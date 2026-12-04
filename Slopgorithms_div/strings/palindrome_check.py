def palindrome_check(text):
    """True if text reads the same both ways, ignoring case, spaces and punctuation."""
    letters = [char.lower() for char in text if char.isalnum()]
    left, right = 0, len(letters) - 1
    while left < right:
        if letters[left] != letters[right]:
            return False
        left += 1
        right -= 1
    return True


if __name__ == "__main__":
    assert palindrome_check("A man, a plan, a canal: Panama")
    assert palindrome_check("racecar")
    assert not palindrome_check("hello")
    assert palindrome_check("")
    print("ok")
