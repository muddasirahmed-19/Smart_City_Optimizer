# Smart City Transportation Optimizer

A Multi-Algorithm Approach to Traffic Routing and Resource Allocation
(DAA Complex Engineering Problem — Mini Project)

## Structure
```
smart_city_optimizer/
├── main.py                 # Integration demo — run this
├── REPORT.md                # Complexity analysis, proofs, trade-offs skeleton
├── src/
│   ├── graph.py             # Task 1: Dijkstra, A*, BFS, DFS
│   ├── dynamic_routing.py   # Task 2: Bellman-Ford DP + D&C incremental reroute
│   ├── scheduling.py        # Task 3: Greedy / DP / Branch-and-Bound allocation
│   ├── tsp.py                # Task 4: Nearest-Neighbor / Held-Karp / Branch-and-Bound
│   └── benchmark.py          # Task 6: empirical runtime benchmarks + charts
└── results/                  # Generated charts + full_report.json
```

## Setup
```bash
pip install matplotlib
```

## Run
```bash
python3 main.py
```
This runs all six tasks end-to-end: builds a sample 12-intersection
city, compares pathfinding algorithms, simulates a traffic spike and
reroutes, allocates vehicles to routes three different ways, solves a
10-city TSP exactly and approximately, then runs the empirical
benchmarks and saves charts to `results/`.

## Where each Core Requirement is implemented
| Task | File |
|---|---|
| 1. Graph Representation & Pathfinding | `src/graph.py` |
| 2. Dynamic Traffic Routing | `src/dynamic_routing.py` |
| 3. Vehicle Scheduling & Resource Allocation | `src/scheduling.py` |
| 4. NP-Complete Sub-problem (TSP) | `src/tsp.py` |
| 5. Complexity Analysis & Proofs | docstrings in all `src/*.py` + `REPORT.md` |
| 6. Empirical Performance Evaluation | `src/benchmark.py`, `results/*.png` |

## Customizing
- Change the sample city graph in `main.py::build_sample_city`.
- Change fleet/route data in `main.py::main` (the `routes` list and
  `fleet_capacity`).
- Change TSP instance size via `n_cities` in `main.py::main`.
- Change benchmark input-size ranges in `src/benchmark.py`.
