"""Exhaustive four-vertex directed Hamiltonian-path baseline. Stdlib only."""
from itertools import permutations
from math import factorial
import json

def traveler(n, edges):
    expansions = 0
    def walk(path, remaining):
        nonlocal expansions
        expansions += 1
        if not remaining:
            return path
        for v in sorted(remaining):
            if not path or (path[-1], v) in edges:
                result = walk(path + (v,), remaining - {v})
                if result is not None:
                    return result
        return None
    path = walk((), set(range(n)))
    return path, expansions

def witness(n, edges, path):
    return (len(path) == n and set(path) == set(range(n))
            and all(e in edges for e in zip(path, path[1:])))

def benchmark(n=4):
    if not 2 <= n <= 4:
        raise ValueError("exhaustive run supports 2–4 vertices")
    arcs = [(u, v) for u in range(n) for v in range(n) if u != v]
    paths = list(permutations(range(n)))
    arc_bit = {edge: 1 << i for i, edge in enumerate(arcs)}
    masks = [sum(arc_bit[e] for e in zip(path, path[1:])) for path in paths]
    graphs = 1 << len(arcs)
    yes = expansions = valid_checks = 0
    for mask in range(graphs):
        edges = {arc for arc in arcs if mask & arc_bit[arc]}
        got, count = traveler(n, edges)
        oracle = [mask & required == required for required in masks]
        checked = [witness(n, edges, path) for path in paths]
        assert checked == oracle, (mask, "checker disagreement")
        assert (got is not None) == any(oracle), (mask, "search disagreement")
        if got is not None:
            assert witness(n, edges, got), (mask, "invalid returned path")
            yes += 1
        expansions += count
        valid_checks += sum(checked)
    full = set(arcs)
    good = tuple(range(n))
    controls = [
        (full, (0,) * n),
        (full, good[:-1]),
        (full, good[:-1] + (n,)),
        (full - {(0, 1)}, good),
    ]
    assert all(not witness(n, edges, path) for edges, path in controls)
    assert witness(n, full, good)
    return dict(vertices=n, graphs=graphs, yes=yes, no=graphs - yes,
                candidate_checks=graphs * factorial(n), accepted_candidates=valid_checks,
                search_expansions=expansions, invalid_controls_rejected=len(controls))

if __name__ == "__main__":
    print(json.dumps(benchmark(), indent=2, sort_keys=True))
