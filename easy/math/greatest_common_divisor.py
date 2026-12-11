def greatest_common_divisor(a, b):
    """Largest number dividing both a and b, using Euclid's remainder trick."""
    a, b = abs(a), abs(b)
    while b:
        a, b = b, a % b
    return a


if __name__ == "__main__":
    assert greatest_common_divisor(48, 18) == 6
    assert greatest_common_divisor(17, 5) == 1
    assert greatest_common_divisor(0, 9) == 9
    print("ok")
