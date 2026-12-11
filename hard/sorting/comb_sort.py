def comb_sort(items):
    """Compare values a shrinking gap apart, finishing with neighbour swaps."""
    items = list(items)
    gap = len(items)
    done = False
    while not done:
        gap = max(1, int(gap / 1.3))
        done = gap == 1
        for i in range(len(items) - gap):
            if items[i] > items[i + gap]:
                items[i], items[i + gap] = items[i + gap], items[i]
                done = False
    return items


if __name__ == "__main__":
    import random
    for _ in range(100):
        data = [random.randint(-50, 50) for _ in range(random.randint(0, 30))]
        assert comb_sort(data) == sorted(data)
    print("ok")
