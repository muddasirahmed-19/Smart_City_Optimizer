"""
Task 4: NP-Complete Sub-problem -- Traveling Salesman Problem (TSP)
---------------------------------------------------------------------
Models route optimization for a single vehicle that must visit a set of
stops exactly once and return to the depot, minimizing total distance.
TSP is NP-hard; the decision version ("is there a tour of cost <= k?")
is NP-complete, so no known polynomial-time exact algorithm exists.

Implements:
    - Exact Branch-and-Bound (with Held-Karp style DP fallback note)
        Worst case O(n!) naive, pruned to much less in practice.
    - Held-Karp exact DP                     O(n^2 * 2^n) time, O(n * 2^n) space
    - Nearest-Neighbor approximation         O(n^2) time
        Approximation ratio: not bounded in general (no metric guarantee
        unless the triangle inequality holds; with it, NN is within a
        logarithmic factor in the worst case, but performs well in practice).
"""

import itertools
import math
import time


def tour_length(dist_matrix, tour):
    n = len(tour)
    return sum(dist_matrix[tour[i]][tour[(i + 1) % n]] for i in range(n))


def nearest_neighbor_tsp(dist_matrix, start=0):
    """
    Greedy approximation heuristic: repeatedly go to the closest
    unvisited city.

    Time complexity: O(n^2) -- for each of n steps, scan up to n
    remaining cities.
    Quality: fast but can be arbitrarily bad in pathological instances;
    empirically within ~25% of optimal on random Euclidean instances.
    """
    n = len(dist_matrix)
    visited = [False] * n
    tour = [start]
    visited[start] = True
    current = start
    for _ in range(n - 1):
        nxt, best_d = None, math.inf
        for j in range(n):
            if not visited[j] and dist_matrix[current][j] < best_d:
                best_d, nxt = dist_matrix[current][j], j
        tour.append(nxt)
        visited[nxt] = True
        current = nxt
    return tour, tour_length(dist_matrix, tour)


def held_karp_tsp(dist_matrix):
    """
    Exact TSP via Held-Karp dynamic programming.

    State: dp[(S, j)] = minimum cost to start at city 0, visit exactly
    the set of cities S (0 in S, j in S), and currently be at city j.

    Recurrence:
        dp[({0}, 0)] = 0
        dp[(S, j)] = min over k in S\\{j} of dp[(S\\{j}, k)] + dist[k][j]

    This is an exact DP (not an approximation): because it enumerates
    every reachable (subset, endpoint) pair exactly once and takes the
    true minimum at each step, by induction on |S| the final answer
    min_j dp[(full set, j)] + dist[j][0] is the optimal tour length.

    Time complexity: O(n^2 * 2^n). Space: O(n * 2^n).
    Only practical for small n (roughly n <= 15-18); used here as the
    "exact" baseline for small instances, with Branch-and-Bound used for
    slightly larger ones.
    """
    n = len(dist_matrix)
    if n > 18:
        raise ValueError("Held-Karp is only practical for n <= ~18 cities")

    C = {}
    for k in range(1, n):
        C[(1 << k, k)] = dist_matrix[0][k]

    for subset_size in range(2, n):
        for subset in itertools.combinations(range(1, n), subset_size):
            bits = 0
            for b in subset:
                bits |= 1 << b
            for k in subset:
                prev_bits = bits & ~(1 << k)
                best = math.inf
                for m in subset:
                    if m == k:
                        continue
                    cand = C.get((prev_bits, m), math.inf) + dist_matrix[m][k]
                    if cand < best:
                        best = cand
                C[(bits, k)] = best

    bits = (1 << n) - 2  # all cities except 0
    best_cost, best_k = math.inf, None
    for k in range(1, n):
        cand = C.get((bits, k), math.inf) + dist_matrix[k][0]
        if cand < best_cost:
            best_cost, best_k = cand, k

    # Reconstruct path
    path = [0]
    bits_ = bits
    k = best_k
    tour_rev = [k]
    while bits_ != (1 << k):
        prev_best, prev_m = math.inf, None
        for m in range(1, n):
            if m == k or not (bits_ & (1 << m)):
                continue
            cand = C.get((bits_ & ~(1 << k), m), math.inf) + dist_matrix[m][k]
            if cand < prev_best:
                prev_best, prev_m = cand, m
        bits_ = bits_ & ~(1 << k)
        k = prev_m
        tour_rev.append(k)

    full_tour = [0] + list(reversed(tour_rev))
    return full_tour, best_cost


def branch_and_bound_tsp(dist_matrix, time_limit_s=5.0):
    """
    Exact Branch-and-Bound TSP for larger small/medium instances
    (where Held-Karp's 2^n memory is too much, but n! brute force is
    infeasible).

    Bound: current partial-tour cost + minimum outgoing edge cost for
    each unvisited city (and the start) gives a lower bound on any
    completion; branches whose bound exceeds the best full tour found
    so far are pruned.

    Worst case: O(n!) -- same as brute force -- but pruning typically
    cuts this down dramatically. A wall-clock time_limit_s guards
    against pathological blow-up; if hit, returns the best found so far
    (clearly labeled as a bound, not a proven optimum).
    """
    n = len(dist_matrix)
    best = {"cost": math.inf, "tour": None}
    start_time = time.perf_counter()
    timed_out = {"flag": False}

    min_edge = [min(dist_matrix[i][j] for j in range(n) if j != i) for i in range(n)]

    def recurse(path, visited, cost):
        if time.perf_counter() - start_time > time_limit_s:
            timed_out["flag"] = True
            return
        if len(path) == n:
            total = cost + dist_matrix[path[-1]][0]
            if total < best["cost"]:
                best["cost"], best["tour"] = total, list(path)
            return
        # Lower bound: current cost + cheapest outgoing edge for each
        # remaining unvisited city.
        lb = cost + sum(min_edge[c] for c in range(n) if c not in visited)
        if lb >= best["cost"]:
            return
        for nxt in range(n):
            if nxt not in visited:
                visited.add(nxt)
                path.append(nxt)
                recurse(path, visited, cost + dist_matrix[path[-2]][nxt])
                path.pop()
                visited.remove(nxt)

    recurse([0], {0}, 0)
    return best["tour"], best["cost"], timed_out["flag"]


def compare_tsp(dist_matrix):
    n = len(dist_matrix)
    results = {}

    t0 = time.perf_counter()
    nn_tour, nn_cost = nearest_neighbor_tsp(dist_matrix)
    results["Nearest-Neighbor (approx)"] = {
        "tour": nn_tour, "cost": nn_cost, "time_s": time.perf_counter() - t0
    }

    t0 = time.perf_counter()
    if n <= 18:
        exact_tour, exact_cost = held_karp_tsp(dist_matrix)
        results["Held-Karp (exact DP)"] = {
            "tour": exact_tour, "cost": exact_cost, "time_s": time.perf_counter() - t0
        }

    t0 = time.perf_counter()
    bb_tour, bb_cost, timed_out = branch_and_bound_tsp(dist_matrix, time_limit_s=5.0)
    results["Branch-and-Bound (exact)"] = {
        "tour": bb_tour, "cost": bb_cost, "time_s": time.perf_counter() - t0,
        "timed_out": timed_out,
    }

    if "Held-Karp (exact DP)" in results:
        opt = results["Held-Karp (exact DP)"]["cost"]
        results["Nearest-Neighbor (approx)"]["approx_ratio"] = (
            nn_cost / opt if opt > 0 else float("nan")
        )

    return results
