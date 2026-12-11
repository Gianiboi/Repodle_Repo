"""SLH-DSA (FIPS 205): the stateless hash-based signature scheme formerly called SPHINCS+.

Security rests only on the hash function. A message picks a few-time FORS key
inside a huge hypertree of Merkle trees whose leaves are one-time WOTS+ keys,
and the signature is the path of signatures from that key up to the root.

This uses the SHAKE parameter sets. Written for learning: slow and not
constant-time, so never use it to protect real secrets.
"""
import hashlib
import os

#            n   h   d  h'  a   k  lg_w  m
PARAMS = {
    "SLH-DSA-SHAKE-128s": (16, 63, 7, 9, 12, 14, 4, 30),
    "SLH-DSA-SHAKE-128f": (16, 66, 22, 3, 6, 33, 4, 34),
    "SLH-DSA-SHAKE-192s": (24, 63, 7, 9, 14, 17, 4, 39),
    "SLH-DSA-SHAKE-192f": (24, 66, 22, 3, 8, 33, 4, 42),
    "SLH-DSA-SHAKE-256s": (32, 64, 8, 8, 14, 22, 4, 47),
    "SLH-DSA-SHAKE-256f": (32, 68, 17, 4, 9, 35, 4, 49),
}

WOTS_HASH, WOTS_PK, TREE, FORS_TREE, FORS_ROOTS, WOTS_PRF, FORS_PRF = range(7)


class Address:
    """The 32-byte address that makes every hash call in the structure unique."""

    def __init__(self, data=None):
        self.data = bytearray(data or 32)

    def copy(self):
        return Address(self.data)

    def _set(self, start, length, value):
        self.data[start:start + length] = value.to_bytes(length, "big")

    def set_layer(self, x):
        self._set(0, 4, x)

    def set_tree(self, x):
        self._set(4, 12, x)

    def set_type_and_clear(self, x):
        self._set(16, 4, x)
        self.data[20:32] = bytes(12)

    def set_key_pair(self, x):
        self._set(20, 4, x)

    def get_key_pair(self):
        return int.from_bytes(self.data[20:24], "big")

    def set_chain(self, x):
        self._set(24, 4, x)

    set_tree_height = set_chain

    def set_hash(self, x):
        self._set(28, 4, x)

    set_tree_index = set_hash

    def get_tree_index(self):
        return int.from_bytes(self.data[28:32], "big")

    def __bytes__(self):
        return bytes(self.data)


class SLHDSA:
    def __init__(self, name="SLH-DSA-SHAKE-128f"):
        self.n, self.h, self.d, self.hp, self.a, self.k, self.lg_w, self.m = PARAMS[name]
        self.w = 1 << self.lg_w
        self.len1 = (8 * self.n + self.lg_w - 1) // self.lg_w
        self.len2 = ((self.len1 * (self.w - 1)).bit_length() - 1) // self.lg_w + 1
        self.len = self.len1 + self.len2

    # Tweakable hash functions, all built from SHAKE256
    def _shake(self, *parts, length=None):
        return hashlib.shake_256(b"".join(parts)).digest(length or self.n)

    def F(self, pk_seed, adrs, *blocks):
        return self._shake(pk_seed, bytes(adrs), *blocks)

    H = T = F

    def prf(self, pk_seed, sk_seed, adrs):
        return self._shake(pk_seed, bytes(adrs), sk_seed)

    def prf_msg(self, sk_prf, opt_rand, message):
        return self._shake(sk_prf, opt_rand, message)

    def h_msg(self, r, pk_seed, pk_root, message):
        return self._shake(r, pk_seed, pk_root, message, length=self.m)

    @staticmethod
    def base_2b(data, b, out_len):
        total = bits = pos = 0
        out = []
        for _ in range(out_len):
            while bits < b:
                total = (total << 8) + data[pos]
                pos += 1
                bits += 8
            bits -= b
            out.append((total >> bits) & ((1 << b) - 1))
        return out

    # WOTS+ one-time signatures
    def chain(self, x, start, steps, pk_seed, adrs):
        for j in range(start, start + steps):
            adrs.set_hash(j)
            x = self.F(pk_seed, adrs, x)
        return x

    def _wots_secret(self, sk_seed, pk_seed, adrs, i):
        sk_adrs = adrs.copy()
        sk_adrs.set_type_and_clear(WOTS_PRF)
        sk_adrs.set_key_pair(adrs.get_key_pair())
        sk_adrs.set_chain(i)
        return self.prf(pk_seed, sk_seed, sk_adrs)

    def _wots_compress(self, ends, pk_seed, adrs):
        pk_adrs = adrs.copy()
        pk_adrs.set_type_and_clear(WOTS_PK)
        pk_adrs.set_key_pair(adrs.get_key_pair())
        return self.T(pk_seed, pk_adrs, *ends)

    def _wots_digits(self, message):
        digits = self.base_2b(message, self.lg_w, self.len1)
        checksum = sum(self.w - 1 - x for x in digits)
        checksum <<= (8 - (self.len2 * self.lg_w) % 8) % 8
        checksum_bytes = checksum.to_bytes((self.len2 * self.lg_w + 7) // 8, "big")
        return digits + self.base_2b(checksum_bytes, self.lg_w, self.len2)

    def wots_pk_gen(self, sk_seed, pk_seed, adrs):
        ends = []
        for i in range(self.len):
            secret = self._wots_secret(sk_seed, pk_seed, adrs, i)
            adrs.set_chain(i)
            ends.append(self.chain(secret, 0, self.w - 1, pk_seed, adrs))
        return self._wots_compress(ends, pk_seed, adrs)

    def wots_sign(self, message, sk_seed, pk_seed, adrs):
        signature = []
        for i, digit in enumerate(self._wots_digits(message)):
            secret = self._wots_secret(sk_seed, pk_seed, adrs, i)
            adrs.set_chain(i)
            signature.append(self.chain(secret, 0, digit, pk_seed, adrs))
        return signature

    def wots_pk_from_sig(self, signature, message, pk_seed, adrs):
        ends = []
        for i, digit in enumerate(self._wots_digits(message)):
            adrs.set_chain(i)
            ends.append(self.chain(signature[i], digit, self.w - 1 - digit, pk_seed, adrs))
        return self._wots_compress(ends, pk_seed, adrs)

    # XMSS: a Merkle tree of WOTS+ keys
    def xmss_node(self, sk_seed, i, z, pk_seed, adrs):
        if z == 0:
            adrs.set_type_and_clear(WOTS_HASH)
            adrs.set_key_pair(i)
            return self.wots_pk_gen(sk_seed, pk_seed, adrs)
        left = self.xmss_node(sk_seed, 2 * i, z - 1, pk_seed, adrs)
        right = self.xmss_node(sk_seed, 2 * i + 1, z - 1, pk_seed, adrs)
        adrs.set_type_and_clear(TREE)
        adrs.set_tree_height(z)
        adrs.set_tree_index(i)
        return self.H(pk_seed, adrs, left, right)

    def xmss_sign(self, message, sk_seed, idx, pk_seed, adrs):
        auth = [self.xmss_node(sk_seed, (idx >> j) ^ 1, j, pk_seed, adrs) for j in range(self.hp)]
        adrs.set_type_and_clear(WOTS_HASH)
        adrs.set_key_pair(idx)
        return self.wots_sign(message, sk_seed, pk_seed, adrs) + auth

    def _climb(self, node, index, auth, pk_seed, adrs):
        """Hash a leaf up to its root using the authentication path."""
        for j, sibling in enumerate(auth):
            adrs.set_tree_height(j + 1)
            if (index >> j) % 2 == 0:
                adrs.set_tree_index(adrs.get_tree_index() // 2)
                node = self.H(pk_seed, adrs, node, sibling)
            else:
                adrs.set_tree_index((adrs.get_tree_index() - 1) // 2)
                node = self.H(pk_seed, adrs, sibling, node)
        return node

    def xmss_pk_from_sig(self, idx, signature, message, pk_seed, adrs):
        adrs.set_type_and_clear(WOTS_HASH)
        adrs.set_key_pair(idx)
        node = self.wots_pk_from_sig(signature[:self.len], message, pk_seed, adrs)
        adrs.set_type_and_clear(TREE)
        adrs.set_tree_index(idx)
        return self._climb(node, idx, signature[self.len:], pk_seed, adrs)

    # The hypertree: d layers of XMSS trees, each signing the root below it
    def ht_sign(self, message, sk_seed, pk_seed, idx_tree, idx_leaf):
        adrs = Address()
        adrs.set_tree(idx_tree)
        sig = self.xmss_sign(message, sk_seed, idx_leaf, pk_seed, adrs)
        out = list(sig)
        root = self.xmss_pk_from_sig(idx_leaf, sig, message, pk_seed, adrs)
        for layer in range(1, self.d):
            idx_leaf = idx_tree % (1 << self.hp)
            idx_tree >>= self.hp
            adrs.set_layer(layer)
            adrs.set_tree(idx_tree)
            sig = self.xmss_sign(root, sk_seed, idx_leaf, pk_seed, adrs)
            out += sig
            if layer < self.d - 1:
                root = self.xmss_pk_from_sig(idx_leaf, sig, root, pk_seed, adrs)
        return out

    def ht_verify(self, message, signature, pk_seed, idx_tree, idx_leaf, pk_root):
        size = self.len + self.hp
        adrs = Address()
        adrs.set_tree(idx_tree)
        node = self.xmss_pk_from_sig(idx_leaf, signature[:size], message, pk_seed, adrs)
        for layer in range(1, self.d):
            idx_leaf = idx_tree % (1 << self.hp)
            idx_tree >>= self.hp
            adrs.set_layer(layer)
            adrs.set_tree(idx_tree)
            node = self.xmss_pk_from_sig(idx_leaf, signature[layer * size:(layer + 1) * size], node, pk_seed, adrs)
        return node == pk_root

    # FORS: k small Merkle trees, one revealed leaf each
    def fors_secret(self, sk_seed, pk_seed, adrs, idx):
        sk_adrs = adrs.copy()
        sk_adrs.set_type_and_clear(FORS_PRF)
        sk_adrs.set_key_pair(adrs.get_key_pair())
        sk_adrs.set_tree_index(idx)
        return self.prf(pk_seed, sk_seed, sk_adrs)

    def fors_node(self, sk_seed, i, z, pk_seed, adrs):
        if z == 0:
            secret = self.fors_secret(sk_seed, pk_seed, adrs, i)
            adrs.set_tree_height(0)
            adrs.set_tree_index(i)
            return self.F(pk_seed, adrs, secret)
        left = self.fors_node(sk_seed, 2 * i, z - 1, pk_seed, adrs)
        right = self.fors_node(sk_seed, 2 * i + 1, z - 1, pk_seed, adrs)
        adrs.set_tree_height(z)
        adrs.set_tree_index(i)
        return self.H(pk_seed, adrs, left, right)

    def fors_sign(self, digest, sk_seed, pk_seed, adrs):
        out = []
        for i, index in enumerate(self.base_2b(digest, self.a, self.k)):
            out.append(self.fors_secret(sk_seed, pk_seed, adrs, (i << self.a) + index))
            for j in range(self.a):
                sibling = (index >> j) ^ 1
                out.append(self.fors_node(sk_seed, (i << (self.a - j)) + sibling, j, pk_seed, adrs))
        return out

    def fors_pk_from_sig(self, signature, digest, pk_seed, adrs):
        roots = []
        for i, index in enumerate(self.base_2b(digest, self.a, self.k)):
            block = signature[i * (self.a + 1):(i + 1) * (self.a + 1)]
            adrs.set_tree_height(0)
            adrs.set_tree_index((i << self.a) + index)
            node = self.F(pk_seed, adrs, block[0])
            roots.append(self._climb(node, index, block[1:], pk_seed, adrs))
        pk_adrs = adrs.copy()
        pk_adrs.set_type_and_clear(FORS_ROOTS)
        pk_adrs.set_key_pair(adrs.get_key_pair())
        return self.T(pk_seed, pk_adrs, *roots)

    # Splitting the message digest into the FORS message and the leaf to use
    def _split_digest(self, digest):
        md_len = (self.k * self.a + 7) // 8
        tree_bits = self.h - self.h // self.d
        tree_len = (tree_bits + 7) // 8
        leaf_bits = self.h // self.d
        leaf_len = (leaf_bits + 7) // 8
        md = digest[:md_len]
        idx_tree = int.from_bytes(digest[md_len:md_len + tree_len], "big") % (1 << tree_bits)
        idx_leaf = int.from_bytes(digest[md_len + tree_len:md_len + tree_len + leaf_len], "big") % (1 << leaf_bits)
        return md, idx_tree, idx_leaf

    # SLH-DSA itself
    def keygen(self, seed=None):
        """Return (public key, secret key) from 3n bytes of randomness."""
        seed = seed or os.urandom(3 * self.n)
        sk_seed, sk_prf, pk_seed = seed[:self.n], seed[self.n:2 * self.n], seed[2 * self.n:]
        adrs = Address()
        adrs.set_layer(self.d - 1)
        pk_root = self.xmss_node(sk_seed, 0, self.hp, pk_seed, adrs)
        return pk_seed + pk_root, sk_seed + sk_prf + pk_seed + pk_root

    def sign(self, sk, message, context=b"", deterministic=False):
        n = self.n
        sk_seed, sk_prf, pk_seed, pk_root = (sk[i * n:(i + 1) * n] for i in range(4))
        m_prime = bytes([0, len(context)]) + context + message
        opt_rand = pk_seed if deterministic else os.urandom(n)
        r = self.prf_msg(sk_prf, opt_rand, m_prime)
        md, idx_tree, idx_leaf = self._split_digest(self.h_msg(r, pk_seed, pk_root, m_prime))
        adrs = Address()
        adrs.set_tree(idx_tree)
        adrs.set_type_and_clear(FORS_TREE)
        adrs.set_key_pair(idx_leaf)
        fors = self.fors_sign(md, sk_seed, pk_seed, adrs)
        fors_pk = self.fors_pk_from_sig(fors, md, pk_seed, adrs)
        ht = self.ht_sign(fors_pk, sk_seed, pk_seed, idx_tree, idx_leaf)
        return r + b"".join(fors) + b"".join(ht)

    def verify(self, pk, message, signature, context=b""):
        n = self.n
        fors_count = self.k * (self.a + 1)
        ht_count = self.d * (self.len + self.hp)
        if len(signature) != n * (1 + fors_count + ht_count) or len(context) > 255:
            return False
        pk_seed, pk_root = pk[:n], pk[n:]
        blocks = [signature[i:i + n] for i in range(0, len(signature), n)]
        r, fors, ht = blocks[0], blocks[1:1 + fors_count], blocks[1 + fors_count:]
        m_prime = bytes([0, len(context)]) + context + message
        md, idx_tree, idx_leaf = self._split_digest(self.h_msg(r, pk_seed, pk_root, m_prime))
        adrs = Address()
        adrs.set_tree(idx_tree)
        adrs.set_type_and_clear(FORS_TREE)
        adrs.set_key_pair(idx_leaf)
        fors_pk = self.fors_pk_from_sig(fors, md, pk_seed, adrs)
        return self.ht_verify(fors_pk, ht, pk_seed, idx_tree, idx_leaf, pk_root)


if __name__ == "__main__":
    scheme = SLHDSA("SLH-DSA-SHAKE-128f")
    pk, sk = scheme.keygen()
    signature = scheme.sign(sk, b"hash-based and proud")
    assert len(signature) == 17088
    assert scheme.verify(pk, b"hash-based and proud", signature)
    assert not scheme.verify(pk, b"hash-based and loud", signature)
    broken = signature[:-1] + bytes([signature[-1] ^ 1])
    assert not scheme.verify(pk, b"hash-based and proud", broken)
    print("ok")
