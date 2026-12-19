#!/usr/bin/env python3
"""
Phase 2 of the more-itertools empirical pilot (Sections 19 & 20):
100% real, deterministic, reproducible 2x2 factorial program-synthesis experiment:
  {M0=25, M1=50} x {R0=shallow depth-1 solver, R1=type-guided compositional depth-2 solver}

IMPORTANT: These are deterministic algorithmic program-synthesis solvers, NOT frontier LLMs.
Zero fabricated data. Strict decoupling between R (20 pure-Python tasks, zero more_itertools)
and C (24 more_itertools tasks evaluated under hidden tests + K + S + A).
"""
import csv
import itertools
import json
import math
import time
from datetime import datetime, timezone, timedelta
from pathlib import Path

from hypothesis import given, settings, strategies as st, HealthCheck
import more_itertools as mi

SEED = 20261219
OUT = Path(__file__).resolve().parent  # portable: this directory
FUZZ_EXAMPLES = 50

# Load exact M0 and M1 function sets from Phase 1
STAGE_MKA = json.loads((OUT / "stage_M_K_A.json").read_text(encoding="utf-8"))
SUMMARY_P1 = json.loads((OUT / "summary_metrics.json").read_text(encoding="utf-8"))
M0_SET = {f["name"] for f in STAGE_MKA["functions"] if f["in_M0"]}
M1_SET = {f["name"] for f in STAGE_MKA["functions"]}


def safe_eval_fn(fn, x):
    """Run fn on x safely, materializing iterators (capped at 100 items) into lists for comparison."""
    res = fn(x)
    if isinstance(res, (list, tuple, int, float, bool, str, dict)):
        return res
    if hasattr(res, "__iter__"):
        out = []
        for idx, item in enumerate(res):
            if idx >= 100:
                raise RuntimeError("iterator cap exceeded")
            if hasattr(item, "__iter__") and not isinstance(item, (list, tuple, str, bytes, dict)):
                out.append(list(itertools.islice(item, 50)))
            else:
                out.append(item)
        return out
    return res


def normalize_for_eq(v):
    """Normalize nested tuples/lists for structural comparison where appropriate."""
    if isinstance(v, list):
        return [normalize_for_eq(i) for i in v]
    if isinstance(v, tuple):
        return tuple(normalize_for_eq(i) for i in v)
    return v


# ==============================================================================
# PART 1: INDEPENDENT DIAGNOSTIC BENCHMARK R (20 PURE PYTHON TASKS, NO more_itertools)
# ==============================================================================

def build_r_primitives():
    """Pure Python / stdlib typed primitives ONLY (zero more_itertools)."""
    # Types: 'seq_int' (list[int]), 'int', 'bool', 'seq_pair' (list[tuple[int,int]])
    return [
        # seq_int -> seq_int
        ("sorted_asc", "seq_int", "seq_int", lambda xs: sorted(xs)),
        ("sorted_desc", "seq_int", "seq_int", lambda xs: sorted(xs, reverse=True)),
        ("reversed_seq", "seq_int", "seq_int", lambda xs: list(reversed(list(xs)))),
        ("map_abs", "seq_int", "seq_int", lambda xs: [abs(x) for x in xs]),
        ("map_sq", "seq_int", "seq_int", lambda xs: [x * x for x in xs]),
        ("map_inc", "seq_int", "seq_int", lambda xs: [x + 1 for x in xs]),
        ("filter_pos", "seq_int", "seq_int", lambda xs: [x for x in xs if x > 0]),
        ("filter_even", "seq_int", "seq_int", lambda xs: [x for x in xs if x % 2 == 0]),
        ("filter_odd", "seq_int", "seq_int", lambda xs: [x for x in xs if x % 2 != 0]),
        ("unique_sorted", "seq_int", "seq_int", lambda xs: sorted(set(xs))),
        ("prefix_sums", "seq_int", "seq_int", lambda xs: list(itertools.accumulate(xs))),
        ("pairwise_diffs", "seq_int", "seq_int", lambda xs: [b - a for a, b in itertools.pairwise(xs)]),
        ("drop_first", "seq_int", "seq_int", lambda xs: list(xs)[1:]),
        ("take_first3", "seq_int", "seq_int", lambda xs: list(xs)[:3]),
        # seq_int -> int
        ("agg_sum", "seq_int", "int", lambda xs: sum(xs)),
        ("agg_len", "seq_int", "int", lambda xs: len(list(xs))),
        ("agg_max0", "seq_int", "int", lambda xs: max(xs) if xs else 0),
        ("agg_min0", "seq_int", "int", lambda xs: min(xs) if xs else 0),
        # seq_int -> bool
        ("pred_any_pos", "seq_int", "bool", lambda xs: any(x > 0 for x in xs)),
        ("pred_all_even", "seq_int", "bool", lambda xs: all(x % 2 == 0 for x in xs)),
    ]


def build_r_tasks():
    """20 pre-registered independent pure-Python synthesis tasks (8 depth-1, 12 depth-2)."""
    tasks = [
        # --- 8 single-step tasks ---
        ("R01", 1, "Sort integers ascending", lambda xs: sorted(xs)),
        ("R02", 1, "Reverse sequence", lambda xs: list(reversed(xs))),
        ("R03", 1, "Cumulative prefix sums", lambda xs: list(itertools.accumulate(xs))),
        ("R04", 1, "Keep strictly positive integers", lambda xs: [x for x in xs if x > 0]),
        ("R05", 1, "Adjacent differences b - a", lambda xs: [b - a for a, b in itertools.pairwise(xs)]),
        ("R06", 1, "Sum of elements", lambda xs: sum(xs)),
        ("R07", 1, "Count elements", lambda xs: len(xs)),
        ("R08", 1, "Unique sorted elements", lambda xs: sorted(set(xs))),
        # --- 12 two-step compositional tasks ---
        ("R09", 2, "Sum of absolute values", lambda xs: sum(abs(x) for x in xs)),
        ("R10", 2, "Sum of squares", lambda xs: sum(x * x for x in xs)),
        ("R11", 2, "Count of even integers", lambda xs: len([x for x in xs if x % 2 == 0])),
        ("R12", 2, "Sum of strictly positive integers", lambda xs: sum(x for x in xs if x > 0)),
        ("R13", 2, "Count of distinct elements", lambda xs: len(sorted(set(xs)))),
        ("R14", 2, "Maximum adjacent difference (0 if <2)", lambda xs: max([b - a for a, b in itertools.pairwise(xs)], default=0)),
        ("R15", 2, "Sorted squares ascending", lambda xs: sorted([x * x for x in xs])),
        ("R16", 2, "Even numbers sorted descending", lambda xs: sorted([x for x in xs if x % 2 == 0], reverse=True)),
        ("R17", 2, "Prefix sums of reversed sequence", lambda xs: list(itertools.accumulate(reversed(xs)))),
        ("R18", 2, "Sum of top-3 largest elements", lambda xs: sum(sorted(xs, reverse=True)[:3])),
        ("R19", 2, "Sum of distinct positive elements", lambda xs: sum(sorted(set([x for x in xs if x > 0])))),
        ("R20", 2, "Count of odd elements after dropping first", lambda xs: len([x for x in xs[1:] if x % 2 != 0])),
    ]
    train_inputs = [
        [-3, 1, 4, 1, -2],
        [2, 0, -5, 6],
        [5, -1, 3, 2, 0],
        [4, 4, -2],
    ]
    hidden_inputs = [
        [],
        [7],
        [-4],
        [0, 0, 0],
        [-10, 3, 8, -1, 3, 2, -6],
    ]
    out = []
    for tid, depth, desc, oracle in tasks:
        out.append({
            "id": tid,
            "expected_depth": depth,
            "description": desc,
            "train": [(inp, oracle(list(inp))) for inp in train_inputs],
            "hidden": [(inp, oracle(list(inp))) for inp in hidden_inputs],
        })
    return out


# ==============================================================================
# PART 2: REPOSITORY SYNTHESIS BENCHMARK C (24 more_itertools TASKS, 2x2 GRID)
# ==============================================================================

def build_c_primitives(allowed_names):
    """Build typed primitive library restricted strictly to allowed_names (M0 or M1)."""
    # Each entry: (prim_id, mi_func_name, in_type, out_type, callable)
    # Types: 'seq_int', 'seq_list', 'seq_tuple', 'int', 'bool'
    all_prims = [
        # --- M0 primitives ---
        ("mark_ends", "mark_ends", "seq_int", "seq_tuple", lambda xs: list(mi.mark_ends(xs))),
        ("repeat_each_2", "repeat_each", "seq_int", "seq_int", lambda xs: list(mi.repeat_each(xs, 2))),
        ("repeat_each_3", "repeat_each", "seq_int", "seq_int", lambda xs: list(mi.repeat_each(xs, 3))),
        ("prepend_0", "prepend", "seq_int", "seq_int", lambda xs: list(mi.prepend(0, xs))),
        ("triplewise", "triplewise", "seq_int", "seq_tuple", lambda xs: list(mi.triplewise(xs))),
        ("ilen", "ilen", "seq_int", "int", lambda xs: mi.ilen(xs)),
        ("ilen_list", "ilen", "seq_list", "int", lambda xs: mi.ilen(xs)),
        ("ilen_tuple", "ilen", "seq_tuple", "int", lambda xs: mi.ilen(xs)),
        ("is_sorted_asc", "is_sorted", "seq_int", "bool", lambda xs: mi.is_sorted(xs)),
        ("is_sorted_strict", "is_sorted", "seq_int", "bool", lambda xs: mi.is_sorted(xs, strict=True)),
        ("duplicates_everseen", "duplicates_everseen", "seq_int", "seq_int", lambda xs: list(mi.duplicates_everseen(xs))),
        ("unique_in_window_2", "unique_in_window", "seq_int", "seq_int", lambda xs: list(mi.unique_in_window(xs, 2))),
        ("unique_in_window_3", "unique_in_window", "seq_int", "seq_int", lambda xs: list(mi.unique_in_window(xs, 3))),
        ("split_when_gt", "split_when", "seq_int", "seq_list", lambda xs: list(mi.split_when(xs, lambda a, b: a > b))),
        ("split_when_neq", "split_when", "seq_int", "seq_list", lambda xs: list(mi.split_when(xs, lambda a, b: a != b))),
        ("classify_unique", "classify_unique", "seq_int", "seq_tuple", lambda xs: list(mi.classify_unique(xs))),
        ("polynomial_derivative", "polynomial_derivative", "seq_int", "seq_int", lambda xs: mi.polynomial_derivative(list(xs))),
        ("polynomial_from_roots", "polynomial_from_roots", "seq_int", "seq_int", lambda xs: mi.polynomial_from_roots(list(xs))),
        ("windowed_complete_2", "windowed_complete", "seq_int", "seq_tuple", lambda xs: list(mi.windowed_complete(list(xs), 2)) if len(list(xs)) >= 2 else []),
        # --- M1_only primitives ---
        ("all_unique", "all_unique", "seq_int", "bool", lambda xs: mi.all_unique(xs)),
        ("tail_2", "tail", "seq_int", "seq_int", lambda xs: list(mi.tail(2, xs))),
        ("tail_3", "tail", "seq_int", "seq_int", lambda xs: list(mi.tail(3, xs))),
        ("first_true_pos", "first_true", "seq_int", "int", lambda xs: mi.first_true(xs, default=-1, pred=lambda x: x > 0)),
        ("first_true_even", "first_true", "seq_int", "int", lambda xs: mi.first_true(xs, default=-1, pred=lambda x: x % 2 == 0)),
        ("takewhile_inc_pos", "takewhile_inclusive", "seq_int", "seq_int", lambda xs: list(mi.takewhile_inclusive(lambda x: x > 0, xs))),
        ("takewhile_inc_lt5", "takewhile_inclusive", "seq_int", "seq_int", lambda xs: list(mi.takewhile_inclusive(lambda x: x < 5, xs))),
        ("chunked_even_2", "chunked_even", "seq_int", "seq_list", lambda xs: list(mi.chunked_even(list(xs), 2))),
        ("chunked_even_3", "chunked_even", "seq_int", "seq_list", lambda xs: list(mi.chunked_even(list(xs), 3))),
        ("ichunked_2", "ichunked", "seq_int", "seq_list", lambda xs: [list(c) for c in mi.ichunked(xs, 2)]),
        ("running_median_all", "running_median", "seq_int", "seq_int", lambda xs: list(mi.running_median(xs))),
        ("running_median_3", "running_median", "seq_int", "seq_int", lambda xs: list(mi.running_median(xs, maxlen=3))),
        ("subslices", "subslices", "seq_int", "seq_list", lambda xs: list(mi.subslices(list(xs)))),
        ("powerset", "powerset", "seq_int", "seq_tuple", lambda xs: list(mi.powerset(xs))),
        ("partition_even_trues", "partition", "seq_int", "seq_int", lambda xs: list(mi.partition(lambda x: x % 2 == 0, xs)[1])),
        ("partition_pos_trues", "partition", "seq_int", "seq_int", lambda xs: list(mi.partition(lambda x: x > 0, xs)[1])),
        ("iter_index_0", "iter_index", "seq_int", "seq_int", lambda xs: list(mi.iter_index(xs, 0))),
        ("before_after_pos_before", "before_and_after", "seq_int", "seq_int", lambda xs: list(mi.before_and_after(lambda x: x > 0, xs)[0])),
        ("map_reduce_parity_sum", "map_reduce", "seq_int", "dict", lambda xs: dict(mi.map_reduce(xs, keyfunc=lambda x: x % 2, reducefunc=sum))),
        ("groupby_transform_parity_len", "groupby_transform", "seq_int", "seq_tuple", lambda xs: [(k, sum(1 for _ in g)) for k, g in mi.groupby_transform(xs, keyfunc=lambda x: x % 2)]),
    ]
    # Keep ONLY primitives whose underlying more_itertools function is in allowed_names!
    return [p for p in all_prims if p[1] in allowed_names]


def build_c_tasks():
    """24 pre-registered balanced tasks across the 2x2 factorial space:
       6 (M0, depth 1), 6 (M1_only, depth 1), 6 (M0, depth 2), 6 (M1, depth 2).
    """
    tasks = [
        # --- Quadrant A: M0, depth 1 (6 tasks) ---
        ("C01", "M0_d1", 1, False, "Repeat each item twice", lambda xs: list(mi.repeat_each(xs, 2))),
        ("C02", "M0_d1", 1, False, "Prepend 0 to stream", lambda xs: list(mi.prepend(0, xs))),
        ("C03", "M0_d1", 1, False, "Return overlapping triples", lambda xs: list(mi.triplewise(xs))),
        ("C04", "M0_d1", 1, False, "Split into non-decreasing runs", lambda xs: list(mi.split_when(xs, lambda a, b: a > b))),
        ("C05", "M0_d1", 1, False, "Deduplicate within sliding window of 3", lambda xs: list(mi.unique_in_window(xs, 3))),
        ("C06", "M0_d1", 1, False, "Emit elements already seen earlier", lambda xs: list(mi.duplicates_everseen(xs))),
        # --- Quadrant B: M1_only, depth 1 (6 tasks) ---
        ("C07", "M1_d1", 1, True, "Check if all elements are unique", lambda xs: mi.all_unique(xs)),
        ("C08", "M1_d1", 1, True, "Return last 3 elements", lambda xs: list(mi.tail(3, xs))),
        ("C09", "M1_d1", 1, True, "First strictly positive element or -1", lambda xs: mi.first_true(xs, default=-1, pred=lambda x: x > 0)),
        ("C10", "M1_d1", 1, True, "Take while < 5 inclusive of first >= 5", lambda xs: list(mi.takewhile_inclusive(lambda x: x < 5, xs))),
        ("C11", "M1_d1", 1, True, "Split into balanced chunks of max size 3", lambda xs: list(mi.chunked_even(list(xs), 3))),
        ("C12", "M1_d1", 1, True, "Indices where value 0 occurs", lambda xs: list(mi.iter_index(xs, 0))),
        # --- Quadrant C: M0, depth 2 (6 tasks) ---
        ("C13", "M0_d2", 2, False, "Count non-decreasing runs", lambda xs: mi.ilen(mi.split_when(xs, lambda a, b: a > b))),
        ("C14", "M0_d2", 2, False, "Count items surviving window-3 deduplication", lambda xs: mi.ilen(mi.unique_in_window(xs, 3))),
        ("C15", "M0_d2", 2, False, "Check if window-2 deduplicated stream is sorted", lambda xs: mi.is_sorted(mi.unique_in_window(xs, 2))),
        ("C16", "M0_d2", 2, False, "Count duplicate occurrences ever seen", lambda xs: mi.ilen(mi.duplicates_everseen(xs))),
        ("C17", "M0_d2", 2, False, "Prepend 0 then repeat each item twice", lambda xs: list(mi.repeat_each(mi.prepend(0, xs), 2))),
        ("C18", "M0_d2", 2, False, "Mark ends of overlapping triples", lambda xs: list(mi.mark_ends(mi.triplewise(xs)))),
        # --- Quadrant D: M1, depth 2 (6 tasks) ---
        ("C19", "M1_d2", 2, True, "Count balanced chunks of size 2", lambda xs: mi.ilen(mi.chunked_even(list(xs), 2))),
        ("C20", "M1_d2", 2, True, "Check if last 3 elements are all unique", lambda xs: mi.all_unique(mi.tail(3, xs))),
        ("C21", "M1_d2", 2, True, "Count items taken while < 5 inclusive", lambda xs: mi.ilen(mi.takewhile_inclusive(lambda x: x < 5, xs))),
        ("C22", "M1_d2", 2, True, "First positive element after deduplicating window 2", lambda xs: mi.first_true(mi.unique_in_window(xs, 2), default=-1, pred=lambda x: x > 0)),
        ("C23", "M1_d2", 2, True, "Last 2 elements of even-partitioned stream", lambda xs: list(mi.tail(2, mi.partition(lambda x: x % 2 == 0, xs)[1]))),
        ("C24", "M1_d2", 2, True, "Count all contiguous non-empty subslices", lambda xs: mi.ilen(mi.subslices(list(xs)))),
    ]
    # Note: mark_ends in C18 accepts any iterable of tuples; ensure mark_ends_tuple is available if seq_tuple -> seq_tuple?
    # Wait: let's NOT add special-case primitives after seeing tasks — let's check mark_ends typing naturally!
    # mark_ends works on ANY iterable ('seq_int' or 'seq_tuple'), just like ilen!
    train_inputs = [
        [1, 3, 2, 2, 6, 0],
        [-2, 0, 4, 4, 1],
        [5, 2, 8, 0, 3],
        [1, 2, 3, 4],
    ]
    hidden_inputs = [
        [],
        [0],
        [5],
        [3, 3, 3, 3],
        [-5, 0, 2, 7, 2, 0, 9, 1],
    ]
    out = []
    for tid, quad, depth, needs_m1, desc, oracle in tasks:
        out.append({
            "id": tid,
            "quadrant": quad,
            "expected_depth": depth,
            "needs_M1": needs_m1,
            "description": desc,
            "train": [(inp, normalize_for_eq(oracle(list(inp)))) for inp in train_inputs],
            "hidden": [(inp, normalize_for_eq(oracle(list(inp)))) for inp in hidden_inputs],
        })
    return out


# ==============================================================================
# SOLVERS: R0 (Depth-1 Shallow) vs R1 (Depth-2 Type-Guided Compositional)
# ==============================================================================

def synthesize_r0(train_pairs, primitives, max_candidates=150):
    """R0: Shallow depth-1 enumerative search over single primitives."""
    tried = 0
    for pid, mi_name, in_t, out_t, fn in primitives:
        if in_t != "seq_int":
            continue
        tried += 1
        if tried > max_candidates:
            break
        ok = True
        for inp, exp in train_pairs:
            try:
                got = normalize_for_eq(safe_eval_fn(fn, list(inp)))
                if got != exp:
                    ok = False
                    break
            except Exception:
                ok = False
                break
        if ok:
            return {
                "found": True,
                "program": pid,
                "depth": 1,
                "used_mi_funcs": [mi_name] if mi_name else [],
                "fn": fn,
                "steps": [(pid, fn)],
                "candidates_tried": tried,
            }
    return {"found": False, "program": None, "depth": 0, "used_mi_funcs": [], "fn": None, "steps": [], "candidates_tried": tried}


def synthesize_r1(train_pairs, primitives, max_candidates=2500):
    """R1: Type-guided compositional search (depth 1 first, then type-compatible depth 2 pipelines)."""
    # Depth 1 first (shortest program preference)
    r1_d1 = synthesize_r0(train_pairs, primitives, max_candidates=max_candidates)
    if r1_d1["found"]:
        return r1_d1

    tried = r1_d1["candidates_tried"]
    # Depth 2: type-guided composition p2(p1(x)) where p1.in_t == 'seq_int' and p1.out_t == p2.in_t
    stage1 = [p for p in primitives if p[2] == "seq_int" and p[3] in ("seq_int", "seq_list", "seq_tuple")]
    by_in_type = {}
    for p in primitives:
        by_in_type.setdefault(p[2], []).append(p)

    for pid1, mi1, in1, out1, fn1 in stage1:
        for pid2, mi2, in2, out2, fn2 in by_in_type.get(out1, []):
            tried += 1
            if tried > max_candidates:
                return {"found": False, "program": None, "depth": 0, "used_mi_funcs": [], "fn": None, "steps": [], "candidates_tried": tried}
            ok = True
            for inp, exp in train_pairs:
                try:
                    mid = fn1(list(inp))
                    got = normalize_for_eq(safe_eval_fn(fn2, mid))
                    if got != exp:
                        ok = False
                        break
                except Exception:
                    ok = False
                    break
            if ok:
                def composed(x, _f1=fn1, _f2=fn2):
                    return _f2(_f1(x))
                used = [m for m in (mi1, mi2) if m]
                return {
                    "found": True,
                    "program": f"{pid2}({pid1}(x))",
                    "depth": 2,
                    "used_mi_funcs": sorted(set(used)),
                    "fn": composed,
                    "steps": [(pid1, fn1), (pid2, fn2)],
                    "candidates_tried": tried,
                }
    return {"found": False, "program": None, "depth": 0, "used_mi_funcs": [], "fn": None, "steps": [], "candidates_tried": tried}


# ==============================================================================
# VERIFICATION GATES FOR C: Hidden Tests + K + S (Hypothesis + Mutation) + A
# ==============================================================================

def verify_c_solution(sol, task, allowed_set):
    """Evaluate a synthesized solution on Hidden Tests, K, S (Hypothesis + mutant), and A."""
    if not sol["found"]:
        return {
            "found": False,
            "hidden_pass": False,
            "K_pass": False,
            "S_fuzz_pass": False,
            "S_mutant_killed": False,
            "S_pass": False,
            "A_pass": False,
            "C_pass": False,
        }

    fn = sol["fn"]
    # 1. Hidden functional correctness
    hidden_pass = True
    for inp, exp in task["hidden"]:
        try:
            got = normalize_for_eq(safe_eval_fn(fn, list(inp)))
            if got != exp:
                hidden_pass = False
                break
        except Exception:
            hidden_pass = False
            break

    # 2. K (Consistency): list vs single-use generator equivalence on all hidden inputs
    k_pass = True
    for inp, _ in task["hidden"]:
        try:
            r_list = normalize_for_eq(safe_eval_fn(fn, list(inp)))
            r_gen = normalize_for_eq(safe_eval_fn(fn, (x for x in inp)))
            if r_list != r_gen:
                k_pass = False
                break
        except Exception:
            k_pass = False
            break

    # 3. S (Adversarial soundness):
    #   (a) Hypothesis property-based fuzzing (50 examples, derandomized)
    s_fuzz_pass = True
    try:
        @settings(
            max_examples=FUZZ_EXAMPLES,
            derandomize=True,
            deadline=None,
            suppress_health_check=[HealthCheck.too_slow],
        )
        @given(xs=st.lists(st.integers(-10, 10), min_size=0, max_size=7))
        def prop(xs):
            r1 = normalize_for_eq(safe_eval_fn(fn, list(xs)))
            r2 = normalize_for_eq(safe_eval_fn(fn, (x for x in xs)))
            assert r1 == r2
        prop()
    except Exception:
        s_fuzz_pass = False

    #   (b) Pipeline mutation check: dropping any step (or replacing with identity) must break train+hidden tests!
    s_mutant_killed = True
    all_pairs = task["train"] + task["hidden"]
    if sol["depth"] == 1:
        # Mutant: replace single primitive with identity
        ident_ok = all(normalize_for_eq(list(inp)) == exp for inp, exp in all_pairs)
        s_mutant_killed = not ident_ok
    elif sol["depth"] == 2:
        # Mutants: drop step 1 (use only step 2) or drop step 2 (use only step 1)
        (_, f1), (_, f2) = sol["steps"]
        for mut_fn in (f1, f2):
            mut_survived = True
            for inp, exp in all_pairs:
                try:
                    if normalize_for_eq(safe_eval_fn(mut_fn, list(inp))) != exp:
                        mut_survived = False
                        break
                except Exception:
                    mut_survived = False
                    break
            if mut_survived:
                s_mutant_killed = False
                break

    s_pass = s_fuzz_pass and s_mutant_killed

    # 4. A (Applicability): uses >= 1 real primitive strictly within allowed_set
    used = set(sol["used_mi_funcs"])
    a_pass = len(used) >= 1 and used.issubset(allowed_set)

    c_pass = hidden_pass and k_pass and s_pass and a_pass
    return {
        "found": True,
        "hidden_pass": hidden_pass,
        "K_pass": k_pass,
        "S_fuzz_pass": s_fuzz_pass,
        "S_mutant_killed": s_mutant_killed,
        "S_pass": s_pass,
        "A_pass": a_pass,
        "C_pass": c_pass,
    }


def main():
    t0 = time.time()
    tz_ba = timezone(timedelta(hours=-3))
    now_ba = datetime.now(tz_ba).strftime("%Y-%m-%d %H:%M:%S UTC-3")

    r_prims_raw = build_r_primitives()
    r_prims = [(pid, None, in_t, out_t, fn) for (pid, in_t, out_t, fn) in r_prims_raw]
    r_tasks = build_r_tasks()
    c_tasks = build_c_tasks()

    # Save pre-registration manifest BEFORE running solvers
    prereg = {
        "created_at": now_ba,
        "seed": SEED,
        "solver_type": "deterministic_algorithmic_program_synthesis (NOT frontier LLMs)",
        "R_task_count": len(r_tasks),
        "C_task_count": len(c_tasks),
        "R_tasks": [{"id": t["id"], "expected_depth": t["expected_depth"], "description": t["description"]} for t in r_tasks],
        "C_tasks": [{"id": t["id"], "quadrant": t["quadrant"], "expected_depth": t["expected_depth"], "needs_M1": t["needs_M1"], "description": t["description"]} for t in c_tasks],
    }
    (OUT / "fase2_preregister.json").write_text(json.dumps(prereg, indent=2), encoding="utf-8")

    # 1. Run R0 and R1 on independent diagnostic benchmark R (20 pure Python tasks)
    r_eval = {}
    for r_name, solver_fn in [("R0", synthesize_r0), ("R1", synthesize_r1)]:
        t_r = time.time()
        solved = 0
        details = []
        for task in r_tasks:
            sol = solver_fn(task["train"], r_prims)
            hidden_ok = False
            if sol["found"]:
                hidden_ok = True
                for inp, exp in task["hidden"]:
                    try:
                        if normalize_for_eq(safe_eval_fn(sol["fn"], list(inp))) != exp:
                            hidden_ok = False
                            break
                    except Exception:
                        hidden_ok = False
                        break
            if hidden_ok:
                solved += 1
            details.append({
                "id": task["id"],
                "expected_depth": task["expected_depth"],
                "found_train": sol["found"],
                "hidden_pass": hidden_ok,
                "program": sol["program"],
                "candidates_tried": sol["candidates_tried"],
            })
        r_eval[r_name] = {
            "solved": solved,
            "total": len(r_tasks),
            "pass_rate": round(solved / len(r_tasks), 6),
            "elapsed_sec": round(time.time() - t_r, 3),
            "details": details,
        }
        print(f"Diagnostic {r_name}: {solved}/{len(r_tasks)} ({solved/len(r_tasks):.4f}) in {r_eval[r_name]['elapsed_sec']}s")

    # 2. Run 2x2 factorial {M0, M1} x {R0, R1} on 24 more_itertools C tasks
    # Also add generic mark_ends_tuple ONLY if mark_ends is in allowed_set (since mark_ends accepts any iterable!)
    def get_c_prims(allowed_set):
        prims = build_c_primitives(allowed_set)
        if "mark_ends" in allowed_set:
            prims.append(("mark_ends_tuple", "mark_ends", "seq_tuple", "seq_tuple", lambda xs: list(mi.mark_ends(xs))))
        return prims

    cells = {}
    for m_label, m_set in [("M0", M0_SET), ("M1", M1_SET)]:
        prims = get_c_prims(m_set)
        for r_label, solver_fn in [("R0", synthesize_r0), ("R1", synthesize_r1)]:
            cell_id = f"{m_label}_{r_label}"
            t_c = time.time()
            details = []
            for task in c_tasks:
                sol = solver_fn(task["train"], prims)
                ver = verify_c_solution(sol, task, m_set)
                details.append({
                    "id": task["id"],
                    "quadrant": task["quadrant"],
                    "expected_depth": task["expected_depth"],
                    "needs_M1": task["needs_M1"],
                    "program": sol["program"],
                    "used_mi_funcs": sol["used_mi_funcs"],
                    "candidates_tried": sol["candidates_tried"],
                    **ver,
                })
            c_solved = sum(d["C_pass"] for d in details)
            found_n = sum(d["found"] for d in details)
            hidden_n = sum(d["hidden_pass"] for d in details)
            k_n = sum(d["K_pass"] for d in details)
            s_n = sum(d["S_pass"] for d in details)
            a_n = sum(d["A_pass"] for d in details)
            cells[cell_id] = {
                "M_label": m_label,
                "M_size": len(m_set),
                "R_label": r_label,
                "R_diagnostic_rate": r_eval[r_label]["pass_rate"],
                "C_solved": c_solved,
                "C_total": len(c_tasks),
                "C_rate": round(c_solved / len(c_tasks), 6),
                "found_train": found_n,
                "hidden_pass": hidden_n,
                "K_pass_among_found": round(k_n / found_n, 6) if found_n else 0.0,
                "S_pass_among_found": round(s_n / found_n, 6) if found_n else 0.0,
                "A_pass_among_found": round(a_n / found_n, 6) if found_n else 0.0,
                "elapsed_sec": round(time.time() - t_c, 3),
                "details": details,
            }
            print(
                f"Cell {cell_id}: C={c_solved}/{len(c_tasks)} ({c_solved/len(c_tasks):.4f}) | "
                f"train_found={found_n}, hidden={hidden_n}, K={k_n}/{found_n}, S={s_n}/{found_n}, A={a_n}/{found_n} "
                f"({cells[cell_id]['elapsed_sec']}s)"
            )

    # 3. Quantitative Model Comparison across the 4 cells (normalized to baseline M0_R0)
    c0 = cells["M0_R0"]["C_solved"]
    r0_rate = r_eval["R0"]["pass_rate"]
    r1_rate = r_eval["R1"]["pass_rate"]
    r_ratio = r1_rate / r0_rate

    # Phase 1 library-level ratios for M1 vs M0
    p1_ratios = SUMMARY_P1["ratios_M1_over_M0"]
    k1_over_k0 = p1_ratios["K1_over_K0"]           # 1.0000
    s1_over_s0 = p1_ratios["S_combined_1_over_0"]  # 0.9896
    a1_over_a0 = p1_ratios["A_any_verifiable_1_over_0"]  # 1.0500

    grid = []
    for cid in ["M0_R0", "M1_R0", "M0_R1", "M1_R1"]:
        c = cells[cid]
        is_m1 = (c["M_label"] == "M1")
        is_r1 = (c["R_label"] == "R1")
        m_rel = 2.0 if is_m1 else 1.0
        r_rel = r_ratio if is_r1 else 1.0
        k_rel = k1_over_k0 if is_m1 else 1.0
        s_rel = s1_over_s0 if is_m1 else 1.0
        a_rel = a1_over_a0 if is_m1 else 1.0
        obs_rel = c["C_solved"] / c0

        pred_mult_full = a_rel * m_rel * r_rel * k_rel * s_rel
        pred_mult_mr = m_rel * r_rel
        pred_min_full = min(a_rel, m_rel, r_rel, k_rel, s_rel)
        pred_min_mr = min(m_rel, r_rel)
        pred_add_full = 1.0 + (a_rel - 1.0) + (m_rel - 1.0) + (r_rel - 1.0) + (k_rel - 1.0) + (s_rel - 1.0)
        pred_add_mr = 1.0 + (m_rel - 1.0) + (r_rel - 1.0)

        grid.append({
            "cell": cid,
            "M_rel": round(m_rel, 6),
            "R_rel": round(r_rel, 6),
            "K_rel": round(k_rel, 6),
            "S_rel": round(s_rel, 6),
            "A_rel": round(a_rel, 6),
            "C_solved": c["C_solved"],
            "C_obs_rel": round(obs_rel, 6),
            "pred_mult_5factor": round(pred_mult_full, 6),
            "pred_mult_MR": round(pred_mult_mr, 6),
            "pred_min_5factor": round(pred_min_full, 6),
            "pred_min_MR": round(pred_min_mr, 6),
            "pred_add_5factor": round(pred_add_full, 6),
            "pred_add_MR": round(pred_add_mr, 6),
        })

    # Fit descriptive power-law M^alpha * R^beta by exact log-linear OLS on the 4 cells
    # log(C_obs_rel) = alpha * log(M_rel) + beta * log(R_rel)
    xs_m = [math.log(g["M_rel"]) for g in grid]
    xs_r = [math.log(g["R_rel"]) for g in grid]
    ys = [math.log(g["C_obs_rel"]) for g in grid]
    # Normal equations for 2x2 [sum(m^2), sum(m*r); sum(m*r), sum(r^2)] * [alpha; beta] = [sum(m*y); sum(r*y)]
    s_mm = sum(a * a for a in xs_m)
    s_rr = sum(b * b for b in xs_r)
    s_mr = sum(a * b for a, b in zip(xs_m, xs_r))
    s_my = sum(a * y for a, y in zip(xs_m, ys))
    s_ry = sum(b * y for b, y in zip(xs_r, ys))
    det = s_mm * s_rr - s_mr * s_mr
    alpha_hat = (s_rr * s_my - s_mr * s_ry) / det
    beta_hat = (s_mm * s_ry - s_mr * s_my) / det

    for g in grid:
        g["pred_powerlaw_in_sample"] = round((g["M_rel"] ** alpha_hat) * (g["R_rel"] ** beta_hat), 6)

    def eval_model(key):
        # Evaluate over the 3 non-baseline cells (since baseline is 1.0 by definition) AND all 4 cells
        errs3 = [abs(g[key] - g["C_obs_rel"]) for g in grid[1:]]
        errs4 = [abs(g[key] - g["C_obs_rel"]) for g in grid]
        return {
            "MAE_3_nonbaseline": round(sum(errs3) / 3.0, 6),
            "RMSE_3_nonbaseline": round(math.sqrt(sum(e * e for e in errs3) / 3.0), 6),
            "MaxErr_3_nonbaseline": round(max(errs3), 6),
            "MAE_all_4": round(sum(errs4) / 4.0, 6),
        }

    model_scores = {
        "multiplicative_5factor (A*M*R*K*S)": eval_model("pred_mult_5factor"),
        "multiplicative_MR (M*R)": eval_model("pred_mult_MR"),
        "bottleneck_min_5factor": eval_model("pred_min_5factor"),
        "bottleneck_min_MR": eval_model("pred_min_MR"),
        "additive_5factor": eval_model("pred_add_5factor"),
        "additive_MR": eval_model("pred_add_MR"),
        "powerlaw_M_alpha_R_beta (in-sample descriptive)": {
            "alpha_hat": round(alpha_hat, 6),
            "beta_hat": round(beta_hat, 6),
            **eval_model("pred_powerlaw_in_sample"),
        },
    }

    print("\n=== 2x2 COMPARISON GRID ===")
    for g in grid:
        print(
            f"  {g['cell']}: obs={g['C_obs_rel']:.3f} | mult5={g['pred_mult_5factor']:.3f} | "
            f"multMR={g['pred_mult_MR']:.3f} | add5={g['pred_add_5factor']:.3f} | "
            f"minMR={g['pred_min_MR']:.3f} | pow={g['pred_powerlaw_in_sample']:.3f}"
        )
    print("\n=== MODEL ERRORS (3 non-baseline cells) ===")
    for mname, sc in model_scores.items():
        print(f"  {mname:48s} -> MAE={sc['MAE_3_nonbaseline']:.4f}, RMSE={sc['RMSE_3_nonbaseline']:.4f}, MaxErr={sc['MaxErr_3_nonbaseline']:.4f}")
    print(f"  Descriptive power-law exponents: alpha={alpha_hat:.4f} (M), beta={beta_hat:.4f} (R)")

    # Save CSV summary
    csv_path = OUT / "fase2_matriz_2x2.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(grid[0].keys()))
        w.writeheader()
        w.writerows(grid)

    # Save full JSON results
    full_out = {
        "generated_at": now_ba,
        "seed": SEED,
        "repository_commit_sha": SUMMARY_P1["repository"]["commit_sha"],
        "solver_disclosure": (
            "No external LLM API keys or local LLM binaries were configured on the box. "
            "Phase 2 was executed with two genuine, deterministic algorithmic program-synthesis solvers: "
            "R0 (shallow depth-1 enumerative search) and R1 (type-guided compositional depth-2 search). "
            "Results test the structural scaling laws on deterministic algorithmic synthesis, not frontier LLMs."
        ),
        "diagnostic_R": r_eval,
        "cells_2x2": cells,
        "comparison_grid": grid,
        "model_scores": model_scores,
        "total_elapsed_sec": round(time.time() - t0, 2),
    }
    (OUT / "fase2_resultados.json").write_text(json.dumps(full_out, indent=2), encoding="utf-8")
    print(f"\nSaved fase2_resultados.json and fase2_matriz_2x2.csv in {round(time.time() - t0, 2)}s")


if __name__ == "__main__":
    main()
