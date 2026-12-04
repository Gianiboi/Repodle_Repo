def radix_sort(items):
    """Sort non-negative integers digit by digit, starting with the ones place."""
    items = list(items)
    if not items:
        return items
    place = 1
    while max(items) // place > 0:
        buckets = [[] for _ in range(10)]
        for value in items:
            buckets[(value // place) % 10].append(value)
        items = [value for bucket in buckets for value in bucket]
        place *= 10
    return items


if __name__ == "__main__":
    import random
    for _ in range(100):
        data = [random.randint(0, 9999) for _ in range(random.randint(0, 30))]
        assert radix_sort(data) == sorted(data)
    print("ok")
