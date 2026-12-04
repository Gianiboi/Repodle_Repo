def fast_exponentiation(base, exponent, modulus=None):
    """Raise base to exponent by squaring, in O(log exponent) multiplications."""
    result = 1
    while exponent > 0:
        if exponent & 1:
            result *= base
            if modulus:
                result %= modulus
        base *= base
        if modulus:
            base %= modulus
        exponent >>= 1
    return result % modulus if modulus else result


if __name__ == "__main__":
    assert fast_exponentiation(2, 10) == 1024
    assert fast_exponentiation(3, 0) == 1
    assert fast_exponentiation(7, 128, 13) == pow(7, 128, 13)
    print("ok")
