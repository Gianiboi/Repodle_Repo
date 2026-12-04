from collections import Counter


def anagram_check(first, second):
    """True if both texts use exactly the same letters, ignoring case and spaces."""
    def letters(text):
        return Counter(char.lower() for char in text if not char.isspace())

    return letters(first) == letters(second)


if __name__ == "__main__":
    assert anagram_check("listen", "silent")
    assert anagram_check("Dormitory", "dirty room")
    assert not anagram_check("apple", "paper")
    print("ok")
