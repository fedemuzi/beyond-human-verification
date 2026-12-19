#!/usr/bin/env python3
"""
Step 2 (M), Step 3 (K), and Step 5 (A) for the 50-function empirical pilot on more-itertools.
Zero fabricated data: every metric comes directly from AST inspection, mypy, doctest, pytest, and real dependency analysis.
"""
import ast
import doctest
import inspect
import json
import os
import random
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

import more_itertools

SEED = 20261219
OUT = Path(__file__).resolve().parent  # portable: this directory
REPO = OUT / "repo"  # pinned clone, see README
VENV_BIN = Path(sys.executable).parent  # bin dir of the interpreter running this script (no resolve: keep venv)

STRATUM_MAP = {
    "Grouping": "Grouping",
    "Windowing": "Windowing",
    "Augmenting": "Augmenting",
    "Combining": "Combining",
    "Summarizing": "Summarizing",
    "Selecting": "Selecting",
    "Math": "Math & Statistics",
    "Integer math": "Math & Statistics",
    "Statistics": "Math & Statistics",
    "Combinatorics": "Combinatorics",
    "Others": "Others & Utilities",
    "Wrapping": "Others & Utilities",
    "Lookahead and lookback": "Others & Utilities",
}

STRATUM_QUOTAS = {
    "Grouping": 6,
    "Windowing": 4,
    "Augmenting": 4,
    "Combining": 6,
    "Summarizing": 6,
    "Selecting": 8,
    "Math & Statistics": 6,
    "Combinatorics": 6,
    "Others & Utilities": 4,
}


def parse_readme_categories():
    readme = (REPO / "README.rst").read_text(encoding="utf-8")
    cats = {}
    cur = None
    for line in readme.splitlines():
        if not line.startswith("|"):
            continue
        parts = [p.strip() for p in line.split("|")[1:-1]]
        if len(parts) < 2:
            continue
        if parts[0]:
            cur = parts[0]
            cats.setdefault(cur, [])
        if cur:
            names = re.findall(r"#more_itertools\.([a-zA-Z0-9_]+)>", parts[1])
            cats[cur].extend(names)
    return cats


def build_catalog():
    cats = parse_readme_categories()
    more_src = (REPO / "more_itertools/more.py").read_text(encoding="utf-8")
    rec_src = (REPO / "more_itertools/recipes.py").read_text(encoding="utf-8")
    more_tree = ast.parse(more_src)
    rec_tree = ast.parse(rec_src)
    more_pyi = ast.parse((REPO / "more_itertools/more.pyi").read_text(encoding="utf-8"))
    rec_pyi = ast.parse((REPO / "more_itertools/recipes.pyi").read_text(encoding="utf-8"))

    more_defs = {n.name: n for n in more_tree.body if isinstance(n, ast.FunctionDef)}
    rec_defs = {n.name: n for n in rec_tree.body if isinstance(n, ast.FunctionDef)}

    stub_names = set()
    for tr in (more_pyi, rec_pyi):
        for n in tr.body:
            if isinstance(n, (ast.FunctionDef, ast.ClassDef)):
                stub_names.add(n.name)
            elif isinstance(n, ast.Assign):
                for t in n.targets:
                    if isinstance(t, ast.Name):
                        stub_names.add(t.id)

    tm_tree = ast.parse((REPO / "tests/test_more.py").read_text(encoding="utf-8"))
    tr_tree = ast.parse((REPO / "tests/test_recipes.py").read_text(encoding="utf-8"))
    test_map = {}
    for fn, tr in [("tests/test_more.py", tm_tree), ("tests/test_recipes.py", tr_tree)]:
        for n in tr.body:
            if isinstance(n, ast.ClassDef) and n.name.endswith("Tests"):
                base = n.name[:-5].lower()
                n_methods = sum(
                    1 for b in n.body if isinstance(b, ast.FunctionDef) and b.name.startswith("test_")
                )
                test_map[base] = (fn, n.name, n_methods)

    by_stratum = {s: [] for s in STRATUM_QUOTAS}
    seen = set()
    for raw_cat, fns in cats.items():
        if raw_cat not in STRATUM_MAP:
            continue
        stratum = STRATUM_MAP[raw_cat]
        for name in fns:
            if name in seen:
                continue
            src_file = "more_itertools/more.py" if name in more_defs else (
                "more_itertools/recipes.py" if name in rec_defs else None
            )
            if not src_file:
                continue
            node = more_defs[name] if name in more_defs else rec_defs[name]
            has_stub = name in stub_names
            obj = getattr(more_itertools, name, None)
            doc = getattr(obj, "__doc__", None) or ""
            key = name.replace("_", "").lower()
            tinfo = test_map.get(key)
            if has_stub and doc.strip() and tinfo:
                seen.add(name)
                try:
                    sig = str(inspect.signature(obj))
                except Exception:
                    sig = "(...)"
                by_stratum[stratum].append({
                    "name": name,
                    "raw_category": raw_cat,
                    "stratum": stratum,
                    "source_file": src_file,
                    "is_stdlib_recipe": src_file.endswith("recipes.py"),
                    "lineno": node.lineno,
                    "end_lineno": node.end_lineno,
                    "loc": (node.end_lineno - node.lineno + 1) if node.end_lineno else 0,
                    "signature": sig,
                    "has_docstring": True,
                    "has_type_stub": True,
                    "test_file": tinfo[0],
                    "test_class": tinfo[1],
                    "test_methods_ast": tinfo[2],
                })
    return by_stratum, more_tree, rec_tree


def select_50(by_stratum):
    rng = random.Random(SEED)
    selected = []
    for stratum, quota in STRATUM_QUOTAS.items():
        pool = sorted(by_stratum[stratum], key=lambda x: x["name"])
        picked = rng.sample(pool, quota)
        # Split deterministically 50/50 into M0 and M1_extra
        rng.shuffle(picked)
        half = quota // 2
        for idx, item in enumerate(picked):
            item["split"] = "M0" if idx < half else "M1_only"
            item["in_M0"] = idx < half
            item["in_M1"] = True
            selected.append(item)
    selected.sort(key=lambda x: (x["stratum"], not x["in_M0"], x["name"]))
    return selected


def run_mypy_check():
    proc = subprocess.run(
        [str(VENV_BIN / "mypy"), "more_itertools", "--no-error-summary"],
        cwd=str(REPO),
        capture_output=True,
        text=True,
    )
    errors = [ln for ln in proc.stdout.splitlines() if ": error:" in ln]
    return {
        "returncode": proc.returncode,
        "error_count": len(errors),
        "stdout": proc.stdout.strip(),
        "stderr": proc.stderr.strip(),
    }


def run_doctest_for_func(name):
    obj = getattr(more_itertools, name)
    finder = doctest.DocTestFinder()
    globs = dict(getattr(obj, "__globals__", {}))
    globs.update(vars(more_itertools))
    globs[name] = obj
    globs["more_itertools"] = more_itertools
    tests = finder.find(obj, name=name, globs=globs)
    runner = doctest.DocTestRunner(verbose=False)
    attempted = 0
    failed = 0
    for t in tests:
        res = runner.run(t)
        attempted += res.attempted
        failed += res.failed
    return {
        "doctest_attempted": attempted,
        "doctest_failed": failed,
        "doctest_pass": (failed == 0 and attempted > 0),
        "has_doctest_examples": attempted > 0,
    }


def run_pytest_for_func(test_file, test_class):
    target = f"{test_file}::{test_class}"
    proc = subprocess.run(
        [str(VENV_BIN / "pytest"), "-q", "--tb=short", target],
        cwd=str(REPO),
        capture_output=True,
        text=True,
    )
    out = proc.stdout + "\n" + proc.stderr
    m_pass = re.search(r"(\d+)\s+passed", out)
    m_fail = re.search(r"(\d+)\s+failed", out)
    m_sub = re.search(r"(\d+)\s+subtests passed", out)
    passed = int(m_pass.group(1)) if m_pass else 0
    failed = int(m_fail.group(1)) if m_fail else 0
    subtests = int(m_sub.group(1)) if m_sub else 0
    return {
        "pytest_returncode": proc.returncode,
        "pytest_passed": passed,
        "pytest_failed": failed,
        "pytest_subtests": subtests,
        "pytest_pass": (proc.returncode == 0 and passed > 0 and failed == 0),
    }


def compute_internal_reuse(more_tree, rec_tree, target_names):
    """Count distinct top-level functions/classes in more_itertools that call each target function."""
    callers = {name: set() for name in target_names}
    for mod_name, tree in [("more", more_tree), ("recipes", rec_tree)]:
        for node in tree.body:
            if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
                caller_id = f"{mod_name}.{node.name}"
                for sub in ast.walk(node):
                    if isinstance(sub, ast.Call):
                        callee = None
                        if isinstance(sub.func, ast.Name):
                            callee = sub.func.id
                        elif isinstance(sub.func, ast.Attribute):
                            callee = sub.func.attr
                        if callee in callers and node.name != callee:
                            callers[callee].add(caller_id)
    return {k: sorted(v) for k, v in callers.items()}


def fetch_external_metadata():
    """Fetch verifiable public package metadata for more-itertools from GitHub & PyPI stats API."""
    meta = {}
    # 1. GitHub repo metadata
    try:
        req = urllib.request.Request(
            "https://api.github.com/repos/more-itertools/more-itertools",
            headers={"User-Agent": "pilot-study-more-itertools"},
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            meta["github"] = {
                "stargazers_count": data.get("stargazers_count"),
                "forks_count": data.get("forks_count"),
                "open_issues_count": data.get("open_issues_count"),
                "license": (data.get("license") or {}).get("spdx_id"),
            }
    except Exception as e:
        meta["github_error"] = str(e)

    # 2. PyPI stats (pypistats.org public API)
    try:
        req = urllib.request.Request(
            "https://pypistats.org/api/packages/more-itertools/recent",
            headers={"User-Agent": "pilot-study-more-itertools"},
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            meta["pypistats_recent"] = data.get("data", {})
    except Exception as e:
        meta["pypistats_error"] = str(e)

    # 3. Check real imports/calls in installed site-packages on this box (verifiable external corpus)
    # Scan system python + venv site-packages (excluding more_itertools itself)
    site_dirs = set()
    for p in sys.path:
        if p and "site-packages" in p and Path(p).is_dir():
            site_dirs.add(Path(p))
    for p in ["/usr/lib/python3/dist-packages", "/usr/local/lib/python3.13/dist-packages"]:
        if Path(p).is_dir():
            site_dirs.add(Path(p))

    ext_hits = {}
    packages_importing_mi = set()
    for sdir in sorted(site_dirs):
        for pyfile in sdir.rglob("*.py"):
            if "more_itertools" in pyfile.parts:
                continue
            try:
                txt = pyfile.read_text(encoding="utf-8", errors="ignore")
            except Exception:
                continue
            if "more_itertools" not in txt:
                continue
            rel = pyfile.relative_to(sdir)
            top_pkg = rel.parts[0]
            packages_importing_mi.add(top_pkg)
            ext_hits.setdefault(top_pkg, []).append(str(pyfile))

    meta["local_site_packages_scanned"] = [str(d) for d in sorted(site_dirs)]
    meta["local_packages_importing_more_itertools"] = sorted(packages_importing_mi)
    return meta, ext_hits


def main():
    by_stratum, more_tree, rec_tree = build_catalog()
    total_eligible = sum(len(v) for v in by_stratum.values())
    selected = select_50(by_stratum)
    names = [x["name"] for x in selected]

    print(f"Eligible pure functions: {total_eligible}")
    print(f"Selected: {len(selected)} (M0={sum(x['in_M0'] for x in selected)}, M1={len(selected)})")

    mypy_res = run_mypy_check()
    print(f"mypy returncode={mypy_res['returncode']} errors={mypy_res['error_count']}")

    internal_callers = compute_internal_reuse(more_tree, rec_tree, set(names))
    ext_meta, ext_hits = fetch_external_metadata()

    # Check which of the 50 functions are referenced in local external packages that import more_itertools
    ext_func_callers = {n: set() for n in names}
    for pkg, files in ext_hits.items():
        for fp in files:
            try:
                txt = Path(fp).read_text(encoding="utf-8", errors="ignore")
            except Exception:
                continue
            for n in names:
                if re.search(rf"\b{re.escape(n)}\b", txt):
                    ext_func_callers[n].add(pkg)

    for item in selected:
        n = item["name"]
        item["mypy_pass"] = (mypy_res["returncode"] == 0 and mypy_res["error_count"] == 0)
        dt = run_doctest_for_func(n)
        pt = run_pytest_for_func(item["test_file"], item["test_class"])
        item.update(dt)
        item.update(pt)
        # K_strict: mypy_pass AND pytest_pass AND (doctest_pass if has_doctest_examples else True)
        item["K_pass"] = bool(
            item["mypy_pass"]
            and item["pytest_pass"]
            and (item["doctest_pass"] if item["has_doctest_examples"] else True)
        )
        callers = internal_callers[n]
        item["internal_callers"] = callers
        item["internal_caller_count"] = len(callers)
        item["local_ext_packages"] = sorted(ext_func_callers[n])
        item["local_ext_package_count"] = len(ext_func_callers[n])
        # A_signal: verifiable usage via internal reuse OR official stdlib itertools recipe OR local external package usage
        item["A_internal_reused"] = len(callers) > 0
        item["A_any_verifiable_use"] = (
            len(callers) > 0 or item["is_stdlib_recipe"] or len(ext_func_callers[n]) > 0
        )

    out_data = {
        "seed": SEED,
        "total_eligible_functions": total_eligible,
        "stratum_quotas": STRATUM_QUOTAS,
        "mypy": mypy_res,
        "external_metadata": ext_meta,
        "functions": selected,
    }
    (OUT / "stage_M_K_A.json").write_text(json.dumps(out_data, indent=2), encoding="utf-8")

    # Print summary
    for label, subset in [("M0 (n=25)", [x for x in selected if x["in_M0"]]), ("M1 (n=50)", selected)]:
        n_tot = len(subset)
        k_pass = sum(x["K_pass"] for x in subset)
        dt_has = sum(x["has_doctest_examples"] for x in subset)
        dt_pass = sum(x["doctest_pass"] for x in subset)
        dt_att = sum(x["doctest_attempted"] for x in subset)
        dt_fail = sum(x["doctest_failed"] for x in subset)
        pt_pass = sum(x["pytest_pass"] for x in subset)
        pt_tests = sum(x["pytest_passed"] for x in subset)
        pt_subs = sum(x["pytest_subtests"] for x in subset)
        a_int = sum(x["A_internal_reused"] for x in subset)
        a_rec = sum(x["is_stdlib_recipe"] for x in subset)
        a_ext = sum(x["local_ext_package_count"] > 0 for x in subset)
        a_any = sum(x["A_any_verifiable_use"] for x in subset)
        print(f"=== {label} ===")
        print(f"  K_pass: {k_pass}/{n_tot} ({k_pass/n_tot:.4f}) | pytest: {pt_pass}/{n_tot} ({pt_tests} tests, {pt_subs} subtests)")
        print(f"  doctest: {dt_pass}/{dt_has} funcs with examples ({dt_att} examples, {dt_fail} failed)")
        print(f"  A: internal_reused={a_int}/{n_tot} ({a_int/n_tot:.4f}), stdlib_recipe={a_rec}/{n_tot} ({a_rec/n_tot:.4f}), local_ext={a_ext}/{n_tot}, any_verifiable={a_any}/{n_tot} ({a_any/n_tot:.4f})")

    print("External metadata:", json.dumps(ext_meta, indent=2))
    # Show any doctest failures if they occurred
    dt_fails = [x["name"] for x in selected if x["doctest_failed"] > 0]
    if dt_fails:
        print("Doctest failures:", dt_fails)


if __name__ == "__main__":
    main()
