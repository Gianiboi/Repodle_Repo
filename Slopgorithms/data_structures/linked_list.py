class Node:
    def __init__(self, value, next_node=None):
        self.value = value
        self.next = next_node


class LinkedList:
    """A chain of nodes where each one points to the next."""

    def __init__(self, values=()):
        self.head = None
        for value in reversed(list(values)):
            self.push_front(value)

    def push_front(self, value):
        self.head = Node(value, self.head)

    def remove(self, value):
        previous, current = None, self.head
        while current:
            if current.value == value:
                if previous:
                    previous.next = current.next
                else:
                    self.head = current.next
                return True
            previous, current = current, current.next
        return False

    def reverse(self):
        previous, current = None, self.head
        while current:
            current.next, previous, current = previous, current, current.next
        self.head = previous

    def __iter__(self):
        current = self.head
        while current:
            yield current.value
            current = current.next


if __name__ == "__main__":
    chain = LinkedList([1, 2, 3, 4])
    assert list(chain) == [1, 2, 3, 4]
    chain.reverse()
    assert list(chain) == [4, 3, 2, 1]
    assert chain.remove(3) and not chain.remove(9)
    assert list(chain) == [4, 2, 1]
    print("ok")
