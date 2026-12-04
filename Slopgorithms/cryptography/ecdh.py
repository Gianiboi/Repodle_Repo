"""Elliptic-curve Diffie-Hellman on the NIST P-256 curve.

Each side multiplies the other's public point by its own secret number;
both land on the same point, which nobody watching can work out.

Written for learning: not constant-time, so never use it for real secrets.
"""
import secrets

P = 2**256 - 2**224 + 2**192 + 2**96 - 1
A = -3
B = 0x5AC635D8AA3A93E7B3EBBD55769886BC651D06B0CC53B0F63BCE3C3E27D2604B
G = (0x6B17D1F2E12C4247F8BCE6E563A440F277037D812DEB33A0F4A13945D898C296,
     0x4FE342E2FE1A7F9B8EE7EB4A7C0F9E162BCE33576B315ECECBB6406837BF51F5)
ORDER = 0xFFFFFFFF00000000FFFFFFFFFFFFFFFFBCE6FAADA7179E84F3B9CAC2FC632551


def on_curve(point):
    if point is None:
        return True
    x, y = point
    return (y * y - (x * x * x + A * x + B)) % P == 0


def point_add(p1, p2):
    """Add two points; None stands for the point at infinity."""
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
    """k * point by double-and-add."""
    result = None
    addend = point
    while k:
        if k & 1:
            result = point_add(result, addend)
        addend = point_add(addend, addend)
        k >>= 1
    return result


def keygen():
    private = secrets.randbelow(ORDER - 1) + 1
    return private, scalar_mult(private, G)


def shared_secret(private, other_public):
    if other_public is None or not on_curve(other_public):
        raise ValueError("public key is not on the curve")
    point = scalar_mult(private, other_public)
    if point is None:
        raise ValueError("shared point is at infinity")
    return point[0].to_bytes(32, "big")


if __name__ == "__main__":
    assert on_curve(G) and scalar_mult(ORDER, G) is None
    alice_private, alice_public = keygen()
    bob_private, bob_public = keygen()
    assert shared_secret(alice_private, bob_public) == shared_secret(bob_private, alice_public)
    try:
        shared_secret(alice_private, (1, 1))
        raise AssertionError("invalid point accepted")
    except ValueError:
        pass
    print("ok")
