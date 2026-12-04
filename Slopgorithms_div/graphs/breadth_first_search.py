from collections import deque


def breadth_first_search(graph, start):
    """Visit nodes level by level from start; return them in visiting order."""
    visited = {start}
    order = []
    queue = deque([start])
    while queue:
        node = queue.popleft()
        order.append(node)
        for neighbour in graph.get(node, []):
            if neighbour not in visited:
                visited.add(neighbour)
                queue.append(neighbour)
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
    assert breadth_first_search(graph, "A") == ["A", "B", "C", "D", "E", "F"]
    print("ok")
