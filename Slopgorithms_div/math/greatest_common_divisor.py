def greatest_common_divisor(a, b):
    """Largest number dividing both a and b, using Euclid's remainder trick."""
    a, b = abs(a), abs(b)
    while b:
        a, b = b, a % b
    return a


def least_common_multiple(a, b):
    """Smallest positive number that both a and b divide."""
    if a == 0 or b == 0:
        return 0
    return abs(a * b) // greatest_common_divisor(a, b)


if __name__ == "__main__":
    assert greatest_common_divisor(48, 18) == 6
    assert greatest_common_divisor(17, 5) == 1
    assert greatest_common_divisor(0, 9) == 9
    assert least_common_multiple(4, 6) == 12
    print("ok")
