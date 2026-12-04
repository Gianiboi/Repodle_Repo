def caesar_cipher(text, shift):
    """Shift every letter by a fixed amount through the alphabet, keeping case."""
    result = []
    for char in text:
        if char.isalpha():
            base = ord("A") if char.isupper() else ord("a")
            result.append(chr((ord(char) - base + shift) % 26 + base))
        else:
            result.append(char)
    return "".join(result)


if __name__ == "__main__":
    secret = caesar_cipher("Hello, World!", 3)
    assert secret == "Khoor, Zruog!"
    assert caesar_cipher(secret, -3) == "Hello, World!"
    assert caesar_cipher("xyz", 3) == "abc"
    print("ok")
