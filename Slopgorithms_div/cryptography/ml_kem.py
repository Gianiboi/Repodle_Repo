"""ML-KEM (FIPS 203): the lattice-based key encapsulation mechanism formerly called Kyber.

Two parties end up with the same 32-byte shared secret: one publishes an
encapsulation key, the other uses it to wrap a fresh secret into a ciphertext,
and only the holder of the decapsulation key can unwrap it.

Written for learning. It follows the standard step by step but is slow and
not constant-time, so never use it to protect real secrets.
"""
import hashlib
import os

Q = 3329
N = 256
PARAMS = {
    "ML-KEM-512": dict(k=2, eta1=3, eta2=2, du=10, dv=4),
    "ML-KEM-768": dict(k=3, eta1=2, eta2=2, du=10, dv=4),
    "ML-KEM-1024": dict(k=4, eta1=2, eta2=2, du=11, dv=5),
}


def bitrev7(i):
    return int(f"{i:07b}"[::-1], 2)


ZETAS = [pow(17, bitrev7(i), Q) for i in range(128)]
GAMMAS = [pow(17, 2 * bitrev7(i) + 1, Q) for i in range(128)]


# Hash functions used by the standard
def G(data):
    digest = hashlib.sha3_512(data).digest()
    return digest[:32], digest[32:]


def H(data):
    return hashlib.sha3_256(data).digest()


def J(data):
    return hashlib.shake_256(data).digest(32)


def prf(eta, seed, nonce):
    return hashlib.shake_256(seed + bytes([nonce])).digest(64 * eta)


# Encoding: 256 coefficients of d bits each, least significant bit first
def byte_encode(f, d):
    value = 0
    for i, coeff in enumerate(f):
        value |= coeff << (i * d)
    return value.to_bytes(32 * d, "little")


def byte_decode(data, d):
    value = int.from_bytes(data, "little")
    mask = (1 << d) - 1
    f = [(value >> (i * d)) & mask for i in range(N)]
    return [c % Q for c in f] if d == 12 else f


def compress(f, d):
    return [((x << d) + Q // 2) // Q % (1 << d) for x in f]


def decompress(f, d):
    return [(y * Q + (1 << (d - 1))) >> d for y in f]


# Sampling
def sample_ntt(seed):
    """Uniform polynomial in NTT form, read from a SHAKE128 stream by rejection."""
    stream = hashlib.shake_128(seed).digest(840)
    coeffs, pos = [], 0
    while len(coeffs) < N:
        if pos + 3 > len(stream):
            stream = hashlib.shake_128(seed).digest(2 * len(stream))
        b0, b1, b2 = stream[pos:pos + 3]
        pos += 3
        d1 = b0 + 256 * (b1 % 16)
        d2 = b1 // 16 + 16 * b2
        if d1 < Q:
            coeffs.append(d1)
        if d2 < Q and len(coeffs) < N:
            coeffs.append(d2)
    return coeffs


def sample_cbd(data, eta):
    """Small noise polynomial from a centred binomial distribution."""
    bits = int.from_bytes(data, "little")
    low = (1 << eta) - 1
    f = []
    for i in range(N):
        chunk = (bits >> (2 * i * eta)) & ((1 << 2 * eta) - 1)
        a = bin(chunk & low).count("1")
        b = bin(chunk >> eta).count("1")
        f.append((a - b) % Q)
    return f


# Number-theoretic transform: fast polynomial multiplication mod X^256 + 1
def ntt(f):
    f = list(f)
    i = 1
    length = 128
    while length >= 2:
        for start in range(0, N, 2 * length):
            zeta = ZETAS[i]
            i += 1
            for j in range(start, start + length):
                t = zeta * f[j + length] % Q
                f[j + length] = (f[j] - t) % Q
                f[j] = (f[j] + t) % Q
        length //= 2
    return f


def intt(f):
    f = list(f)
    i = 127
    length = 2
    while length <= 128:
        for start in range(0, N, 2 * length):
            zeta = ZETAS[i]
            i -= 1
            for j in range(start, start + length):
                t = f[j]
                f[j] = (t + f[j + length]) % Q
                f[j + length] = zeta * (f[j + length] - t) % Q
        length *= 2
    return [x * 3303 % Q for x in f]


def multiply_ntts(f, g):
    h = [0] * N
    for i in range(128):
        a0, a1 = f[2 * i], f[2 * i + 1]
        b0, b1 = g[2 * i], g[2 * i + 1]
        h[2 * i] = (a0 * b0 + a1 * b1 * GAMMAS[i]) % Q
        h[2 * i + 1] = (a0 * b1 + a1 * b0) % Q
    return h


def add(f, g):
    return [(a + b) % Q for a, b in zip(f, g)]


def sub(f, g):
    return [(a - b) % Q for a, b in zip(f, g)]


# K-PKE: the inner public-key encryption scheme
def kpke_keygen(d, p):
    k = p["k"]
    rho, sigma = G(d + bytes([k]))
    a_hat = [[sample_ntt(rho + bytes([j, i])) for j in range(k)] for i in range(k)]
    nonce = 0
    s = []
    for _ in range(k):
        s.append(sample_cbd(prf(p["eta1"], sigma, nonce), p["eta1"]))
        nonce += 1
    e = []
    for _ in range(k):
        e.append(sample_cbd(prf(p["eta1"], sigma, nonce), p["eta1"]))
        nonce += 1
    s_hat = [ntt(x) for x in s]
    e_hat = [ntt(x) for x in e]
    t_hat = []
    for i in range(k):
        acc = e_hat[i]
        for j in range(k):
            acc = add(acc, multiply_ntts(a_hat[i][j], s_hat[j]))
        t_hat.append(acc)
    ek = b"".join(byte_encode(t, 12) for t in t_hat) + rho
    dk = b"".join(byte_encode(s, 12) for s in s_hat)
    return ek, dk


def kpke_encrypt(ek, message, r, p):
    k, du, dv = p["k"], p["du"], p["dv"]
    t_hat = [byte_decode(ek[384 * i:384 * (i + 1)], 12) for i in range(k)]
    rho = ek[384 * k:]
    a_hat = [[sample_ntt(rho + bytes([j, i])) for j in range(k)] for i in range(k)]
    nonce = 0
    y = []
    for _ in range(k):
        y.append(sample_cbd(prf(p["eta1"], r, nonce), p["eta1"]))
        nonce += 1
    e1 = []
    for _ in range(k):
        e1.append(sample_cbd(prf(p["eta2"], r, nonce), p["eta2"]))
        nonce += 1
    e2 = sample_cbd(prf(p["eta2"], r, nonce), p["eta2"])
    y_hat = [ntt(x) for x in y]
    u = []
    for i in range(k):
        acc = [0] * N
        for j in range(k):
            acc = add(acc, multiply_ntts(a_hat[j][i], y_hat[j]))
        u.append(add(intt(acc), e1[i]))
    mu = decompress(byte_decode(message, 1), 1)
    acc = [0] * N
    for i in range(k):
        acc = add(acc, multiply_ntts(t_hat[i], y_hat[i]))
    v = add(add(intt(acc), e2), mu)
    c1 = b"".join(byte_encode(compress(x, du), du) for x in u)
    c2 = byte_encode(compress(v, dv), dv)
    return c1 + c2


def kpke_decrypt(dk, ciphertext, p):
    k, du, dv = p["k"], p["du"], p["dv"]
    size = 32 * du
    u = [decompress(byte_decode(ciphertext[size * i:size * (i + 1)], du), du) for i in range(k)]
    v = decompress(byte_decode(ciphertext[size * k:], dv), dv)
    s_hat = [byte_decode(dk[384 * i:384 * (i + 1)], 12) for i in range(k)]
    acc = [0] * N
    for i in range(k):
        acc = add(acc, multiply_ntts(s_hat[i], ntt(u[i])))
    w = sub(v, intt(acc))
    return byte_encode(compress(w, 1), 1)


# ML-KEM itself
def keygen(params="ML-KEM-768", seed=None):
    """Return (encapsulation key, decapsulation key). seed is d || z, 64 bytes."""
    p = PARAMS[params]
    seed = seed or os.urandom(64)
    d, z = seed[:32], seed[32:]
    ek, dk_pke = kpke_keygen(d, p)
    dk = dk_pke + ek + H(ek) + z
    return ek, dk


def encapsulate(ek, params="ML-KEM-768", message=None):
    """Return (shared secret, ciphertext) for the holder of ek."""
    p = PARAMS[params]
    message = message or os.urandom(32)
    shared, r = G(message + H(ek))
    return shared, kpke_encrypt(ek, message, r, p)


def decapsulate(dk, ciphertext, params="ML-KEM-768"):
    """Recover the shared secret. A tampered ciphertext yields an unrelated secret."""
    p = PARAMS[params]
    k = p["k"]
    dk_pke = dk[:384 * k]
    ek = dk[384 * k:768 * k + 32]
    h = dk[768 * k + 32:768 * k + 64]
    z = dk[768 * k + 64:]
    message = kpke_decrypt(dk_pke, ciphertext, p)
    shared, r = G(message + h)
    rejected = J(z + ciphertext)
    if kpke_encrypt(ek, message, r, p) != ciphertext:
        return rejected
    return shared


if __name__ == "__main__":
    for name in PARAMS:
        ek, dk = keygen(name)
        secret, ciphertext = encapsulate(ek, name)
        assert decapsulate(dk, ciphertext, name) == secret
        tampered = bytes([ciphertext[0] ^ 1]) + ciphertext[1:]
        assert decapsulate(dk, tampered, name) != secret
    print("ok")
