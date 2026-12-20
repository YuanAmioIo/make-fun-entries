#!/usr/bin/env python3
"""Futoshiki Blitz: Fastest Inequality Grid Solver (make.fun bounty).

Spec: input line 1 = T (1..32). Each puzzle: 'N K' (4<=N<=8), then N lines
of N ints (0=empty, 1..N given), then K lines 'r1 c1 r2 c2' (0-indexed)
meaning grid[r1][c1] < grid[r2][c2]. Rows/cols contain 1..N once.
Unique solution guaranteed. Output N lines of space-separated ints per
puzzle, no separator between puzzles.

I/O: brief mentions /input/<id>.in -> /output/<id>.out; public sample uses
stdin/stdout. Both supported, plus explicit argv paths:
  python3 main.py < in.txt | ...     python3 main.py in.txt out.txt
  python3 main.py                    (batch /input/*.in -> /output/*.out)

Algorithm: bitmask domains; inequality-chain bounds (longest path in the
constraint DAG) seed each domain; worklist propagation (singleton peer
elimination + inequality arc pruning + hidden singles); MRV branching.
Standard library only.
"""
import os
import sys

sys.setrecursionlimit(10000)


_STRUCT_CACHE = {}


def _board_structures(n):
    cached = _STRUCT_CACHE.get(n)
    if cached is not None:
        return cached
    peers = []
    for i in range(n * n):
        r, c = divmod(i, n)
        ps = [r * n + j for j in range(n) if j != c]
        ps += [j * n + c for j in range(n) if j != r]
        peers.append(ps)
    units = [[r * n + j for j in range(n)] for r in range(n)]
    units += [[j * n + c for j in range(n)] for c in range(n)]
    _STRUCT_CACHE[n] = (peers, units)
    return peers, units


def solve_one(n, givens, ineqs):
    """givens: list of n*n ints (0=empty). ineqs: list of (a, b) cell idx, a<b.
    Returns list of n*n ints (the solution)."""
    cells = n * n
    full = (1 << n) - 1

    peers, units = _board_structures(n)

    # inequality adjacency: less[i] = cells that must be > i; greater[i] = < i
    less = [[] for _ in range(cells)]
    greater = [[] for _ in range(cells)]
    for a, b in ineqs:
        less[a].append(b)
        greater[b].append(a)

    # Bounds from longest chains: lb[i] = 1 + longest chain ending at i,
    # ub[i] = n - longest chain starting at i. DAG (solvable => acyclic);
    # iterate to fixpoint, bounded by n passes.
    lb = [1] * cells
    ub = [n] * cells
    for _ in range(n):
        changed = False
        for a, b in ineqs:
            if lb[b] < lb[a] + 1:
                lb[b] = lb[a] + 1
                changed = True
            if ub[a] > ub[b] - 1:
                ub[a] = ub[b] - 1
                changed = True
        if not changed:
            break

    dom = [0] * cells
    for i in range(cells):
        g = givens[i]
        if g:
            dom[i] = 1 << (g - 1)
        else:
            m = 0
            for v in range(lb[i], ub[i] + 1):
                m |= 1 << (v - 1)
            dom[i] = m & full

    # masks for inequality pruning: bits < v, bits > v
    lt_mask = [0] + [(1 << (v - 1)) - 1 for v in range(1, n + 2)]  # values < v
    gt_mask = [full ^ ((1 << v) - 1) for v in range(n + 2)]      # values > v

    def propagate(dom, queue):
        """Mutate dom in place. queue: list of cells whose domain shrank.
        Return False on contradiction."""
        in_q = [False] * cells
        for i in queue:
            in_q[i] = True
        head = [0]  # queue consumed via head index; shrink() appends

        def shrink(i, new):
            if new == dom[i]:
                return True
            if new == 0:
                return False
            dom[i] = new
            if not in_q[i]:
                queue.append(i)
                in_q[i] = True
            return True

        while True:
            while head[0] < len(queue):
                i = queue[head[0]]
                head[0] += 1
                in_q[i] = False
                d = dom[i]
                if d & (d - 1) == 0:  # singleton: eliminate from peers
                    for p in peers[i]:
                        if dom[p] & d:
                            if not shrink(p, dom[p] & ~d):
                                return False
                # i < b  =>  b > min(i);  a < i  =>  a < max(i)
                lo = (d & -d).bit_length()          # min value in domain
                hi = d.bit_length()                 # max value in domain
                for b in less[i]:
                    if not shrink(b, dom[b] & gt_mask[lo]):
                        return False
                for a in greater[i]:
                    if not shrink(a, dom[a] & lt_mask[hi]):
                        return False
            # Hidden singles: value with exactly one home in a unit.
            progressed = False
            for unit in units:
                seen_once = 0
                seen_twice = 0
                for i in unit:
                    d = dom[i]
                    seen_twice |= seen_once & d
                    seen_once |= d
                singles = seen_once & ~seen_twice
                if seen_once != full:
                    return False  # some value has no home
                while singles:
                    bit = singles & -singles
                    singles ^= bit
                    for i in unit:
                        if dom[i] & bit:
                            if dom[i] != bit:
                                if not shrink(i, bit):
                                    return False
                                progressed = True
                            break
            if not progressed:
                return True

    def search(dom):
        # MRV: smallest domain > 1
        best = -1
        best_size = n + 1
        for i in range(cells):
            s = dom[i].bit_count()
            if 1 < s < best_size:
                best_size = s
                best = i
                if s == 2:
                    break
        if best == -1:
            return dom  # all singletons, propagation ensured consistency
        d = dom[best]
        while d:
            bit = d & -d
            d ^= bit
            nd = dom[:]
            nd[best] = bit
            if propagate(nd, [best]):
                res = search(nd)
                if res is not None:
                    return res
        return None

    if not propagate(dom, list(range(cells))):
        return None
    sol = search(dom)
    if sol is None:
        return None
    return [d.bit_length() for d in sol]  # singleton bit -> value


def solve_text(text):
    nums = list(map(int, text.split()))
    if not nums:
        return ''
    it = iter(nums)
    t = next(it)
    out_lines = []
    for _ in range(t):
        n = next(it)
        k = next(it)
        givens = [next(it) for _ in range(n * n)]
        ineqs = []
        for _ in range(k):
            r1, c1, r2, c2 = next(it), next(it), next(it), next(it)
            ineqs.append((r1 * n + c1, r2 * n + c2))
        sol = solve_one(n, givens, ineqs)
        if sol is None:
            # Spec guarantees a unique solution; emit givens rather than crash.
            sol = givens
        for r in range(n):
            out_lines.append(' '.join(map(str, sol[r * n:(r + 1) * n])))
    return '\n'.join(out_lines) + ('\n' if out_lines else '')


def main():
    argv = sys.argv[1:]
    if argv:
        with open(argv[0], 'r') as f:
            res = solve_text(f.read())
        if len(argv) > 1:
            with open(argv[1], 'w') as f:
                f.write(res)
        else:
            sys.stdout.write(res)
        return
    stdin_is_data = False
    try:
        import stat
        stdin_is_data = not stat.S_ISCHR(os.fstat(0).st_mode)
    except OSError:
        pass
    if stdin_is_data:
        sys.stdout.write(solve_text(sys.stdin.read()))
    elif os.path.isdir('/input'):
        os.makedirs('/output', exist_ok=True)
        for name in sorted(os.listdir('/input')):
            if name.endswith('.in'):
                with open('/input/' + name) as f:
                    res = solve_text(f.read())
                with open('/output/' + name[:-3] + '.out', 'w') as f:
                    f.write(res)
    else:
        sys.stdout.write(solve_text(sys.stdin.read()))


if __name__ == '__main__':
    main()
