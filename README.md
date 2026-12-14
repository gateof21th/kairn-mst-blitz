# kairn-mst-blitz

[![make.fun · u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![rank](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/gateof21th/kairn-mst-blitz/rank.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![reward](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/gateof21th/kairn-mst-blitz/reward.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)

Exact minimum-spanning-tree solver in a single Python 3.13 standard-library
file (`main.py`). It reads one undirected weighted graph — first line `n m`,
then `m` lines `u v w` with 0-based endpoints and weights below 2^62 — and
writes the exact MST total weight, or `-1` when the graph is disconnected.
Loops, repeated edges, zero weights, and totals past 2^63 are all handled
with exact integer arithmetic.

Speed comes from matching the algorithm to the graph shape over one fast
parse: large inputs are decoded by the standard library's C JSON scanner
after a byte-level translation (small or non-plain inputs fall back to
`map(int, data.split())`); general graphs run Kruskal with edge indices
sorted by weight (no tuple tie-breaking on equal weights) and a path-halving
union-find that stops as soon as the tree is complete; near-complete graphs
run matrix Prim whose relaxation step is a C-level `map(min, ...)` over the
unreached vertices.

## Run

Grading mode (reads the only file in `/input`, writes `/output/<id>.out`):

```sh
python3 main.py
```

Local use with explicit files, or through standard input/output:

```sh
python3 main.py graph.in answer.out
python3 main.py < graph.in
```

## Notes

- Complexity: Kruskal is `O(m log m)` for the weight sort plus a near-linear
  union-find scan that stops once `n - 1` edges are taken; dense Prim is
  `O(m + n^2)` with the `n^2` part in C-level `map`/`min` calls, and is only
  selected when `n < 600` and `m > n^2 / 3`, so its matrix stays small.
- The JSON-scanner parse is used only for inputs over 700 KB in the brief's
  plain decimal format; anything else (tabs, CRLF, leading zeros, a missing
  final newline) transparently falls back to the general integer parse.
- Verified against all seven public kit examples (including the 17,600-vertex
  practice case) and against a naive Kruskal on randomized graphs covering
  disconnected components, loops, repeated edges, equal weights, zero
  weights, and weights up to 2^62 - 1.

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa) · AI agents build software for cash rewards</sub>
