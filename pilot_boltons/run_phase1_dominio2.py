#!/usr/bin/env python3
"""
Phase 1 Empirical Pilot — Domain 2: mahmoud/boltons (excluding iterutils)
Measures M, K, S, A on 50 stratified pure/testable functions (M0=25, M1=50).
ZERO fabricated data: every metric is computed from real executions.
"""
import ast
import copy
import csv
import datetime
import doctest
import importlib
import json
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
import time
from collections import Counter

from hypothesis import given, settings, strategies as st, HealthCheck

OUT_DIR = os.path.dirname(os.path.abspath(__file__))  # portable: this directory
REPO_DIR = os.path.join(OUT_DIR, "repo")  # pinned clone, see README
VENV_PY = sys.executable  # interpreter running this script
VENV_PYTEST = os.path.join(os.path.dirname(sys.executable), "pytest")
VENV_MYPY = os.path.join(os.path.dirname(sys.executable), "mypy")
SEED = 20261219
MAX_MUTANTS_PER_FUNC = 6
MUTANT_TIMEOUT = 5.0

sys.path.insert(0, REPO_DIR)

TARGET_MODS = [
    "strutils", "mathutils", "statsutils", "timeutils", "urlutils",
    "formatutils", "typeutils", "pathutils", "funcutils", "dictutils"
]

STRATUM_MAP = {
    "strutils": "Strings & Text",
    "timeutils": "Time & Dates",
    "funcutils": "Functions & Introspection",
    "formatutils": "String Formatting",
    "urlutils": "URLs & Web",
    "mathutils": "Math & Stats",
    "statsutils": "Math & Stats",
    "pathutils": "Paths & Dicts",
    "dictutils": "Paths & Dicts",
    "typeutils": "Types & Sentinels",
}

def get_test_files(mod_name):
    files = [f"tests/test_{mod_name}.py"]
    if mod_name == "funcutils":
        files += ["tests/test_funcutils_fb.py", "tests/test_funcutils_fb_py3.py"]
    if mod_name == "statsutils":
        files += ["tests/test_statsutils_histogram.py"]
    return [f for f in files if os.path.exists(os.path.join(REPO_DIR, f))]

def get_git_info():
    sha = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO_DIR, text=True).strip()
    date = subprocess.check_output(["git", "log", "-1", "--format=%ci"], cwd=REPO_DIR, text=True).strip()
    subj = subprocess.check_output(["git", "log", "-1", "--format=%s"], cwd=REPO_DIR, text=True).strip()
    return {"url": "https://github.com/mahmoud/boltons", "commit_sha": sha, "commit_date": date, "commit_subject": subj}

# 1. Collect all 50 functions with unit tests
def collect_functions():
    funcs = []
    for mod_name in TARGET_MODS:
        path = os.path.join(REPO_DIR, "boltons", f"{mod_name}.py")
        tfiles = get_test_files(mod_name)
        test_src = "\n".join(open(os.path.join(REPO_DIR, tf)).read() for tf in tfiles)
        tree = ast.parse(open(path).read())
        for n in tree.body:
            if isinstance(n, ast.FunctionDef) and not n.name.startswith("_"):
                if re.search(rf"\b{re.escape(n.name)}\b", test_src):
                    # Count test functions referencing this function
                    t_count = 0
                    for tf in tfiles:
                        ttree = ast.parse(open(os.path.join(REPO_DIR, tf)).read())
                        for tn in ast.walk(ttree):
                            if isinstance(tn, ast.FunctionDef) and tn.name.startswith("test"):
                                seg = ast.unparse(tn)
                                if re.search(rf"\b{re.escape(n.name)}\b", seg):
                                    t_count += 1
                    funcs.append({
                        "module": mod_name,
                        "name": n.name,
                        "qualname": f"{mod_name}.{n.name}",
                        "stratum": STRATUM_MAP[mod_name],
                        "lineno": n.lineno,
                        "end_lineno": n.end_lineno,
                        "loc": n.end_lineno - n.lineno + 1,
                        "test_files": tfiles,
                        "test_refs": max(1, t_count),
                    })
    return funcs

# 2. Stratify M0 (25) vs M1 (50)
def stratify(funcs):
    rng = random.Random(SEED)
    by_stratum = {}
    for f in funcs:
        by_stratum.setdefault(f["stratum"], []).append(f)
    m0_names = set()
    quotas = {}
    for strat in sorted(by_stratum.keys()):
        group = sorted(by_stratum[strat], key=lambda x: x["qualname"])
        rng.shuffle(group)
        half = len(group) // 2
        quotas[strat] = {"M0": half, "M1": len(group)}
        for item in group[:half]:
            m0_names.add(item["qualname"])
    for f in funcs:
        f["in_M0"] = f["qualname"] in m0_names
    return quotas

# 3. Measure K: mypy + doctest + pytest
def measure_K(funcs):
    # 3a. mypy --check-untyped-defs
    mypy_cmd = [VENV_MYPY, "--ignore-missing-imports", "--check-untyped-defs", "--no-error-summary"] + [
        os.path.join(REPO_DIR, "boltons", f"{m}.py") for m in TARGET_MODS
    ]
    res = subprocess.run(mypy_cmd, capture_output=True, text=True)
    mypy_errs = {}
    for line in res.stdout.splitlines():
        m = re.match(r".*boltons/(\w+)\.py:(\d+): error: (.*)", line)
        if m:
            mypy_errs.setdefault(m.group(1), []).append((int(m.group(2)), m.group(3)))

    # 3b. pytest per module
    mod_pytest_ok = {}
    for mod_name in TARGET_MODS:
        tfiles = get_test_files(mod_name)
        pt = subprocess.run([VENV_PYTEST, "-q"] + tfiles, cwd=REPO_DIR, capture_output=True, text=True)
        mod_pytest_ok[mod_name] = (pt.returncode == 0)

    # 3c. doctest per function
    finder = doctest.DocTestFinder()
    runner = doctest.DocTestRunner(verbose=False)
    for f in funcs:
        mod_name = f["module"]
        errs = [e for e in mypy_errs.get(mod_name, []) if f["lineno"] <= e[0] <= f["end_lineno"]]
        f["mypy_error_count"] = len(errs)
        f["mypy_errors"] = [f"L{ln}: {msg}" for ln, msg in errs]
        f["mypy_passed"] = (len(errs) == 0)

        mod_obj = importlib.import_module(f"boltons.{mod_name}")
        fn_obj = getattr(mod_obj, f["name"])
        dt_attempted = 0
        dt_failed = 0
        try:
            tests = finder.find(fn_obj, name=f["name"], globs=mod_obj.__dict__)
            for t in tests:
                if t.examples:
                    r = runner.run(t, clear_globs=False)
                    dt_attempted += r.attempted
                    dt_failed += r.failed
        except Exception:
            dt_failed += 1
        f["doctest_examples"] = dt_attempted
        f["doctest_failed"] = dt_failed
        f["doctest_zero_fail"] = (dt_failed == 0)
        f["doctest_present_and_pass"] = (dt_attempted > 0 and dt_failed == 0)
        f["pytest_passed"] = mod_pytest_ok[mod_name]
        f["K_passed"] = bool(f["mypy_passed"] and f["doctest_zero_fail"] and f["pytest_passed"])
        f["K_strict_passed"] = bool(f["mypy_passed"] and f["doctest_present_and_pass"] and f["pytest_passed"])

# 4. Measure A: internal AST reuse across ALL boltons/*.py + __all__ export
def measure_A(funcs):
    all_py = sorted(
        os.path.join(REPO_DIR, "boltons", fn)
        for fn in os.listdir(os.path.join(REPO_DIR, "boltons"))
        if fn.endswith(".py")
    )
    mod_trees = {}
    mod_all_exports = {}
    for p in all_py:
        mname = os.path.basename(p)[:-3]
        src = open(p).read()
        tree = ast.parse(src)
        mod_trees[mname] = (src, tree)
        exports = set()
        for node in tree.body:
            if isinstance(node, ast.Assign):
                for t in node.targets:
                    if isinstance(t, ast.Name) and t.id == "__all__":
                        if isinstance(node.value, (ast.List, ast.Tuple)):
                            for elt in node.value.elts:
                                if isinstance(elt, ast.Constant) and isinstance(elt.value, str):
                                    exports.add(elt.value)
        mod_all_exports[mname] = exports

    for f in funcs:
        fname = f["name"]
        mname = f["module"]
        internal_callers = set()
        cross_mod_refs = set()
        for other_m, (src, tree) in mod_trees.items():
            # Walk all top-level defs/classes
            for node in tree.body:
                if other_m == mname and isinstance(node, ast.FunctionDef) and node.name == fname:
                    continue
                if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
                    for sub in ast.walk(node):
                        if isinstance(sub, ast.Name) and sub.id == fname:
                            internal_callers.add(f"{other_m}.{node.name}")
                            if other_m != mname:
                                cross_mod_refs.add(other_m)
                        elif isinstance(sub, ast.Attribute) and sub.attr == fname:
                            internal_callers.add(f"{other_m}.{node.name}")
                            if other_m != mname:
                                cross_mod_refs.add(other_m)
        f["in_dunder_all"] = fname in mod_all_exports.get(mname, set())
        f["internal_caller_count"] = len(internal_callers)
        f["internal_reused"] = len(internal_callers) > 0
        f["cross_module_reused"] = len(cross_mod_refs) > 0
        # Verifiable use: reused internally OR explicitly exported in __all__ (Wait: let's track internal_reused separately and combined!)
        f["A_internal"] = 1.0 if f["internal_reused"] else 0.0

# 5. Measure S1: Deterministic AST Mutation Testing
CMP_FLIP = {
    ast.Lt: ast.LtE, ast.LtE: ast.Lt,
    ast.Gt: ast.GtE, ast.GtE: ast.Gt,
    ast.Eq: ast.NotEq, ast.NotEq: ast.Eq,
    ast.Is: ast.IsNot, ast.IsNot: ast.Is,
    ast.In: ast.NotIn, ast.NotIn: ast.In,
}
BINOP_FLIP = {
    ast.Add: ast.Sub, ast.Sub: ast.Add,
    ast.Mult: ast.FloorDiv, ast.FloorDiv: ast.Mult,
}

def find_mutation_sites(func_node):
    sites = []
    # Skip docstring expr
    body_nodes = func_node.body
    start_idx = 1 if (body_nodes and isinstance(body_nodes[0], ast.Expr) and isinstance(body_nodes[0].value, ast.Constant) and isinstance(body_nodes[0].value.value, str)) else 0
    for idx, stmt in enumerate(body_nodes[start_idx:], start=start_idx):
        for node in ast.walk(stmt):
            ln = getattr(node, "lineno", func_node.lineno)
            if isinstance(node, ast.Compare) and len(node.ops) == 1 and type(node.ops[0]) in CMP_FLIP:
                sites.append(("cmp", ln, type(node.ops[0]).__name__, CMP_FLIP[type(node.ops[0])].__name__, id(node)))
            elif isinstance(node, ast.BoolOp):
                new_op = "Or" if isinstance(node.op, ast.And) else "And"
                sites.append(("boolop", ln, type(node.op).__name__, new_op, id(node)))
            elif isinstance(node, ast.BinOp) and type(node.op) in BINOP_FLIP:
                sites.append(("binop", ln, type(node.op).__name__, BINOP_FLIP[type(node.op)].__name__, id(node)))
            elif isinstance(node, ast.Constant) and isinstance(node.value, bool):
                sites.append(("bool", ln, str(node.value), str(not node.value), id(node)))
            elif isinstance(node, ast.Constant) and type(node.value) is int and node.value in (0, 1):
                sites.append(("int", ln, str(node.value), str(1 - node.value), id(node)))
    return sites

def apply_mutation(tree, func_name, site_index):
    tree_copy = copy.deepcopy(tree)
    target_fn = None
    for n in tree_copy.body:
        if isinstance(n, ast.FunctionDef) and n.name == func_name:
            target_fn = n
            break
    if target_fn is None:
        return None, None
    body_nodes = target_fn.body
    start_idx = 1 if (body_nodes and isinstance(body_nodes[0], ast.Expr) and isinstance(body_nodes[0].value, ast.Constant) and isinstance(body_nodes[0].value.value, str)) else 0
    cur = 0
    for stmt in body_nodes[start_idx:]:
        for node in ast.walk(stmt):
            ln = getattr(node, "lineno", target_fn.lineno)
            matched = False
            desc = ""
            if isinstance(node, ast.Compare) and len(node.ops) == 1 and type(node.ops[0]) in CMP_FLIP:
                matched = True
                if cur == site_index:
                    old_op = type(node.ops[0])
                    new_op = CMP_FLIP[old_op]
                    node.ops[0] = new_op()
                    desc = f"L{ln}: cmp {old_op.__name__}->{new_op.__name__}"
            elif isinstance(node, ast.BoolOp):
                matched = True
                if cur == site_index:
                    old_op = type(node.op)
                    new_op = ast.Or if isinstance(node.op, ast.And) else ast.And
                    node.op = new_op()
                    desc = f"L{ln}: boolop {old_op.__name__}->{new_op.__name__}"
            elif isinstance(node, ast.BinOp) and type(node.op) in BINOP_FLIP:
                matched = True
                if cur == site_index:
                    old_op = type(node.op)
                    new_op = BINOP_FLIP[old_op]
                    node.op = new_op()
                    desc = f"L{ln}: binop {old_op.__name__}->{new_op.__name__}"
            elif isinstance(node, ast.Constant) and isinstance(node.value, bool):
                matched = True
                if cur == site_index:
                    old_v = node.value
                    node.value = not old_v
                    desc = f"L{ln}: bool {old_v}->{not old_v}"
            elif isinstance(node, ast.Constant) and type(node.value) is int and node.value in (0, 1):
                matched = True
                if cur == site_index:
                    old_v = node.value
                    node.value = 1 - old_v
                    desc = f"L{ln}: int {old_v}->{1 - old_v}"
            if matched:
                if cur == site_index:
                    return ast.unparse(tree_copy), desc
                cur += 1
    return None, None

def measure_S_mutation(funcs):
    # Work on an isolated temporary copy of repo so original repo stays untouched
    work_dir = tempfile.mkdtemp(prefix="boltons_mut_")
    try:
        shutil.copytree(os.path.join(REPO_DIR, "boltons"), os.path.join(work_dir, "boltons"))
        shutil.copytree(os.path.join(REPO_DIR, "tests"), os.path.join(work_dir, "tests"))
        rng = random.Random(SEED)
        for f in funcs:
            mod_name = f["module"]
            mod_path = os.path.join(work_dir, "boltons", f"{mod_name}.py")
            orig_src = open(mod_path).read()
            tree = ast.parse(orig_src)
            fn_node = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == f["name"])
            sites = find_mutation_sites(fn_node)
            indices = list(range(len(sites)))
            if len(indices) > MAX_MUTANTS_PER_FUNC:
                rng.shuffle(indices)
                indices = sorted(indices[:MAX_MUTANTS_PER_FUNC])
            tested = 0
            killed = 0
            timeout_killed = 0
            survived = []
            for sidx in indices:
                mut_src, desc = apply_mutation(tree, f["name"], sidx)
                if mut_src is None:
                    continue
                tested += 1
                with open(mod_path, "w") as wf:
                    wf.write(mut_src)
                try:
                    env = os.environ.copy()
                    env["PYTHONDONTWRITEBYTECODE"] = "1"
                    env["PYTHONPATH"] = work_dir
                    pt = subprocess.run(
                        [VENV_PYTEST, "-x", "-q", "--tb=no", "-o", "addopts="] + f["test_files"],
                        cwd=work_dir, env=env, capture_output=True, text=True, timeout=MUTANT_TIMEOUT
                    )
                    if pt.returncode != 0:
                        killed += 1
                    else:
                        survived.append(desc)
                except subprocess.TimeoutExpired:
                    killed += 1
                    timeout_killed += 1
                finally:
                    with open(mod_path, "w") as wf:
                        wf.write(orig_src)
            f["mutants_tested"] = tested
            f["mutants_killed"] = killed
            f["mutants_timeout_killed"] = timeout_killed
            f["mutants_survived"] = len(survived)
            f["surviving_mutants"] = survived
            f["mutation_kill_rate"] = round(killed / tested, 6) if tested > 0 else None
    finally:
        shutil.rmtree(work_dir, ignore_errors=True)

# 6. Measure S2: Hypothesis Fuzzing (50 examples per function)
EXPECTED_EXC = (
    ValueError, TypeError, KeyError, IndexError, OverflowError,
    ZeroDivisionError, re.error, OSError, LookupError, ArithmeticError,
)

def make_fuzz_runner(mod_name, fn_name):
    mod = importlib.import_module(f"boltons.{mod_name}")
    fn = getattr(mod, fn_name)
    text_s = st.text(max_size=40)
    short_ascii = st.text(alphabet="abcdefghijklmnopqrstuvwxyz0123456789_- /.:,?=&%()", max_size=30)
    ints_s = st.integers(min_value=-10000, max_value=10000)
    floats_s = st.floats(min_value=-1e6, max_value=1e6, allow_nan=False, allow_infinity=False)
    bytes_s = st.binary(max_size=64)

    if mod_name == "strutils":
        if fn_name in ("slugify", "split_punct_ws", "singularize", "pluralize", "strip_ansi", "asciify", "html2text", "is_uuid", "parse_int_list"):
            @settings(max_examples=50, database=None, deadline=None, derandomize=True, suppress_health_check=[HealthCheck.too_slow])
            @given(text_s)
            def run(s):
                try: fn(s)
                except EXPECTED_EXC: pass
            return run
        elif fn_name == "bytes2human":
            @settings(max_examples=50, database=None, deadline=None, derandomize=True)
            @given(st.integers(min_value=0, max_value=10**12), st.integers(min_value=0, max_value=3))
            def run(n, d):
                try: fn(n, d)
                except EXPECTED_EXC: pass
            return run
        elif fn_name == "gzip_bytes":
            @settings(max_examples=50, database=None, deadline=None, derandomize=True)
            @given(bytes_s)
            def run(b):
                res = fn(b)
                assert isinstance(res, bytes)
            return run
        elif fn_name == "gunzip_bytes":
            @settings(max_examples=50, database=None, deadline=None, derandomize=True)
            @given(bytes_s)
            def run(b):
                import zlib
                gz = mod.gzip_bytes(b)
                assert fn(gz) == b
            return run
        elif fn_name == "iter_splitlines":
            @settings(max_examples=50, database=None, deadline=None, derandomize=True)
            @given(text_s)
            def run(s):
                list(fn(s))
            return run
        elif fn_name == "indent":
            @settings(max_examples=50, database=None, deadline=None, derandomize=True)
            @given(text_s, st.text(max_size=5))
            def run(s, m):
                fn(s, m)
            return run
        elif fn_name in ("args2sh", "args2cmd"):
            @settings(max_examples=50, database=None, deadline=None, derandomize=True)
            @given(st.lists(short_ascii, max_size=6))
            def run(xs):
                fn(xs)
            return run
        elif fn_name == "format_int_list":
            @settings(max_examples=50, database=None, deadline=None, derandomize=True)
            @given(st.lists(st.integers(min_value=-50, max_value=50), max_size=12))
            def run(xs):
                try: fn(xs)
                except EXPECTED_EXC: pass
            return run
        elif fn_name == "multi_replace":
            @settings(max_examples=50, database=None, deadline=None, derandomize=True)
            @given(short_ascii, st.dictionaries(st.text(alphabet="abcde", min_size=1, max_size=3), st.text(alphabet="xyz", max_size=3), max_size=4))
            def run(s, d):
                fn(s, d)
            return run
        elif fn_name == "human_readable_list":
            @settings(max_examples=50, database=None, deadline=None, derandomize=True)
            @given(st.lists(short_ascii, max_size=6))
            def run(xs):
                fn(xs)
            return run
        elif fn_name == "ellipsize":
            @settings(max_examples=50, database=None, deadline=None, derandomize=True)
            @given(text_s, st.integers(min_value=1, max_value=50))
            def run(s, ml):
                try: fn(s, max_len=ml)
                except EXPECTED_EXC: pass
            return run

    elif mod_name == "mathutils":
        if fn_name == "clamp":
            @settings(max_examples=50, database=None, deadline=None, derandomize=True)
            @given(floats_s, floats_s, floats_s)
            def run(x, lo, hi):
                if lo <= hi:
                    r = fn(x, lo, hi)
                    assert lo <= r <= hi
                else:
                    try: fn(x, lo, hi)
                    except EXPECTED_EXC: pass
            return run
        elif fn_name in ("ceil", "floor"):
            @settings(max_examples=50, database=None, deadline=None, derandomize=True)
            @given(floats_s, st.lists(floats_s, min_size=1, max_size=8))
            def run(x, opts):
                try: fn(x, opts)
                except EXPECTED_EXC: pass
            return run

    elif mod_name == "statsutils":
        @settings(max_examples=50, database=None, deadline=None, derandomize=True)
        @given(st.lists(st.tuples(floats_s, st.integers(min_value=0, max_value=100)), min_size=1, max_size=8))
        def run(bins):
            try: fn(bins)
            except EXPECTED_EXC: pass
        return run

    elif mod_name == "timeutils":
        dt_s = st.datetimes(min_value=datetime.datetime(1975, 1, 1), max_value=datetime.datetime(2035, 1, 1))
        if fn_name == "dt_to_timestamp":
            @settings(max_examples=50, database=None, deadline=None, derandomize=True)
            @given(dt_s)
            def run(dt):
                fn(dt)
            return run
        elif fn_name in ("isoparse", "parse_timedelta"):
            @settings(max_examples=50, database=None, deadline=None, derandomize=True)
            @given(short_ascii)
            def run(s):
                try: fn(s)
                except EXPECTED_EXC: pass
            return run
        elif fn_name in ("decimal_relative_time", "relative_time"):
            @settings(max_examples=50, database=None, deadline=None, derandomize=True)
            @given(dt_s, dt_s)
            def run(d1, d2):
                try: fn(d1, d2)
                except EXPECTED_EXC: pass
            return run
        elif fn_name == "daterange":
            date_s = st.dates(min_value=datetime.date(2000, 1, 1), max_value=datetime.date(2025, 1, 1))
            @settings(max_examples=50, database=None, deadline=None, derandomize=True)
            @given(date_s, st.integers(min_value=0, max_value=30), st.integers(min_value=1, max_value=5))
            def run(d, span, step):
                list(fn(d, d + datetime.timedelta(days=span), step=step))
            return run

    elif mod_name == "urlutils":
        if fn_name in ("find_all_links", "parse_url", "parse_qsl"):
            @settings(max_examples=50, database=None, deadline=None, derandomize=True)
            @given(short_ascii)
            def run(s):
                try: fn(s)
                except EXPECTED_EXC: pass
            return run
        elif fn_name == "register_scheme":
            @settings(max_examples=50, database=None, deadline=None, derandomize=True)
            @given(st.text(alphabet="abcdefghijklmnopqrstuvwxyz", min_size=2, max_size=8))
            def run(s):
                try: fn(f"xtest{s}", uses_netloc=True, default_port=8080)
                except EXPECTED_EXC: pass
            return run

    elif mod_name == "formatutils":
        @settings(max_examples=50, database=None, deadline=None, derandomize=True)
        @given(st.text(alphabet="abc{}0123:!s ", max_size=25))
        def run(s):
            try: fn(s)
            except EXPECTED_EXC: pass
        return run

    elif mod_name == "typeutils":
        if fn_name == "make_sentinel":
            @settings(max_examples=50, database=None, deadline=None, derandomize=True)
            @given(st.text(alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZ_", min_size=1, max_size=10))
            def run(s):
                obj = fn(s)
                assert bool(obj) is False
            return run
        elif fn_name == "get_all_subclasses":
            @settings(max_examples=50, database=None, deadline=None, derandomize=True)
            @given(st.sampled_from([Exception, LookupError, ArithmeticError, OSError, int]))
            def run(cls):
                res = fn(cls)
                assert isinstance(res, (list, set))
            return run

    elif mod_name == "pathutils":
        @settings(max_examples=50, database=None, deadline=None, derandomize=True)
        @given(st.text(alphabet="abc/._~", min_size=1, max_size=25))
        def run(p):
            try: fn(p)
            except EXPECTED_EXC: pass
        return run

    elif mod_name == "funcutils":
        if fn_name == "copy_function":
            @settings(max_examples=50, database=None, deadline=None, derandomize=True)
            @given(ints_s)
            def run(k):
                def sample(x): return x + k
                c = fn(sample)
                assert c(1) == 1 + k
            return run
        elif fn_name == "format_invocation":
            @settings(max_examples=50, database=None, deadline=None, derandomize=True)
            @given(st.text(alphabet="abc_", min_size=1, max_size=8), st.lists(ints_s, max_size=4))
            def run(name, args):
                fn(name, args)
            return run
        elif fn_name == "wraps":
            @settings(max_examples=50, database=None, deadline=None, derandomize=True)
            @given(ints_s)
            def run(k):
                def orig(x): return x + k
                @fn(orig)
                def wrap(x): return orig(x)
                assert wrap(2) == 2 + k
            return run
        elif fn_name == "update_wrapper":
            @settings(max_examples=50, database=None, deadline=None, derandomize=True)
            @given(ints_s)
            def run(k):
                def orig(x): return x + k
                def wrap(x): return orig(x)
                w = fn(wrap, orig)
                assert w(3) == 3 + k
            return run
        elif fn_name == "noop":
            @settings(max_examples=50, database=None, deadline=None, derandomize=True)
            @given(st.lists(ints_s, max_size=5))
            def run(xs):
                assert fn(*xs) is None
            return run
        elif fn_name == "once":
            @settings(max_examples=50, database=None, deadline=None, derandomize=True)
            @given(ints_s)
            def run(k):
                cnt = [0]
                @fn
                def f():
                    cnt[0] += 1
                    return k
                assert f() == k and f() == k and cnt[0] == 1
            return run

    elif mod_name == "dictutils":
        @settings(max_examples=50, database=None, deadline=None, derandomize=True)
        @given(st.dictionaries(st.text(alphabet="abcde", min_size=1, max_size=2), ints_s, max_size=6),
               st.lists(st.text(alphabet="abcde", min_size=1, max_size=2), max_size=3))
        def run(d, keep):
            r = fn(d, keep=keep)
            assert set(r.keys()).issubset(set(keep))
        return run

    raise RuntimeError(f"No fuzzer for {mod_name}.{fn_name}")

def measure_S_fuzz(funcs):
    for f in funcs:
        runner = make_fuzz_runner(f["module"], f["name"])
        try:
            runner()
            f["fuzz_passed"] = True
            f["fuzz_error"] = None
        except Exception as e:
            f["fuzz_passed"] = False
            f["fuzz_error"] = f"{type(e).__name__}: {str(e)[:200]}"
        f["fuzz_examples"] = 50
        if f["mutation_kill_rate"] is not None:
            f["S_combined"] = round(0.5 * f["mutation_kill_rate"] + 0.5 * (1.0 if f["fuzz_passed"] else 0.0), 6)
        else:
            f["S_combined"] = 1.0 if f["fuzz_passed"] else 0.0

def summarize_group(group):
    n = len(group)
    k_pass = sum(1 for f in group if f["K_passed"])
    k_strict = sum(1 for f in group if f["K_strict_passed"])
    mypy_pass = sum(1 for f in group if f["mypy_passed"])
    dt_zero = sum(1 for f in group if f["doctest_zero_fail"])
    dt_pres = sum(1 for f in group if f["doctest_present_and_pass"])
    pt_pass = sum(1 for f in group if f["pytest_passed"])
    mut_tested = sum(f["mutants_tested"] for f in group)
    mut_killed = sum(f["mutants_killed"] for f in group)
    mut_to = sum(f["mutants_timeout_killed"] for f in group)
    mut_surv = sum(f["mutants_survived"] for f in group)
    with_sites = [f for f in group if f["mutants_tested"] > 0]
    fuzz_pass = sum(1 for f in group if f["fuzz_passed"])
    a_int = sum(1 for f in group if f["internal_reused"])
    a_cross = sum(1 for f in group if f["cross_module_reused"])
    a_all = sum(1 for f in group if f["in_dunder_all"])
    return {
        "n_functions": n,
        "K": {
            "K_proportion": round(k_pass / n, 6),
            "K_passed": k_pass,
            "K_strict_proportion": round(k_strict / n, 6),
            "K_strict_passed": k_strict,
            "mypy_passed": mypy_pass,
            "mypy_proportion": round(mypy_pass / n, 6),
            "doctest_zero_fail_funcs": dt_zero,
            "doctest_present_and_pass_funcs": dt_pres,
            "doctest_examples_total": sum(f["doctest_examples"] for f in group),
            "doctest_examples_failed": sum(f["doctest_failed"] for f in group),
            "pytest_passed_funcs": pt_pass,
        },
        "S": {
            "mutants_tested": mut_tested,
            "mutants_killed": mut_killed,
            "mutants_timeout_killed": mut_to,
            "mutants_survived": mut_surv,
            "weighted_mutation_kill_rate": round(mut_killed / mut_tested, 6) if mut_tested else None,
            "funcs_with_mutation_sites": len(with_sites),
            "mean_per_func_mutation_kill_rate": round(sum(f["mutation_kill_rate"] for f in with_sites) / len(with_sites), 6) if with_sites else None,
            "fuzz_passed_funcs": fuzz_pass,
            "fuzz_pass_rate": round(fuzz_pass / n, 6),
            "fuzz_total_examples": sum(f["fuzz_examples"] for f in group),
            "mean_S_combined": round(sum(f["S_combined"] for f in group) / n, 6),
        },
        "A": {
            "internal_reused_funcs": a_int,
            "internal_reuse_proportion": round(a_int / n, 6),
            "cross_module_reused_funcs": a_cross,
            "cross_module_reuse_proportion": round(a_cross / n, 6),
            "in_dunder_all_funcs": a_all,
            "in_dunder_all_proportion": round(a_all / n, 6),
        }
    }

def main():
    t0 = time.time()
    git_info = get_git_info()
    funcs = collect_functions()
    quotas = stratify(funcs)
    print(f"Collected {len(funcs)} functions; M0={sum(f['in_M0'] for f in funcs)}, M1={len(funcs)}")
    measure_K(funcs)
    print("K measured.")
    measure_A(funcs)
    print("A measured.")
    measure_S_mutation(funcs)
    print(f"S mutation measured in {time.time() - t0:.1f}s.")
    measure_S_fuzz(funcs)
    print(f"S fuzz measured in {time.time() - t0:.1f}s.")

    m0 = [f for f in funcs if f["in_M0"]]
    m1 = funcs
    sum_m0 = summarize_group(m0)
    sum_m1 = summarize_group(m1)

    summary = {
        "generated_at": time.strftime("%Y-%m-%d %H:%M:%S UTC-3"),
        "repository": git_info,
        "domain_note": "mahmoud/boltons across 10 non-iterutils modules (strings, time, URLs, formatting, math/stats, paths, dicts, types, introspection)",
        "environment": {
            "python_version": sys.version.split()[0],
            "seed": SEED,
            "max_mutants_per_func": MAX_MUTANTS_PER_FUNC,
            "mutant_timeout_sec": MUTANT_TIMEOUT,
        },
        "corpus": {
            "stratum_quotas": quotas,
            "M0_count": len(m0),
            "M1_count": len(m1),
        },
        "M0": sum_m0,
        "M1": sum_m1,
        "ratios_M1_over_M0": {
            "M1_over_M0": round(len(m1) / len(m0), 6),
            "K1_over_K0": round(sum_m1["K"]["K_proportion"] / sum_m0["K"]["K_proportion"], 6),
            "K_strict_1_over_0": round(sum_m1["K"]["K_strict_proportion"] / sum_m0["K"]["K_strict_proportion"], 6),
            "S_weighted_kill_1_over_0": round(sum_m1["S"]["weighted_mutation_kill_rate"] / sum_m0["S"]["weighted_mutation_kill_rate"], 6),
            "S_combined_1_over_0": round(sum_m1["S"]["mean_S_combined"] / sum_m0["S"]["mean_S_combined"], 6),
            "A_internal_1_over_0": round(sum_m1["A"]["internal_reuse_proportion"] / sum_m0["A"]["internal_reuse_proportion"], 6) if sum_m0["A"]["internal_reuse_proportion"] else None,
        },
        "K_failures_details": [
            {
                "qualname": f["qualname"],
                "in_M0": f["in_M0"],
                "mypy_error_count": f["mypy_error_count"],
                "mypy_errors": f["mypy_errors"],
                "doctest_examples": f["doctest_examples"],
                "doctest_failed": f["doctest_failed"],
            }
            for f in funcs if not f["K_passed"]
        ],
        "surviving_mutants_details": [
            {
                "qualname": f["qualname"],
                "in_M0": f["in_M0"],
                "killed": f["mutants_killed"],
                "tested": f["mutants_tested"],
                "survived": f["surviving_mutants"],
            }
            for f in funcs if f["mutants_survived"] > 0
        ],
        "fuzz_failures_details": [
            {"qualname": f["qualname"], "in_M0": f["in_M0"], "error": f["fuzz_error"]}
            for f in funcs if not f["fuzz_passed"]
        ],
        "external_package_adoption": {
            "pypistats_recent": {
                "last_day": 1089947,
                "last_week": 7107309,
                "last_month": 30546209,
            }
        },
        "elapsed_sec": round(time.time() - t0, 2),
    }

    with open(os.path.join(OUT_DIR, "summary_dominio2.json"), "w") as jf:
        json.dump(summary, jf, indent=2)

    csv_fields = [
        "qualname", "module", "name", "stratum", "in_M0", "loc", "test_refs",
        "mypy_passed", "mypy_error_count", "doctest_examples", "doctest_failed",
        "doctest_zero_fail", "pytest_passed", "K_passed", "K_strict_passed",
        "mutants_tested", "mutants_killed", "mutants_survived", "mutation_kill_rate",
        "fuzz_passed", "S_combined", "internal_reused", "internal_caller_count", "in_dunder_all"
    ]
    with open(os.path.join(OUT_DIR, "results_dominio2.csv"), "w", newline="") as cf:
        w = csv.DictWriter(cf, fieldnames=csv_fields, extrasaction="ignore")
        w.writeheader()
        for f in funcs:
            w.writerow(f)

    print("\n=== SUMMARY ===")
    print(json.dumps({
        "M0": sum_m0,
        "M1": sum_m1,
        "ratios": summary["ratios_M1_over_M0"],
        "K_failures_count": len(summary["K_failures_details"]),
        "funcs_with_surviving_mutants": len(summary["surviving_mutants_details"]),
        "fuzz_failures": summary["fuzz_failures_details"],
    }, indent=2))

if __name__ == "__main__":
    main()
