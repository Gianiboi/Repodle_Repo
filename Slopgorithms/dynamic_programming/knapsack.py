def knapsack(weights, values, capacity):
    """Best total value of items that fit in capacity, each item used at most once."""
    best = [0] * (capacity + 1)
    for weight, value in zip(weights, values):
        for room in range(capacity, weight - 1, -1):
            best[room] = max(best[room], best[room - weight] + value)
    return best[capacity]


if __name__ == "__main__":
    assert knapsack([1, 3, 4, 5], [1, 4, 5, 7], 7) == 9
    assert knapsack([10], [100], 5) == 0
    assert knapsack([], [], 10) == 0
    print("ok")
