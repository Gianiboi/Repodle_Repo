def counting_sort(items):
    """Count how often each integer appears, then write them back in order."""
    if not items:
        return []
    low, high = min(items), max(items)
    counts = [0] * (high - low + 1)
    for value in items:
        counts[value - low] += 1
    result = []
    for offset, count in enumerate(counts):
        result.extend([offset + low] * count)
    return result


if __name__ == "__main__":
    import random
    for _ in range(100):
        data = [random.randint(-50, 50) for _ in range(random.randint(0, 30))]
        assert counting_sort(data) == sorted(data)
    print("ok")
