def fibonacci_search(items, target):
    """Narrow a sorted list using steps taken from the Fibonacci sequence."""
    n = len(items)
    fib2, fib1 = 0, 1
    fib = fib1 + fib2
    while fib < n:
        fib2, fib1 = fib1, fib
        fib = fib1 + fib2
    offset = -1
    while fib > 1:
        i = min(offset + fib2, n - 1)
        if items[i] < target:
            fib, fib1 = fib1, fib2
            fib2 = fib - fib1
            offset = i
        elif items[i] > target:
            fib, fib1 = fib2, fib1 - fib2
            fib2 = fib - fib1
        else:
            return i
    if fib1 and offset + 1 < n and items[offset + 1] == target:
        return offset + 1
    return -1


if __name__ == "__main__":
    data = [10, 22, 35, 40, 45, 50, 80, 82, 85, 90, 100]
    for i, value in enumerate(data):
        assert fibonacci_search(data, value) == i
    assert fibonacci_search(data, 41) == -1
    assert fibonacci_search([], 1) == -1
    print("ok")
