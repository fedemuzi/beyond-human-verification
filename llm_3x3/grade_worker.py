#!/usr/bin/env python3
"""Grading worker (runs in an isolated subprocess). Reads a JSON job on stdin, prints JSON result.

Job: {"bank": "R"|"C", "task_id": str, "code": str, "allowed": [names] | null}
"""
import ast
import copy
import importlib
import itertools
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "pilot_more_itertools"  # pinned clone lives in pilot_more_itertools/repo
sys.path.insert(0, str(BASE / "repo"))
sys.path.insert(0, str(BASE))

import more_itertools as mi  # noqa: E402
import run_fase2 as f2  # noqa: E402  (reuse Phase 2 oracles exactly)

PREREG = json.loads((HERE / "grid_3x3_preregister.json").read_text(encoding="utf-8"))
ALL_50 = set(PREREG["M_levels"]["M2"]["functions"])
FUZZ_EXAMPLES = 50

R_ORACLE = dict(f2.R_ORACLE) if hasattr(f2, "R_ORACLE") else None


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
    if hasattr(res, "__iter__"):
        out = []
        for i, item in enumerate(res):
            if i >= limit:
                raise RuntimeError("output iterator too long")
            out.append(item)
        return norm(out)
    return norm(res)


def get_oracles(bank):
    if bank == "R":
        tasks = {t[0]: t[3] for t in f2.build_r_tasks()}
        # build_r_tasks stores oracle? It stores train/hidden pairs only; rebuild lambdas instead.
        return None
    return None


def oracles_from_prereg(bank):
    key = "R_diagnostic_bank" if bank == "R" else "C_synthesis_bank"
    out = {}
    for t in PREREG[key]["tasks"]:
        table = {}
        for ex in t["train_examples"] + t["hidden_tests"]:
            table[tuple(ex["input"])] = ex["output"]
        out[t["id"]] = (t, table)
    return out


def extract_code(text):
    import re
    blocks = re.findall(r"\x60\x60\x60(?:python|py)?\s*\n(.*?)(?:\x60\x60\x60|$)", text, flags=re.S)
    if blocks:
        return blocks[0]
    return text


def check_imports(tree, bank, allowed):
    """Return (ok, reason). R: stdlib only, no more_itertools. C: stdlib + more_itertools only."""
    stdlib = set(sys.stdlib_module_names)
    for node in ast.walk(tree):
        mods = []
        if isinstance(node, ast.Import):
            mods = [a.name.split(".")[0] for a in node.names]
        elif isinstance(node, ast.ImportFrom):
            mods = [(node.module or "").split(".")[0]]
        for m in mods:
            if m == "more_itertools":
                if bank == "R":
                    return False, "R task imports more_itertools"
                continue
            if m not in stdlib:
                return False, "non-stdlib import: " + m
    return True, ""


def mi_usage(tree):
    """Names of more_itertools public functions referenced by the candidate."""
    public = set(dir(mi))
    module_aliases = set()
    direct = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                if a.name.split(".")[0] == "more_itertools":
                    module_aliases.add(a.asname or "more_itertools")
        elif isinstance(node, ast.ImportFrom) and (node.module or "").split(".")[0] == "more_itertools":
            for a in node.names:
                direct[a.asname or a.name] = a.name
    used = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id in module_aliases:
            if node.attr in public:
                used.add(node.attr)
        elif isinstance(node, ast.Name) and node.id in direct:
            used.add(direct[node.id])
        elif isinstance(node, ast.Attribute) and isinstance(node.value, ast.Attribute):
            pass
    # also catch direct imports that are merely referenced (conservative: count imported+referenced only)
    return used


def load_solution(code):
    ns = {"__name__": "candidate"}
    exec(compile(code, "<candidate>", "exec"), ns)
    fn = ns.get("solve")
    if not callable(fn):
        raise ValueError("no callable solve(xs) defined")
    return fn


def run_pairs(fn, tests):
    for ex in tests:
        try:
            got = materialize(fn(list(ex["input"])))
        except Exception as e:
            return False, "exception on " + repr(ex["input"]) + ": " + type(e).__name__ + ": " + str(e)[:200]
        if got != ex["output"]:
            return False, "wrong output on " + repr(ex["input"]) + ": got " + repr(got)[:200] + " expected " + repr(ex["output"])[:200]
    return True, ""


def check_k(fn, tests):
    for ex in tests:
        try:
            a = materialize(fn(list(ex["input"])))
            b = materialize(fn((x for x in ex["input"])))
        except Exception as e:
            return False, "K exception: " + type(e).__name__
        if a != b:
            return False, "list vs generator mismatch on " + repr(ex["input"])
    return True, ""


def check_fuzz(fn, table):
    from hypothesis import given, settings, strategies as st, HealthCheck
    fails = []

    @settings(max_examples=FUZZ_EXAMPLES, derandomize=True, deadline=None,
              suppress_health_check=[HealthCheck.too_slow, HealthCheck.filter_too_much])
    @given(xs=st.lists(st.integers(-10, 10), min_size=0, max_size=8))
    def prop(xs):
        try:
            got = materialize(fn(list(xs)))
        except Exception as e:
            fails.append("exception " + type(e).__name__ + " on " + repr(xs))
            raise AssertionError(fails[-1])
        if tuple(xs) in table and got != table[tuple(xs)]:
            fails.append("oracle mismatch on " + repr(xs))
            raise AssertionError(fails[-1])
        try:
            got_g = materialize(fn((x for x in xs)))
        except Exception as e:
            fails.append("generator exception " + type(e).__name__)
            raise AssertionError(fails[-1])
        if got_g != got:
            fails.append("list/generator mismatch on " + repr(xs))
            raise AssertionError(fails[-1])

    try:
        prop()
        return True, ""
    except Exception as e:
        return False, (fails[-1] if fails else type(e).__name__ + ": " + str(e)[:200])


CMP_SWAPS = {ast.Lt: ast.LtE, ast.LtE: ast.Lt, ast.Gt: ast.GtE, ast.GtE: ast.Gt,
             ast.Eq: ast.NotEq, ast.NotEq: ast.Eq}
BIN_SWAPS = {ast.Add: ast.Sub, ast.Sub: ast.Add}


def library_mutants(fname, max_mutants=3):
    """Deterministic AST mutants (unparsed source) of a library function from the pinned repo."""
    src_file = None
    for cand in ("more_itertools/more.py", "more_itertools/recipes.py"):
        tree = ast.parse((BASE / "repo" / cand).read_text(encoding="utf-8"))
        for n in tree.body:
            if isinstance(n, ast.FunctionDef) and n.name == fname:
                src_file, node = cand, n
                break
        if src_file:
            break
    if not src_file:
        return None, []
    doc = None
    if node.body and isinstance(node.body[0], ast.Expr) and isinstance(getattr(node.body[0], "value", None), ast.Constant):
        doc = node.body[0].value
    mutants = []
    for sub in ast.walk(node):
        if sub is doc:
            continue
        if isinstance(sub, ast.Compare):
            for i, op in enumerate(sub.ops):
                if type(op) in CMP_SWAPS:
                    mutants.append(("cmp", sub.lineno, i, CMP_SWAPS[type(op)]))
        elif isinstance(sub, ast.BinOp) and type(sub.op) in BIN_SWAPS:
            mutants.append(("bin", sub.lineno, None, BIN_SWAPS[type(sub.op)]))
        elif isinstance(sub, ast.Constant) and type(sub.value) is int and sub.value in (0, 1):
            mutants.append(("int", sub.lineno, sub.col_offset, 1 - sub.value))
    out = []
    for kind, lineno, extra, repl in mutants[:max_mutants]:
        m = copy.deepcopy(node)
        for sub in ast.walk(m):
            if getattr(sub, "lineno", None) != lineno:
                continue
            if kind == "cmp" and isinstance(sub, ast.Compare) and extra < len(sub.ops) and type(sub.ops[extra]) in CMP_SWAPS and CMP_SWAPS[type(sub.ops[extra])] is repl:
                sub.ops[extra] = repl()
                break
            if kind == "bin" and isinstance(sub, ast.BinOp) and type(sub.op) in BIN_SWAPS and BIN_SWAPS[type(sub.op)] is repl:
                sub.op = repl()
                break
            if kind == "int" and isinstance(sub, ast.Constant) and sub.col_offset == extra and type(sub.value) is int and sub.value in (0, 1):
                sub.value = repl
                break
        ast.fix_missing_locations(m)
        out.append(ast.unparse(m))
    modname = "more_itertools.more" if src_file.endswith("more.py") else "more_itertools.recipes"
    return modname, out


def candidate_mutants(code, max_mutants=5):
    """Deterministic AST mutants of the candidate solution itself (comparisons, +/- and -/+ swaps,
    boolean and/or swaps, integer constants n -> n+1 and n -> n-1, True/False flips)."""
    tree = ast.parse(code)
    sites = []
    counter = [0]

    def nid():
        counter[0] += 1
        return counter[0] - 1

    for node in ast.walk(tree):
        idx = nid()
        node._mid = idx
    # assign ids in walk order deterministically
    for node in ast.walk(tree):
        if isinstance(node, ast.Compare):
            for i, op in enumerate(node.ops):
                if type(op) in CMP_SWAPS:
                    sites.append((node._mid, "cmp", i, CMP_SWAPS[type(op)]))
        elif isinstance(node, ast.BinOp) and type(node.op) in BIN_SWAPS:
            sites.append((node._mid, "bin", None, BIN_SWAPS[type(node.op)]))
        elif isinstance(node, ast.BoolOp):
            sites.append((node._mid, "bool", None, ast.Or if isinstance(node.op, ast.And) else ast.And))
        elif isinstance(node, ast.Constant) and type(node.value) is bool:
            sites.append((node._mid, "const", None, not node.value))
        elif isinstance(node, ast.Constant) and type(node.value) is int:
            sites.append((node._mid, "const", None, node.value + 1))
            if node.value - 1 >= 0:
                sites.append((node._mid, "const", None, node.value - 1))
    out = []
    for mid, kind, extra, repl in sites[:max_mutants]:
        m = ast.parse(code)
        for i, node in enumerate(ast.walk(m)):
            if i != mid:
                continue
            if kind == "cmp":
                node.ops[extra] = repl()
            elif kind in ("bin", "bool"):
                node.op = repl()
            elif kind == "const":
                node.value = repl
            break
        ast.fix_missing_locations(m)
        out.append(ast.unparse(m))
    return out


def check_mutation(code, tests):
    """Mutate the candidate; a mutant is killed if it fails any train/hidden test or raises.
    Passes if there are no mutable sites, or at least one mutant is killed."""
    muts = candidate_mutants(code)
    if not muts:
        return True, "no_candidate_mutants", 0, 0
    killed = 0
    for msrc in muts:
        try:
            fn = load_solution(msrc)
            ok, _ = run_pairs(fn, tests)
        except Exception:
            ok = False
        if not ok:
            killed += 1
    return killed > 0, "", killed, len(muts)


def main():
    job = json.loads(sys.stdin.read())
    bank, tid, raw = job["bank"], job["task_id"], job["code"]
    allowed = set(job.get("allowed") or [])
    bank_tasks = oracles_from_prereg(bank)
    task, table = bank_tasks[tid]
    tests_hidden = task["hidden_tests"]
    tests_all = task["train_examples"] + task["hidden_tests"]
    res = {"task_id": tid, "bank": bank, "parsed": False, "imports_ok": False, "defines_solve": False,
           "hidden_pass": False, "K_pass": False, "S_fuzz_pass": None, "S_mutation_pass": None,
           "S_pass": None, "A_pass": None, "used_more_itertools": [], "outside_allowed": [], "pass": False,
           "notes": []}
    code = extract_code(raw)
    res["extracted_code"] = code
    try:
        tree = ast.parse(code)
        res["parsed"] = True
    except SyntaxError as e:
        res["notes"].append("syntax error: " + str(e)[:200])
        print(json.dumps(res))
        return
    ok, why = check_imports(tree, bank, allowed)
    res["imports_ok"] = ok
    if not ok:
        res["notes"].append(why)
        print(json.dumps(res))
        return
    try:
        fn = load_solution(code)
        res["defines_solve"] = True
    except Exception as e:
        res["notes"].append("load failed: " + type(e).__name__ + ": " + str(e)[:200])
        print(json.dumps(res))
        return
    hp, why = run_pairs(fn, tests_hidden)
    res["hidden_pass"] = hp
    if why:
        res["notes"].append(why)
    if bank == "R":
        res["pass"] = bool(hp)
        print(json.dumps(res))
        return
    kp, why = check_k(fn, tests_all)
    res["K_pass"] = kp
    if why:
        res["notes"].append(why)
    fp, why = check_fuzz(fn, table)
    res["S_fuzz_pass"] = fp
    if why:
        res["notes"].append("fuzz: " + why)
    used = mi_usage(tree)
    res["used_more_itertools"] = sorted(used)
    outside = sorted(u for u in used if u not in allowed)
    res["outside_allowed"] = outside
    res["A_pass"] = bool(used & allowed) and not outside
    if hp:
        mp, why, killed, tested = check_mutation(code, tests_all)
        res["S_mutation_pass"] = mp
        res["S_mutation_killed"] = killed
        res["S_mutation_tested"] = tested
        if why:
            res["notes"].append(why)
    else:
        res["S_mutation_pass"] = False
    res["S_pass"] = bool(fp and res["S_mutation_pass"])
    res["pass"] = bool(hp and kp and res["S_pass"] and res["A_pass"])
    print(json.dumps(res))


if __name__ == "__main__":
    main()
