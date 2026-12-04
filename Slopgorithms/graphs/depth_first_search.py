def depth_first_search(graph, start):
    """Follow each branch as deep as it goes before backtracking."""
    visited = set()
    order = []

    def visit(node):
        visited.add(node)
        order.append(node)
        for neighbour in graph.get(node, []):
            if neighbour not in visited:
                visit(neighbour)

    visit(start)
    return order


if __name__ == "__main__":
    graph = {
        "A": ["B", "C"],
        "B": ["D", "E"],
        "C": ["F"],
        "D": [],
        "E": ["F"],
        "F": [],
    }
    assert depth_first_search(graph, "A") == ["A", "B", "D", "E", "F", "C"]
    print("ok")
