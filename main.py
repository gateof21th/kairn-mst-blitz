"""Exact minimum-spanning-tree total for one undirected weighted graph.

Input (the only file in /input during grading, or a path given on the
command line, or standard input locally): a first line ``n m`` followed by
``m`` lines ``u v w`` with 0-based endpoints and ``0 <= w < 2**62``.
Output: the exact MST total weight as one decimal line, or ``-1`` when the
graph is disconnected.  Loops and repeated edges are allowed; a single
vertex answers 0.  Totals may exceed 2**63 and are kept as exact Python
integers throughout.

Two exact algorithms share one fast parse, chosen by graph shape:

* Kruskal (the general path): edge indices are sorted by weight with the
  built-in sort keyed on the weight list, so equal weights never pay for
  tuple tie-breaking, then a union-find with path halving and union by
  size scans edges only until the tree is complete.
* Dense Prim (small ``n``, ``m`` a large fraction of ``n**2``): a
  cheapest-edge matrix is built in one pass and each Prim step relaxes
  with C-level ``map(min, ...)`` over the still-unreached vertices, which
  beats sorting a near-complete graph whose last vertex may only join
  through its heaviest edges.

Parsing dominates at these sizes (up to 50,000 vertices / 100,000 edges),
so large inputs are turned into a JSON array of integers by a C-level
byte translation and decoded by the standard library's C JSON scanner;
small inputs, and anything that is not in the plain decimal format the
brief guarantees, fall back to ``map(int, data.split())``.
"""

import os
import sys

# Space and newline both become commas, turning "n m\nu v w\n..." into the
# body of a JSON array "[n,m,u,v,w,...]".
_TRANS = bytes.maketrans(b" \n", b",,")
# Below this size the json import costs more than the parse saves.
_JSON_MIN_BYTES = 700_000


def _parse(data):
    """Return every integer in *data* as a flat list of exact ints."""
    if len(data) > _JSON_MIN_BYTES:
        try:
            from json import loads

            body = data.translate(_TRANS)
            if body.endswith(b","):
                body = body[:-1]
            return loads(b"[" + body + b"]")
        except Exception:
            pass  # not the brief's plain format; use the general parse
    return list(map(int, data.split()))


def _kruskal(n, us, vs, ws):
    """MST total by Kruskal, or -1 when disconnected."""
    order = list(range(len(ws)))
    order.sort(key=ws.__getitem__)
    parent = list(range(n))
    size = [1] * n
    total = 0
    taken = 0
    need = n - 1
    for i in order:
        u = us[i]
        v = vs[i]
        ru = parent[u]
        if ru != u:
            while parent[ru] != ru:
                parent[ru] = parent[parent[ru]]
                ru = parent[ru]
            parent[u] = ru
        rv = parent[v]
        if rv != v:
            while parent[rv] != rv:
                parent[rv] = parent[parent[rv]]
                rv = parent[rv]
            parent[v] = rv
        if ru != rv:
            if size[ru] < size[rv]:
                ru, rv = rv, ru
            parent[rv] = ru
            size[ru] += size[rv]
            total += ws[i]
            taken += 1
            if taken == need:
                break
    return total if taken == need else -1


def _prim_dense(n, us, vs, ws):
    """MST total by matrix Prim for near-complete graphs, or -1."""
    inf = 1 << 62  # strictly above every legal weight
    mat = [[inf] * n for _ in range(n)]
    for u, v, w in zip(us, vs, ws):
        row = mat[u]
        if w < row[v]:
            row[v] = w
            mat[v][u] = w
    alive = list(range(1, n))
    dist = mat[0][1:]
    total = 0
    while alive:
        d = min(dist)
        if d >= inf:
            return -1
        idx = dist.index(d)
        u = alive.pop(idx)
        dist.pop(idx)
        total += d
        if alive:
            row = mat[u]
            dist = list(map(min, dist, map(row.__getitem__, alive)))
    return total


def solve(data):
    """Answer for one graph given as raw input bytes."""
    nums = _parse(data)
    n = nums[0]
    if n <= 1:
        return 0
    m = nums[1]
    if m < n - 1:
        return -1
    us = nums[2::3]
    vs = nums[3::3]
    ws = nums[4::3]
    if n < 600 and m > n * n // 3:
        return _prim_dense(n, us, vs, ws)
    return _kruskal(n, us, vs, ws)


def main():
    argv = sys.argv
    if len(argv) > 1:
        with open(argv[1], "rb") as fh:
            answer = solve(fh.read())
        if len(argv) > 2:
            with open(argv[2], "w") as fh:
                fh.write(f"{answer}\n")
        else:
            sys.stdout.write(f"{answer}\n")
    else:
        # Grading mounts exactly one case file in /input; an absent or
        # empty /input means local use, so fall through to stdin.
        names = os.listdir("/input") if os.path.isdir("/input") else []
        if names:
            name = names[0]
            with open("/input/" + name, "rb") as fh:
                answer = solve(fh.read())
            stem = name[:-3] if name.endswith(".in") else name
            try:
                out = open("/output/" + stem + ".out", "w")
            except FileNotFoundError:
                os.makedirs("/output", exist_ok=True)
                out = open("/output/" + stem + ".out", "w")
            with out:
                out.write(f"{answer}\n")
        else:
            answer = solve(sys.stdin.buffer.read())
            sys.stdout.write(f"{answer}\n")


if __name__ == "__main__":
    main()
