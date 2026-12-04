"""ECDSA signatures on the NIST P-256 curve with SHA-256.

A signature (r, s) ties the message hash to the private key through a fresh
secret nonce k. Reusing k for two messages reveals the private key, so the
nonce here comes from a cryptographic random source every time.

Written for learning: not constant-time, so never use it for real secrets.
"""
import hashlib
import secrets

P = 2**256 - 2**224 + 2**192 + 2**96 - 1
A = -3
B = 0x5AC635D8AA3A93E7B3EBBD55769886BC651D06B0CC53B0F63BCE3C3E27D2604B
G = (0x6B17D1F2E12C4247F8BCE6E563A440F277037D812DEB33A0F4A13945D898C296,
     0x4FE342E2FE1A7F9B8EE7EB4A7C0F9E162BCE33576B315ECECBB6406837BF51F5)
ORDER = 0xFFFFFFFF00000000FFFFFFFFFFFFFFFFBCE6FAADA7179E84F3B9CAC2FC632551


def point_add(p1, p2):
    if p1 is None:
        return p2
    if p2 is None:
        return p1
    (x1, y1), (x2, y2) = p1, p2
    if x1 == x2 and (y1 + y2) % P == 0:
        return None
    if p1 == p2:
        slope = (3 * x1 * x1 + A) * pow(2 * y1, -1, P) % P
    else:
        slope = (y2 - y1) * pow(x2 - x1, -1, P) % P
    x3 = (slope * slope - x1 - x2) % P
    return x3, (slope * (x1 - x3) - y1) % P


def scalar_mult(k, point):
    result = None
    while k:
        if k & 1:
            result = point_add(result, point)
        point = point_add(point, point)
        k >>= 1
    return result


def hash_to_int(message):
    return int.from_bytes(hashlib.sha256(message).digest(), "big") % ORDER


def keygen():
    private = secrets.randbelow(ORDER - 1) + 1
    return private, scalar_mult(private, G)


def sign(private, message):
    z = hash_to_int(message)
    while True:
        k = secrets.randbelow(ORDER - 1) + 1
        r = scalar_mult(k, G)[0] % ORDER
        if r == 0:
            continue
        s = pow(k, -1, ORDER) * (z + r * private) % ORDER
        if s:
            return r, s


def verify(public, message, signature):
    r, s = signature
    if not (0 < r < ORDER and 0 < s < ORDER):
        return False
    z = hash_to_int(message)
    w = pow(s, -1, ORDER)
    point = point_add(scalar_mult(z * w % ORDER, G), scalar_mult(r * w % ORDER, public))
    return point is not None and point[0] % ORDER == r


if __name__ == "__main__":
    private, public = keygen()
    signature = sign(private, b"pay bob 10 coins")
    assert verify(public, b"pay bob 10 coins", signature)
    assert not verify(public, b"pay bob 99 coins", signature)
    _, other_public = keygen()
    assert not verify(other_public, b"pay bob 10 coins", signature)
    print("ok")
