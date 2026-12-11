def heap_sort(items):
    """Build a max-heap in place, then move the root to the end one value at a time."""
    items = list(items)
    n = len(items)

    def sift_down(root, size):
        while True:
            largest = root
            left, right = 2 * root + 1, 2 * root + 2
            if left < size and items[left] > items[largest]:
                largest = left
            if right < size and items[right] > items[largest]:
                largest = right
            if largest == root:
                return
            items[root], items[largest] = items[largest], items[root]
            root = largest

    for root in range(n // 2 - 1, -1, -1):
        sift_down(root, n)
    for end in range(n - 1, 0, -1):
        items[0], items[end] = items[end], items[0]
        sift_down(0, end)
    return items


if __name__ == "__main__":
    import random
    for _ in range(100):
        data = [random.randint(-50, 50) for _ in range(random.randint(0, 30))]
        assert heap_sort(data) == sorted(data)
    print("ok")
