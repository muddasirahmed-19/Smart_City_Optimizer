"""
Smart City Transportation Optimizer -- Integration & Demo
=============================================================
Ties together all six tasks into one runnable demonstration:

    1. Graph Representation & Pathfinding   (src/graph.py)
    2. Dynamic Traffic Routing              (src/dynamic_routing.py)
    3. Vehicle Scheduling & Allocation      (src/scheduling.py)
    4. NP-Complete TSP Sub-problem          (src/tsp.py)
    5. Complexity analysis                  (see docstrings + REPORT.md)
    6. Empirical Performance Evaluation     (src/benchmark.py)

Run:  python3 main.py
"""

import random
import json

from src.graph import CityGraph, compare_pathfinding
from src.dynamic_routing import demo_dynamic_routing
from src.scheduling import compare_scheduling
from src.tsp import compare_tsp
from src.benchmark import run_all_benchmarks


def build_sample_city():
    """Builds a small illustrative city graph (12 intersections)."""
    rng = random.Random(7)
    g = CityGraph()
    coords = {
        0: (0, 0), 1: (10, 2), 2: (20, 0), 3: (5, 10), 4: (15, 12),
        5: (25, 10), 6: (0, 20), 7: (10, 22), 8: (20, 20), 9: (30, 15),
        10: (35, 5), 11: (18, 6),
    }
    for node, (x, y) in coords.items():
        g.add_node(node, x, y)

    roads = [
        (0, 1, 4), (1, 2, 5), (0, 3, 6), (1, 11, 4), (11, 2, 5),
        (3, 4, 5), (4, 5, 6), (2, 5, 7), (3, 6, 8), (4, 7, 4),
        (5, 9, 6), (6, 7, 3), (7, 8, 5), (8, 9, 4), (9, 10, 5),
        (5, 10, 9), (8, 4, 5), (7, 3, 4), (11, 4, 5), (2, 11, 5),
    ]
    for u, v, w in roads:
        g.add_edge(u, v, w)
        g.add_edge(v, u, w)  # treat as (mostly) two-way roads
    return g


def section(title):
    print("\n" + "=" * 70)
    print(title)
    print("=" * 70)


def main():
    report = {}

    # ---------------- Task 1: Pathfinding ----------------
    section("TASK 1: Graph Representation & Pathfinding")
    city = build_sample_city()
    source, target = 0, 9
    pf_results = compare_pathfinding(city, source, target)
    for algo, res in pf_results.items():
        print(f"{algo:10s} -> {res}")
    report["pathfinding"] = pf_results

    # ---------------- Task 2: Dynamic Routing ----------------
    section("TASK 2: Dynamic Traffic Routing (DP + Divide & Conquer rerouting)")
    city2 = build_sample_city()
    dyn_results = demo_dynamic_routing(city2, source, target)
    for k, v in dyn_results.items():
        print(f"{k}: {v}")
    report["dynamic_routing"] = dyn_results

    # ---------------- Task 3: Scheduling ----------------
    section("TASK 3: Vehicle Scheduling & Resource Allocation")
    routes = [
        {"name": "Route-A", "value": 80, "cost": 30},
        {"name": "Route-B", "value": 55, "cost": 20},
        {"name": "Route-C", "value": 40, "cost": 15},
        {"name": "Route-D", "value": 70, "cost": 25},
        {"name": "Route-E", "value": 35, "cost": 10},
        {"name": "Route-F", "value": 60, "cost": 22},
        {"name": "Route-G", "value": 45, "cost": 18},
    ]
    fleet_capacity = 60  # total vehicle-hours available
    sched_results = compare_scheduling(routes, fleet_capacity)
    for algo, res in sched_results.items():
        print(f"{algo:20s} -> value={res['total_value']:<6} chosen={res['chosen']} time={res['time_s']:.6f}s")
    report["scheduling"] = sched_results

    # ---------------- Task 4: TSP ----------------
    section("TASK 4: NP-Complete Sub-problem (TSP) -- exact vs approximate")
    rng = random.Random(3)
    n_cities = 10
    pts = [(rng.uniform(0, 100), rng.uniform(0, 100)) for _ in range(n_cities)]
    dist_matrix = [[((pts[i][0]-pts[j][0])**2 + (pts[i][1]-pts[j][1])**2) ** 0.5
                    for j in range(n_cities)] for i in range(n_cities)]
    tsp_results = compare_tsp(dist_matrix)
    for algo, res in tsp_results.items():
        print(f"{algo:28s} -> cost={res['cost']:.2f} time={res['time_s']:.6f}s"
              + (f" approx_ratio={res['approx_ratio']:.3f}" if "approx_ratio" in res else ""))
    report["tsp"] = tsp_results

    # ---------------- Task 5: Complexity Analysis ----------------
    section("TASK 5: Complexity Analysis & Proofs")
    print("See docstrings in src/*.py and REPORT.md for full asymptotic")
    print("analysis, loop invariants, recurrence relations, and proofs.")

    # ---------------- Task 6: Empirical Evaluation ----------------
    section("TASK 6: Empirical Performance Evaluation")
    bench = run_all_benchmarks()
    report["benchmarks"] = bench
    print("Saved charts to results/*.png")

    with open("results/full_report.json", "w") as f:
        json.dump(report, f, indent=2, default=str)
    print("\nFull results saved to results/full_report.json")


if __name__ == "__main__":
    main()
