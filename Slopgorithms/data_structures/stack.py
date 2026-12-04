class Stack:
    """Last in, first out: the newest item is always the next one out."""

    def __init__(self):
        self._items = []

    def push(self, item):
        self._items.append(item)

    def pop(self):
        if not self._items:
            raise IndexError("pop from empty stack")
        return self._items.pop()

    def peek(self):
        return self._items[-1] if self._items else None

    def __len__(self):
        return len(self._items)


def balanced_brackets(text):
    """Use a stack to check that every bracket is closed in the right order."""
    pairs = {")": "(", "]": "[", "}": "{"}
    stack = Stack()
    for char in text:
        if char in "([{":
            stack.push(char)
        elif char in pairs:
            if not len(stack) or stack.pop() != pairs[char]:
                return False
    return len(stack) == 0


if __name__ == "__main__":
    stack = Stack()
    for value in (1, 2, 3):
        stack.push(value)
    assert stack.pop() == 3 and stack.peek() == 2 and len(stack) == 2
    assert balanced_brackets("{[()()]}")
    assert not balanced_brackets("([)]")
    print("ok")
