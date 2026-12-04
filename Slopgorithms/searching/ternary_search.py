def ternary_search(items, target):
    """Split the sorted list into three parts and keep the one that can hold target."""
    low, high = 0, len(items) - 1
    while low <= high:
        third = (high - low) // 3
        mid1, mid2 = low + third, high - third
        if items[mid1] == target:
            return mid1
        if items[mid2] == target:
            return mid2
        if target < items[mid1]:
            high = mid1 - 1
        elif target > items[mid2]:
            low = mid2 + 1
        else:
            low, high = mid1 + 1, mid2 - 1
    return -1


if __name__ == "__main__":
    data = [1, 4, 6, 8, 11, 14, 18, 21, 25]
    for i, value in enumerate(data):
        assert ternary_search(data, value) == i
    assert ternary_search(data, 9) == -1
    print("ok")
