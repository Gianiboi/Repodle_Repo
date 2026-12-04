def coin_change(coins, amount):
    """Fewest coins that add up to amount, or -1 if it cannot be made."""
    fewest = [0] + [float("inf")] * amount
    for total in range(1, amount + 1):
        for coin in coins:
            if coin <= total and fewest[total - coin] + 1 < fewest[total]:
                fewest[total] = fewest[total - coin] + 1
    return fewest[amount] if fewest[amount] != float("inf") else -1


if __name__ == "__main__":
    assert coin_change([1, 2, 5], 11) == 3
    assert coin_change([2], 3) == -1
    assert coin_change([1, 3, 4], 6) == 2
    assert coin_change([7], 0) == 0
    print("ok")
