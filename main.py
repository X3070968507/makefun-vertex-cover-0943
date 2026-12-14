import os
import sys

sys.setrecursionlimit(10000)
BIT = [1 << i for i in range(64)]


def alpha_branch(mask, adj, memo):
    """Maximum independent set size by branch-and-reduce on a bitmask.

    Leaves (and isolated vertices) can always be taken; disconnected
    remainders split; otherwise branch on a maximum-degree vertex.
    This is the fast path for sparse, irregular graphs.
    """
    got = memo.get(mask)
    if got is not None:
        return got
    total = 0
    m = mask
    while True:
        if not m:
            memo[mask] = total
            return total
        reduced = False
        mm = m
        while mm:
            lsb = mm & -mm
            mm ^= lsb
            if not lsb & m:
                continue
            nb = adj[lsb.bit_length() - 1] & m
            if not nb or not nb & (nb - 1):
                total += 1
                m &= ~(lsb | nb)
                reduced = True
        if reduced:
            continue
        comp = m & -m
        frontier = comp
        while frontier:
            nxt = 0
            f = frontier
            while f:
                b = f & -f
                nxt |= adj[b.bit_length() - 1]
                f ^= b
            frontier = nxt & m & ~comp
            comp |= frontier
        if comp != m:
            ans = total + alpha_branch(comp, adj, memo) + alpha_branch(m ^ comp, adj, memo)
            memo[mask] = ans
            return ans
        break
    best_v = -1
    best_d = -1
    mm = m
    while mm:
        lsb = mm & -mm
        v = lsb.bit_length() - 1
        d = (adj[v] & m).bit_count()
        if d > best_d:
            best_d = d
            best_v = v
        mm ^= lsb
    take = 1 + alpha_branch(m & ~(BIT[best_v] | adj[best_v]), adj, memo)
    drop = alpha_branch(m ^ BIT[best_v], adj, memo)
    ans = total + (take if take >= drop else drop)
    memo[mask] = ans
    return ans


def color_sort(cands, adj):
    """Greedy colouring of the complement graph.

    A colour class is a clique of the original graph, so an independent
    set meets each class at most once: the colour numbers bound how
    much any independent set inside `cands` can still grow.
    Returns candidates sorted by colour, with their colour numbers.
    """
    classes = []
    buckets = []
    for v in cands:
        av = adj[v]
        for i, cm in enumerate(classes):
            if not cm & ~av:
                classes[i] = cm | BIT[v]
                buckets[i].append(v)
                break
        else:
            classes.append(BIT[v])
            buckets.append([v])
    order = []
    colors = []
    for i, bucket in enumerate(buckets):
        order.extend(bucket)
        colors.extend([i + 1] * len(bucket))
    return order, colors


def alpha_mcq(mask, adj):
    """Maximum independent set size by branch and bound with the
    complement-colouring bound (a maximum-clique search on the
    complement graph). Fast on regular and dense graphs."""
    verts = []
    m = mask
    while m:
        b = m & -m
        verts.append(b.bit_length() - 1)
        m ^= b
    # Greedy independent sets seed the incumbent.
    best = 0
    deg = {v: (adj[v] & mask).bit_count() for v in verts}
    for order in (sorted(verts, key=deg.get), sorted(verts, key=lambda v: -deg[v])):
        rem = mask
        cnt = 0
        for v in order:
            if rem & BIT[v]:
                cnt += 1
                rem &= ~(adj[v] | BIT[v])
        if cnt > best:
            best = cnt
    cands, colors = color_sort(sorted(verts, key=lambda v: -deg[v]), adj)
    bit = BIT

    def expand(depth, cands, colors):
        nonlocal best
        for i in range(len(cands) - 1, -1, -1):
            if depth + colors[i] <= best:
                return
            v = cands[i]
            av = adj[v]
            new = [u for u in cands[:i] if not av & bit[u]]
            if new:
                nc, ncol = color_sort(new, adj)
                if depth + 1 + ncol[-1] > best:
                    expand(depth + 1, nc, ncol)
            elif depth + 1 > best:
                best = depth + 1

    expand(0, cands, colors)
    return best


def bipartite_cover(comp, adj):
    """Minimum vertex cover of a bipartite component, or None.

    By Koenig's theorem it equals the size of a maximum matching,
    found here with Kuhn's augmenting-path search.
    """
    color = {}
    start = (comp & -comp).bit_length() - 1
    color[start] = 0
    queue = [start]
    left = []
    for v in queue:
        if color[v] == 0:
            left.append(v)
        nb = adj[v] & comp
        while nb:
            b = nb & -nb
            u = b.bit_length() - 1
            nb ^= b
            c = color.get(u)
            if c is None:
                color[u] = color[v] ^ 1
                queue.append(u)
            elif c == color[v]:
                return None
    match_r = {}

    def augment(v, seen):
        nb = adj[v] & comp
        while nb:
            b = nb & -nb
            u = b.bit_length() - 1
            nb ^= b
            if u in seen:
                continue
            seen.add(u)
            if u not in match_r or augment(match_r[u], seen):
                match_r[u] = v
                return True
        return False

    size = 0
    for v in left:
        if augment(v, set()):
            size += 1
    return size


def solve_graph(n, adj):
    keep = 0
    for v in range(n):
        if adj[v]:
            keep |= BIT[v]
    if not keep:
        return 0
    total = 0
    rest = keep
    while rest:
        comp = rest & -rest
        frontier = comp
        while frontier:
            nxt = 0
            f = frontier
            while f:
                b = f & -f
                nxt |= adj[b.bit_length() - 1]
                f ^= b
            frontier = nxt & rest & ~comp
            comp |= frontier
        rest ^= comp
        cover = bipartite_cover(comp, adj)
        if cover is not None:
            total += cover
            continue
        size = comp.bit_count()
        edges2 = 0
        min_deg = size
        max_deg = 0
        mm = comp
        while mm:
            b = mm & -mm
            d = (adj[b.bit_length() - 1] & comp).bit_count()
            edges2 += d
            if d < min_deg:
                min_deg = d
            if d > max_deg:
                max_deg = d
            mm ^= b
        # Sparse and irregular: reductions win. Regular or denser: the
        # colouring bound wins.
        if edges2 < 16 * size and max_deg - min_deg >= 3:
            total += size - alpha_branch(comp, adj, {})
        else:
            total += size - alpha_mcq(comp, adj)
    return total


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    src = None
    for name in os.listdir(in_dir):
        if name.endswith(".in"):
            src = name
            break
    with open(os.path.join(in_dir, src), "rb") as fh:
        nums = list(map(int, fh.read().split()))
    if not nums:
        return
    pos = 1
    out = []
    for _ in range(nums[0]):
        n = nums[pos]
        m = nums[pos + 1]
        pos += 2
        adj = [0] * n
        for _ in range(m):
            u = nums[pos]
            v = nums[pos + 1]
            pos += 2
            adj[u] |= BIT[v]
            adj[v] |= BIT[u]
        out.append(str(solve_graph(n, adj)))
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, src[:-3] + ".out"), "w") as fh:
        fh.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
