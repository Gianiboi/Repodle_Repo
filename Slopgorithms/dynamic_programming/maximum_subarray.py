def maximum_subarray(numbers):
    """Largest sum of any contiguous slice, keeping a running best as it scans."""
    best = current = numbers[0]
    for value in numbers[1:]:
        current = max(value, current + value)
        best = max(best, current)
    return best


if __name__ == "__main__":
    assert maximum_subarray([-2, 1, -3, 4, -1, 2, 1, -5, 4]) == 6
    assert maximum_subarray([-3, -1, -2]) == -1
    assert maximum_subarray([5]) == 5
    print("ok")
