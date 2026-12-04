"""ChaCha20 stream cipher (RFC 8439).

A 4x4 grid of 32-bit words (constants, key, counter, nonce) is scrambled by
20 rounds of add-rotate-xor quarter rounds; the result is the keystream that
gets xored with the message.

Written for learning: never reuse a nonce with the same key, and add a MAC
such as Poly1305 before trusting decrypted data.
"""
import os
import struct

MASK = 0xFFFFFFFF


def rotl32(x, n):
    return ((x << n) | (x >> (32 - n))) & MASK


def quarter_round(s, a, b, c, d):
    s[a] = (s[a] + s[b]) & MASK
    s[d] = rotl32(s[d] ^ s[a], 16)
    s[c] = (s[c] + s[d]) & MASK
    s[b] = rotl32(s[b] ^ s[c], 12)
    s[a] = (s[a] + s[b]) & MASK
    s[d] = rotl32(s[d] ^ s[a], 8)
    s[c] = (s[c] + s[d]) & MASK
    s[b] = rotl32(s[b] ^ s[c], 7)


def chacha20_block(key, counter, nonce):
    state = list(struct.unpack("<4I", b"expand 32-byte k"))
    state += list(struct.unpack("<8I", key))
    state += [counter]
    state += list(struct.unpack("<3I", nonce))
    working = list(state)
    for _ in range(10):
        quarter_round(working, 0, 4, 8, 12)
        quarter_round(working, 1, 5, 9, 13)
        quarter_round(working, 2, 6, 10, 14)
        quarter_round(working, 3, 7, 11, 15)
        quarter_round(working, 0, 5, 10, 15)
        quarter_round(working, 1, 6, 11, 12)
        quarter_round(working, 2, 7, 8, 13)
        quarter_round(working, 3, 4, 9, 14)
    return struct.pack("<16I", *((a + b) & MASK for a, b in zip(working, state)))


def chacha20(key, nonce, data, counter=1):
    """Encrypt or decrypt: the same operation both ways."""
    out = bytearray()
    for offset in range(0, len(data), 64):
        stream = chacha20_block(key, counter + offset // 64, nonce)
        chunk = data[offset:offset + 64]
        out += bytes(a ^ b for a, b in zip(chunk, stream))
    return bytes(out)


if __name__ == "__main__":
    s = [0x11111111, 0x01020304, 0x9b8d6f43, 0x01234567]
    quarter_round(s, 0, 1, 2, 3)  # RFC 8439, section 2.1.1
    assert s == [0xea2a92f4, 0xcb1cf8ce, 0x4581472e, 0x5881c4bb]
    key, nonce = os.urandom(32), os.urandom(12)
    message = b"Ladies and Gentlemen of the class of '99: sunscreen!" * 3
    secret = chacha20(key, nonce, message)
    assert secret != message and chacha20(key, nonce, secret) == message
    print("ok")
