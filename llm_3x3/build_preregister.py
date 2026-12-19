#!/usr/bin/env python3
"""Build grid_3x3_preregister.json deterministically from the Phase 1 50-function CSV
and the Phase 2 diagnostic R / repository C task banks (oracles evaluated for real)."""
import csv
import hashlib
import itertools
import json
import random
import subprocess
from datetime import datetime, timezone, timedelta
from pathlib import Path

import more_itertools as mi

SEED = 20261219
OUT = Path(__file__).resolve().parent  # portable: this directory
BASE = OUT.parent / "pilot_more_itertools"
REPO = BASE / "repo"

TARGETS = {"M0": 16, "M1": 33, "M2": 50}

rows = list(csv.DictReader((BASE / "results_50_functions.csv").open(encoding="utf-8")))
assert len(rows) == 50
by_stratum = {}
for r in rows:
    by_stratum.setdefault(r["stratum"], []).append(r)
meta = {r["name"]: r for r in rows}


def largest_remainder(sizes, target):
    total = sum(sizes.values())
    quotas = {s: sizes[s] * target / total for s in sizes}
    alloc = {s: int(quotas[s]) for s in sizes}
    rem = target - sum(alloc.values())
    order = sorted(sizes, key=lambda s: (-(quotas[s] - alloc[s]), s))
    for s in order[:rem]:
        alloc[s] += 1
    return alloc


sizes = {s: len(v) for s, v in by_stratum.items()}
alloc0 = largest_remainder(sizes, TARGETS["M0"])
alloc1 = largest_remainder(sizes, TARGETS["M1"])

levels = {}
stratum_alloc = {}
for s in sorted(by_stratum):
    names = sorted(r["name"] for r in by_stratum[s])
    rng = random.Random(f"{SEED}:{s}")
    rng.shuffle(names)
    a0, a1 = alloc0[s], alloc1[s]
    assert a0 <= a1 <= len(names), (s, a0, a1)
    stratum_alloc[s] = {"total": len(names), "M0": a0, "M1": a1, "M2": len(names)}
    for i, n in enumerate(names):
        levels[n] = "M0" if i < a0 else ("M1" if i < a1 else "M2")

M0 = sorted(n for n, l in levels.items() if l == "M0")
M1 = sorted(n for n, l in levels.items() if l in ("M0", "M1"))
M2 = sorted(levels)
assert (len(M0), len(M1), len(M2)) == (16, 33, 50), (len(M0), len(M1), len(M2))
assert set(M0) <= set(M1) <= set(M2)
LEVEL_SETS = {"M0": M0, "M1": M1, "M2": M2}


def norm(v):
    if isinstance(v, list):
        return [norm(i) for i in v]
    if isinstance(v, tuple):
        return [norm(i) for i in v]
    if isinstance(v, dict):
        return {str(k): norm(x) for k, x in v.items()}
    return v


def materialize(res, limit=200):
    if isinstance(res, (list, tuple, int, float, bool, str, dict)) or res is None:
        return norm(res)
    out = []
    for i, item in enumerate(res):
        if i >= limit:
            break
        out.append(item)
    return norm(out)


# ---------------- Diagnostic R bank (20 pure-Python tasks, Phase 2) ----------------
R_TRAIN = [[-3, 1, 4, 1, -2], [2, 0, -5, 6], [5, -1, 3, 2, 0], [4, 4, -2]]
R_HIDDEN = [[], [7], [-4], [0, 0, 0], [-10, 3, 8, -1, 3, 2, -6]]
R_DEF = [
    ("R01", 1, "Given a list of integers, return a new list with the integers sorted in ascending order."),
    ("R02", 1, "Given a list of integers, return a new list with the elements in reverse order."),
    ("R03", 1, "Given a list of integers, return the list of cumulative prefix sums."),
    ("R04", 1, "Given a list of integers, return the strictly positive integers, preserving order."),
    ("R05", 1, "Given a list of integers, return the adjacent differences b - a for each consecutive pair (a, b)."),
    ("R06", 1, "Given a list of integers, return the sum of its elements."),
    ("R07", 1, "Given a list of integers, return the number of elements."),
    ("R08", 1, "Given a list of integers, return the sorted list of its distinct elements (ascending)."),
    ("R09", 2, "Given a list of integers, return the sum of the absolute values of its elements."),
    ("R10", 2, "Given a list of integers, return the sum of the squares of its elements."),
    ("R11", 2, "Given a list of integers, return how many elements are even."),
    ("R12", 2, "Given a list of integers, return the sum of the strictly positive elements."),
    ("R13", 2, "Given a list of integers, return the number of distinct elements."),
    ("R14", 2, "Given a list of integers, return the maximum adjacent difference b - a (0 if fewer than 2 elements)."),
    ("R15", 2, "Given a list of integers, return the squares of its elements sorted in ascending order."),
    ("R16", 2, "Given a list of integers, return the even elements sorted in descending order."),
    ("R17", 2, "Given a list of integers, return the prefix sums of the reversed list."),
    ("R18", 2, "Given a list of integers, return the sum of its three largest elements (all of them if fewer than three)."),
    ("R19", 2, "Given a list of integers, return the sum of the distinct strictly positive elements."),
    ("R20", 2, "Given a list of integers, return how many odd elements remain after dropping the first element."),
]
R_ORACLE = {
    "R01": lambda xs: sorted(xs),
    "R02": lambda xs: list(reversed(xs)),
    "R03": lambda xs: list(itertools.accumulate(xs)),
    "R04": lambda xs: [x for x in xs if x > 0],
    "R05": lambda xs: [b - a for a, b in itertools.pairwise(xs)],
    "R06": lambda xs: sum(xs),
    "R07": lambda xs: len(xs),
    "R08": lambda xs: sorted(set(xs)),
    "R09": lambda xs: sum(abs(x) for x in xs),
    "R10": lambda xs: sum(x * x for x in xs),
    "R11": lambda xs: len([x for x in xs if x % 2 == 0]),
    "R12": lambda xs: sum(x for x in xs if x > 0),
    "R13": lambda xs: len(sorted(set(xs))),
    "R14": lambda xs: max([b - a for a, b in itertools.pairwise(xs)], default=0),
    "R15": lambda xs: sorted([x * x for x in xs]),
    "R16": lambda xs: sorted([x for x in xs if x % 2 == 0], reverse=True),
    "R17": lambda xs: list(itertools.accumulate(reversed(xs))),
    "R18": lambda xs: sum(sorted(xs, reverse=True)[:3]),
    "R19": lambda xs: sum(sorted(set([x for x in xs if x > 0]))),
    "R20": lambda xs: len([x for x in xs[1:] if x % 2 != 0]),
}

# ---------------- Repository C bank (24 more_itertools tasks, Phase 2) ----------------
C_TRAIN = [[1, 3, 2, 2, 6, 0], [-2, 0, 4, 4, 1], [5, 2, 8, 0, 3], [1, 2, 3, 4]]
C_HIDDEN = [[], [0], [5], [3, 3, 3, 3], [-5, 0, 2, 7, 2, 0, 9, 1]]
C_DEF = [
    ("C01", 1, "Given a list of integers, return a list where each element is repeated twice consecutively.", ["repeat_each"]),
    ("C02", 1, "Given a list of integers, return a list with 0 prepended at the start.", ["prepend"]),
    ("C03", 1, "Given a list of integers, return the list of overlapping consecutive triples (each as a list).", ["triplewise"]),
    ("C04", 1, "Given a list of integers, split it into maximal non-decreasing consecutive runs and return the list of runs.", ["split_when"]),
    ("C05", 1, "Given a list of integers, remove elements that repeat a value seen within the previous 3 emitted elements (sliding window of 3), preserving order.", ["unique_in_window"]),
    ("C06", 1, "Given a list of integers, return the elements that have already appeared earlier in the list, in order of appearance.", ["duplicates_everseen"]),
    ("C07", 1, "Given a list of integers, return True if all elements are unique, else False.", ["all_unique"]),
    ("C08", 1, "Given a list of integers, return its last 3 elements (or all elements if fewer than 3).", ["tail"]),
    ("C09", 1, "Given a list of integers, return the first strictly positive element, or -1 if there is none.", ["first_true"]),
    ("C10", 1, "Given a list of integers, return the prefix taken while elements are < 5, including the first element that is >= 5.", ["takewhile_inclusive"]),
    ("C11", 1, "Given a list of integers, split it into balanced consecutive chunks of maximum size 3 whose lengths differ by at most 1, and return the list of chunks.", ["chunked_even"]),
    ("C12", 1, "Given a list of integers, return the list of indices where the value 0 occurs.", ["iter_index"]),
    ("C13", 2, "Given a list of integers, return the number of maximal non-decreasing consecutive runs.", ["ilen", "split_when"]),
    ("C14", 2, "Given a list of integers, return how many elements survive deduplication within a sliding window of 3.", ["ilen", "unique_in_window"]),
    ("C15", 2, "Given a list of integers, deduplicate within a sliding window of 2 and return True if the surviving sequence is sorted ascending, else False.", ["is_sorted", "unique_in_window"]),
    ("C16", 2, "Given a list of integers, return how many elements had already appeared earlier in the list.", ["ilen", "duplicates_everseen"]),
    ("C17", 2, "Given a list of integers, prepend 0 and then repeat each element of the result twice consecutively.", ["repeat_each", "prepend"]),
    ("C18", 2, "Given a list of integers, take the overlapping consecutive triples and mark the ends, returning (is_first, is_last, triple) for each triple (as lists).", ["mark_ends", "triplewise"]),
    ("C19", 2, "Given a list of integers, split it into balanced chunks of maximum size 2 and return the number of chunks.", ["ilen", "chunked_even"]),
    ("C20", 2, "Given a list of integers, return True if its last 3 elements are all unique, else False.", ["all_unique", "tail"]),
    ("C21", 2, "Given a list of integers, return how many elements are in the prefix taken while elements are < 5, including the first element >= 5.", ["ilen", "takewhile_inclusive"]),
    ("C22", 2, "Given a list of integers, deduplicate within a sliding window of 2, then return the first strictly positive surviving element, or -1 if none.", ["first_true", "unique_in_window"]),
    ("C23", 2, "Given a list of integers, keep the even elements (preserving order) and return the last 2 of them.", ["tail", "partition"]),
    ("C24", 2, "Given a list of integers, return the number of contiguous non-empty subslices.", ["ilen", "subslices"]),
]
C_ORACLE = {
    "C01": lambda xs: list(mi.repeat_each(xs, 2)),
    "C02": lambda xs: list(mi.prepend(0, xs)),
    "C03": lambda xs: list(mi.triplewise(xs)),
    "C04": lambda xs: list(mi.split_when(xs, lambda a, b: a > b)),
    "C05": lambda xs: list(mi.unique_in_window(xs, 3)),
    "C06": lambda xs: list(mi.duplicates_everseen(xs)),
    "C07": lambda xs: mi.all_unique(xs),
    "C08": lambda xs: list(mi.tail(3, xs)),
    "C09": lambda xs: mi.first_true(xs, default=-1, pred=lambda x: x > 0),
    "C10": lambda xs: list(mi.takewhile_inclusive(lambda x: x < 5, xs)),
    "C11": lambda xs: list(mi.chunked_even(list(xs), 3)),
    "C12": lambda xs: list(mi.iter_index(xs, 0)),
    "C13": lambda xs: mi.ilen(mi.split_when(xs, lambda a, b: a > b)),
    "C14": lambda xs: mi.ilen(mi.unique_in_window(xs, 3)),
    "C15": lambda xs: mi.is_sorted(mi.unique_in_window(xs, 2)),
    "C16": lambda xs: mi.ilen(mi.duplicates_everseen(xs)),
    "C17": lambda xs: list(mi.repeat_each(mi.prepend(0, xs), 2)),
    "C18": lambda xs: list(mi.mark_ends(mi.triplewise(xs))),
    "C19": lambda xs: mi.ilen(mi.chunked_even(list(xs), 2)),
    "C20": lambda xs: mi.all_unique(mi.tail(3, xs)),
    "C21": lambda xs: mi.ilen(mi.takewhile_inclusive(lambda x: x < 5, xs)),
    "C22": lambda xs: mi.first_true(mi.unique_in_window(xs, 2), default=-1, pred=lambda x: x > 0),
    "C23": lambda xs: list(mi.tail(2, mi.partition(lambda x: x % 2 == 0, xs)[1])),
    "C24": lambda xs: mi.ilen(mi.subslices(list(xs))),
}
C_MUT_TARGET = {
    "C01": "repeat_each", "C02": "prepend", "C03": "triplewise", "C04": "split_when",
    "C05": "unique_in_window", "C06": "duplicates_everseen", "C07": "all_unique", "C08": "tail",
    "C09": "first_true", "C10": "takewhile_inclusive", "C11": "chunked_even", "C12": "iter_index",
    "C13": "split_when", "C14": "unique_in_window", "C15": "unique_in_window", "C16": "duplicates_everseen",
    "C17": "prepend", "C18": "triplewise", "C19": "chunked_even", "C20": "tail",
    "C21": "takewhile_inclusive", "C22": "unique_in_window", "C23": "partition", "C24": "subslices",
}

order = {"M0": 0, "M1": 1, "M2": 2}
r_tasks = []
for tid, depth, spec in R_DEF:
    o = R_ORACLE[tid]
    r_tasks.append({
        "id": tid, "expected_depth": depth, "spec": spec,
        "train_examples": [{"input": x, "output": norm(o(list(x)))} for x in R_TRAIN],
        "hidden_tests": [{"input": x, "output": norm(o(list(x)))} for x in R_HIDDEN],
    })

c_tasks = []
for tid, depth, spec, req in C_DEF:
    o = C_ORACLE[tid]
    min_level = max((levels[f] for f in req), key=lambda l: order[l])
    c_tasks.append({
        "id": tid, "expected_depth": depth, "spec": spec,
        "canonical_primitives": req,
        "canonical_primitive_levels": {f: levels[f] for f in req},
        "min_M_level": min_level,
        "mutation_target": C_MUT_TARGET[tid],
        "train_examples": [{"input": x, "output": materialize(o(list(x)))} for x in C_TRAIN],
        "hidden_tests": [{"input": x, "output": materialize(o(list(x)))} for x in C_HIDDEN],
    })


def lib_metrics(names):
    n = len(names)
    sub = [meta[x] for x in names]
    k = sum(r["K_pass"] == "True" for r in sub) / n
    s = sum(float(r["S_combined"]) for r in sub) / n
    a = sum(r["A_any_verifiable_use"] == "True" for r in sub) / n
    mt = sum(int(r["mutants_tested"]) for r in sub)
    mk = sum(int(r["mutants_killed"]) for r in sub)
    return {
        "n": n, "K": round(k, 6), "S_mean_combined": round(s, 6),
        "S_weighted_mutation_kill_rate": round(mk / mt, 6) if mt else None,
        "A_any_verifiable_use": round(a, 6),
    }


lib = {lvl: lib_metrics(LEVEL_SETS[lvl]) for lvl in ("M0", "M1", "M2")}
for lvl in lib:
    lib[lvl]["M_rel"] = round(lib[lvl]["n"] / lib["M0"]["n"], 6)
    for key, rel in (("K", "K_rel"), ("S_mean_combined", "S_rel"), ("A_any_verifiable_use", "A_rel")):
        lib[lvl][rel] = round(lib[lvl][key] / lib["M0"][key], 6) if lib["M0"][key] else None

commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=str(REPO), text=True).strip()
funcs = []
for n in M2:
    r = meta[n]
    obj = getattr(mi, n)
    doc = obj.__doc__ or ""
    funcs.append({
        "name": n, "stratum": r["stratum"], "signature": f"{n}{r and ''}",
        "level_first_available": levels[n],
        "docstring_sha256": hashlib.sha256(doc.encode()).hexdigest(),
    })
import inspect
for f in funcs:
    try:
        f["signature"] = f"{f['name']}{inspect.signature(getattr(mi, f['name']))}"
    except Exception:
        f["signature"] = f"{f['name']}(...)"

prereg = {
    "created_at": datetime.now(timezone(timedelta(hours=-3))).strftime("%Y-%m-%d %H:%M:%S UTC-3"),
    "seed": SEED,
    "repository": "https://github.com/more-itertools/more-itertools",
    "commit_sha": commit,
    "more_itertools_version": getattr(mi, "__version__", "unknown"),
    "design": "{M0, M1, M2} x {R0, R1, R2} = 9 cells; R measured on independent pure-Python diagnostic bank; C on repository synthesis bank.",
    "M_levels": {
        lvl: {"count": len(LEVEL_SETS[lvl]), "functions": LEVEL_SETS[lvl]} for lvl in ("M0", "M1", "M2")
    },
    "M_split_method": "Per stratum, functions sorted alphabetically then shuffled with random.Random(f'{SEED}:{stratum}'); nested prefixes assigned by largest-remainder quotas for 16 and 33.",
    "M_stratum_allocation": stratum_alloc,
    "library_metrics_by_M_level": lib,
    "functions": funcs,
    "R_diagnostic_bank": {"count": len(r_tasks), "tasks": r_tasks},
    "C_synthesis_bank": {"count": len(c_tasks), "tasks": c_tasks},
    "grading_rules": {
        "R_pass": "defines solve(xs); no third-party imports; passes all 5 hidden tests",
        "C_pass": "hidden tests AND K (list vs one-shot generator equivalence; lazy outputs materialized) AND S (50 derandomized Hypothesis examples vs oracle + library-primitive mutation check) AND A (>=1 call to an allowed-M more_itertools function and no call to a more_itertools function outside the cell's M set)",
    },
}
(OUT / "grid_3x3_preregister.json").write_text(json.dumps(prereg, indent=2, ensure_ascii=False), encoding="utf-8")

print("commit", commit)
print("M0", len(M0), M0)
print("M1", len(M1))
print("M2", len(M2))
print("strata", json.dumps(stratum_alloc))
print("lib", json.dumps(lib, indent=1))
from collections import Counter
print("C min levels", Counter(t["min_M_level"] for t in c_tasks))
for t in c_tasks:
    print(t["id"], t["min_M_level"], t["canonical_primitive_levels"])
