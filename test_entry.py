import itertools
import random

from main import solve_graph


def brute(n, edges):
    best = n
    for s in range(1 << n):
        if all((s >> u & 1) or (s >> v & 1) for u, v in edges):
            best = min(best, bin(s).count("1"))
    return best


def check(n, edges, expected):
    adj = [0] * n
    for u, v in edges:
        adj[u] |= 1 << v
        adj[v] |= 1 << u
    got = solve_graph(n, adj)
    assert got == expected, (n, edges, got, expected)


def main():
    check(1, [], 0)
    check(40, [], 0)
    check(2, [(0, 1)], 1)
    check(5, [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0)], 3)
    check(4, list(itertools.combinations(range(4), 2)), 3)
    check(4, [(0, 1), (1, 2), (2, 3)], 2)
    check(40, list(itertools.combinations(range(40), 2)), 39)
    check(40, [(0, i) for i in range(1, 40)], 1)
    rng = random.Random(20261214)
    for _ in range(300):
        n = rng.randint(1, 14)
        p = rng.choice([0.1, 0.3, 0.5, 0.8])
        edges = [(u, v) for u, v in itertools.combinations(range(n), 2)
                 if rng.random() < p]
        check(n, edges, brute(n, edges))
    print("all tests passed")


if __name__ == "__main__":
    main()
