"""
Part B: Graph Algorithms — BFS, DFS, Dijkstra, Bellman-Ford, Floyd-Warshall
Uses roads.csv (directed weighted graph)
"""

import csv
import heapq
from collections import defaultdict, deque


# ──────────────────────────────────────────────
# Graph loading
# ──────────────────────────────────────────────

def load_roads(filepath):
    """Load directed weighted graph from CSV. Returns adjacency list and vertex set."""
    graph = defaultdict(list)   # vertex -> [(neighbour, weight)]
    vertices = set()
    with open(filepath) as f:
        reader = csv.DictReader(f)
        for row in reader:
            s, d, w = row['source'], row['destination'], int(row['weight'])
            graph[s].append((d, w))
            vertices.add(s)
            vertices.add(d)
    return graph, sorted(vertices)


# ──────────────────────────────────────────────
# B1: BFS — Unweighted hop distances
# ──────────────────────────────────────────────

def bfs(graph, vertices, source):
    """
    BFS on unweighted version of the graph.
    Returns:
        dist   – minimum hop count from source to each vertex (inf if unreachable)
        parent – parent map for path reconstruction
    """
    dist = {v: float('inf') for v in vertices}
    parent = {v: None for v in vertices}
    dist[source] = 0
    queue = deque([source])

    while queue:
        u = queue.popleft()
        for (v, _) in graph[u]:          # ignore weights
            if dist[v] == float('inf'):
                dist[v] = dist[u] + 1
                parent[v] = u
                queue.append(v)

    return dist, parent


def reconstruct_path(parent, source, target):
    """Reconstruct path from source to target using parent map."""
    if parent[target] is None and target != source:
        return None      # unreachable
    path = []
    cur = target
    while cur is not None:
        path.append(cur)
        cur = parent[cur]
    path.reverse()
    return path


def run_bfs(filepath, source='A'):
    print("=" * 60)
    print("B1: BFS — Unweighted Hop Distances")
    print("=" * 60)
    graph, vertices = load_roads(filepath)
    dist, parent = bfs(graph, vertices, source)

    print(f"Source: {source}\n")
    print(f"{'Target':<10} {'Hops':<10} {'Path'}")
    print("-" * 45)
    for v in vertices:
        if v == source:
            continue
        path = reconstruct_path(parent, source, v)
        hops = dist[v]
        path_str = " -> ".join(path) if path else "unreachable"
        hops_str = str(hops) if hops != float('inf') else "inf"
        print(f"{v:<10} {hops_str:<10} {path_str}")
    print()


# ──────────────────────────────────────────────
# B2: DFS — Structure Analysis
# ──────────────────────────────────────────────

def dfs(graph, vertices):
    """
    Iterative DFS with explicit stack to track discovery/finish times and edge types.
    Returns:
        disc     – discovery times
        fin      – finish times
        parent   – parent map
        edges    – list of (u, v, edge_type)
    """
    disc = {}
    fin = {}
    parent = {v: None for v in vertices}
    color = {v: 'WHITE' for v in vertices}   # WHITE=undiscovered, GRAY=active, BLACK=done
    edges = []
    timer = [0]

    def dfs_visit(u):
        color[u] = 'GRAY'
        timer[0] += 1
        disc[u] = timer[0]
        for (v, _) in graph[u]:
            if color[v] == 'WHITE':
                parent[v] = u
                edges.append((u, v, 'TREE'))
                dfs_visit(v)
            elif color[v] == 'GRAY':
                edges.append((u, v, 'BACK'))
            elif color[v] == 'BLACK':
                if disc[u] < disc[v]:
                    edges.append((u, v, 'FORWARD'))
                else:
                    edges.append((u, v, 'CROSS'))
        color[u] = 'BLACK'
        timer[0] += 1
        fin[u] = timer[0]

    for v in vertices:
        if color[v] == 'WHITE':
            dfs_visit(v)

    return disc, fin, parent, edges


def run_dfs(filepath):
    print("=" * 60)
    print("B2: DFS — Structure Analysis")
    print("=" * 60)
    graph, vertices = load_roads(filepath)
    disc, fin, parent, edges = dfs(graph, vertices)

    print(f"{'Vertex':<10} {'Discovery':<12} {'Finish':<10} {'Parent'}")
    print("-" * 45)
    for v in vertices:
        p = parent[v] if parent[v] else "None"
        print(f"{v:<10} {disc[v]:<12} {fin[v]:<10} {p}")

    print("\nEdge Classifications:")
    print("-" * 45)
    for (u, v, etype) in edges:
        print(f"  ({u} -> {v}) : {etype}")

    has_back = any(etype == 'BACK' for (_, _, etype) in edges)
    print(f"\nCycles detected (back edges present): {has_back}")
    print("\nDiscussion:")
    print("  - TREE edges form the DFS spanning tree.")
    print("  - BACK edges point to ancestors → indicate cycles.")
    print("  - FORWARD edges go from ancestor to non-child descendant.")
    print("  - CROSS edges connect vertices in different DFS subtrees.")
    print("  - If no back edges exist, the graph is a DAG (acyclic).")
    print()


# ──────────────────────────────────────────────
# B3: Dijkstra and Bellman-Ford
# ──────────────────────────────────────────────

def dijkstra(graph, vertices, source):
    """
    Dijkstra's algorithm using a min-heap.
    Assumption: all edge weights must be non-negative.
    Time complexity: O((V + E) log V) with binary heap.
    """
    dist = {v: float('inf') for v in vertices}
    parent = {v: None for v in vertices}
    dist[source] = 0
    heap = [(0, source)]    # (distance, vertex)

    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:
            continue        # stale entry
        for (v, w) in graph[u]:
            if dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
                parent[v] = u
                heapq.heappush(heap, (dist[v], v))

    return dist, parent


def bellman_ford(graph, vertices, source):
    """
    Bellman-Ford algorithm.
    Works with negative weights; detects negative cycles.
    Time complexity: O(V * E).
    Returns (dist, parent, has_negative_cycle).
    """
    dist = {v: float('inf') for v in vertices}
    parent = {v: None for v in vertices}
    dist[source] = 0

    # Collect all edges
    all_edges = [(u, v, w) for u in vertices for (v, w) in graph[u]]

    # Relax V-1 times
    for _ in range(len(vertices) - 1):
        for (u, v, w) in all_edges:
            if dist[u] != float('inf') and dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
                parent[v] = u

    # Check for negative cycles (one more relaxation)
    has_negative_cycle = False
    for (u, v, w) in all_edges:
        if dist[u] != float('inf') and dist[u] + w < dist[v]:
            has_negative_cycle = True
            break

    return dist, parent, has_negative_cycle


def run_shortest_paths(filepath, source='A'):
    print("=" * 60)
    print("B3: Dijkstra vs Bellman-Ford")
    print("=" * 60)
    graph, vertices = load_roads(filepath)

    # --- Dijkstra ---
    print(f"[Dijkstra] Source = {source}")
    d_dist, d_parent = dijkstra(graph, vertices, source)
    print(f"{'Target':<10} {'Dist':<10} {'Path'}")
    print("-" * 45)
    for v in vertices:
        if v == source:
            continue
        path = reconstruct_path(d_parent, source, v)
        path_str = " -> ".join(path) if path else "unreachable"
        dist_str = str(d_dist[v]) if d_dist[v] != float('inf') else "inf"
        print(f"{v:<10} {dist_str:<10} {path_str}")

    # --- Bellman-Ford ---
    print(f"\n[Bellman-Ford] Source = {source}")
    bf_dist, bf_parent, neg_cycle = bellman_ford(graph, vertices, source)
    print(f"Negative cycle detected: {neg_cycle}")
    print(f"{'Target':<10} {'Dist':<10} {'Path'}")
    print("-" * 45)
    for v in vertices:
        if v == source:
            continue
        path = reconstruct_path(bf_parent, source, v)
        path_str = " -> ".join(path) if path else "unreachable"
        dist_str = str(bf_dist[v]) if bf_dist[v] != float('inf') else "inf"
        print(f"{v:<10} {dist_str:<10} {path_str}")

    print("\nDiscussion:")
    print("  Dijkstra: O((V+E)logV), requires non-negative weights.")
    print("  Bellman-Ford: O(VE), handles negative weights, detects negative cycles.")
    print("  Prefer Dijkstra for speed on non-negative graphs; Bellman-Ford otherwise.")

    # --- Demonstrate negative-weight graph ---
    print("\n[Bellman-Ford on graph with negative edge]")
    neg_graph = defaultdict(list)
    neg_vertices = ['X', 'Y', 'Z']
    neg_graph['X'].append(('Y', 3))
    neg_graph['Y'].append(('Z', -5))
    neg_graph['X'].append(('Z', 4))
    bf_d, bf_p, nc = bellman_ford(neg_graph, neg_vertices, 'X')
    print(f"  X->Y->Z with neg edge Y->Z=-5: dist to Z = {bf_d['Z']} (expected -2)")
    print(f"  Negative cycle: {nc}")
    print()


# ──────────────────────────────────────────────
# B4: Floyd-Warshall — All-Pairs Shortest Paths
# ──────────────────────────────────────────────

def floyd_warshall(vertices, edges):
    """
    Floyd-Warshall all-pairs shortest paths.
    Time complexity: O(V^3).
    Returns (dist_matrix, next_matrix, has_negative_cycle).
    dist_matrix[i][j]  = shortest distance from i to j
    next_matrix[i][j]  = next hop on shortest path from i to j
    """
    n = len(vertices)
    idx = {v: i for i, v in enumerate(vertices)}

    INF = float('inf')
    dist = [[INF] * n for _ in range(n)]
    nxt = [[None] * n for _ in range(n)]

    for i in range(n):
        dist[i][i] = 0

    for (u, v, w) in edges:
        i, j = idx[u], idx[v]
        if w < dist[i][j]:
            dist[i][j] = w
            nxt[i][j] = j

    for k in range(n):
        for i in range(n):
            for j in range(n):
                if dist[i][k] != INF and dist[k][j] != INF:
                    if dist[i][k] + dist[k][j] < dist[i][j]:
                        dist[i][j] = dist[i][k] + dist[k][j]
                        nxt[i][j] = nxt[i][k]

    has_neg_cycle = any(dist[i][i] < 0 for i in range(n))
    return dist, nxt, has_neg_cycle, idx, vertices


def fw_reconstruct(nxt, idx, vertices, src, dst):
    i, j = idx[src], idx[dst]
    if nxt[i][j] is None:
        return None
    path = [src]
    while i != j:
        i = nxt[i][j]
        path.append(vertices[i])
    return path


def run_floyd_warshall(filepath):
    print("=" * 60)
    print("B4: Floyd-Warshall — All-Pairs Shortest Paths")
    print("=" * 60)
    graph, vertices = load_roads(filepath)
    edges = [(u, v, w) for u in vertices for (v, w) in graph[u]]

    dist, nxt, neg_cycle, idx, vlist = floyd_warshall(vertices, edges)

    print(f"Negative cycle detected: {neg_cycle}\n")
    print("Distance Matrix:")
    header = f"{'':>5}" + "".join(f"{v:>7}" for v in vlist)
    print(header)
    for i, u in enumerate(vlist):
        row = f"{u:>5}"
        for j in range(len(vlist)):
            val = dist[i][j]
            row += f"{'inf':>7}" if val == float('inf') else f"{val:>7}"
        print(row)

    print("\nPath Reconstruction Examples:")
    for src in vlist:
        for dst in vlist:
            if src != dst:
                path = fw_reconstruct(nxt, idx, vlist, src, dst)
                path_str = " -> ".join(path) if path else "unreachable"
                d = dist[idx[src]][idx[dst]]
                d_str = str(d) if d != float('inf') else "inf"
                print(f"  {src} -> {dst}: dist={d_str}, path={path_str}")

    print("\nReflection:")
    print("  Floyd-Warshall is O(V^3); best for dense graphs or when all-pairs")
    print("  distances are needed. For sparse graphs or single-source queries,")
    print("  repeated Dijkstra (O(VE logV)) is typically faster.")
    print()


# ──────────────────────────────────────────────
# Main
# ──────────────────────────────────────────────

if __name__ == '__main__':
    filepath = 'data/roads.csv'
    run_bfs(filepath, source='A')
    run_dfs(filepath)
    run_shortest_paths(filepath, source='A')
    run_floyd_warshall(filepath)
