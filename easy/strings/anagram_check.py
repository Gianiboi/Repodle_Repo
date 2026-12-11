def anagram_check(first, second):
    """Return True if both texts use exactly the same letters.
    """

    # Anagrams must have the same number of letters.
    if len(first) != len(second):
        return False

    # Sorting puts the letters in alphabetical order.
    # If both texts use the same letters, the sorted lists will be equal.
    return sorted(first) == sorted(second)


if __name__ == "__main__":
    assert anagram_check("listen", "silent")
    assert anagram_check("Dormitory", "dirty room")
    assert not anagram_check("apple", "paper")
    print("ok")
