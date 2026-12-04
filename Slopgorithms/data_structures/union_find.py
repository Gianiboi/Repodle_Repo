class UnionFind:
    """Tracks which items belong to the same group, merging groups quickly."""

    def __init__(self, size):
        self.parent = list(range(size))
        self.rank = [0] * size

    def find(self, item):
        while self.parent[item] != item:
            self.parent[item] = self.parent[self.parent[item]]
            item = self.parent[item]
        return item

    def union(self, a, b):
        root_a, root_b = self.find(a), self.find(b)
        if root_a == root_b:
            return False
        if self.rank[root_a] < self.rank[root_b]:
            root_a, root_b = root_b, root_a
        self.parent[root_b] = root_a
        if self.rank[root_a] == self.rank[root_b]:
            self.rank[root_a] += 1
        return True

    def connected(self, a, b):
        return self.find(a) == self.find(b)


if __name__ == "__main__":
    groups = UnionFind(6)
    groups.union(0, 1)
    groups.union(1, 2)
    groups.union(3, 4)
    assert groups.connected(0, 2)
    assert not groups.connected(2, 3)
    assert not groups.union(0, 2)
    print("ok")
