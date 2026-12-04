def knuth_morris_pratt(text, pattern):
    """Return every start index of pattern in text without re-reading characters."""
    if not pattern:
        return list(range(len(text) + 1))
    fallback = [0] * len(pattern)
    k = 0
    for i in range(1, len(pattern)):
        while k and pattern[i] != pattern[k]:
            k = fallback[k - 1]
        if pattern[i] == pattern[k]:
            k += 1
        fallback[i] = k
    matches = []
    k = 0
    for i, char in enumerate(text):
        while k and char != pattern[k]:
            k = fallback[k - 1]
        if char == pattern[k]:
            k += 1
        if k == len(pattern):
            matches.append(i - k + 1)
            k = fallback[k - 1]
    return matches


if __name__ == "__main__":
    assert knuth_morris_pratt("abababcab", "abab") == [0, 2]
    assert knuth_morris_pratt("aaaa", "aa") == [0, 1, 2]
    assert knuth_morris_pratt("hello", "xyz") == []
    print("ok")
