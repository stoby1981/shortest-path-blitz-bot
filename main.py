"""Shortest-path solver for make.fun's "Shortest Path Blitz" bounty.

Reads one case from /input/<id>.in, writes one answer per query to
/output/<id>.out. Standard input/output are not used.

Task: for each query (s, t), the least total weight of a directed path
from s to t, or -1 when t is unreachable. Exact integers (answers can
exceed 2**53), weights 0..10**12, parallel edges and 0-weight cycles
allowed, s may equal t (answer 0).

Method
------
Queries are grouped by source; one shortest-path run per distinct
source, stopping as soon as every target asked from that source is
settled. Repeated query pairs are answered from the same run.

Two search engines, picked per case by the largest edge weight:

* Binary-heap Dijkstra (heapq) for general weights. Distances live in
  one array shared by all sources; a "touched" list resets only the
  nodes a run actually reached, so a run over many sources never pays
  O(N) per source to clear distances.
* Dial's bucket queue when every weight is at most 1000. Edge weights
  are small non-negative integers, so all distances sitting in the
  queue lie within a window of max-weight size and a circular array of
  max-weight + 1 buckets replaces the heap: each relaxation is a list
  append, each pop a list pop, and the bucket pointer only moves
  forward. This is much faster on the many-ties shapes (weights 0/1/2
  plus short cuts), and still beats the heap on weights up to 1000.

Both engines are exact: no floats anywhere, no infinity smaller than
any real answer (unreached is a sentinel above every reachable
distance), 0-weight edges and self-loops handled, parallel edges all
kept (the heap/Dial simply relaxes each of them).

Input is parsed in one C-speed pass (bytes split + map(int, ...)).
Output is one decimal integer per query, in input order.
"""

import os
from heapq import heappush, heappop

DIAL_MAX = 1000


def solve():
    in_dir = '/input'
    out_dir = '/output'
    name = os.listdir(in_dir)[0]
    cid = name[:-3] if name.endswith('.in') else name
    with open(os.path.join(in_dir, name), 'rb') as f:
        nums = list(map(int, f.read().split()))
    n = nums[0]
    m = nums[1]
    q = nums[2]

    if m == 0:
        # No edges at all: only s == t is reachable, at distance 0.
        ans = [-1] * q
        i = 3
        for k in range(q):
            if nums[i] == nums[i + 1]:
                ans[k] = 0
            i += 2
        out = '\n'.join(map(str, ans)) + '\n'
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, cid + '.out'), 'w') as f:
            f.write(out)
        return

    # Adjacency as lists of (neighbour, weight). Parallel edges are all
    # kept; the search relaxes each and the lightest wins naturally.
    adj = [[] for _ in range(n)]
    i = 3
    maxw = 0
    for _ in range(m):
        u = nums[i]
        v = nums[i + 1]
        w = nums[i + 2]
        if w > maxw:
            maxw = w
        adj[u].append((v, w))
        i += 3

    # Group queries by source, then by target (repeated pairs share one run).
    by_src = {}
    for k in range(q):
        s = nums[i]
        t = nums[i + 1]
        i += 2
        d = by_src.get(s)
        if d is None:
            by_src[s] = {t: [k]}
        else:
            lst = d.get(t)
            if lst is None:
                d[t] = [k]
            else:
                lst.append(k)

    ans = [-1] * q
    INF = 1 << 62
    dist = [INF] * n

    def dijkstra_heap(s, tmap):
        targets = set(tmap)
        if s in targets:
            for k in tmap[s]:
                ans[k] = 0
            targets.discard(s)
            if not targets:
                return
        dist[s] = 0
        touched = [s]
        heap = [(0, s)]
        remaining = len(targets)
        while heap and remaining:
            du, u = heappop(heap)
            if du != dist[u]:
                continue
            if u in targets:
                for k in tmap[u]:
                    ans[k] = du
                remaining -= 1
                if not remaining:
                    break
            for v, w in adj[u]:
                nd = du + w
                if nd < dist[v]:
                    if dist[v] == INF:
                        touched.append(v)
                    dist[v] = nd
                    heappush(heap, (nd, v))
        for v in touched:
            dist[v] = INF

    def dijkstra_dial(s, tmap, nb):
        # Circular buckets of size nb = maxw + 1. Every distance in the
        # queue lies within [curd, curd + maxw], so nd % nb is injective
        # on that window and the bucket pointer only moves forward.
        targets = set(tmap)
        if s in targets:
            for k in tmap[s]:
                ans[k] = 0
            targets.discard(s)
            if not targets:
                return
        buckets = [[] for _ in range(nb)]
        dist[s] = 0
        touched = [s]
        buckets[0].append(s)
        curd = 0
        remaining = len(targets)
        pending = 1
        while remaining and pending:
            b = buckets[curd % nb]
            while not b:
                curd += 1
                b = buckets[curd % nb]
            u = b.pop()
            pending -= 1
            if dist[u] != curd:
                continue
            if u in targets:
                for k in tmap[u]:
                    ans[k] = curd
                remaining -= 1
                if not remaining:
                    break
            for v, w in adj[u]:
                nd = curd + w
                if nd < dist[v]:
                    if dist[v] == INF:
                        touched.append(v)
                    dist[v] = nd
                    buckets[nd % nb].append(v)
                    pending += 1
        for v in touched:
            dist[v] = INF

    if maxw <= DIAL_MAX:
        nb = maxw + 1
        for s, tmap in by_src.items():
            dijkstra_dial(s, tmap, nb)
    else:
        for s, tmap in by_src.items():
            dijkstra_heap(s, tmap)

    out = '\n'.join(map(str, ans)) + '\n'
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, cid + '.out'), 'w') as f:
        f.write(out)


if __name__ == '__main__':
    solve()
