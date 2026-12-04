class MinHeap:
    """A tree stored in a list where every parent is smaller than its children."""

    def __init__(self):
        self._data = []

    def push(self, value):
        data = self._data
        data.append(value)
        child = len(data) - 1
        while child > 0:
            parent = (child - 1) // 2
            if data[parent] <= data[child]:
                break
            data[parent], data[child] = data[child], data[parent]
            child = parent

    def pop(self):
        data = self._data
        if not data:
            raise IndexError("pop from empty heap")
        smallest = data[0]
        last = data.pop()
        if data:
            data[0] = last
            parent = 0
            while True:
                left, right = 2 * parent + 1, 2 * parent + 2
                child = parent
                if left < len(data) and data[left] < data[child]:
                    child = left
                if right < len(data) and data[right] < data[child]:
                    child = right
                if child == parent:
                    break
                data[parent], data[child] = data[child], data[parent]
                parent = child
        return smallest

    def __len__(self):
        return len(self._data)


if __name__ == "__main__":
    import random
    heap = MinHeap()
    values = [random.randint(0, 100) for _ in range(50)]
    for value in values:
        heap.push(value)
    assert [heap.pop() for _ in range(len(values))] == sorted(values)
    print("ok")
