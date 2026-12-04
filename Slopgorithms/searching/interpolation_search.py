def interpolation_search(items, target):
    """Guess the position of target from its value, for evenly spread sorted data."""
    low, high = 0, len(items) - 1
    while low <= high and items[low] <= target <= items[high]:
        if items[high] == items[low]:
            return low if items[low] == target else -1
        pos = low + (target - items[low]) * (high - low) // (items[high] - items[low])
        if items[pos] == target:
            return pos
        if items[pos] < target:
            low = pos + 1
        else:
            high = pos - 1
    return -1


if __name__ == "__main__":
    data = [10, 20, 30, 40, 50, 60, 70, 80, 90]
    for i, value in enumerate(data):
        assert interpolation_search(data, value) == i
    assert interpolation_search(data, 55) == -1
    assert interpolation_search([5, 5, 5], 5) == 0
    print("ok")
