class Trie:
    """A tree of characters where words that share a prefix share a path."""

    def __init__(self):
        self.children = {}
        self.is_word = False

    def insert(self, word):
        node = self
        for char in word:
            node = node.children.setdefault(char, Trie())
        node.is_word = True

    def _find(self, prefix):
        node = self
        for char in prefix:
            node = node.children.get(char)
            if node is None:
                return None
        return node

    def contains(self, word):
        node = self._find(word)
        return bool(node and node.is_word)

    def starting_with(self, prefix):
        node = self._find(prefix)
        words = []

        def collect(current, path):
            if current.is_word:
                words.append(path)
            for char in sorted(current.children):
                collect(current.children[char], path + char)

        if node:
            collect(node, prefix)
        return words


if __name__ == "__main__":
    words = Trie()
    for word in ("car", "card", "care", "cat", "dog"):
        words.insert(word)
    assert words.contains("card") and not words.contains("ca")
    assert words.starting_with("car") == ["car", "card", "care"]
    assert words.starting_with("x") == []
    print("ok")
