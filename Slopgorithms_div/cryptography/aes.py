"""AES block cipher (FIPS 197) for 128, 192 and 256-bit keys.

Each round substitutes bytes through the S-box, shifts rows, mixes columns
and adds a round key. The S-box is built here from its definition: the
inverse in GF(2^8) followed by an affine transform.

Written for learning: table lookups are not constant-time, and a single
block is not a mode of operation, so never use it to protect real secrets.
"""


def gf_mul(a, b):
    """Multiply two bytes as polynomials modulo x^8 + x^4 + x^3 + x + 1."""
    product = 0
    while b:
        if b & 1:
            product ^= a
        a = ((a << 1) ^ 0x11B) if a & 0x80 else a << 1
        b >>= 1
    return product


def rotl8(x, n):
    return ((x << n) | (x >> (8 - n))) & 0xFF


def build_sbox():
    sbox = []
    for x in range(256):
        inverse = 0
        if x:
            inverse = 1
            for _ in range(254):
                inverse = gf_mul(inverse, x)
        sbox.append(inverse ^ rotl8(inverse, 1) ^ rotl8(inverse, 2) ^ rotl8(inverse, 3) ^ rotl8(inverse, 4) ^ 0x63)
    return sbox


SBOX = build_sbox()
INV_SBOX = [SBOX.index(i) for i in range(256)]


def expand_key(key):
    nk = len(key) // 4
    if nk not in (4, 6, 8):
        raise ValueError("key must be 16, 24 or 32 bytes")
    rounds = nk + 6
    words = [list(key[4 * i:4 * i + 4]) for i in range(nk)]
    rcon = 1
    for i in range(nk, 4 * (rounds + 1)):
        temp = list(words[i - 1])
        if i % nk == 0:
            temp = [SBOX[b] for b in temp[1:] + temp[:1]]
            temp[0] ^= rcon
            rcon = gf_mul(rcon, 2)
        elif nk > 6 and i % nk == 4:
            temp = [SBOX[b] for b in temp]
        words.append([a ^ b for a, b in zip(words[i - nk], temp)])
    return [sum(words[4 * r:4 * r + 4], []) for r in range(rounds + 1)]


def shift_rows(s):
    return [s[r + 4 * ((c + r) % 4)] for c in range(4) for r in range(4)]


def inv_shift_rows(s):
    return [s[r + 4 * ((c - r) % 4)] for c in range(4) for r in range(4)]


def mix_columns(s, m):
    out = []
    for c in range(4):
        col = s[4 * c:4 * c + 4]
        for r in range(4):
            value = 0
            for i in range(4):
                value ^= gf_mul(m[(i - r) % 4], col[i])
            out.append(value)
    return out


def add_round_key(s, k):
    return [a ^ b for a, b in zip(s, k)]


def encrypt_block(key, block):
    round_keys = expand_key(key)
    state = add_round_key(list(block), round_keys[0])
    for rnd in range(1, len(round_keys)):
        state = shift_rows([SBOX[b] for b in state])
        if rnd < len(round_keys) - 1:
            state = mix_columns(state, [2, 3, 1, 1])
        state = add_round_key(state, round_keys[rnd])
    return bytes(state)


def decrypt_block(key, block):
    round_keys = expand_key(key)
    state = add_round_key(list(block), round_keys[-1])
    for rnd in range(len(round_keys) - 2, -1, -1):
        state = [INV_SBOX[b] for b in inv_shift_rows(state)]
        state = add_round_key(state, round_keys[rnd])
        if rnd > 0:
            state = mix_columns(state, [14, 11, 13, 9])
    return bytes(state)


if __name__ == "__main__":
    plain = bytes.fromhex("00112233445566778899aabbccddeeff")
    vectors = {  # FIPS 197, appendix C
        16: "69c4e0d86a7b0430d8cdb78070b4c55a",
        24: "dda97ca4864cdfe06eaf70a0ec0d7191",
        32: "8ea2b7ca516745bfeafc49904b496089",
    }
    for size, expected in vectors.items():
        key = bytes(range(size))
        cipher = encrypt_block(key, plain)
        assert cipher.hex() == expected
        assert decrypt_block(key, cipher) == plain
    print("ok")
