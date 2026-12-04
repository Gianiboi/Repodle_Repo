"""RSA: security from how hard it is to factor n = p * q.

Encryption raises a number to the public exponent e mod n; only someone who
knows p and q can compute the private exponent d that undoes it.

This is textbook RSA for learning. Real systems need padding such as OAEP
for encryption and PSS for signatures; without it, RSA is insecure.
"""
import hashlib
import secrets


def is_probable_prime(n, rounds=40):
    """Miller-Rabin primality test."""
    if n < 2:
        return False
    for small in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % small == 0:
            return n == small
    d, r = n - 1, 0
    while d % 2 == 0:
        d //= 2
        r += 1
    for _ in range(rounds):
        x = pow(secrets.randbelow(n - 3) + 2, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    return True


def random_prime(bits):
    while True:
        candidate = secrets.randbits(bits) | (1 << (bits - 1)) | (1 << (bits - 2)) | 1
        if is_probable_prime(candidate):
            return candidate


def keygen(bits=2048, e=65537):
    while True:
        p = random_prime(bits // 2)
        q = random_prime(bits // 2)
        phi = (p - 1) * (q - 1)
        if p != q and phi % e:
            break
    n = p * q
    d = pow(e, -1, phi)
    return (n, e), (n, d, p, q)


def encrypt(public, m):
    n, e = public
    return pow(m, e, n)


def decrypt(private, c):
    """Decrypt with the Chinese remainder theorem: two half-size exponentiations."""
    n, d, p, q = private
    mp = pow(c, d % (p - 1), p)
    mq = pow(c, d % (q - 1), q)
    h = pow(q, -1, p) * (mp - mq) % p
    return mq + h * q


def sign(private, message):
    digest = int.from_bytes(hashlib.sha256(message).digest(), "big")
    return decrypt(private, digest)


def verify(public, message, signature):
    digest = int.from_bytes(hashlib.sha256(message).digest(), "big")
    return encrypt(public, signature) == digest


if __name__ == "__main__":
    public, private = keygen(1024)
    m = int.from_bytes(b"meet me at noon", "big")
    assert decrypt(private, encrypt(public, m)) == m
    signature = sign(private, b"contract v1")
    assert verify(public, b"contract v1", signature)
    assert not verify(public, b"contract v2", signature)
    assert is_probable_prime(2**127 - 1) and not is_probable_prime(2**128 + 1)
    print("ok")
