"""
Part C: Greedy Network Design — Prim's MST
Uses infra.csv (undirected weighted graph)
"""

import csv
import heapq
from collections import defaultdict


def load_infra(filepath):
    """Load undirected weighted graph from CSV."""
    graph = defaultdict(list)
    vertices = set()
    with open(filepath) as f:
        reader = csv.DictReader(f)
        for row in reader:
            u, v, w = row['u'], row['v'], int(row['weight'])
            graph[u].append((v, w))
            graph[v].append((u, w))   # undirected
            vertices.add(u)
            vertices.add(v)
    return graph, sorted(vertices)


def prim(graph, vertices, start=None):
    """
    Prim's algorithm using a min-heap.
    Grows MST one edge at a time by always picking the minimum-weight edge
    that connects the current MST to a new vertex.
    Time complexity: O(E log V) with binary heap.
    Returns: (mst_edges, total_cost)
    """
    if start is None:
        start = vertices[0]

    in_mst = set()
    # Heap entries: (weight, from_vertex, to_vertex)
    heap = [(0, None, start)]
    mst_edges = []
    total_cost = 0

    while heap and len(in_mst) < len(vertices):
        w, u, v = heapq.heappop(heap)
        if v in in_mst:
            continue                   # already in MST
        in_mst.add(v)
        if u is not None:              # skip the dummy start entry
            mst_edges.append((u, v, w))
            total_cost += w

        for (nbr, edge_w) in graph[v]:
            if nbr not in in_mst:
                heapq.heappush(heap, (edge_w, v, nbr))

    return mst_edges, total_cost


def run_prim(filepath):
    print("=" * 60)
    print("C1: Prim's Algorithm — Minimum Spanning Tree")
    print("=" * 60)
    graph, vertices = load_infra(filepath)
    mst_edges, total_cost = prim(graph, vertices)

    print("MST Edges:")
    print(f"  {'From':<8} {'To':<8} {'Weight'}")
    print("  " + "-" * 28)
    for (u, v, w) in mst_edges:
        print(f"  {u:<8} {v:<8} {w}")

    print(f"\nTotal MST Cost: {total_cost}")
    print(f"Number of edges in MST: {len(mst_edges)} (expected V-1 = {len(vertices)-1})")

    # Check for possible alternative MSTs (equal-weight edges)
    all_weights = []
    seen = set()
    with open(filepath) as f:
        reader = csv.DictReader(f)
        for row in reader:
            all_weights.append(int(row['weight']))

    mst_w_set = [w for (_, _, w) in mst_edges]
    print("\nNote on multiple MSTs:")
    if len(set(all_weights)) < len(all_weights):
        print("  Duplicate edge weights exist → multiple MSTs may be possible.")
        print("  Prim's output depends on tie-breaking order in the heap.")
    else:
        print("  All edge weights are distinct → the MST is unique.")
    print()


if __name__ == '__main__':
    run_prim('data/infra.csv')
