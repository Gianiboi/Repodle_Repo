from bisect import bisect_left


def longest_increasing_subsequence(numbers):
    """Length of the longest strictly rising run of values, not necessarily adjacent."""
    tails = []
    for value in numbers:
        position = bisect_left(tails, value)
        if position == len(tails):
            tails.append(value)
        else:
            tails[position] = value
    return len(tails)


if __name__ == "__main__":
    assert longest_increasing_subsequence([10, 9, 2, 5, 3, 7, 101, 18]) == 4
    assert longest_increasing_subsequence([5, 4, 3]) == 1
    assert longest_increasing_subsequence([]) == 0
    print("ok")
