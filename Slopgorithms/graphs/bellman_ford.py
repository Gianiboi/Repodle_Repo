def bellman_ford(nodes, edges, source):
    """Shortest distances from source, allowing negative edge weights.

    edges is a list of (u, v, weight). Raises ValueError on a negative cycle.
    """
    dist = {node: float("inf") for node in nodes}
    dist[source] = 0
    for _ in range(len(nodes) - 1):
        changed = False
        for u, v, weight in edges:
            if dist[u] + weight < dist[v]:
                dist[v] = dist[u] + weight
                changed = True
        if not changed:
            break
    for u, v, weight in edges:
        if dist[u] + weight < dist[v]:
            raise ValueError("negative cycle")
    return dist


if __name__ == "__main__":
    nodes = ["S", "A", "B", "C"]
    edges = [("S", "A", 4), ("S", "B", 5), ("B", "A", -3), ("A", "C", 2)]
    assert bellman_ford(nodes, edges, "S") == {"S": 0, "A": 2, "B": 5, "C": 4}
    try:
        bellman_ford(["X", "Y"], [("X", "Y", 1), ("Y", "X", -2)], "X")
        raise AssertionError("negative cycle not detected")
    except ValueError:
        pass
    print("ok")
