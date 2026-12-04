def encode(text):
    """Replace each run of repeated characters with the count and the character."""
    if not text:
        return ""
    parts = []
    current, count = text[0], 1
    for char in text[1:]:
        if char == current:
            count += 1
        else:
            parts.append(f"{count}{current}")
            current, count = char, 1
    parts.append(f"{count}{current}")
    return "".join(parts)


def decode(encoded):
    """Expand count-character pairs back into the original text."""
    result = []
    digits = ""
    for char in encoded:
        if char.isdigit():
            digits += char
        else:
            result.append(char * int(digits))
            digits = ""
    return "".join(result)


if __name__ == "__main__":
    assert encode("aaabccdddd") == "3a1b2c4d"
    assert decode("3a1b2c4d") == "aaabccdddd"
    assert decode(encode("wwwwwwwwwwwwb")) == "wwwwwwwwwwwwb"
    assert encode("") == ""
    print("ok")
