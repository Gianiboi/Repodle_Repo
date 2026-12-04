"""Ed25519 signatures (RFC 8032) on a twisted Edwards curve.

Unlike ECDSA the nonce is derived from the key and the message, so the same
input always gives the same signature and a bad random source cannot leak
the key.

Written for learning: not constant-time, so never use it for real secrets.
"""
import hashlib
import os

P = 2**255 - 19
D = -121665 * pow(121666, -1, P) % P
ORDER = 2**252 + 27742317777372353535851937790883648493
SQRT_M1 = pow(2, (P - 1) // 4, P)


def recover_x(y, sign):
    if y >= P:
        return None
    x2 = (y * y - 1) * pow(D * y * y + 1, -1, P) % P
    if x2 == 0:
        return None if sign else 0
    x = pow(x2, (P + 3) // 8, P)
    if (x * x - x2) % P:
        x = x * SQRT_M1 % P
    if (x * x - x2) % P:
        return None
    return P - x if (x & 1) != sign else x


GY = 4 * pow(5, -1, P) % P
GX = recover_x(GY, 0)
BASE = (GX, GY, 1, GX * GY % P)  # extended coordinates (X, Y, Z, T)


def point_add(p, q):
    a = (p[1] - p[0]) * (q[1] - q[0]) % P
    b = (p[1] + p[0]) * (q[1] + q[0]) % P
    c = 2 * p[3] * q[3] * D % P
    d = 2 * p[2] * q[2] % P
    e, f, g, h = b - a, d - c, d + c, b + a
    return e * f % P, g * h % P, f * g % P, e * h % P


def scalar_mult(k, point):
    result = (0, 1, 1, 0)
    while k:
        if k & 1:
            result = point_add(result, point)
        point = point_add(point, point)
        k >>= 1
    return result


def points_equal(p, q):
    return (p[0] * q[2] - q[0] * p[2]) % P == 0 and (p[1] * q[2] - q[1] * p[2]) % P == 0


def compress(point):
    z_inv = pow(point[2], -1, P)
    x, y = point[0] * z_inv % P, point[1] * z_inv % P
    return (y | (x & 1) << 255).to_bytes(32, "little")


def decompress(data):
    value = int.from_bytes(data, "little")
    y = value & ((1 << 255) - 1)
    x = recover_x(y, value >> 255)
    return None if x is None else (x, y, 1, x * y % P)


def sha512_int(*parts):
    return int.from_bytes(hashlib.sha512(b"".join(parts)).digest(), "little")


def expand_secret(secret):
    digest = hashlib.sha512(secret).digest()
    scalar = int.from_bytes(digest[:32], "little")
    scalar &= (1 << 254) - 8
    scalar |= 1 << 254
    return scalar, digest[32:]


def public_key(secret):
    return compress(scalar_mult(expand_secret(secret)[0], BASE))


def sign(secret, message):
    scalar, prefix = expand_secret(secret)
    public = compress(scalar_mult(scalar, BASE))
    r = sha512_int(prefix, message) % ORDER
    big_r = compress(scalar_mult(r, BASE))
    h = sha512_int(big_r, public, message) % ORDER
    s = (r + h * scalar) % ORDER
    return big_r + s.to_bytes(32, "little")


def verify(public, message, signature):
    if len(public) != 32 or len(signature) != 64:
        return False
    a = decompress(public)
    r = decompress(signature[:32])
    s = int.from_bytes(signature[32:], "little")
    if a is None or r is None or s >= ORDER:
        return False
    h = sha512_int(signature[:32], public, message) % ORDER
    return points_equal(scalar_mult(s, BASE), point_add(r, scalar_mult(h, a)))


if __name__ == "__main__":
    # Test 1 from RFC 8032, section 7.1
    secret = bytes.fromhex("9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60")
    assert public_key(secret).hex() == "d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a"
    assert sign(secret, b"").hex() == (
        "e5564300c360ac729086e2cc806e828a84877f1eb8e5d974d873e065224901555fb8821590a33bacc61e39701cf9b46bd25bf5f0595bbe24655141438e7a100b")
    secret = os.urandom(32)
    signature = sign(secret, b"hello")
    assert verify(public_key(secret), b"hello", signature)
    assert not verify(public_key(secret), b"hellO", signature)
    print("ok")
