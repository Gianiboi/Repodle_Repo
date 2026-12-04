def longest_common_subsequence(a, b):
    """Longest sequence of characters appearing in both a and b in the same order."""
    table = [[""] * (len(b) + 1) for _ in range(len(a) + 1)]
    for i in range(len(a) - 1, -1, -1):
        for j in range(len(b) - 1, -1, -1):
            if a[i] == b[j]:
                table[i][j] = a[i] + table[i + 1][j + 1]
            else:
                table[i][j] = max(table[i + 1][j], table[i][j + 1], key=len)
    return table[0][0]


if __name__ == "__main__":
    assert longest_common_subsequence("ABCBDAB", "BDCABA") in {"BCBA", "BDAB", "BCAB"}
    assert longest_common_subsequence("abc", "def") == ""
    assert longest_common_subsequence("dynamic", "programming") in {"ami", "ain", "amn"}
    print("ok")
