from collections import deque


def topological_sort(graph):
    """Order the nodes of a directed acyclic graph so every edge points forward."""
    indegree = {node: 0 for node in graph}
    for targets in graph.values():
        for target in targets:
            indegree[target] = indegree.get(target, 0) + 1
    ready = deque(node for node, count in indegree.items() if count == 0)
    order = []
    while ready:
        node = ready.popleft()
        order.append(node)
        for target in graph.get(node, []):
            indegree[target] -= 1
            if indegree[target] == 0:
                ready.append(target)
    if len(order) != len(indegree):
        raise ValueError("graph has a cycle")
    return order


if __name__ == "__main__":
    graph = {
        "wake up": ["shower", "coffee"],
        "shower": ["get dressed"],
        "coffee": ["leave"],
        "get dressed": ["leave"],
        "leave": [],
    }
    order = topological_sort(graph)
    for node, targets in graph.items():
        for target in targets:
            assert order.index(node) < order.index(target)
    try:
        topological_sort({"a": ["b"], "b": ["a"]})
        raise AssertionError("cycle not detected")
    except ValueError:
        pass
    print("ok")
