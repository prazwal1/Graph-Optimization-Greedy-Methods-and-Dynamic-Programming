"""
Assignment 4 — Main Runner
Runs all parts: B, C, D and saves output to output/results.txt
"""

import sys
import io
from part_b import run_bfs, run_dfs, run_shortest_paths, run_floyd_warshall
from part_c import run_prim
from part_d import run_greedy, run_dp

ROADS  = 'data/roads.csv'
INFRA  = 'data/infra.csv'
JOBS   = 'data/jobs.csv'

def main():
    # Capture output
    old_stdout = sys.stdout
    sys.stdout = buffer = io.StringIO()

    print("╔══════════════════════════════════════════════════════════╗")
    print("║    Assignment 4 — Graph Optimization, Greedy & DP       ║")
    print("╚══════════════════════════════════════════════════════════╝")
    print()

    # Part B
    run_bfs(ROADS, source='A')
    run_dfs(ROADS)
    run_shortest_paths(ROADS, source='A')
    run_floyd_warshall(ROADS)

    # Part C
    run_prim(INFRA)

    # Part D
    run_greedy(JOBS)
    run_dp(JOBS)

    output = buffer.getvalue()
    sys.stdout = old_stdout
    print(output)

    with open('output/results.txt', 'w') as f:
        f.write(output)
    print("Output saved to output/results.txt")

if __name__ == '__main__':
    main()
