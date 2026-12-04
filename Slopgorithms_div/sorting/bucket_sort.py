def bucket_sort(items, bucket_count=10):
    """Spread values into ranges, sort each range, then join them."""
    if not items:
        return []
    low, high = min(items), max(items)
    width = (high - low) / bucket_count or 1
    buckets = [[] for _ in range(bucket_count)]
    for value in items:
        index = min(int((value - low) / width), bucket_count - 1)
        buckets[index].append(value)
    result = []
    for bucket in buckets:
        result.extend(sorted(bucket))
    return result


if __name__ == "__main__":
    import random
    for _ in range(100):
        data = [random.uniform(-5, 5) for _ in range(random.randint(0, 30))]
        assert bucket_sort(data) == sorted(data)
    print("ok")
