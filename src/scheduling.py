"""
Task 3: Vehicle Scheduling & Resource Allocation
--------------------------------------------------
Given a fleet of buses/taxis and a set of routes (each with a demand
"value" and a resource "cost"), allocate vehicles to routes.

Implements:
    - Greedy allocation            O(n log n)
    - 0/1 Knapsack-style DP         O(n * C)   (optimal)
    - Branch-and-Bound allocation   worst-case exponential, pruned with
                                     a fractional-knapsack bound

All three solve the same combinatorial optimization problem:
    maximize   sum(value_i * x_i)
    subject to sum(cost_i * x_i) <= capacity,   x_i in {0,1}
so their results can be directly compared for solution quality and speed.
"""

import time
from functools import lru_cache


def greedy_allocation(routes, capacity):
    """
    Greedy heuristic: sort routes by value/cost ratio (density) descending,
    take while capacity remains.

    This is optimal for the *fractional* knapsack problem but only a
    heuristic (not guaranteed optimal) for the 0/1 version used here —
    useful because it is fast: O(n log n) vs. DP's O(n * capacity).
    """
    order = sorted(routes, key=lambda r: r["value"] / r["cost"], reverse=True)
    remaining = capacity
    chosen = []
    total_value = 0
    for r in order:
        if r["cost"] <= remaining:
            chosen.append(r["name"])
            remaining -= r["cost"]
            total_value += r["value"]
    return {"chosen": chosen, "total_value": total_value, "remaining_capacity": remaining}


def dp_allocation(routes, capacity):
    """
    Optimal 0/1 knapsack via dynamic programming.

    Recurrence:
        dp[i][c] = max( dp[i-1][c],                     # skip route i
                        dp[i-1][c - cost_i] + value_i )  # take route i
                                                           (if cost_i <= c)
    Base case: dp[0][c] = 0 for all c.

    Correctness: dp[i][c] represents the optimal value achievable using
    only the first i routes with budget c; the recurrence is a complete
    case split (take / skip), so by induction on i it is exact.

    Time complexity: O(n * capacity).  Space: O(n * capacity)
    (reducible to O(capacity) with a 1D rolling array).
    """
    n = len(routes)
    cap = int(capacity)
    dp = [[0] * (cap + 1) for _ in range(n + 1)]

    for i in range(1, n + 1):
        cost = int(routes[i - 1]["cost"])
        value = routes[i - 1]["value"]
        for c in range(cap + 1):
            dp[i][c] = dp[i - 1][c]
            if cost <= c:
                dp[i][c] = max(dp[i][c], dp[i - 1][c - cost] + value)

    # Backtrack to find chosen routes
    chosen = []
    c = cap
    for i in range(n, 0, -1):
        if dp[i][c] != dp[i - 1][c]:
            chosen.append(routes[i - 1]["name"])
            c -= int(routes[i - 1]["cost"])

    return {"chosen": list(reversed(chosen)), "total_value": dp[n][cap]}


def branch_and_bound_allocation(routes, capacity):
    """
    Branch-and-Bound 0/1 knapsack: explores the same include/exclude
    decision tree as brute force, but prunes branches whose *fractional
    relaxation upper bound* cannot beat the best solution found so far.

    Worst case O(2^n) (same as brute force) but in practice prunes most
    of the tree -- demonstrates why exact NP-hard-adjacent problems are
    tractable on small/medium instances despite exponential worst case.
    """
    order = sorted(routes, key=lambda r: r["value"] / r["cost"], reverse=True)
    n = len(order)
    best = {"value": 0, "chosen": []}

    def bound(i, remaining_cap, value_so_far):
        """Fractional-knapsack upper bound on remaining items."""
        bnd = value_so_far
        cap = remaining_cap
        for j in range(i, n):
            if order[j]["cost"] <= cap:
                cap -= order[j]["cost"]
                bnd += order[j]["value"]
            else:
                bnd += order[j]["value"] * (cap / order[j]["cost"])
                break
        return bnd

    def recurse(i, remaining_cap, value_so_far, chosen):
        if value_so_far > best["value"]:
            best["value"] = value_so_far
            best["chosen"] = list(chosen)
        if i == n or bound(i, remaining_cap, value_so_far) <= best["value"]:
            return
        # Branch 1: include route i (if it fits)
        r = order[i]
        if r["cost"] <= remaining_cap:
            chosen.append(r["name"])
            recurse(i + 1, remaining_cap - r["cost"], value_so_far + r["value"], chosen)
            chosen.pop()
        # Branch 2: exclude route i
        recurse(i + 1, remaining_cap, value_so_far, chosen)

    recurse(0, capacity, 0, [])
    return {"chosen": best["chosen"], "total_value": best["value"]}


def compare_scheduling(routes, capacity):
    results = {}
    for name, fn in [
        ("Greedy", greedy_allocation),
        ("Dynamic Programming", dp_allocation),
        ("Branch-and-Bound", branch_and_bound_allocation),
    ]:
        t0 = time.perf_counter()
        out = fn(routes, capacity)
        out["time_s"] = time.perf_counter() - t0
        results[name] = out
    return results
