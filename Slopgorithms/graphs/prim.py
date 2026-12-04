import heapq


def prim(graph, start):
    """Minimum spanning tree grown from start by always adding the cheapest edge out.

    graph maps each node to a list of (neighbour, weight) pairs, in both directions.
    Returns the total weight of the tree.
    """
    visited = {start}
    heap = [(weight, neighbour) for neighbour, weight in graph[start]]
    heapq.heapify(heap)
    total = 0
    while heap and len(visited) < len(graph):
        weight, node = heapq.heappop(heap)
        if node in visited:
            continue
        visited.add(node)
        total += weight
        for neighbour, edge_weight in graph[node]:
            if neighbour not in visited:
                heapq.heappush(heap, (edge_weight, neighbour))
    return total


if __name__ == "__main__":
    graph = {
        "A": [("B", 1), ("C", 4)],
        "B": [("A", 1), ("C", 3), ("D", 5)],
        "C": [("A", 4), ("B", 3), ("D", 2)],
        "D": [("B", 5), ("C", 2)],
    }
    assert prim(graph, "A") == 6
    print("ok")
