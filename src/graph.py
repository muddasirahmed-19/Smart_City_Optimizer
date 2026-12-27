"""
Task 1: Graph Representation & Pathfinding
--------------------------------------------
Models the city as a weighted directed graph: nodes = intersections,
edges = roads (with travel-time / distance weights).

Implements:
    - Dijkstra's Algorithm      O((V + E) log V)  with a binary heap
    - A* Search                 O((V + E) log V)  worst case, usually faster
    - BFS                       O(V + E)   (unweighted shortest path / reachability)
    - DFS                       O(V + E)   (reachability / exploration)

Correctness notes (loop invariants) are given in each function's docstring;
full proofs are reproduced in the written report.
"""

import heapq
import math
import time
from collections import deque, defaultdict


class CityGraph:
    """Weighted directed graph representing a city's road network."""

    def __init__(self):
        self.adj = defaultdict(list)       # node -> [(neighbor, weight)]
        self.nodes = set()
        self.coords = {}                   # node -> (x, y) for A* heuristic

    def add_node(self, node, x=0.0, y=0.0):
        self.nodes.add(node)
        self.coords[node] = (x, y)

    def add_edge(self, u, v, weight):
        """Directed road u -> v with given travel weight (time/distance)."""
        if u not in self.nodes:
            self.add_node(u)
        if v not in self.nodes:
            self.add_node(v)
        self.adj[u].append((v, weight))

    def update_edge_weight(self, u, v, new_weight):
        """Used by the dynamic routing module when traffic conditions change."""
        for i, (nbr, _) in enumerate(self.adj[u]):
            if nbr == v:
                self.adj[u][i] = (v, new_weight)
                return True
        return False

    # ------------------------------------------------------------------
    # Dijkstra's Algorithm
    # ------------------------------------------------------------------
    def dijkstra(self, source, target=None):
        """
        Single-source shortest paths with non-negative weights.

        Loop invariant: at the moment a node u is popped from the priority
        queue, dist[u] already holds the true shortest-path distance from
        source to u. This holds because every edge weight is non-negative,
        so no later-discovered path through an unsettled (larger-distance)
        node could ever shorten a settled node's distance.

        Time complexity: O((V + E) log V) using a binary heap.
        Space complexity: O(V).
        """
        dist = {node: math.inf for node in self.nodes}
        prev = {node: None for node in self.nodes}
        dist[source] = 0
        pq = [(0, source)]
        visited = set()

        while pq:
            d, u = heapq.heappop(pq)
            if u in visited:
                continue
            visited.add(u)
            if target is not None and u == target:
                break
            for v, w in self.adj[u]:
                nd = d + w
                if nd < dist[v]:
                    dist[v] = nd
                    prev[v] = u
                    heapq.heappush(pq, (nd, v))

        return dist, prev

    # ------------------------------------------------------------------
    # A* Search
    # ------------------------------------------------------------------
    def _heuristic(self, a, b):
        """Euclidean distance heuristic — admissible & consistent for road
        networks since straight-line distance never overestimates travel
        distance (triangle inequality)."""
        (x1, y1), (x2, y2) = self.coords[a], self.coords[b]
        return math.hypot(x1 - x2, y1 - y2)

    def a_star(self, source, target):
        """
        A* shortest path using f(n) = g(n) + h(n).

        Correctness: because h is admissible (never overestimates) and
        consistent (h(u) <= w(u,v) + h(v)), the first time target is popped
        from the open set, g(target) is optimal — the same settling
        argument as Dijkstra, restricted to nodes with f(n) <= optimal cost.

        Time complexity: O((V + E) log V) worst case (degrades to Dijkstra
        when h = 0); typically much faster in practice due to pruning.
        """
        g = {node: math.inf for node in self.nodes}
        g[source] = 0
        prev = {node: None for node in self.nodes}
        open_set = [(self._heuristic(source, target), source)]
        closed = set()

        while open_set:
            _, u = heapq.heappop(open_set)
            if u in closed:
                continue
            if u == target:
                break
            closed.add(u)
            for v, w in self.adj[u]:
                tentative = g[u] + w
                if tentative < g[v]:
                    g[v] = tentative
                    prev[v] = u
                    f = tentative + self._heuristic(v, target)
                    heapq.heappush(open_set, (f, v))

        return g, prev

    # ------------------------------------------------------------------
    # BFS / DFS
    # ------------------------------------------------------------------
    def bfs(self, source):
        """
        Unweighted shortest path (hop count) from source to every node.
        Invariant: BFS explores nodes in non-decreasing order of hop-distance
        from source, since the queue is FIFO and every edge adds exactly 1 hop.
        Time: O(V + E).
        """
        dist = {source: 0}
        prev = {source: None}
        q = deque([source])
        while q:
            u = q.popleft()
            for v, _ in self.adj[u]:
                if v not in dist:
                    dist[v] = dist[u] + 1
                    prev[v] = u
                    q.append(v)
        return dist, prev

    def dfs(self, source):
        """
        Depth-first exploration / reachability from source.
        Time: O(V + E).
        """
        visited = {source}
        order = []
        stack = [source]
        while stack:
            u = stack.pop()
            order.append(u)
            for v, _ in reversed(self.adj[u]):
                if v not in visited:
                    visited.add(v)
                    stack.append(v)
        return order, visited

    @staticmethod
    def reconstruct_path(prev, target):
        path = []
        node = target
        while node is not None:
            path.append(node)
            node = prev.get(node)
        return list(reversed(path))


def compare_pathfinding(graph: CityGraph, source, target):
    """Run all four pathfinding algorithms and report timing + path cost."""
    results = {}

    t0 = time.perf_counter()
    dist, prev = graph.dijkstra(source, target)
    results["Dijkstra"] = {
        "cost": dist[target],
        "path": graph.reconstruct_path(prev, target),
        "time_s": time.perf_counter() - t0,
    }

    t0 = time.perf_counter()
    g, prev_a = graph.a_star(source, target)
    results["A*"] = {
        "cost": g[target],
        "path": graph.reconstruct_path(prev_a, target),
        "time_s": time.perf_counter() - t0,
    }

    t0 = time.perf_counter()
    hops, prev_b = graph.bfs(source)
    results["BFS"] = {
        "hops_to_target": hops.get(target, math.inf),
        "path": graph.reconstruct_path(prev_b, target) if target in hops else [],
        "time_s": time.perf_counter() - t0,
    }

    t0 = time.perf_counter()
    order, visited = graph.dfs(source)
    results["DFS"] = {
        "reachable_nodes": len(visited),
        "target_reachable": target in visited,
        "time_s": time.perf_counter() - t0,
    }

    return results
