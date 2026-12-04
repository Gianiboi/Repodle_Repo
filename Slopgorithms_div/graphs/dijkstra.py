import heapq


def dijkstra(graph, source):
    """Shortest distance from source to every node, for non-negative edge weights.

    graph maps each node to a list of (neighbour, weight) pairs.
    """
    distances = {source: 0}
    heap = [(0, source)]
    while heap:
        distance, node = heapq.heappop(heap)
        if distance > distances.get(node, float("inf")):
            continue
        for neighbour, weight in graph.get(node, []):
            candidate = distance + weight
            if candidate < distances.get(neighbour, float("inf")):
                distances[neighbour] = candidate
                heapq.heappush(heap, (candidate, neighbour))
    return distances


if __name__ == "__main__":
    graph = {
        "A": [("B", 4), ("C", 1)],
        "C": [("B", 2), ("D", 5)],
        "B": [("D", 1)],
        "D": [],
    }
    assert dijkstra(graph, "A") == {"A": 0, "B": 3, "C": 1, "D": 4}
    print("ok")
