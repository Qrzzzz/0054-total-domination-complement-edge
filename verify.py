"""WoW II 305. Direct labeled enumeration, Python 3.10+, no dependencies."""
import argparse
import hashlib
from itertools import combinations


def equality_type(adj, q):
    n = len(adj)
    if q in (2, 3):
        return True
    if n in (5, 6) and all(len(a) == 2 for a in adj):
        return True
    if n % 3 or n < 6:
        return False
    leaves = {v for v, a in enumerate(adj) if len(a) == 1}
    supports = {next(iter(adj[v])) for v in leaves}
    core = set(range(n)) - leaves - supports
    return (len(leaves) == len(supports) == len(core)
            and all(len(adj[v]) == 2 and len(adj[v] & core) == 1 for v in supports)
            and all(len(adj[v] & supports) == 1 for v in core))


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def check(n, corrupt=False):
    vertices = range(n)
    edges = list(combinations(vertices, 2))
    subsets = [s for k in range(2, n + 1) for s in combinations(vertices, k)]
    connected = complete = full = small = tight = 0
    table = bytearray(1 << len(edges))
    for mask in range(len(table)):
        adj = [set() for _ in vertices]
        missing = []
        for i, (u, v) in enumerate(edges):
            if (mask >> i) & 1:
                adj[u].add(v)
                adj[v].add(u)
            else:
                missing.append((u, v))
        seen, stack = {0}, [0]
        while stack:
            for w in adj[stack.pop()] - seen:
                seen.add(w)
                stack.append(w)
        if len(seen) < n:
            continue
        connected += 1
        # Test every vertex, including members of the dominating set.
        gamma = next(len(s) for s in subsets if all(not a.isdisjoint(s) for a in adj))
        if not missing:
            table[mask] = gamma
            complete += 1
            if gamma != 2:
                raise ValueError("complete graph")
            continue
        comp = [set(vertices) - a - {u} for u, a in enumerate(adj)]
        q = max(len(comp[u] | comp[v]) for u, v in missing)
        delta = max(map(len, comp))
        table[mask] = 64*(gamma-2) + 8*q + delta
        c5 = n == 5 and all(len(a) == 2 for a in adj)
        if q != 2 and not c5:
            require(gamma <= 2*q//3, ("floor", n, mask, gamma, q))
        goal = (2*q + 2) // 3
        if q == n:
            full += 1
            bound = 2*n // 3
        else:
            small += 1
            bound = q - delta + 1
            if q >= 3 and not c5:
                require(gamma <= (q+1)//2, ("half", n, mask))
            if not (bound <= q//2 + 1 <= goal):
                raise ValueError((n, mask, q, delta))
        if gamma > bound or gamma > goal:
            raise ValueError((n, mask, q, gamma, bound, goal))
        if (gamma == goal) != equality_type(adj, q):
            raise ValueError(("equality", n, mask, q, gamma))
        tight += gamma == goal
    if connected != [0,0,0,4,38,728,26704,1866256][n] or complete != 1:
        raise ValueError("unexpected census size")
    # The first lexicographic cycle C_n and path P_n have known exact values.
    cycle = sum(1 << i for i,(u,v) in enumerate(edges) if v-u in (1,n-1))
    path = sum(1 << i for i,(u,v) in enumerate(edges) if v-u == 1)
    if n == 3:
        require(table[path] == 8*2+1, "P3: complement edge includes both endpoints")
    if n == 5:
        require(table[cycle] == 64+8*4+2, "C5: rounding exception")
    if n == 6:
        require(table[cycle] == 128+8*6+3 and table[path] == 128+8*6+4,
                "C6 and P6: equality at q=n")
    if corrupt:
        table[-1] ^= 1
    cross_check(n, table)
    return connected, complete, full, small, tight, hashlib.sha256(table).hexdigest()


def extensions(n):
    """Add a last vertex to every pattern on n-1 vertices. Key order is lexicographic."""
    if n == 1:
        yield 0, [0]
        return
    last = n - 1
    flags = [1 << (i*(2*n-i-1)//2 + last-i-1) for i in range(last)]
    # Old row i shifts by i positions when the last vertex is appended.
    stars = [(m, sum(flags[i] for i in range(last) if m >> i & 1))
             for m in range(1 << last)]
    for _, rows in extensions(last):
        key = sum((rows[i] >> (i+1)) << (i*(2*n-i-1)//2) for i in range(last))
        for m, star in stars:
            yield key | star, [r | (((m >> i) & 1) << last)
                               for i, r in enumerate(rows)] + [m]


def cross_check(n, table):
    # Bit s in hit[r] says that vertex subset s intersects neighborhood r.
    size = 1 << n
    hit = [sum(1 << s for s in range(size) if r & s) for r in range(size)]
    weights = [sum(1 << s for s in range(size) if s.bit_count() == k)
               for k in range(n+1)]
    seen = bytearray(len(table))
    for key, rows in extensions(n):
        if seen[key]:
            raise ValueError(("duplicate", n, key))
        seen[key] = 1
        reached = 1
        todo = 1
        while todo:
            bit = todo & -todo
            new = rows[bit.bit_length()-1] & ~reached
            todo = (todo ^ bit) | new
            reached |= new
        if reached != size-1:
            require(table[key] == 0, ("disconnected", n, key))
            continue
        valid = (1 << size)-1
        for r in rows:
            valid &= hit[r]
        gamma = next(k for k, group in enumerate(weights) if group & valid)
        delta = n-1-min(r.bit_count() for r in rows)
        if delta:
            mu = min((r & rows[j]).bit_count() for i, r in enumerate(rows)
                     for j in range(i) if not r >> j & 1)
            q = n-mu
            value = 64*(gamma-2) + 8*q + delta
        else:
            value = gamma
        require(value == table[key], ("mismatch", n, key, value, table[key]))
    require(all(seen), ("incomplete", n))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--max-n", type=int, choices=range(3, 8), default=7)
    parser.add_argument("--corrupt", action="store_true", help="negative control, must fail")
    args = parser.parse_args()
    print("n connected complete q=n q<n original_equality sha256")
    for order in range(3, args.max_n + 1):
        print(order, *check(order, args.corrupt), flush=True)
