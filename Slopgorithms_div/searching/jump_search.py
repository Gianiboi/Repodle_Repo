import math


def jump_search(items, target):
    """Search a sorted list by jumping ahead in blocks of sqrt(n)."""
    n = len(items)
    if n == 0:
        return -1
    step = int(math.sqrt(n))
    prev = 0
    while items[min(step, n) - 1] < target:
        prev = step
        step += int(math.sqrt(n))
        if prev >= n:
            return -1
    for i in range(prev, min(step, n)):
        if items[i] == target:
            return i
    return -1


if __name__ == "__main__":
    data = list(range(0, 100, 3))
    for i, value in enumerate(data):
        assert jump_search(data, value) == i
    assert jump_search(data, 4) == -1
    assert jump_search(data, 1000) == -1
    print("ok")
