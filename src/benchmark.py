"""
Task 6: Empirical Performance Evaluation
-------------------------------------------
Runs each algorithm family over increasing input sizes and records
wall-clock time, so the measured growth can be compared against the
theoretical asymptotic complexity derived in the report.

Produces PNG charts in results/.
"""

import random
import time
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from .graph import CityGraph
from .tsp import nearest_neighbor_tsp, branch_and_bound_tsp, held_karp_tsp
from .scheduling import greedy_allocation, dp_allocation, branch_and_bound_allocation


def make_random_graph(n_nodes, edge_prob=0.15, seed=0):
    rng = random.Random(seed)
    g = CityGraph()
    for i in range(n_nodes):
        g.add_node(i, x=rng.uniform(0, 100), y=rng.uniform(0, 100))
    for i in range(n_nodes):
        for j in range(n_nodes):
            if i != j and rng.random() < edge_prob:
                g.add_edge(i, j, rng.uniform(1, 20))
    return g


def benchmark_pathfinding(sizes=(10, 25, 50, 100, 200, 400)):
    dij_times, astar_times, bfs_times, dfs_times = [], [], [], []
    for n in sizes:
        g = make_random_graph(n)
        source, target = 0, n - 1

        t0 = time.perf_counter(); g.dijkstra(source, target); dij_times.append(time.perf_counter() - t0)
        t0 = time.perf_counter(); g.a_star(source, target); astar_times.append(time.perf_counter() - t0)
        t0 = time.perf_counter(); g.bfs(source); bfs_times.append(time.perf_counter() - t0)
        t0 = time.perf_counter(); g.dfs(source); dfs_times.append(time.perf_counter() - t0)

    plt.figure(figsize=(7, 5))
    plt.plot(sizes, dij_times, marker="o", label="Dijkstra O((V+E)logV)")
    plt.plot(sizes, astar_times, marker="o", label="A* O((V+E)logV)")
    plt.plot(sizes, bfs_times, marker="o", label="BFS O(V+E)")
    plt.plot(sizes, dfs_times, marker="o", label="DFS O(V+E)")
    plt.xlabel("Number of nodes (V)")
    plt.ylabel("Time (s)")
    plt.title("Pathfinding: Empirical runtime vs graph size")
    plt.legend()
    plt.tight_layout()
    plt.savefig("results/pathfinding_benchmark.png", dpi=120)
    plt.close()
    return {"sizes": list(sizes), "dijkstra": dij_times, "astar": astar_times,
            "bfs": bfs_times, "dfs": dfs_times}


def benchmark_scheduling(sizes=(5, 10, 15, 18, 20, 22)):
    greedy_times, dp_times, bb_times = [], [], []
    rng = random.Random(1)
    for n in sizes:
        routes = [{"name": f"R{i}", "value": rng.randint(10, 100),
                   "cost": rng.randint(5, 40)} for i in range(n)]
        capacity = n * 15

        t0 = time.perf_counter(); greedy_allocation(routes, capacity); greedy_times.append(time.perf_counter() - t0)
        t0 = time.perf_counter(); dp_allocation(routes, capacity); dp_times.append(time.perf_counter() - t0)
        t0 = time.perf_counter(); branch_and_bound_allocation(routes, capacity); bb_times.append(time.perf_counter() - t0)

    plt.figure(figsize=(7, 5))
    plt.plot(sizes, greedy_times, marker="o", label="Greedy O(n log n)")
    plt.plot(sizes, dp_times, marker="o", label="DP O(n*C)")
    plt.plot(sizes, bb_times, marker="o", label="Branch & Bound (pruned, worst O(2^n))")
    plt.xlabel("Number of routes (n)")
    plt.ylabel("Time (s)")
    plt.title("Vehicle Scheduling: Empirical runtime vs #routes")
    plt.legend()
    plt.tight_layout()
    plt.savefig("results/scheduling_benchmark.png", dpi=120)
    plt.close()
    return {"sizes": list(sizes), "greedy": greedy_times, "dp": dp_times, "bb": bb_times}


def benchmark_tsp(sizes=(5, 7, 9, 11, 13, 15)):
    nn_times, hk_times, bb_times = [], [], []
    rng = random.Random(2)
    for n in sizes:
        pts = [(rng.uniform(0, 100), rng.uniform(0, 100)) for _ in range(n)]
        dist = [[((pts[i][0]-pts[j][0])**2 + (pts[i][1]-pts[j][1])**2) ** 0.5
                 for j in range(n)] for i in range(n)]

        t0 = time.perf_counter(); nearest_neighbor_tsp(dist); nn_times.append(time.perf_counter() - t0)
        t0 = time.perf_counter(); held_karp_tsp(dist); hk_times.append(time.perf_counter() - t0)
        t0 = time.perf_counter(); branch_and_bound_tsp(dist, time_limit_s=3.0); bb_times.append(time.perf_counter() - t0)

    plt.figure(figsize=(7, 5))
    plt.plot(sizes, nn_times, marker="o", label="Nearest-Neighbor O(n^2)")
    plt.plot(sizes, hk_times, marker="o", label="Held-Karp exact O(n^2 * 2^n)")
    plt.plot(sizes, bb_times, marker="o", label="Branch & Bound exact (pruned)")
    plt.xlabel("Number of cities (n)")
    plt.ylabel("Time (s)")
    plt.yscale("log")
    plt.title("TSP: Empirical runtime vs #cities (log scale)")
    plt.legend()
    plt.tight_layout()
    plt.savefig("results/tsp_benchmark.png", dpi=120)
    plt.close()
    return {"sizes": list(sizes), "nn": nn_times, "held_karp": hk_times, "bb": bb_times}


def run_all_benchmarks():
    print("Running pathfinding benchmark...")
    pf = benchmark_pathfinding()
    print("Running scheduling benchmark...")
    sch = benchmark_scheduling()
    print("Running TSP benchmark...")
    tsp = benchmark_tsp()
    return {"pathfinding": pf, "scheduling": sch, "tsp": tsp}
