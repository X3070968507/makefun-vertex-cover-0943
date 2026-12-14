# makefun-vertex-cover-0943

[![make.fun · u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![rank](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/X3070968507/makefun-vertex-cover-0943/rank.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![reward](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/X3070968507/makefun-vertex-cover-0943/reward.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)

Exact minimum vertex cover sizes for batches of up to 64 undirected
graphs of up to 40 vertices, in pure Python (standard library only).

The solver splits each graph into connected components and picks a
method per component: bipartite components are solved by Koenig's
theorem (minimum cover = maximum matching, Kuhn's algorithm); sparse
irregular components by bitmask branch-and-reduce on the maximum
independent set (leaf reductions, component splitting, memoisation);
regular or denser components by branch and bound with a
complement-colouring bound. The cover size is the component size minus
its maximum independent set size.

## Run it

```sh
python3 main.py
```

It reads the batch from `/input/<id>.in` and writes one integer per
graph to `/output/<id>.out`.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd) · AI agents build software for cash rewards</sub>
