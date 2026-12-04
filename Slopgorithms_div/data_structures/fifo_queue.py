class Queue:
    """First in, first out, built from two lists so both ends stay cheap."""

    def __init__(self):
        self._incoming = []
        self._outgoing = []

    def enqueue(self, item):
        self._incoming.append(item)

    def dequeue(self):
        if not self._outgoing:
            while self._incoming:
                self._outgoing.append(self._incoming.pop())
        if not self._outgoing:
            raise IndexError("dequeue from empty queue")
        return self._outgoing.pop()

    def __len__(self):
        return len(self._incoming) + len(self._outgoing)


if __name__ == "__main__":
    line = Queue()
    for person in ("Ada", "Grace", "Linus"):
        line.enqueue(person)
    assert line.dequeue() == "Ada"
    line.enqueue("Guido")
    assert [line.dequeue() for _ in range(3)] == ["Grace", "Linus", "Guido"]
    assert len(line) == 0
    print("ok")
