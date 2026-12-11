def exponential_search(items, target):
    """Double the search bound until it passes target, then binary search that range."""
    if not items:
        return -1
    if items[0] == target:
        return 0
    bound = 1
    while bound < len(items) and items[bound] < target:
        bound *= 2
    low, high = bound // 2, min(bound, len(items) - 1)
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
    data = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31]
    for i, value in enumerate(data):
        assert exponential_search(data, value) == i
    assert exponential_search(data, 4) == -1
    print("ok")
