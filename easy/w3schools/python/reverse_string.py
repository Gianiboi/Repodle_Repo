# Topic: https://www.w3schools.com/python/python_howto_reverse_string.asp


def reverse_string(text):
    """Return text reversed using slice notation."""
    return text[::-1]


if __name__ == "__main__":
    assert reverse_string("Hello World") == "dlroW olleH"
    assert reverse_string("") == ""
    assert reverse_string("a") == "a"
    print("ok")
