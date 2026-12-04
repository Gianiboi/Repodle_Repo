def kruskal(nodes, edges):
    """Minimum spanning tree: take the cheapest edges that do not form a cycle.

    edges is a list of (weight, u, v) tuples. Returns the chosen edges.
    """
    parent = {node: node for node in nodes}

    def find(node):
        while parent[node] != node:
            parent[node] = parent[parent[node]]
            node = parent[node]
        return node

    tree = []
    for weight, u, v in sorted(edges):
        root_u, root_v = find(u), find(v)
        if root_u != root_v:
            parent[root_u] = root_v
            tree.append((weight, u, v))
    return tree


if __name__ == "__main__":
    nodes = ["A", "B", "C", "D"]
    edges = [(1, "A", "B"), (3, "B", "C"), (4, "A", "C"), (2, "C", "D"), (5, "B", "D")]
    tree = kruskal(nodes, edges)
    assert sum(weight for weight, _, _ in tree) == 6
    assert len(tree) == len(nodes) - 1
    print("ok")
