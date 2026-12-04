"""ML-DSA (FIPS 204): the lattice-based signature scheme formerly called Dilithium.

The signer proves knowledge of short secret vectors s1, s2 with t = A*s1 + s2,
retrying ("Fiat-Shamir with aborts") until a signature leaks nothing about them.

Written for learning. It follows the standard step by step but is slow and
not constant-time, so never use it to protect real secrets.
"""
import hashlib
import os

Q = 8380417
N = 256
D = 13
PARAMS = {
    "ML-DSA-44": dict(tau=39, lam=128, gamma1=1 << 17, gamma2=(Q - 1) // 88, k=4, l=4, eta=2, beta=78, omega=80),
    "ML-DSA-65": dict(tau=49, lam=192, gamma1=1 << 19, gamma2=(Q - 1) // 32, k=6, l=5, eta=4, beta=196, omega=55),
    "ML-DSA-87": dict(tau=60, lam=256, gamma1=1 << 19, gamma2=(Q - 1) // 32, k=8, l=7, eta=2, beta=120, omega=75),
}


def bitrev8(i):
    return int(f"{i:08b}"[::-1], 2)


ZETAS = [pow(1753, bitrev8(i), Q) for i in range(256)]


def shake256(data, length):
    return hashlib.shake_256(data).digest(length)


def mod_pm(r, m):
    """Centred remainder in (-m/2, m/2]."""
    r %= m
    return r - m if r > m // 2 else r


def inf_norm(vector):
    return max(abs(mod_pm(c, Q)) for poly in vector for c in poly)


# Number-theoretic transform
def ntt(w):
    w = list(w)
    m = 0
    length = 128
    while length >= 1:
        for start in range(0, N, 2 * length):
            m += 1
            z = ZETAS[m]
            for j in range(start, start + length):
                t = z * w[j + length] % Q
                w[j + length] = (w[j] - t) % Q
                w[j] = (w[j] + t) % Q
        length //= 2
    return w


def intt(w):
    w = list(w)
    m = 256
    length = 1
    while length < N:
        for start in range(0, N, 2 * length):
            m -= 1
            z = -ZETAS[m]
            for j in range(start, start + length):
                t = w[j]
                w[j] = (t + w[j + length]) % Q
                w[j + length] = z * (t - w[j + length]) % Q
        length *= 2
    return [x * 8347681 % Q for x in w]


def pmul(a, b):
    return [x * y % Q for x, y in zip(a, b)]


def padd(a, b):
    return [(x + y) % Q for x, y in zip(a, b)]


def psub(a, b):
    return [(x - y) % Q for x, y in zip(a, b)]


def mat_vec(a_hat, v_hat):
    out = []
    for row in a_hat:
        acc = [0] * N
        for a, v in zip(row, v_hat):
            acc = padd(acc, pmul(a, v))
        out.append(acc)
    return out


# Bit packing: coefficients of a fixed width, least significant bit first
def pack(coeffs, width):
    value = 0
    for i, c in enumerate(coeffs):
        value |= c << (i * width)
    return value.to_bytes(width * N // 8, "little")


def unpack(data, width):
    value = int.from_bytes(data, "little")
    mask = (1 << width) - 1
    return [(value >> (i * width)) & mask for i in range(N)]


def simple_bit_pack(w, b):
    return pack(w, b.bit_length())


def bit_pack(w, a, b):
    return pack([(b - c) % Q for c in w], (a + b).bit_length())


def bit_unpack(data, a, b):
    return [(b - c) % Q for c in unpack(data, (a + b).bit_length())]


def hint_pack(h, p):
    out = bytearray(p["omega"] + p["k"])
    index = 0
    for i, poly in enumerate(h):
        for j, bit in enumerate(poly):
            if bit:
                out[index] = j
                index += 1
        out[p["omega"] + i] = index
    return bytes(out)


def hint_unpack(y, p):
    omega, k = p["omega"], p["k"]
    h = [[0] * N for _ in range(k)]
    index = 0
    for i in range(k):
        if y[omega + i] < index or y[omega + i] > omega:
            return None
        first = index
        while index < y[omega + i]:
            if index > first and y[index - 1] >= y[index]:
                return None
            h[i][y[index]] = 1
            index += 1
    if any(y[i] for i in range(index, omega)):
        return None
    return h


# Sampling
def rej_ntt_poly(seed):
    stream = hashlib.shake_128(seed).digest(894)
    coeffs, pos = [], 0
    while len(coeffs) < N:
        if pos + 3 > len(stream):
            stream = hashlib.shake_128(seed).digest(2 * len(stream))
        z = stream[pos] + (stream[pos + 1] << 8) + ((stream[pos + 2] & 127) << 16)
        pos += 3
        if z < Q:
            coeffs.append(z)
    return coeffs


def rej_bounded_poly(seed, eta):
    def from_half_byte(b):
        if eta == 2 and b < 15:
            return 2 - b % 5
        if eta == 4 and b < 9:
            return 4 - b
        return None

    stream = shake256(seed, 512)
    coeffs, pos = [], 0
    while len(coeffs) < N:
        if pos >= len(stream):
            stream = shake256(seed, 2 * len(stream))
        byte = stream[pos]
        pos += 1
        for half in (byte & 15, byte >> 4):
            c = from_half_byte(half)
            if c is not None and len(coeffs) < N:
                coeffs.append(c % Q)
    return coeffs


def expand_a(rho, p):
    return [[rej_ntt_poly(rho + bytes([s, r])) for s in range(p["l"])] for r in range(p["k"])]


def expand_s(rho_prime, p):
    l, k = p["l"], p["k"]
    s1 = [rej_bounded_poly(rho_prime + r.to_bytes(2, "little"), p["eta"]) for r in range(l)]
    s2 = [rej_bounded_poly(rho_prime + (r + l).to_bytes(2, "little"), p["eta"]) for r in range(k)]
    return s1, s2


def expand_mask(rho, kappa, p):
    gamma1 = p["gamma1"]
    width = 1 + (gamma1 - 1).bit_length()
    return [bit_unpack(shake256(rho + (kappa + r).to_bytes(2, "little"), 32 * width), gamma1 - 1, gamma1)
            for r in range(p["l"])]


def sample_in_ball(seed, tau):
    stream = shake256(seed, 8 + 4 * N)
    signs = int.from_bytes(stream[:8], "little")
    c = [0] * N
    pos = 8
    for i in range(N - tau, N):
        while True:
            if pos >= len(stream):
                stream = shake256(seed, 2 * len(stream))
            j = stream[pos]
            pos += 1
            if j <= i:
                break
        c[i] = c[j]
        c[j] = Q - 1 if (signs >> (i + tau - N)) & 1 else 1
    return c


# Rounding
def power2round(r):
    r %= Q
    r0 = mod_pm(r, 1 << D)
    return (r - r0) >> D, r0


def decompose(r, gamma2):
    r %= Q
    r0 = mod_pm(r, 2 * gamma2)
    if r - r0 == Q - 1:
        return 0, r0 - 1
    return (r - r0) // (2 * gamma2), r0


def high_bits(r, gamma2):
    return decompose(r, gamma2)[0]


def low_bits(r, gamma2):
    return decompose(r, gamma2)[1]


def make_hint(z, r, gamma2):
    return int(high_bits(r, gamma2) != high_bits(r + z, gamma2))


def use_hint(h, r, gamma2):
    m = (Q - 1) // (2 * gamma2)
    r1, r0 = decompose(r, gamma2)
    if h and r0 > 0:
        return (r1 + 1) % m
    if h:
        return (r1 - 1) % m
    return r1


def w1_encode(w1, p):
    top = (Q - 1) // (2 * p["gamma2"]) - 1
    return b"".join(simple_bit_pack(poly, top) for poly in w1)


# Key and signature formats
def pk_encode(rho, t1):
    return rho + b"".join(simple_bit_pack(t, (1 << (23 - D)) - 1) for t in t1)


def pk_decode(pk, p):
    width = 32 * (23 - D)
    return pk[:32], [unpack(pk[32 + width * i:32 + width * (i + 1)], 23 - D) for i in range(p["k"])]


def sk_encode(rho, key, tr, s1, s2, t0, p):
    eta = p["eta"]
    out = rho + key + tr
    out += b"".join(bit_pack(s, eta, eta) for s in s1)
    out += b"".join(bit_pack(s, eta, eta) for s in s2)
    out += b"".join(bit_pack(t, (1 << (D - 1)) - 1, 1 << (D - 1)) for t in t0)
    return out


def sk_decode(sk, p):
    eta, k, l = p["eta"], p["k"], p["l"]
    rho, key, tr = sk[:32], sk[32:64], sk[64:128]
    size = 32 * (2 * eta).bit_length()
    pos = 128
    s1 = []
    for _ in range(l):
        s1.append(bit_unpack(sk[pos:pos + size], eta, eta))
        pos += size
    s2 = []
    for _ in range(k):
        s2.append(bit_unpack(sk[pos:pos + size], eta, eta))
        pos += size
    t0 = []
    for _ in range(k):
        t0.append(bit_unpack(sk[pos:pos + 32 * D], (1 << (D - 1)) - 1, 1 << (D - 1)))
        pos += 32 * D
    return rho, key, tr, s1, s2, t0


def sig_encode(c_tilde, z, h, p):
    gamma1 = p["gamma1"]
    return c_tilde + b"".join(bit_pack(poly, gamma1 - 1, gamma1) for poly in z) + hint_pack(h, p)


def sig_decode(sig, p):
    gamma1 = p["gamma1"]
    c_len = p["lam"] // 4
    size = 32 * (1 + (gamma1 - 1).bit_length())
    z = [bit_unpack(sig[c_len + size * i:c_len + size * (i + 1)], gamma1 - 1, gamma1) for i in range(p["l"])]
    h = hint_unpack(sig[c_len + size * p["l"]:], p)
    return sig[:c_len], z, h


# ML-DSA itself
def keygen(params="ML-DSA-44", seed=None):
    """Return (public key, secret key) from a 32-byte seed."""
    p = PARAMS[params]
    seed = seed or os.urandom(32)
    expanded = shake256(seed + bytes([p["k"], p["l"]]), 128)
    rho, rho_prime, key = expanded[:32], expanded[32:96], expanded[96:]
    a_hat = expand_a(rho, p)
    s1, s2 = expand_s(rho_prime, p)
    t = [padd(intt(x), s) for x, s in zip(mat_vec(a_hat, [ntt(s) for s in s1]), s2)]
    t1, t0 = [], []
    for poly in t:
        pairs = [power2round(c) for c in poly]
        t1.append([hi for hi, _ in pairs])
        t0.append([lo % Q for _, lo in pairs])
    pk = pk_encode(rho, t1)
    tr = shake256(pk, 64)
    return pk, sk_encode(rho, key, tr, s1, s2, t0, p)


def sign(sk, message, params="ML-DSA-44", context=b"", deterministic=False):
    p = PARAMS[params]
    gamma1, gamma2, beta = p["gamma1"], p["gamma2"], p["beta"]
    m_prime = bytes([0, len(context)]) + context + message
    rho, key, tr, s1, s2, t0 = sk_decode(sk, p)
    s1_hat = [ntt(s) for s in s1]
    s2_hat = [ntt(s) for s in s2]
    t0_hat = [ntt(t) for t in t0]
    a_hat = expand_a(rho, p)
    mu = shake256(tr + m_prime, 64)
    rnd = bytes(32) if deterministic else os.urandom(32)
    rho_pp = shake256(key + rnd + mu, 64)
    kappa = 0
    while True:
        y = expand_mask(rho_pp, kappa, p)
        kappa += p["l"]
        w = [intt(x) for x in mat_vec(a_hat, [ntt(v) for v in y])]
        w1 = [[high_bits(c, gamma2) for c in poly] for poly in w]
        c_tilde = shake256(mu + w1_encode(w1, p), p["lam"] // 4)
        c_hat = ntt(sample_in_ball(c_tilde, p["tau"]))
        cs1 = [intt(pmul(c_hat, s)) for s in s1_hat]
        cs2 = [intt(pmul(c_hat, s)) for s in s2_hat]
        z = [padd(a, b) for a, b in zip(y, cs1)]
        w_minus = [psub(a, b) for a, b in zip(w, cs2)]
        r0 = [[low_bits(c, gamma2) for c in poly] for poly in w_minus]
        if inf_norm(z) >= gamma1 - beta or max(abs(c) for poly in r0 for c in poly) >= gamma2 - beta:
            continue
        ct0 = [intt(pmul(c_hat, t)) for t in t0_hat]
        h = [[make_hint((-a) % Q, (b + a) % Q, gamma2) for a, b in zip(ct, wm)] for ct, wm in zip(ct0, w_minus)]
        if inf_norm(ct0) >= gamma2 or sum(map(sum, h)) > p["omega"]:
            continue
        return sig_encode(c_tilde, z, h, p)


def verify(pk, message, signature, params="ML-DSA-44", context=b""):
    p = PARAMS[params]
    c_len = p["lam"] // 4
    expected = c_len + p["l"] * 32 * (1 + (p["gamma1"] - 1).bit_length()) + p["omega"] + p["k"]
    if len(signature) != expected or len(context) > 255:
        return False
    rho, t1 = pk_decode(pk, p)
    c_tilde, z, h = sig_decode(signature, p)
    if h is None or inf_norm(z) >= p["gamma1"] - p["beta"]:
        return False
    m_prime = bytes([0, len(context)]) + context + message
    mu = shake256(shake256(pk, 64) + m_prime, 64)
    c_hat = ntt(sample_in_ball(c_tilde, p["tau"]))
    az = mat_vec(expand_a(rho, p), [ntt(v) for v in z])
    ct1 = [pmul(c_hat, ntt([(c << D) % Q for c in t])) for t in t1]
    w_approx = [intt(psub(a, b)) for a, b in zip(az, ct1)]
    w1 = [[use_hint(hb, c, p["gamma2"]) for hb, c in zip(hp, wp)] for hp, wp in zip(h, w_approx)]
    return shake256(mu + w1_encode(w1, p), c_len) == c_tilde


if __name__ == "__main__":
    for name in PARAMS:
        pk, sk = keygen(name)
        signature = sign(sk, b"attack at dawn", name)
        assert verify(pk, b"attack at dawn", signature, name)
        assert not verify(pk, b"attack at dusk", signature, name)
        assert not verify(pk, b"attack at dawn", signature, name, context=b"other")
    print("ok")
