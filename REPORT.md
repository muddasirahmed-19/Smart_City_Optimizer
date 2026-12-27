# Smart City Transportation Optimizer — Report

*Design and Analysis of Algorithms — Complex Engineering Problem (Mini Project)*

> This file is a structured skeleton with the required analysis already
> filled in. Expand the prose sections, paste in the charts from
> `results/*.png`, and format into your final 10–15 page submission.

## 1. Problem Formulation

The city is modeled as a weighted directed graph G = (V, E): each
intersection is a node, each road is a directed edge carrying a travel
weight (time/distance). Traffic conditions make weights time-varying.
On top of this graph we must solve three further sub-problems:
vehicle-to-route allocation (a 0/1 knapsack-style resource allocation),
and single-vehicle multi-stop routing (TSP), then evaluate everything
both theoretically and empirically.

## 2. Algorithm Design Choices & Correctness Proofs

### 2.1 Dijkstra's Algorithm
- **Choice**: optimal for non-negative edge weights; used as the static
  shortest-path baseline.
- **Loop invariant**: when a node `u` is popped (settled) from the
  priority queue, `dist[u]` equals the true shortest-path distance from
  the source. *Proof sketch*: assume not — some settled node `u` has a
  shorter true path `P`. `P` must leave the settled set at some edge
  `(x,y)` with `x` settled, `y` not. Since `dist[x]` is correct (induction)
  and edges are non-negative, `dist[y] <= dist[x] + w(x,y) <= cost(P) <
  dist[u]`, so `y` would have been popped before `u` — contradiction.
- **Complexity**: O((V+E) log V) with a binary heap.

### 2.2 A* Search
- **Choice**: speeds up Dijkstra using a geometric heuristic, useful
  when intersections have real coordinates.
- **Correctness**: holds when the heuristic `h` is *admissible*
  (`h(n) <= true cost to goal`) and *consistent*
  (`h(u) <= w(u,v) + h(v)`). Euclidean distance on a road network
  satisfies both by the triangle inequality, since no road can be
  shorter than the straight-line distance between its endpoints.
- **Complexity**: O((V+E) log V) worst case; typically much less.

### 2.3 BFS / DFS
- Used for unweighted reachability / hop-count queries and graph
  exploration. **Complexity**: O(V+E) each.

### 2.4 Dynamic Routing: Bellman-Ford DP vs. Divide & Conquer re-route
- **Recurrence** (Bellman-Ford):
  `dist[v] = min over edges (u,v) of dist[u] + w(u,v)`, base case
  `dist[source]=0`.
- **Proof by induction on round k**: after k rounds, `dist[v]` is
  correct for every `v` whose true shortest path has at most `k` edges.
  A shortest *simple* path has at most `V-1` edges, so `V-1` rounds
  suffice. Complexity: O(V·E).
- **Divide & Conquer incremental reroute**: restricts recomputation to
  the sub-region reachable from changed edges, trading guaranteed
  correctness under weight *increases* for speed (see the documented
  limitation in `src/dynamic_routing.py`). This is a key trade-off
  discussion point: **D&C reroute is faster but can return stale
  (too-optimistic) distances when congestion worsens; Bellman-Ford DP is
  slower but always correct.**

### 2.5 Vehicle Scheduling (0/1 Knapsack formulation)
- **Greedy** (by value/cost density): O(n log n); optimal for
  *fractional* knapsack, only a heuristic for 0/1 — can be strictly
  sub-optimal (shown empirically in `main.py` output: Greedy found
  value 160 vs. the optimal 170).
- **DP recurrence**: `dp[i][c] = max(dp[i-1][c], dp[i-1][c-cost_i] +
  value_i)`. Exact by induction on `i` (complete take/skip case split).
  Complexity O(n·C).
- **Branch-and-Bound**: same search space as brute force (O(2^n) worst
  case) but prunes using a fractional-knapsack upper bound; reaches the
  same optimum as DP, often much faster in practice than brute force.

### 2.6 TSP (NP-complete)
- TSP's decision version is NP-complete (reduces to/from Hamiltonian
  Cycle); no known polynomial-time exact algorithm is believed to
  exist (unless P = NP).
- **Held-Karp exact DP**: state `dp[(S,j)]` = min cost to visit exactly
  subset `S` ending at `j`. Recurrence: `dp[(S,j)] = min over k in S\{j}
  of dp[(S\{k}, k)] + dist[k][j]`. Exact by induction on `|S|`.
  Complexity O(n² · 2ⁿ) — exponential but far better than the O(n!)
  brute force; practical up to ~15–18 cities.
- **Branch-and-Bound exact**: same O(n!) worst case as brute force, but
  the "cheapest remaining edge" lower bound prunes most branches.
- **Nearest-Neighbor approximation**: O(n²) greedy heuristic; empirical
  approximation ratio measured directly against Held-Karp's optimum in
  `main.py` output (typically within 2–20% of optimal on random
  instances, no worst-case guarantee in general).

## 3. Complexity Summary Table

| Algorithm | Time Complexity | Space | Exact? |
|---|---|---|---|
| Dijkstra | O((V+E) log V) | O(V) | Yes |
| A* | O((V+E) log V) worst case | O(V) | Yes |
| BFS / DFS | O(V+E) | O(V) | Yes (unweighted) |
| Bellman-Ford DP | O(V·E) | O(V) | Yes |
| D&C incremental reroute | O((V'+E') log V') | O(V) | Partial (see limitation) |
| Greedy allocation | O(n log n) | O(n) | No (heuristic) |
| DP 0/1 Knapsack | O(n·C) | O(n·C) | Yes |
| Branch-and-Bound allocation | O(2ⁿ) worst case | O(n) | Yes |
| Nearest-Neighbor TSP | O(n²) | O(n) | No (heuristic) |
| Held-Karp TSP | O(n²·2ⁿ) | O(n·2ⁿ) | Yes |
| Branch-and-Bound TSP | O(n!) worst case | O(n) | Yes |

## 4. Trade-off Discussion (time vs space, exact vs approximate)

- **Exact vs approximate**: Held-Karp/Branch-and-Bound TSP and DP
  knapsack give provably optimal answers but scale poorly (exponential);
  Nearest-Neighbor and Greedy scale well (polynomial) but sacrifice
  optimality — acceptable when near-optimal, fast answers matter more
  than perfection (e.g., real-time dispatch).
- **Time vs space**: Held-Karp trades exponential *space* (2ⁿ subsets)
  for better time than brute force; Branch-and-Bound uses only O(n)
  space but can revisit more of the search tree in the worst case.
- **Correctness vs responsiveness**: the dynamic-routing comparison
  (Section 2.4) is the clearest example — the incremental D&C re-route
  is fast but can go stale under weight increases, while Bellman-Ford DP
  is always correct but costs O(V·E) every time.

## 5. Simulation / Empirical Results

See `results/pathfinding_benchmark.png`, `results/scheduling_benchmark.png`,
and `results/tsp_benchmark.png`, generated by `src/benchmark.py`, and the
raw numbers in `results/full_report.json`. Insert the charts here and
compare the observed curve shapes against the theoretical complexities
in Section 3 (e.g., Held-Karp's time should visibly explode
exponentially past ~n=13–15, while Nearest-Neighbor stays flat).

## 6. Conclusion

(Summarize: which algorithm would you deploy for a real smart-city
system and why, given the measured time/quality trade-offs.)
