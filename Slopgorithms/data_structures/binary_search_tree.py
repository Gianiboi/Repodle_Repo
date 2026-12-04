class TreeNode:
    def __init__(self, key):
        self.key = key
        self.left = None
        self.right = None


class BinarySearchTree:
    """Smaller keys go left, larger keys go right, so lookups halve the tree."""

    def __init__(self):
        self.root = None

    def insert(self, key):
        if self.root is None:
            self.root = TreeNode(key)
            return
        node = self.root
        while True:
            if key < node.key:
                if node.left is None:
                    node.left = TreeNode(key)
                    return
                node = node.left
            elif key > node.key:
                if node.right is None:
                    node.right = TreeNode(key)
                    return
                node = node.right
            else:
                return

    def contains(self, key):
        node = self.root
        while node:
            if key == node.key:
                return True
            node = node.left if key < node.key else node.right
        return False

    def in_order(self):
        result = []

        def walk(node):
            if node:
                walk(node.left)
                result.append(node.key)
                walk(node.right)

        walk(self.root)
        return result


if __name__ == "__main__":
    tree = BinarySearchTree()
    for key in (50, 30, 70, 20, 40, 60, 80, 30):
        tree.insert(key)
    assert tree.in_order() == [20, 30, 40, 50, 60, 70, 80]
    assert tree.contains(60) and not tree.contains(65)
    print("ok")
