# Assignment 4 — Graph Optimization, Greedy Methods, and Dynamic Programming

## Prerequisites
- Python 3.8+
- No external libraries required (only standard library: `csv`, `heapq`, `collections`, `bisect`)

## Project Structure
```
Graph-Optimization-Greedy-Methods-and-Dynamic-Programming/
├── data/
│   ├── roads.csv       # Directed weighted road network (Parts B)
│   ├── infra.csv       # Undirected weighted infrastructure graph (Part C)
│   └── jobs.csv        # Job scheduling data (Part D)
├── part_b.py           # BFS, DFS, Dijkstra, Bellman-Ford, Floyd-Warshall
├── part_c.py           # Prim's MST algorithm
├── part_d.py           # Greedy interval scheduling + Weighted DP scheduling
├── main.py             # Runs all parts and saves output
├── output/
│   └── results.txt     # Generated output (auto-created on run)
├── README.md
└── Report.pdf
```

## How to Run

### Run everything at once
```bash
cd Graph-Optimization-Greedy-Methods-and-Dynamic-Programming/
python main.py
```
Output is printed to console and saved to `output/results.txt`.

### Run individual parts
```bash
python part_b.py     # Parts B1–B4
python part_c.py     # Part C1
python part_d.py     # Parts D1–D2
```

## Input File Formats

**roads.csv** — directed weighted graph
```
source,destination,weight
A,B,4
...
```

**infra.csv** — undirected weighted graph
```
u,v,weight
A,B,7
...
```

**jobs.csv** — job scheduling
```
job_id,start,finish,reward
J1,1,4,5
...
```

## Algorithm Summary

| Part | Algorithm             | File       |
|------|-----------------------|------------|
| B1   | BFS (hop distances)   | part_b.py  |
| B2   | DFS (edge classify)   | part_b.py  |
| B3   | Dijkstra + Bellman-Ford | part_b.py |
| B4   | Floyd-Warshall        | part_b.py  |
| C1   | Prim's MST            | part_c.py  |
| D1   | Greedy Interval Sched.| part_d.py  |
| D2   | Weighted DP Sched.    | part_d.py  |

## Constraints / Rules followed
- No built-in graph algorithm libraries used.
- Standard data structures only: `heapq` (priority queue), `deque` (queue), `defaultdict`, `bisect`.
