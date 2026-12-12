"""Target the two structural cases in results.md without enumerating all graphs."""
from functools import lru_cache
from itertools import combinations


def edges(n):
    return set(combinations(range(n), 2))


def neighbors(n, pairs):
    adj = [0] * n
    for u, v in pairs:
        adj[u] |= 1 << v
        adj[v] |= 1 << u
    return adj


def connected(adj):
    seen = 1
    while True:
        old = seen
        for i, a in enumerate(adj):
            if seen >> i & 1:
                seen |= a
        if seen == old:
            return seen == (1 << len(adj)) - 1


def gamma(adj):
    # Cover the most constrained uncovered vertex. Every solution must choose
    # a neighbor of this vertex. Chosen vertices have no uncovered neighbors.
    order = sorted(range(len(adj)), key=lambda i: adj[i].bit_count())

    @lru_cache(None)
    def cost(left):
        if not left:
            return 0
        u = next(i for i in order if left >> i & 1)
        return 1 + min(cost(left & ~a) for a in adj if a >> u & 1)

    return cost((1 << len(adj))-1)


def measure(n, pairs):
    adj = neighbors(n, pairs)
    missing = edges(n) - pairs
    comp = neighbors(n, missing)
    q = max((comp[u] | comp[v]).bit_count() for u, v in missing)
    return q, gamma(adj)


def coronas():
    bases = added = 0
    for m in (2, 3, 4):
        choices = sorted(edges(m))
        for mask in range(1 << len(choices)):
            graph = {e for i, e in enumerate(choices) if mask >> i & 1}
            if not connected(neighbors(m, graph)):
                continue
            bases += 1
            graph.update((i, i+m) for i in range(2*m))
            n = 3*m
            if measure(n, graph) != (n, 2*m):
                raise ValueError(("corona", m, mask))
            for u, v in sorted(edges(n)-graph):
                added += 1
                q, t = measure(n, graph | {(u, v)})
                # The classical 2n/3 equality persists for a core edge
                # or for closing the six-vertex path into a cycle.
                keep = v < m or (m == 2 and u >= 2*m)
                if t > 2*m or (t == 2*m) != keep or t > (2*q+2)//3:
                    raise ValueError((m, mask, u, v, q, t))
    if bases != 43:
        raise ValueError(bases)
    print("connected_labeled_bases", bases, "single_edge_augmentations", added)


def blocked():
    # H: x=0, Y=1..d, S=d+1..2d. Each y misses its partner in S.
    count = 0
    for d in range(2, 9):
        n = 2*d+1
        y = range(1, d+1)
        s = range(d+1, n)
        for size in range(d//2 + 1):
            comp = {(0, i) for i in y} | {(i, j) for i in y for j in s if j != i+d}
            comp.update((i, i+1) for i in range(d+1, d+1+2*size, 2))
            graph = edges(n) - comp
            adj = neighbors(n, graph)
            q, t = measure(n, graph)
            covers = all(a & sum(1 << i for i in s) for a in adj)
            exceptional = d == 2 and size == 1
            if (q != 2*d or covers == exceptional or t > d+int(exceptional)
                    or (exceptional and t != 3)):
                raise ValueError(("blocked", d, size, q, t))
            count += 1
    print("blocked_families", count)


if __name__ == "__main__":
    coronas()
    blocked()
