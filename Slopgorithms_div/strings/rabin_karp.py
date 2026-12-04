def rabin_karp(text, pattern, base=256, mod=1_000_003):
    """Find pattern in text by comparing rolling hashes of each window."""
    m, n = len(pattern), len(text)
    if m == 0 or m > n:
        return []
    high = pow(base, m - 1, mod)
    target = window = 0
    for i in range(m):
        target = (target * base + ord(pattern[i])) % mod
        window = (window * base + ord(text[i])) % mod
    matches = []
    for start in range(n - m + 1):
        if window == target and text[start:start + m] == pattern:
            matches.append(start)
        if start + m < n:
            window = (window - ord(text[start]) * high) % mod
            window = (window * base + ord(text[start + m])) % mod
    return matches


if __name__ == "__main__":
    assert rabin_karp("the cat sat on the mat", "at") == [5, 9, 20]
    assert rabin_karp("aaaa", "aa") == [0, 1, 2]
    assert rabin_karp("short", "much longer") == []
    print("ok")
