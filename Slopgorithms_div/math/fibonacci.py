def fibonacci(n):
    """The n-th number of the sequence where each term adds the two before it."""
    previous, current = 0, 1
    for _ in range(n):
        previous, current = current, previous + current
    return previous


if __name__ == "__main__":
    assert [fibonacci(i) for i in range(10)] == [0, 1, 1, 2, 3, 5, 8, 13, 21, 34]
    assert fibonacci(50) == 12586269025
    print("ok")
