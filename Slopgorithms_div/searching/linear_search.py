def linear_search(items, target):
    """Return the index of target in items, or -1 if it is missing."""
    for index, value in enumerate(items):
        if value == target:
            return index
    return -1


if __name__ == "__main__":
    data = [7, 3, 9, 1, 4]
    assert linear_search(data, 9) == 2
    assert linear_search(data, 5) == -1
    assert linear_search([], 1) == -1
    print("ok")
