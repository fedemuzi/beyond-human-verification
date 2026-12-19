#!/usr/bin/env python3
"""
Step 4 (S — Adversarial Solidity):
  (a) Deterministic AST mutation testing (up to 8 mutants/function, 5s timeout/mutant, isolated subprocess)
  (b) Contract-aware Hypothesis property-based fuzzing (50 examples/function, derandomized)
Saves raw results to /workspace/piloto_more_itertools/stage_S.json.
"""
import ast
import copy
import itertools
import json
import random
import subprocess
import sys
import time
from pathlib import Path

from hypothesis import given, settings, strategies as st, HealthCheck

import more_itertools as mi

SEED = 20261219
MAX_MUTANTS_PER_FUNC = 8
MUTANT_TIMEOUT_SEC = 5.0
FUZZ_EXAMPLES = 50

OUT = Path(__file__).resolve().parent  # portable: this directory
REPO = OUT / "repo"  # pinned clone, see README
VENV_PY = sys.executable  # interpreter running this script

# --- AST Mutation Engine ---

CMP_SWAPS = {
    ast.Lt: ast.LtE,
    ast.LtE: ast.Lt,
    ast.Gt: ast.GtE,
    ast.GtE: ast.Gt,
    ast.Eq: ast.NotEq,
    ast.NotEq: ast.Eq,
    ast.Is: ast.IsNot,
    ast.IsNot: ast.Is,
    ast.In: ast.NotIn,
    ast.NotIn: ast.In,
}

BINOP_SWAPS = {
    ast.Add: ast.Sub,
    ast.Sub: ast.Add,
    ast.Mult: ast.FloorDiv,
    ast.FloorDiv: ast.Mult,
    ast.Mod: ast.Mult,
}

BOOLOP_SWAPS = {
    ast.And: ast.Or,
    ast.Or: ast.And,
}


def find_mutation_sites(func_node: ast.FunctionDef):
    """Return list of (path_id, desc, mutator_fn) for a FunctionDef, skipping docstring."""
    sites = []
    docstring_node = None
    if (
        func_node.body
        and isinstance(func_node.body[0], ast.Expr)
        and isinstance(func_node.body[0].value, ast.Constant)
        and isinstance(func_node.body[0].value.value, str)
    ):
        docstring_node = func_node.body[0].value

    # Walk with stable index numbering
    nodes = list(ast.walk(func_node))
    for idx, node in enumerate(nodes):
        if node is docstring_node:
            continue
        lineno = getattr(node, "lineno", 0)

        if isinstance(node, ast.Compare):
            for op_i, op in enumerate(node.ops):
                if type(op) in CMP_SWAPS:
                    new_op_cls = CMP_SWAPS[type(op)]
                    desc = f"L{lineno}: cmp {type(op).__name__}->{new_op_cls.__name__}"
                    sites.append((idx, "cmp", op_i, new_op_cls, desc))

        elif isinstance(node, ast.BinOp) and type(node.op) in BINOP_SWAPS:
            new_op_cls = BINOP_SWAPS[type(node.op)]
            desc = f"L{lineno}: binop {type(node.op).__name__}->{new_op_cls.__name__}"
            sites.append((idx, "binop", None, new_op_cls, desc))

        elif isinstance(node, ast.BoolOp) and type(node.op) in BOOLOP_SWAPS:
            new_op_cls = BOOLOP_SWAPS[type(node.op)]
            desc = f"L{lineno}: boolop {type(node.op).__name__}->{new_op_cls.__name__}"
            sites.append((idx, "boolop", None, new_op_cls, desc))

        elif isinstance(node, ast.Constant):
            val = node.value
            if isinstance(val, bool):
                desc = f"L{lineno}: bool {val}->{not val}"
                sites.append((idx, "const", None, not val, desc))
            elif type(val) is int and val in (0, 1, 2):
                new_val = 1 if val == 0 else (0 if val == 1 else 1)
                desc = f"L{lineno}: int {val}->{new_val}"
                sites.append((idx, "const", None, new_val, desc))

        elif isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
            desc = f"L{lineno}: remove unary Not"
            sites.append((idx, "unot", None, None, desc))

    return sites


def apply_mutation(func_node: ast.FunctionDef, site):
    idx, kind, extra, replacement, desc = site
    mutated = copy.deepcopy(func_node)
    nodes = list(ast.walk(mutated))
    target = nodes[idx]

    if kind == "cmp":
        target.ops[extra] = replacement()
    elif kind == "binop":
        target.op = replacement()
    elif kind == "boolop":
        target.op = replacement()
    elif kind == "const":
        target.value = replacement
    elif kind == "unot":
        # Replace UnaryOp(Not, operand) with operand in parent
        for parent in ast.walk(mutated):
            for field, val in ast.iter_fields(parent):
                if val is target:
                    setattr(parent, field, target.operand)
                elif isinstance(val, list):
                    for li, item in enumerate(val):
                        if item is target:
                            val[li] = target.operand
    ast.fix_missing_locations(mutated)
    return ast.unparse(mutated)


WORKER_CODE = r'''
import sys, unittest, importlib
sys.path.insert(0, __REPO_DIR__)
mod_name, func_name, test_mod_name, test_cls_name = sys.argv[1:5]
mutated_src = sys.stdin.read()

import more_itertools
target_mod = importlib.import_module(mod_name)
if mutated_src.strip():
    exec(compile(mutated_src, f"<mutant:{func_name}>", "exec"), target_mod.__dict__)
    setattr(more_itertools, func_name, getattr(target_mod, func_name))
    # Also update recipes/more cross-imports if present
    other_name = "more_itertools.recipes" if mod_name == "more_itertools.more" else "more_itertools.more"
    other_mod = importlib.import_module(other_name)
    if func_name in other_mod.__dict__:
        other_mod.__dict__[func_name] = getattr(target_mod, func_name)

test_mod = importlib.import_module(test_mod_name)
# Rebind if test module imported the function directly
if func_name in test_mod.__dict__:
    test_mod.__dict__[func_name] = getattr(target_mod, func_name)

cls = getattr(test_mod, test_cls_name)
suite = unittest.defaultTestLoader.loadTestsFromTestCase(cls)
runner = unittest.TextTestRunner(stream=open("/dev/null", "w"), verbosity=0)
res = runner.run(suite)
sys.exit(0 if res.wasSuccessful() else 1)
'''


def run_unittest_with_mutant(mod_name, func_name, test_mod_name, test_cls_name, mutated_src):
    try:
        proc = subprocess.run(
            [VENV_PY, "-c", WORKER_CODE.replace("__REPO_DIR__", repr(str(REPO))), mod_name, func_name, test_mod_name, test_cls_name],
            input=mutated_src,
            text=True,
            capture_output=True,
            timeout=MUTANT_TIMEOUT_SEC,
        )
        if proc.returncode == 0:
            return "survived"
        return "killed"
    except subprocess.TimeoutExpired:
        return "timeout_killed"


# --- Hypothesis Property-Based Fuzzer ---

def consume(it, limit=50):
    return list(itertools.islice(it, limit))


def make_fuzz_runner(name):
    """Return a callable running 50 Hypothesis examples for the given function."""
    s_small_ints = st.lists(st.integers(-10, 10), min_size=0, max_size=8)
    s_nonempty_ints = st.lists(st.integers(-10, 10), min_size=1, max_size=8)
    s_pos_n = st.integers(1, 5)
    s_nonneg_n = st.integers(0, 5)

    opts = dict(
        max_examples=FUZZ_EXAMPLES,
        derandomize=True,
        deadline=None,
        suppress_health_check=[HealthCheck.too_slow, HealthCheck.filter_too_much],
    )

    # Helper to check list vs generator equivalence
    def check_gen_eq(fn, xs, *args, **kwargs):
        r1 = consume(fn(list(xs), *args, **kwargs))
        r2 = consume(fn((x for x in xs), *args, **kwargs))
        assert r1 == r2, f"list vs gen mismatch: {r1} != {r2}"

    if name == "mark_ends":
        @settings(**opts)
        @given(xs=s_small_ints)
        def t(xs):
            check_gen_eq(mi.mark_ends, xs)
            res = list(mi.mark_ends(xs))
            assert len(res) == len(xs)
            if xs:
                assert res[0][0] is True and res[-1][1] is True
        return t

    if name == "repeat_each":
        @settings(**opts)
        @given(xs=s_small_ints, n=s_nonneg_n)
        def t(xs, n):
            check_gen_eq(mi.repeat_each, xs, n)
            assert len(list(mi.repeat_each(xs, n))) == len(xs) * n
        return t

    if name == "count_cycle":
        @settings(**opts)
        @given(xs=s_small_ints, n=st.one_of(st.none(), s_nonneg_n))
        def t(xs, n):
            check_gen_eq(mi.count_cycle, xs, n)
        return t

    if name == "groupby_transform":
        @settings(**opts)
        @given(xs=s_small_ints)
        def t(xs):
            r1 = [(k, list(g)) for k, g in mi.groupby_transform(xs, keyfunc=lambda x: x % 2, valuefunc=lambda x: x + 1)]
            r2 = [(k, list(g)) for k, g in mi.groupby_transform((x for x in xs), keyfunc=lambda x: x % 2, valuefunc=lambda x: x + 1)]
            assert r1 == r2
        return t

    if name == "combination_index":
        @settings(**opts)
        @given(xs=st.lists(st.integers(0, 20), min_size=1, max_size=6, unique=True), r=st.integers(0, 4))
        def t(xs, r):
            r = min(r, len(xs))
            combos = list(itertools.combinations(xs, r))
            if combos:
                idx = mi.combination_index(combos[0], xs)
                assert idx == 0
                idx_last = mi.combination_index(combos[-1], xs)
                assert idx_last == len(combos) - 1
        return t

    if name == "derangements":
        @settings(**opts)
        @given(xs=st.lists(st.integers(0, 10), min_size=0, max_size=5, unique=True))
        def t(xs):
            res = consume(mi.derangements(xs), 50)
            for d in res:
                assert all(a != b for a, b in zip(d, xs))
        return t

    if name == "random_combination_with_replacement":
        @settings(**opts)
        @given(xs=s_nonempty_ints, r=st.integers(0, 5))
        def t(xs, r):
            res = mi.random_combination_with_replacement(xs, r)
            assert len(res) == r
            assert all(x in xs for x in res)
        return t

    if name == "combination_with_replacement_index":
        @settings(**opts)
        @given(xs=st.lists(st.integers(0, 20), min_size=1, max_size=5, unique=True), r=st.integers(0, 3))
        def t(xs, r):
            combos = list(itertools.combinations_with_replacement(xs, r))
            if combos:
                assert mi.combination_with_replacement_index(combos[0], xs) == 0
                assert mi.combination_with_replacement_index(combos[-1], xs) == len(combos) - 1
        return t

    if name == "nth_combination":
        @settings(**opts)
        @given(xs=st.lists(st.integers(0, 20), min_size=1, max_size=6), r=st.integers(0, 4))
        def t(xs, r):
            r = min(r, len(xs))
            combos = list(itertools.combinations(xs, r))
            if combos:
                assert mi.nth_combination(xs, r, 0) == combos[0]
                assert mi.nth_combination(xs, r, -1) == combos[-1]
        return t

    if name == "powerset":
        @settings(**opts)
        @given(xs=st.lists(st.integers(-5, 5), min_size=0, max_size=5))
        def t(xs):
            check_gen_eq(mi.powerset, xs)
            assert len(list(mi.powerset(xs))) == 2 ** len(xs)
        return t

    if name == "prepend":
        @settings(**opts)
        @given(v=st.integers(-10, 10), xs=s_small_ints)
        def t(v, xs):
            assert list(mi.prepend(v, (x for x in xs))) == [v] + xs
        return t

    if name == "roundrobin":
        @settings(**opts)
        @given(a=s_small_ints, b=s_small_ints, c=s_small_ints)
        def t(a, b, c):
            r1 = list(mi.roundrobin(a, b, c))
            r2 = list(mi.roundrobin((x for x in a), (x for x in b), (x for x in c)))
            assert r1 == r2 and len(r1) == len(a) + len(b) + len(c)
        return t

    if name == "zip_broadcast":
        @settings(**opts)
        @given(a=s_small_ints, s=st.integers(-5, 5))
        def t(a, s):
            res = list(mi.zip_broadcast(a, s))
            assert res == [(x, s) for x in a]
        return t

    if name == "interleave_longest":
        @settings(**opts)
        @given(a=s_small_ints, b=s_small_ints)
        def t(a, b):
            r1 = list(mi.interleave_longest(a, b))
            r2 = list(mi.interleave_longest((x for x in a), (x for x in b)))
            assert r1 == r2 and len(r1) == len(a) + len(b)
        return t

    if name == "partial_product":
        @settings(**opts)
        @given(a=st.lists(st.integers(-5, 5), min_size=0, max_size=4), b=st.lists(st.integers(-5, 5), min_size=0, max_size=4))
        def t(a, b):
            r1 = list(mi.partial_product(a, b))
            r2 = list(mi.partial_product((x for x in a), (y for y in b)))
            assert r1 == r2
            if a and b:
                assert {x for x, _ in r1} == set(a)
                assert {y for _, y in r1} == set(b)
            else:
                assert r1 == []
        return t

    if name == "value_chain":
        @settings(**opts)
        @given(a=st.integers(-5, 5), b=s_small_ints)
        def t(a, b):
            assert list(mi.value_chain(a, b)) == [a] + b
        return t

    if name == "split_into":
        @settings(**opts)
        @given(xs=s_small_ints, sizes=st.lists(st.one_of(st.none(), st.integers(0, 4)), min_size=0, max_size=5))
        def t(xs, sizes):
            r1 = list(mi.split_into(xs, sizes))
            r2 = list(mi.split_into((x for x in xs), (s for s in sizes)))
            assert r1 == r2
        return t

    if name == "split_when":
        @settings(**opts)
        @given(xs=s_small_ints, ms=st.integers(-1, 3))
        def t(xs, ms):
            r1 = list(mi.split_when(xs, lambda x, y: x > y, maxsplit=ms))
            r2 = list(mi.split_when((x for x in xs), lambda x, y: x > y, maxsplit=ms))
            assert r1 == r2
            assert [e for g in r1 for e in g] == xs
        return t

    if name == "unzip":
        @settings(**opts)
        @given(pairs=st.lists(st.tuples(st.integers(-5, 5), st.integers(-5, 5)), min_size=0, max_size=6))
        def t(pairs):
            res = [list(g) for g in mi.unzip((p for p in pairs))]
            if pairs:
                assert res == [[p[0] for p in pairs], [p[1] for p in pairs]]
            else:
                assert res == []
        return t

    if name == "chunked_even":
        @settings(**opts)
        @given(xs=s_small_ints, n=s_pos_n)
        def t(xs, n):
            res = list(mi.chunked_even(xs, n))
            assert [e for c in res for e in c] == xs
            if res:
                lens = [len(c) for c in res]
                assert max(lens) - min(lens) <= 1
        return t

    if name == "ichunked":
        @settings(**opts)
        @given(xs=s_small_ints, n=s_pos_n)
        def t(xs, n):
            res = [list(c) for c in mi.ichunked((x for x in xs), n)]
            assert [e for c in res for e in c] == xs
        return t

    if name == "partition":
        @settings(**opts)
        @given(xs=s_small_ints)
        def t(xs):
            f_it, t_it = mi.partition(lambda x: x % 2 == 0, (x for x in xs))
            assert list(f_it) == [x for x in xs if x % 2 != 0]
            assert list(t_it) == [x for x in xs if x % 2 == 0]
        return t

    if name == "polynomial_derivative":
        @settings(**opts)
        @given(cs=s_small_ints)
        def t(cs):
            res = mi.polynomial_derivative(cs)
            if len(cs) <= 1:
                assert res == []
            else:
                assert len(res) == len(cs) - 1
        return t

    if name == "polynomial_from_roots":
        @settings(**opts)
        @given(roots=st.lists(st.integers(-5, 5), min_size=0, max_size=5))
        def t(roots):
            coeffs = mi.polynomial_from_roots(roots)
            assert len(coeffs) == len(roots) + 1 and coeffs[0] == 1
        return t

    if name == "totient":
        @settings(**opts)
        @given(n=st.integers(1, 200))
        def t(n):
            res = mi.totient(n)
            assert 1 <= res <= n
        return t

    if name == "dotproduct":
        @settings(**opts)
        @given(xs=s_small_ints, ys=s_small_ints)
        def t(xs, ys):
            assert mi.dotproduct((x for x in xs), (y for y in ys)) == sum(x * y for x, y in zip(xs, ys))
        return t

    if name == "matmul":
        @settings(**opts)
        @given(
            a=st.lists(st.lists(st.integers(-5, 5), min_size=2, max_size=2), min_size=2, max_size=2),
            b=st.lists(st.lists(st.integers(-5, 5), min_size=2, max_size=2), min_size=2, max_size=2),
        )
        def t(a, b):
            res = list(mi.matmul(a, b))
            assert len(res) == 2 and all(len(row) == 2 for row in res)
        return t

    if name == "running_median":
        @settings(**opts)
        @given(xs=s_small_ints, ml=st.one_of(st.none(), s_pos_n))
        def t(xs, ml):
            r1 = list(mi.running_median(xs, maxlen=ml))
            r2 = list(mi.running_median((x for x in xs), maxlen=ml))
            assert r1 == r2 and len(r1) == len(xs)
        return t

    if name == "iterate":
        @settings(**opts)
        @given(s=st.integers(-10, 10))
        def t(s):
            res = consume(mi.iterate(lambda x: x + 1, s), 10)
            assert res == [s + i for i in range(10)]
        return t

    if name == "repeatfunc":
        @settings(**opts)
        @given(v=st.integers(-10, 10), times=st.one_of(st.none(), s_nonneg_n))
        def t(v, times):
            res = consume(mi.repeatfunc(lambda x: x, times, v), 10)
            expected_len = 10 if times is None else min(times, 10)
            assert res == [v] * expected_len
        return t

    if name == "doublestarmap":
        @settings(**opts)
        @given(xs=s_small_ints)
        def t(xs):
            dicts = [{"a": x, "b": 1} for x in xs]
            res = list(mi.doublestarmap(lambda a, b: a + b, (d for d in dicts)))
            assert res == [x + 1 for x in xs]
        return t

    if name == "iter_index":
        @settings(**opts)
        @given(xs=s_small_ints, v=st.integers(-10, 10), start=st.integers(0, 4))
        def t(xs, v, start):
            r1 = list(mi.iter_index(xs, v, start))
            r2 = list(mi.iter_index((x for x in xs), v, start))
            assert r1 == r2
        return t

    if name == "classify_unique":
        @settings(**opts)
        @given(xs=s_small_ints)
        def t(xs):
            r1 = list(mi.classify_unique(xs))
            r2 = list(mi.classify_unique((x for x in xs)))
            assert r1 == r2 and len(r1) == len(xs)
        return t

    if name == "duplicates_everseen":
        @settings(**opts)
        @given(xs=s_small_ints)
        def t(xs):
            check_gen_eq(mi.duplicates_everseen, xs)
        return t

    if name == "filter_except":
        @settings(**opts)
        @given(xs=st.lists(st.one_of(st.integers(-5, 5), st.text(max_size=3)), min_size=0, max_size=8))
        def t(xs):
            r1 = list(mi.filter_except(int, xs, ValueError, TypeError))
            r2 = list(mi.filter_except(int, (x for x in xs), ValueError, TypeError))
            assert r1 == r2
        return t

    if name == "unique_in_window":
        @settings(**opts)
        @given(xs=s_small_ints, n=s_pos_n)
        def t(xs, n):
            check_gen_eq(mi.unique_in_window, xs, n)
        return t

    if name == "before_and_after":
        @settings(**opts)
        @given(xs=s_small_ints)
        def t(xs):
            b, a = mi.before_and_after(lambda x: x < 0, (x for x in xs))
            assert list(b) + list(a) == xs
        return t

    if name == "one":
        @settings(**opts)
        @given(xs=st.lists(st.integers(-5, 5), min_size=0, max_size=3))
        def t(xs):
            if len(xs) == 1:
                assert mi.one((x for x in xs)) == xs[0]
            else:
                try:
                    mi.one((x for x in xs))
                    assert False, "should raise ValueError"
                except ValueError:
                    pass
        return t

    if name == "tail":
        @settings(**opts)
        @given(xs=s_small_ints, n=s_nonneg_n)
        def t(xs, n):
            res = list(mi.tail(n, (x for x in xs)))
            expected = xs[-n:] if n > 0 else []
            assert res == expected
        return t

    if name == "takewhile_inclusive":
        @settings(**opts)
        @given(xs=s_small_ints)
        def t(xs):
            check_gen_eq(lambda it: mi.takewhile_inclusive(lambda x: x < 0, it), xs)
        return t

    if name == "ilen":
        @settings(**opts)
        @given(xs=s_small_ints)
        def t(xs):
            assert mi.ilen((x for x in xs)) == len(xs)
        return t

    if name == "is_sorted":
        @settings(**opts)
        @given(xs=s_small_ints, rev=st.booleans(), strict=st.booleans())
        def t(xs, rev, strict):
            r1 = mi.is_sorted(xs, reverse=rev, strict=strict)
            r2 = mi.is_sorted((x for x in xs), reverse=rev, strict=strict)
            assert r1 == r2
        return t

    if name == "unique_to_each":
        @settings(**opts)
        @given(a=s_small_ints, b=s_small_ints)
        def t(a, b):
            r1 = mi.unique_to_each(a, b)
            r2 = mi.unique_to_each((x for x in a), (x for x in b))
            assert r1 == r2
        return t

    if name == "all_unique":
        @settings(**opts)
        @given(xs=s_small_ints)
        def t(xs):
            assert mi.all_unique((x for x in xs)) == (len(xs) == len(set(xs)))
        return t

    if name == "first_true":
        @settings(**opts)
        @given(xs=s_small_ints)
        def t(xs):
            r1 = mi.first_true(xs, default=-999, pred=lambda x: x > 0)
            r2 = mi.first_true((x for x in xs), default=-999, pred=lambda x: x > 0)
            assert r1 == r2
        return t

    if name == "map_reduce":
        @settings(**opts)
        @given(xs=s_small_ints)
        def t(xs):
            r1 = mi.map_reduce(xs, keyfunc=lambda x: x % 2, valuefunc=lambda x: x, reducefunc=sum)
            r2 = mi.map_reduce((x for x in xs), keyfunc=lambda x: x % 2, valuefunc=lambda x: x, reducefunc=sum)
            assert r1 == r2
        return t

    if name == "triplewise":
        @settings(**opts)
        @given(xs=s_small_ints)
        def t(xs):
            check_gen_eq(mi.triplewise, xs)
            assert len(list(mi.triplewise(xs))) == max(0, len(xs) - 2)
        return t

    if name == "windowed_complete":
        @settings(**opts)
        @given(xs=s_small_ints, n=s_nonneg_n)
        def t(xs, n):
            if n <= len(xs):
                res = list(mi.windowed_complete(xs, n))
                assert len(res) == len(xs) - n + 1
            else:
                try:
                    list(mi.windowed_complete(xs, n))
                    assert False, "should raise ValueError"
                except ValueError:
                    pass
        return t

    if name == "subslices":
        @settings(**opts)
        @given(xs=st.lists(st.integers(-5, 5), min_size=0, max_size=5))
        def t(xs):
            res = list(mi.subslices(xs))
            assert len(res) == len(xs) * (len(xs) + 1) // 2
        return t

    if name == "substrings_indexes":
        @settings(**opts)
        @given(xs=st.lists(st.integers(-5, 5), min_size=0, max_size=5), rev=st.booleans())
        def t(xs, rev):
            res = list(mi.substrings_indexes(xs, reverse=rev))
            assert len(res) == len(xs) * (len(xs) + 1) // 2
            for sub, s, e in res:
                assert xs[s:e] == sub
        return t

    raise KeyError(f"No fuzz runner defined for {name}")


def main():
    t0 = time.time()
    stage = json.loads((OUT / "stage_M_K_A.json").read_text(encoding="utf-8"))
    funcs = stage["functions"]

    more_tree = ast.parse((REPO / "more_itertools/more.py").read_text(encoding="utf-8"))
    rec_tree = ast.parse((REPO / "more_itertools/recipes.py").read_text(encoding="utf-8"))
    ast_defs = {}
    for fn, tr in [("more_itertools/more.py", more_tree), ("more_itertools/recipes.py", rec_tree)]:
        for n in tr.body:
            if isinstance(n, ast.FunctionDef):
                ast_defs[(fn, n.name)] = n

    rng = random.Random(SEED)
    results = []

    for idx, f in enumerate(funcs, 1):
        name = f["name"]
        src_file = f["source_file"]
        mod_name = "more_itertools.more" if src_file.endswith("more.py") else "more_itertools.recipes"
        test_mod_name = "tests.test_more" if f["test_file"].endswith("test_more.py") else "tests.test_recipes"
        test_cls_name = f["test_class"]

        # 1. Baseline sanity check in subprocess runner
        base_status = run_unittest_with_mutant(mod_name, name, test_mod_name, test_cls_name, "")
        assert base_status == "survived", f"Baseline unittest failed for {name}: {base_status}"

        # 2. Deterministic AST mutation testing
        node = ast_defs[(src_file, name)]
        all_sites = find_mutation_sites(node)
        if len(all_sites) > MAX_MUTANTS_PER_FUNC:
            chosen_sites = rng.sample(all_sites, MAX_MUTANTS_PER_FUNC)
        else:
            chosen_sites = list(all_sites)

        killed = 0
        timeout_killed = 0
        survived = 0
        survived_descs = []

        for site in chosen_sites:
            mut_src = apply_mutation(node, site)
            status = run_unittest_with_mutant(mod_name, name, test_mod_name, test_cls_name, mut_src)
            if status == "killed":
                killed += 1
            elif status == "timeout_killed":
                killed += 1
                timeout_killed += 1
            else:
                survived += 1
                survived_descs.append(site[4])

        tested = len(chosen_sites)
        kill_rate = (killed / tested) if tested > 0 else None

        # 3. Hypothesis property-based fuzzing
        fuzz_fn = make_fuzz_runner(name)
        fuzz_passed = True
        fuzz_error = ""
        try:
            fuzz_fn()
        except Exception as e:
            fuzz_passed = False
            fuzz_error = f"{type(e).__name__}: {e}"

        s_combined = (kill_rate if kill_rate is not None else 1.0) * (1.0 if fuzz_passed else 0.0)

        results.append({
            "name": name,
            "in_M0": f["in_M0"],
            "stratum": f["stratum"],
            "total_mutation_sites": len(all_sites),
            "mutants_tested": tested,
            "mutants_killed": killed,
            "mutants_timeout_killed": timeout_killed,
            "mutants_survived": survived,
            "mutation_kill_rate": round(kill_rate, 6) if kill_rate is not None else None,
            "survived_mutants": survived_descs,
            "fuzz_examples": FUZZ_EXAMPLES,
            "fuzz_passed": fuzz_passed,
            "fuzz_error": fuzz_error,
            "S_combined": round(s_combined, 6),
        })
        if idx % 10 == 0 or idx == len(funcs):
            print(f"Progress: {idx}/{len(funcs)} ({time.time() - t0:.1f}s)")

    elapsed = round(time.time() - t0, 2)
    out = {
        "seed": SEED,
        "max_mutants_per_func": MAX_MUTANTS_PER_FUNC,
        "mutant_timeout_sec": MUTANT_TIMEOUT_SEC,
        "fuzz_examples_per_func": FUZZ_EXAMPLES,
        "elapsed_sec": elapsed,
        "results": results,
    }
    (OUT / "stage_S.json").write_text(json.dumps(out, indent=2), encoding="utf-8")

    # Print summary for M0 and M1
    for label, sub in [("M0 (n=25)", [r for r in results if r["in_M0"]]), ("M1 (n=50)", results)]:
        tot_tested = sum(r["mutants_tested"] for r in sub)
        tot_killed = sum(r["mutants_killed"] for r in sub)
        tot_to = sum(r["mutants_timeout_killed"] for r in sub)
        tot_surv = sum(r["mutants_survived"] for r in sub)
        with_mut = [r for r in sub if r["mutants_tested"] > 0]
        mean_kill = sum(r["mutation_kill_rate"] for r in with_mut) / len(with_mut)
        fuzz_ok = sum(r["fuzz_passed"] for r in sub)
        mean_s = sum(r["S_combined"] for r in sub) / len(sub)
        zero_mut = [r["name"] for r in sub if r["mutants_tested"] == 0]
        print(f"=== {label} ===")
        print(f"  Mutants: {tot_killed}/{tot_tested} killed ({tot_killed/tot_tested:.4f}), timeout_killed={tot_to}, survived={tot_surv}")
        print(f"  Mean per-func kill rate (n={len(with_mut)} funcs with sites): {mean_kill:.4f} | zero-site funcs: {zero_mut}")
        print(f"  Hypothesis fuzzing: {fuzz_ok}/{len(sub)} passed ({fuzz_ok/len(sub):.4f}) | Mean S_combined: {mean_s:.4f}")
    print(f"Total elapsed: {elapsed}s")


if __name__ == "__main__":
    main()
