def binary_search(items, target):
    """Return the index of target in the sorted list items, or -1."""
    low, high = 0, len(items) - 1
    while low <= high:
        mid = (low + high) // 2
        if items[mid] == target:
            return mid
        if items[mid] < target:
            low = mid + 1
        else:
            high = mid - 1
    return -1


if __name__ == "__main__":
    data = [1, 3, 4, 7, 9, 12, 15]
    for i, value in enumerate(data):
        assert binary_search(data, value) == i
    assert binary_search(data, 8) == -1
    assert binary_search([], 8) == -1
    print("ok")
