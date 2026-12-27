"""Regenerate every chart/diagram in pure black & white for the report."""
import sys
sys.path.insert(0, ".")
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx
import random

from src.benchmark import make_random_graph
from src.tsp import nearest_neighbor_tsp, held_karp_tsp, branch_and_bound_tsp
from src.scheduling import greedy_allocation, dp_allocation, branch_and_bound_allocation
import main as m

plt.rcParams.update({
    "font.size": 10,
    "axes.edgecolor": "black",
    "axes.labelcolor": "black",
    "text.color": "black",
    "xtick.color": "black",
    "ytick.color": "black",
})

BW_STYLES = [
    dict(color="black", marker="o", linestyle="-"),
    dict(color="black", marker="s", linestyle="--"),
    dict(color="black", marker="^", linestyle="-."),
    dict(color="black", marker="D", linestyle=":"),
]

OUT = "results"

# ---------------------------------------------------------------
# 1. System architecture diagram (pipeline)
# ---------------------------------------------------------------
fig, ax = plt.subplots(figsize=(9, 3.2))
ax.axis("off")
boxes = [
    "City Graph\n(Task 1)",
    "Dynamic\nRouting\n(Task 2)",
    "Vehicle\nScheduling\n(Task 3)",
    "TSP / VRP\n(Task 4)",
    "Complexity &\nEmpirical\nEvaluation\n(Task 5-6)",
]
n = len(boxes)
w, h = 1.5, 1.0
gap = 0.5
x0 = 0.2
for i, label in enumerate(boxes):
    x = x0 + i * (w + gap)
    rect = plt.Rectangle((x, 0.5), w, h, fill=False, edgecolor="black", linewidth=1.5)
    ax.add_patch(rect)
    ax.text(x + w / 2, 0.5 + h / 2, label, ha="center", va="center", fontsize=9)
    if i < n - 1:
        ax.annotate("", xy=(x + w + gap - 0.05, 1.0), xytext=(x + w + 0.05, 1.0),
                     arrowprops=dict(arrowstyle="->", color="black", linewidth=1.5))
ax.set_xlim(0, x0 + n * (w + gap))
ax.set_ylim(0, 2)
ax.set_title("System Architecture: Data/Control Flow Between Modules", fontsize=11)
plt.tight_layout()
plt.savefig(f"{OUT}/fig1_architecture.png", dpi=150)
plt.close()

# ---------------------------------------------------------------
# 2. Sample city graph diagram (nodes/edges)
# ---------------------------------------------------------------
city = m.build_sample_city()
G = nx.DiGraph()
for node, (x, y) in city.coords.items():
    G.add_node(node, pos=(x, y))
for u in city.adj:
    for v, w in city.adj[u]:
        G.add_edge(u, v, weight=round(w, 1))

pos = nx.get_node_attributes(G, "pos")
fig, ax = plt.subplots(figsize=(7, 6))
nx.draw_networkx_nodes(G, pos, node_color="white", edgecolors="black", node_size=550, ax=ax)
nx.draw_networkx_labels(G, pos, font_size=9, font_color="black", ax=ax)
nx.draw_networkx_edges(G, pos, edge_color="black", arrows=True, arrowsize=10,
                        connectionstyle="arc3,rad=0.08", width=0.8, ax=ax)
edge_labels = {(u, v): d["weight"] for u, v, d in G.edges(data=True) if u < v}
nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels, font_size=7,
                              font_color="black", ax=ax)
ax.set_title("Sample City Road Network (12 intersections)\nNode = intersection, edge label = road weight (travel time)")
ax.axis("off")
plt.tight_layout()
plt.savefig(f"{OUT}/fig2_city_graph.png", dpi=150)
plt.close()

# ---------------------------------------------------------------
# 3. Shortest path highlighted (Dijkstra result) on the same graph
# ---------------------------------------------------------------
dist, prev = city.dijkstra(0, 9)
path = city.reconstruct_path(prev, 9)
path_edges = list(zip(path, path[1:]))

fig, ax = plt.subplots(figsize=(7, 6))
nx.draw_networkx_nodes(G, pos, node_color="white", edgecolors="black", node_size=550, ax=ax)
nx.draw_networkx_nodes(G, pos, nodelist=path, node_color="lightgray", edgecolors="black",
                        node_size=550, ax=ax)
nx.draw_networkx_labels(G, pos, font_size=9, font_color="black", ax=ax)
nx.draw_networkx_edges(G, pos, edge_color="lightgray", arrows=True, arrowsize=10,
                        connectionstyle="arc3,rad=0.08", width=0.6, ax=ax)
nx.draw_networkx_edges(G, pos, edgelist=path_edges, edge_color="black", arrows=True,
                        arrowsize=14, width=2.5, ax=ax)
ax.set_title(f"Dijkstra Shortest Path 0 -> 9 (cost = {dist[9]:.0f})\nHighlighted = chosen route")
ax.axis("off")
plt.tight_layout()
plt.savefig(f"{OUT}/fig3_shortest_path.png", dpi=150)
plt.close()

# ---------------------------------------------------------------
# 4. TSP tour diagram (Held-Karp exact vs Nearest-Neighbor)
# ---------------------------------------------------------------
rng = random.Random(3)
n_cities = 10
pts = [(rng.uniform(0, 100), rng.uniform(0, 100)) for _ in range(n_cities)]
dist_m = [[((pts[i][0]-pts[j][0])**2 + (pts[i][1]-pts[j][1])**2) ** 0.5
           for j in range(n_cities)] for i in range(n_cities)]
nn_tour, nn_cost = nearest_neighbor_tsp(dist_m)
hk_tour, hk_cost = held_karp_tsp(dist_m)

fig, axes = plt.subplots(1, 2, figsize=(11, 5))
for ax, tour, cost, title in [
    (axes[0], nn_tour, nn_cost, f"Nearest-Neighbor (approx)\ncost={nn_cost:.1f}"),
    (axes[1], hk_tour, hk_cost, f"Held-Karp (exact)\ncost={hk_cost:.1f}"),
]:
    xs = [pts[c][0] for c in tour] + [pts[tour[0]][0]]
    ys = [pts[c][1] for c in tour] + [pts[tour[0]][1]]
    ax.plot(xs, ys, color="black", marker="o", markerfacecolor="white",
            markeredgecolor="black", linewidth=1.5)
    for idx, c in enumerate(tour):
        ax.annotate(str(c), (pts[c][0], pts[c][1]), textcoords="offset points",
                    xytext=(5, 5), fontsize=8)
    ax.set_title(title)
    ax.set_xticks([]); ax.set_yticks([])
plt.tight_layout()
plt.savefig(f"{OUT}/fig4_tsp_tours.png", dpi=150)
plt.close()

# ---------------------------------------------------------------
# 5. Benchmark charts, re-rendered in strict B/W
# ---------------------------------------------------------------
from src.benchmark import benchmark_pathfinding, benchmark_scheduling, benchmark_tsp

pf = benchmark_pathfinding()
plt.figure(figsize=(7, 5))
for (label, vals), style in zip(
    [("Dijkstra O((V+E)logV)", pf["dijkstra"]), ("A* O((V+E)logV)", pf["astar"]),
     ("BFS O(V+E)", pf["bfs"]), ("DFS O(V+E)", pf["dfs"])], BW_STYLES):
    plt.plot(pf["sizes"], vals, label=label, **style)
plt.xlabel("Number of nodes (V)"); plt.ylabel("Time (s)")
plt.title("Fig. 5: Pathfinding — Empirical Runtime vs Graph Size")
plt.legend(fontsize=8); plt.tight_layout()
plt.savefig(f"{OUT}/fig5_pathfinding_bw.png", dpi=150)
plt.close()

sch = benchmark_scheduling()
plt.figure(figsize=(7, 5))
for (label, vals), style in zip(
    [("Greedy O(n log n)", sch["greedy"]), ("DP O(n*C)", sch["dp"]),
     ("Branch & Bound (pruned)", sch["bb"])], BW_STYLES):
    plt.plot(sch["sizes"], vals, label=label, **style)
plt.xlabel("Number of routes (n)"); plt.ylabel("Time (s)")
plt.title("Fig. 6: Vehicle Scheduling — Empirical Runtime vs #Routes")
plt.legend(fontsize=8); plt.tight_layout()
plt.savefig(f"{OUT}/fig6_scheduling_bw.png", dpi=150)
plt.close()

tsp_b = benchmark_tsp()
plt.figure(figsize=(7, 5))
for (label, vals), style in zip(
    [("Nearest-Neighbor O(n^2)", tsp_b["nn"]), ("Held-Karp exact O(n^2*2^n)", tsp_b["held_karp"]),
     ("Branch & Bound exact", tsp_b["bb"])], BW_STYLES):
    plt.plot(tsp_b["sizes"], vals, label=label, **style)
plt.xlabel("Number of cities (n)"); plt.ylabel("Time (s, log scale)")
plt.yscale("log")
plt.title("Fig. 7: TSP — Empirical Runtime vs #Cities")
plt.legend(fontsize=8); plt.tight_layout()
plt.savefig(f"{OUT}/fig7_tsp_bw.png", dpi=150)
plt.close()

print("All diagrams generated in", OUT)
