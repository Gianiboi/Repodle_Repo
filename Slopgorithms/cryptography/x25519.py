"""X25519 key agreement (RFC 7748) with the Montgomery ladder on Curve25519.

The ladder only ever uses x-coordinates and does the same steps for every
bit of the key, which is why this curve is popular for Diffie-Hellman.

Written for learning: Python integers are not constant-time, so never use it
for real secrets.
"""
import os

P = 2**255 - 19
A24 = 121665
BASE_POINT = (9).to_bytes(32, "little")


def clamp(scalar_bytes):
    k = bytearray(scalar_bytes)
    k[0] &= 248
    k[31] &= 127
    k[31] |= 64
    return int.from_bytes(k, "little")


def x25519(scalar_bytes, u_bytes):
    k = clamp(scalar_bytes)
    x1 = int.from_bytes(u_bytes, "little") & ((1 << 255) - 1)
    x2, z2, x3, z3 = 1, 0, x1, 1
    swap = 0
    for t in range(254, -1, -1):
        bit = (k >> t) & 1
        swap ^= bit
        if swap:
            x2, x3, z2, z3 = x3, x2, z3, z2
        swap = bit
        a, b = (x2 + z2) % P, (x2 - z2) % P
        aa, bb = a * a % P, b * b % P
        e = (aa - bb) % P
        c, d = (x3 + z3) % P, (x3 - z3) % P
        da, cb = d * a % P, c * b % P
        x3 = (da + cb) ** 2 % P
        z3 = x1 * (da - cb) ** 2 % P
        x2 = aa * bb % P
        z2 = e * (aa + A24 * e) % P
    if swap:
        x2, z2 = x3, z3
    return (x2 * pow(z2, P - 2, P) % P).to_bytes(32, "little")


def keygen():
    private = os.urandom(32)
    return private, x25519(private, BASE_POINT)


if __name__ == "__main__":
    alice_private, alice_public = keygen()
    bob_private, bob_public = keygen()
    assert x25519(alice_private, bob_public) == x25519(bob_private, alice_public)
    print("ok")
