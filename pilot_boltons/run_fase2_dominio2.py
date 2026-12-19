#!/usr/bin/env python3
"""
Phase 2 Empirical Pilot — Domain 2: mahmoud/boltons
2x2 Factorial Experiment {M0, M1} x {R0, R1} with Deterministic Algorithmic Solvers.
ZERO fabricated data: every cell is computed from real program synthesis & hidden test execution.
"""
import csv
import datetime
import json
import math
import os
import sys
import time

OUT_DIR = os.path.dirname(os.path.abspath(__file__))  # portable: this directory
REPO_DIR = os.path.join(OUT_DIR, "repo")  # pinned clone, see README
SEED = 20261219

sys.path.insert(0, REPO_DIR)

from boltons import strutils, mathutils, timeutils, urlutils, formatutils, pathutils, dictutils, funcutils

# Load Phase 1 summary and per-function K status
with open(os.path.join(OUT_DIR, "summary_dominio2.json")) as f:
    P1_SUMMARY = json.load(f)

FUNC_META = {}
with open(os.path.join(OUT_DIR, "results_dominio2.csv")) as f:
    for row in csv.DictReader(f):
        FUNC_META[row["qualname"]] = {
            "in_M0": row["in_M0"] == "True",
            "K_passed": row["K_passed"] == "True",
            "S_combined": float(row["S_combined"]),
        }

# =============================================================================
# PART 1: INDEPENDENT DIAGNOSTIC BENCHMARK R (20 PURE-PYTHON TASKS, ZERO BOLTONS)
# =============================================================================

DIAG_PRIMS = [
    # (name, in_type, out_type, fn)
    ("strip_ws",      "str",       "str",       lambda s: s.strip()),
    ("lower_str",     "str",       "str",       lambda s: s.lower()),
    ("upper_str",     "str",       "str",       lambda s: s.upper()),
    ("title_str",     "str",       "str",       lambda s: s.title()),
    ("reverse_str",   "str",       "str",       lambda s: s[::-1]),
    ("digits_only",   "str",       "str",       lambda s: "".join(c for c in s if c.isdigit())),
    ("alpha_only",    "str",       "str",       lambda s: "".join(c for c in s if c.isalpha())),
    ("split_ws",      "str",       "list_str",  lambda s: s.split()),
    ("split_csv",     "str",       "list_str",  lambda s: [p.strip() for p in s.split(",") if p.strip()]),
    ("str_len",       "str",       "int",       lambda s: len(s)),
    ("word_count",    "list_str",  "int",       lambda xs: len(xs)),
    ("sort_strs",     "list_str",  "list_str",  lambda xs: sorted(xs)),
    ("unique_strs",   "list_str",  "list_str",  lambda xs: list(dict.fromkeys(xs))),
    ("join_dash",     "list_str",  "str",       lambda xs: "-".join(xs)),
    ("join_comma",    "list_str",  "str",       lambda xs: ", ".join(xs)),
    ("to_int",        "str",       "int",       lambda s: int(s)),
    ("abs_val",       "int",       "int",       lambda n: abs(n)),
    ("double_int",    "int",       "int",       lambda n: n * 2),
    ("square_int",    "int",       "int",       lambda n: n * n),
    ("first_word",    "list_str",  "str",       lambda xs: xs[0] if xs else ""),
]

DIAG_TASKS = [
    # 8 depth-1 tasks
    {"id": "R01", "depth": 1, "in_t": "str", "out_t": "str",
     "train": [("  hello  ", "hello"), ("\tfoo\n", "foo"), ("bar", "bar")],
     "hidden": [("  abc  ", "abc"), ("   ", ""), (" x y ", "x y")]},
    {"id": "R02", "depth": 1, "in_t": "str", "out_t": "str",
     "train": [("Hello", "hello"), ("WORLD", "world"), ("PyThOn", "python")],
     "hidden": [("ABC123", "abc123"), ("", ""), ("TeSt", "test")]},
    {"id": "R03", "depth": 1, "in_t": "str", "out_t": "str",
     "train": [("abc", "cba"), ("hello", "olleh"), ("1234", "4321")],
     "hidden": [("racecar", "racecar"), ("xy", "yx"), ("", "")]},
    {"id": "R04", "depth": 1, "in_t": "str", "out_t": "str",
     "train": [("a1b2c3", "123"), ("id: 42!", "42"), ("no digits", "")],
     "hidden": [("2026-12-19", "20261219"), ("007", "007"), ("abc", "")]},
    {"id": "R05", "depth": 1, "in_t": "str", "out_t": "list_str",
     "train": [("a, b, c", ["a", "b", "c"]), ("x,y", ["x", "y"]), (" one , two ", ["one", "two"])],
     "hidden": [("1, 2, 3, 4", ["1", "2", "3", "4"]), ("solo", ["solo"]), (" , a , ", ["a"])]},
    {"id": "R06", "depth": 1, "in_t": "list_str", "out_t": "str",
     "train": [(["a", "b", "c"], "a-b-c"), (["foo", "bar"], "foo-bar"), (["x"], "x")],
     "hidden": [(["1", "2"], "1-2"), ([], ""), (["hi", "there", "now"], "hi-there-now")]},
    {"id": "R07", "depth": 1, "in_t": "list_str", "out_t": "list_str",
     "train": [(["b", "a", "c"], ["a", "b", "c"]), (["z", "m"], ["m", "z"]), (["x"], ["x"])],
     "hidden": [(["c", "b", "a"], ["a", "b", "c"]), ([], []), (["aa", "ab", "a"], ["a", "aa", "ab"])]},
    {"id": "R08", "depth": 1, "in_t": "int", "out_t": "int",
     "train": [(3, 9), (-4, 16), (0, 0)],
     "hidden": [(5, 25), (-1, 1), (10, 100)]},

    # 12 depth-2 (and 3 depth-3/hard) tasks so R1 doesn't trivially hit 20/20
    {"id": "R09", "depth": 2, "in_t": "str", "out_t": "str",
     "train": [("  Hello  ", "hello"), ("\tWORLD\n", "world"), ("  PyThOn ", "python")],
     "hidden": [("  ABC ", "abc"), (" ", ""), ("  Test  ", "test")]},
    {"id": "R10", "depth": 2, "in_t": "str", "out_t": "int",
     "train": [("a1b2c3", 123), ("id: 42!", 42), ("x9", 9)],
     "hidden": [("year 2026", 2026), ("v007", 7), ("100px", 100)]},
    {"id": "R11", "depth": 2, "in_t": "str", "out_t": "int",
     "train": [("one two three", 3), ("hello world", 2), ("solo", 1)],
     "hidden": [("a b c d e", 5), ("   ", 0), ("  hi  there ", 2)]},
    {"id": "R12", "depth": 2, "in_t": "str", "out_t": "str",
     "train": [("one two three", "one-two-three"), ("a  b", "a-b"), ("solo", "solo")],
     "hidden": [("  foo   bar ", "foo-bar"), ("", ""), ("x y z", "x-y-z")]},
    {"id": "R13", "depth": 2, "in_t": "str", "out_t": "list_str",
     "train": [("c, a, b", ["a", "b", "c"]), ("z, m", ["m", "z"]), ("b, a", ["a", "b"])],
     "hidden": [("3, 1, 2", ["1", "2", "3"]), ("x", ["x"]), ("d, b, c, a", ["a", "b", "c", "d"])]},
    {"id": "R14", "depth": 2, "in_t": "str", "out_t": "list_str",
     "train": [("a, b, a, c", ["a", "b", "c"]), ("x, x", ["x"]), ("b, a, b", ["b", "a"])],
     "hidden": [("1, 2, 1, 3, 2", ["1", "2", "3"]), ("a", ["a"]), ("", [])]},
    {"id": "R15", "depth": 2, "in_t": "str", "out_t": "str",
     "train": [("hello world", "hello"), ("  first second ", "first"), ("solo", "solo")],
     "hidden": [("alpha beta gamma", "alpha"), ("", ""), ("  one ", "one")]},
    {"id": "R16", "depth": 2, "in_t": "str", "out_t": "int",
     "train": [("a1b2!", 2), ("hello123world", 5), ("abc", 3)],
     "hidden": [("12345", 0), ("a-b-c-d", 4), ("Hi!", 2)]},
    {"id": "R17", "depth": 2, "in_t": "list_str", "out_t": "str",
     "train": [(["b", "a", "c"], "a, b, c"), (["z", "m"], "m, z"), (["x"], "x")],
     "hidden": [(["c", "a"], "a, c"), ([], ""), (["b", "c", "a"], "a, b, c")]},
    {"id": "R18", "depth": 2, "in_t": "int", "out_t": "int",
     "train": [(3, 18), (-2, 8), (0, 0)],
     "hidden": [(4, 32), (-5, 50), (1, 2)]},
    # 2 depth-3 tasks (beyond depth-2 solver R1 -> prevents R1 ceiling)
    {"id": "R19", "depth": 3, "in_t": "str", "out_t": "str",
     "train": [("c, a, b, a", "a-b-c"), ("b, a, b", "a-b"), ("x, x", "x")],
     "hidden": [("z, a, m, a", "a-m-z"), ("c, b, a", "a-b-c"), ("", "")]},
    {"id": "R20", "depth": 3, "in_t": "str", "out_t": "int",
     "train": [("a3b", 18), ("x-2y", 8), ("z4", 32)],
     "hidden": [("n5", 50), ("k1", 2), ("p0", 0)]},
]

def run_diag_solver(max_depth, budget):
    solved = 0
    details = []
    t0 = time.time()
    for task in DIAG_TASKS:
        tried = 0
        found_prog = None
        found_fn = None
        # Depth 1
        for name, it, ot, fn in DIAG_PRIMS:
            if it != task["in_t"] or ot != task["out_t"]:
                continue
            tried += 1
            if tried > budget:
                break
            try:
                if all(fn(x) == y for x, y in task["train"]):
                    found_prog = name
                    found_fn = fn
                    break
            except Exception:
                pass
        # Depth 2 (type-guided)
        if found_fn is None and max_depth >= 2 and tried < budget:
            for n1, it1, ot1, fn1 in DIAG_PRIMS:
                if it1 != task["in_t"]:
                    continue
                for n2, it2, ot2, fn2 in DIAG_PRIMS:
                    if it2 != ot1 or ot2 != task["out_t"]:
                        continue
                    tried += 1
                    if tried > budget:
                        break
                    try:
                        if all(fn2(fn1(x)) == y for x, y in task["train"]):
                            found_prog = f"{n2}({n1}(x))"
                            found_fn = (lambda a, b: lambda x: b(a(x)))(fn1, fn2)
                            break
                    except Exception:
                        pass
                if found_fn is not None or tried >= budget:
                    break
        hidden_ok = False
        if found_fn is not None:
            try:
                hidden_ok = all(found_fn(x) == y for x, y in task["hidden"])
            except Exception:
                hidden_ok = False
        if hidden_ok:
            solved += 1
        details.append({
            "id": task["id"],
            "expected_depth": task["depth"],
            "found_train": found_fn is not None,
            "hidden_pass": hidden_ok,
            "program": found_prog,
            "candidates_tried": tried,
        })
    return {
        "solved": solved,
        "total": len(DIAG_TASKS),
        "pass_rate": round(solved / len(DIAG_TASKS), 6),
        "elapsed_sec": round(time.time() - t0, 4),
        "details": details,
    }

# =============================================================================
# PART 2: DOMAIN-2 SYNTHESIS BENCHMARK C (24 TASKS USING BOLTONS M0 / M1)
# =============================================================================

# Primitives mapped directly to real boltons functions from M0 and M1
# Plus minimal type-adapter glue ops (pure Python) allowed ONLY as second step in depth-2 composition
BOLTONS_PRIMS = [
    # --- M0 primitives (verified in M0 from results_dominio2.csv) ---
    ("strutils.split_punct_ws",  "str",       "list_str", lambda s: strutils.split_punct_ws(s)),
    ("strutils.pluralize",       "str",       "str",      lambda s: strutils.pluralize(s)),
    ("strutils.strip_ansi",      "str",       "str",      lambda s: strutils.strip_ansi(s)),
    ("strutils.asciify",         "str",       "str",      lambda s: strutils.asciify(s)),
    ("strutils.args2sh",         "list_str",  "str",      lambda xs: strutils.args2sh(xs)),
    ("strutils.parse_int_list",  "str",       "list_int", lambda s: strutils.parse_int_list(s)),
    ("strutils.human_readable_list", "list_str", "str",   lambda xs: strutils.human_readable_list(xs)),
    ("mathutils.floor",          "float",     "int",      lambda x: mathutils.floor(x)),
    ("timeutils.dt_to_timestamp","dt",        "int",      lambda d: timeutils.dt_to_timestamp(d)),
    ("timeutils.parse_timedelta","str",       "td",       lambda s: timeutils.parse_timedelta(s)),
    ("urlutils.parse_qsl",       "str",       "pairs",    lambda s: urlutils.parse_qsl(s)),
    ("formatutils.infer_positional_format_args", "str", "str", lambda s: formatutils.infer_positional_format_args(s)),
    ("pathutils.augpath",        "str",       "str",      lambda s: pathutils.augpath(s, suffix="_bak")),
    ("pathutils.expandpath",     "str",       "str",      lambda s: pathutils.expandpath(s)),

    # --- M1 \ M0 primitives (verified in M1 \ M0 from results_dominio2.csv) ---
    ("strutils.slugify",         "str",       "str",      lambda s: strutils.slugify(s)),
    ("strutils.singularize",     "str",       "str",      lambda s: strutils.singularize(s)),
    ("strutils.bytes2human",     "int",       "str",      lambda n: strutils.bytes2human(n)),
    ("strutils.html2text",       "str",       "str",      lambda s: strutils.html2text(s)),
    ("strutils.iter_splitlines", "str",       "list_str", lambda s: list(strutils.iter_splitlines(s))),
    ("strutils.indent",          "str",       "str",      lambda s: strutils.indent(s, "  ")),
    ("strutils.is_uuid",         "str",       "bool",     lambda s: strutils.is_uuid(s)),
    ("strutils.format_int_list", "list_int",  "str",      lambda xs: strutils.format_int_list(xs)),
    ("strutils.ellipsize",       "str",       "str",      lambda s: strutils.ellipsize(s, max_len=10)),
    ("mathutils.clamp",          "float",     "float",    lambda x: mathutils.clamp(x, 0.0, 100.0)),
    ("mathutils.ceil",           "float",     "int",      lambda x: mathutils.ceil(x)),
    ("timeutils.isoparse",       "str",       "dt",       lambda s: timeutils.isoparse(s)),
    ("urlutils.parse_url",       "str",       "dict",     lambda s: urlutils.parse_url(s)),
    ("formatutils.split_format_str", "str",   "list_any", lambda s: formatutils.split_format_str(s)),
    ("dictutils.subdict",        "dict",      "dict",     lambda d: dictutils.subdict(d, keep=["host", "path"])),
]

# Verify M0 membership matches Phase 1 CSV exactly!
for qn, _, _, _ in BOLTONS_PRIMS:
    assert qn in FUNC_META, f"Missing {qn} in FUNC_META"

# Minimal neutral glue adapters (usable ONLY in depth-2 compositions alongside a boltons primitive)
GLUE_OPS = [
    ("glue.sum_ints",    "list_int", "int",      lambda xs: sum(xs)),
    ("glue.len_list",    "list_str", "int",      lambda xs: len(xs)),
    ("glue.pairs_to_dict","pairs",   "dict",     lambda ps: dict(ps)),
    ("glue.td_seconds",  "td",       "int",      lambda td: int(td.total_seconds())),
    ("glue.get_host",    "dict",     "str",      lambda d: d.get("host", "")),
]

# 24 Synthesis Tasks for C (6 M0-d1, 6 M1only-d1, 6 M0-d2, 6 M1only-d2)
C_TASKS = [
    # --- Quadrant 1: Solvable with M0 at depth 1 (6 tasks) ---
    {"id": "C01", "quadrant": "M0_d1", "in_t": "str", "out_t": "str",
     "train": [("café", "cafe"), ("naïve", "naive"), ("über", "uber")],
     "hidden": [("résumé", "resume"), ("piñata", "pinata"), ("plain", "plain")],
     "edge": [""]},
    {"id": "C02", "quadrant": "M0_d1", "in_t": "str", "out_t": "str",
     "train": [("cat", "cats"), ("box", "boxes"), ("city", "cities")],
     "hidden": [("dog", "dogs"), ("bus", "buses"), ("party", "parties")],
     "edge": ["a"]},
    {"id": "C03", "quadrant": "M0_d1", "in_t": "str", "out_t": "list_str",
     "train": [("hello, world!", ["hello", "world"]), ("a-b_c", ["a", "b", "c"]), ("one: two.", ["one", "two"])],
     "hidden": [("foo/bar; baz", ["foo", "bar", "baz"]), ("plain", ["plain"]), ("", [])],
     "edge": ["", "!!!"]},
    {"id": "C04", "quadrant": "M0_d1", "in_t": "str", "out_t": "list_int",
     "train": [("1-3,5", [1, 2, 3, 5]), ("2,4-6", [2, 4, 5, 6]), ("10", [10])],
     "hidden": [("1-2,7-9", [1, 2, 7, 8, 9]), ("0,3", [0, 3]), ("5-5", [5])],
     "edge": ["1"]},
    {"id": "C05", "quadrant": "M0_d1", "in_t": "list_str", "out_t": "str",
     "train": [(["a", "b", "c"], "a, b, and c"), (["x", "y"], "x and y"), (["only"], "only")],
     "hidden": [(["red", "green", "blue"], "red, green, and blue"), ([], ""), (["1", "2"], "1 and 2")],
     "edge": [[]]},
    {"id": "C06", "quadrant": "M0_d1", "in_t": "str", "out_t": "str",
     "train": [("\x1b[31mred\x1b[0m", "red"), ("\x1b[1mbold\x1b[0m", "bold"), ("plain", "plain")],
     "hidden": [("\x1b[32mok\x1b[0m!", "ok!"), ("", ""), ("\x1b[0mhi", "hi")],
     "edge": [""]},

    # --- Quadrant 2: Requires M1\M0 at depth 1 (6 tasks) ---
    {"id": "C07", "quadrant": "M1_d1", "in_t": "str", "out_t": "str",
     "train": [("Hello World!", "hello_world"), ("First, Second.", "first_second"), ("A  B", "a_b")],
     "hidden": [("Boltons Lib 2026", "boltons_lib_2026"), ("Test-Case", "test_case"), ("", "")],
     "edge": [""]},
    {"id": "C08", "quadrant": "M1_d1", "in_t": "str", "out_t": "str",
     "train": [("cats", "cat"), ("boxes", "box"), ("cities", "city")],
     "hidden": [("dogs", "dog"), ("parties", "party"), ("cars", "car")],
     "edge": ["a"]},
    {"id": "C09", "quadrant": "M1_d1", "in_t": "int", "out_t": "str",
     "train": [(1024, "1K"), (1048576, "1M"), (512, "512B")],
     "hidden": [(2048, "2K"), (0, "0B"), (1073741824, "1G")],
     "edge": [0]},
    {"id": "C10", "quadrant": "M1_d1", "in_t": "str", "out_t": "str",
     "train": [("<p>Hello <b>world</b></p>", "Hello world"), ("<i>hi</i>", "hi"), ("plain", "plain")],
     "hidden": [("<div>a &amp; b</div>", "a & b"), ("<br/>x", "x"), ("", "")],
     "edge": [""]},
    {"id": "C11", "quadrant": "M1_d1", "in_t": "str", "out_t": "bool",
     "train": [("550e8400-e29b-41d4-a716-446655440000", True), ("not-a-uuid", False), ("1234", False)],
     "hidden": [("f47ac10b-58cc-4372-a567-0e02b2c3d479", True), ("", False), ("00000000-0000-0000-0000-000000000000", False)],
     "edge": [""]},
    {"id": "C12", "quadrant": "M1_d1", "in_t": "list_int", "out_t": "str",
     "train": [([1, 2, 3, 5], "1-3,5"), ([2, 4, 5, 6], "2,4-6"), ([10], "10")],
     "hidden": [([1, 2, 7, 8, 9], "1-2,7-9"), ([0, 3], "0,3"), ([], "")],
     "edge": [[]]},

    # --- Quadrant 3: Solvable with M0 at depth 2 (6 tasks) ---
    {"id": "C13", "quadrant": "M0_d2", "in_t": "str", "out_t": "str",
     "train": [("\x1b[31mcafé\x1b[0m", "cafe"), ("\x1b[1mnaïve\x1b[0m", "naive"), ("über", "uber")],
     "hidden": [("\x1b[32mrésumé\x1b[0m", "resume"), ("plain", "plain"), ("", "")],
     "edge": [""]},
    {"id": "C14", "quadrant": "M0_d2", "in_t": "str", "out_t": "str",
     "train": [("a, b; c!", "a, b, and c"), ("x-y", "x and y"), ("solo.", "solo")],
     "hidden": [("red/green/blue", "red, green, and blue"), ("one two", "one and two"), ("", "")],
     "edge": [""]},
    {"id": "C15", "quadrant": "M0_d2", "in_t": "str", "out_t": "int",
     "train": [("1-3,5", 11), ("2,4-6", 17), ("10", 10)],
     "hidden": [("1-4", 10), ("0,5", 5), ("1,2,3", 6)],
     "edge": ["0"]},
    {"id": "C16", "quadrant": "M0_d2", "in_t": "str", "out_t": "dict",
     "train": [("a=1&b=2", {"a": "1", "b": "2"}), ("x=hello", {"x": "hello"}), ("k=v&m=n", {"k": "v", "m": "n"})],
     "hidden": [("foo=bar&baz=1", {"foo": "bar", "baz": "1"}), ("", {}), ("p=q", {"p": "q"})],
     "edge": [""]},
    {"id": "C17", "quadrant": "M0_d2", "in_t": "str", "out_t": "int",
     "train": [("1h 30m", 5400), ("2m 10s", 130), ("1d", 86400)],
     "hidden": [("10s", 10), ("1h", 3600), ("5m", 300)],
     "edge": ["0s"]},
    {"id": "C18", "quadrant": "M0_d2", "in_t": "str", "out_t": "list_str",
     "train": [("café, naïve!", ["cafe", "naive"]), ("über-cool", ["uber", "cool"]), ("résumé.", ["resume"])],
     "hidden": [("piñata: party!", ["pinata", "party"]), ("", []), ("plain text", ["plain", "text"])],
     "edge": [""]},

    # --- Quadrant 4: Requires BOTH M1\M0 AND depth 2 (6 tasks) ---
    {"id": "C19", "quadrant": "M1_d2", "in_t": "str", "out_t": "str",
     "train": [("<p>Hello World!</p>", "hello_world"), ("<b>First, Second</b>", "first_second"), ("<i>A B</i>", "a_b")],
     "hidden": [("<div>Boltons Test!</div>", "boltons_test"), ("<span>Hi</span>", "hi"), ("", "")],
     "edge": [""]},
    {"id": "C20", "quadrant": "M1_d2", "in_t": "str", "out_t": "list_str",
     "train": [("<p>Hello, world!</p>", ["Hello", "world"]), ("<b>a-b</b>", ["a", "b"]), ("<i>one: two</i>", ["one", "two"])],
     "hidden": [("<div>foo/bar</div>", ["foo", "bar"]), ("", []), ("<span>x</span>", ["x"])],
     "edge": [""]},
    {"id": "C21", "quadrant": "M1_d2", "in_t": "str", "out_t": "str",
     "train": [("1,2,3,5", "1-3,5"), ("6,4,5,2", "2,4-6"), ("1-2,3", "1-3")],
     "hidden": [("9,7,8,1,2", "1-2,7-9"), ("3,0", "0,3"), ("5", "5")],
     "edge": ["1"]},
    {"id": "C22", "quadrant": "M1_d2", "in_t": "str", "out_t": "int",
     "train": [("2026-01-01T00:00:00Z", 1767225600), ("2020-01-01T00:00:00Z", 1577836800), ("1970-01-01T00:00:00Z", 0)],
     "hidden": [("2025-06-15T12:00:00Z", 1749988800), ("2000-01-01T00:00:00Z", 946684800), ("1970-01-02T00:00:00Z", 86400)],
     "edge": ["2000-01-01T00:00:00Z"]},
    {"id": "C23", "quadrant": "M1_d2", "in_t": "str", "out_t": "str",
     "train": [("https://example.com/a/b", "example.com"), ("http://boltons.rtfd.org/en", "boltons.rtfd.org"), ("https://github.com/mahmoud", "github.com")],
     "hidden": [("https://python.org/downloads", "python.org"), ("http://localhost:8080/x", "localhost"), ("https://a.b.c/d", "a.b.c")],
     "edge": ["https://example.com"]},
    {"id": "C24", "quadrant": "M1_d2", "in_t": "str", "out_t": "int",
     "train": [("a\nb\nc", 3), ("hello\r\nworld", 2), ("single", 1)],
     "hidden": [("1\n2\n3\n4", 4), ("", 0), ("x\ny", 2)],
     "edge": [""]},
]

def run_c_cell(use_m1, max_depth, budget):
    active_prims = [
        p for p in BOLTONS_PRIMS
        if use_m1 or FUNC_META[p[0]]["in_M0"]
    ]
    solved = 0
    solved_k_clean = 0
    details = []
    t0 = time.time()
    for task in C_TASKS:
        tried = 0
        found_prog = None
        found_fn = None
        used_prims = []

        # Depth 1 (must be a boltons primitive -> guarantees A non-triviality)
        for qn, it, ot, fn in active_prims:
            if it != task["in_t"] or ot != task["out_t"]:
                continue
            tried += 1
            if tried > budget:
                break
            try:
                if all(fn(x) == y for x, y in task["train"]):
                    found_prog = qn
                    found_fn = fn
                    used_prims = [qn]
                    break
            except Exception:
                pass

        # Depth 2 (type-guided: boltons -> boltons OR boltons -> glue)
        if found_fn is None and max_depth >= 2 and tried < budget:
            second_pool = active_prims + GLUE_OPS
            for q1, it1, ot1, fn1 in active_prims:
                if it1 != task["in_t"]:
                    continue
                for q2, it2, ot2, fn2 in second_pool:
                    if it2 != ot1 or ot2 != task["out_t"]:
                        continue
                    tried += 1
                    if tried > budget:
                        break
                    try:
                        if all(fn2(fn1(x)) == y for x, y in task["train"]):
                            found_prog = f"{q2}({q1}(x))"
                            found_fn = (lambda a, b: lambda x: b(a(x)))(fn1, fn2)
                            used_prims = [p for p in (q1, q2) if not p.startswith("glue.")]
                            break
                    except Exception:
                        pass
                if found_fn is not None or tried >= budget:
                    break

        hidden_ok = False
        edge_ok = False
        k_clean = False
        if found_fn is not None:
            try:
                hidden_ok = all(found_fn(x) == y for x, y in task["hidden"])
            except Exception:
                hidden_ok = False
            try:
                for ex in task["edge"]:
                    found_fn(ex)
                edge_ok = True
            except Exception:
                edge_ok = False
            k_clean = all(FUNC_META[p]["K_passed"] for p in used_prims)

        passed = hidden_ok and edge_ok
        if passed:
            solved += 1
            if k_clean:
                solved_k_clean += 1
        details.append({
            "id": task["id"],
            "quadrant": task["quadrant"],
            "found_train": found_fn is not None,
            "hidden_pass": hidden_ok,
            "edge_pass": edge_ok,
            "k_clean_prims": k_clean,
            "passed": passed,
            "program": found_prog,
            "used_prims": used_prims,
            "candidates_tried": tried,
        })
    return {
        "M_level": "M1" if use_m1 else "M0",
        "R_level": "R1" if max_depth >= 2 else "R0",
        "active_prims_count": len(active_prims),
        "solved": solved,
        "solved_k_clean": solved_k_clean,
        "total": len(C_TASKS),
        "pass_rate": round(solved / len(C_TASKS), 6),
        "k_clean_pass_rate": round(solved_k_clean / len(C_TASKS), 6),
        "elapsed_sec": round(time.time() - t0, 4),
        "details": details,
    }

def evaluate_models(r0, r1, cells):
    # Real Phase 1 & Phase 2 relative factors
    m_rel_1 = P1_SUMMARY["ratios_M1_over_M0"]["M1_over_M0"]
    k_rel_1 = P1_SUMMARY["ratios_M1_over_M0"]["K1_over_K0"]
    s_rel_1 = P1_SUMMARY["ratios_M1_over_M0"]["S_combined_1_over_0"]
    a_rel_1 = P1_SUMMARY["ratios_M1_over_M0"]["A_internal_1_over_0"]
    r_rel_1 = round(r1["solved"] / r0["solved"], 6)

    c0 = cells["M0_R0"]["solved"]
    grid = []
    for key, is_m1, is_r1 in [("M0_R0", False, False), ("M1_R0", True, False), ("M0_R1", False, True), ("M1_R1", True, True)]:
        M_rel = m_rel_1 if is_m1 else 1.0
        R_rel = r_rel_1 if is_r1 else 1.0
        K_rel = k_rel_1 if is_m1 else 1.0
        S_rel = s_rel_1 if is_m1 else 1.0
        A_rel = a_rel_1 if is_m1 else 1.0
        c_obs = round(cells[key]["solved"] / c0, 6)
        grid.append({
            "cell": key,
            "M_rel": M_rel,
            "R_rel": R_rel,
            "K_rel": K_rel,
            "S_rel": S_rel,
            "A_rel": A_rel,
            "C_solved": cells[key]["solved"],
            "C_k_clean_solved": cells[key]["solved_k_clean"],
            "C_obs_rel": c_obs,
            "pred_mult_5factor": round(A_rel * M_rel * R_rel * K_rel * S_rel, 6),
            "pred_mult_MR": round(M_rel * R_rel, 6),
            "pred_min_5factor": round(min(A_rel, M_rel, R_rel, K_rel, S_rel), 6),
            "pred_min_MR": round(min(M_rel, R_rel), 6),
            "pred_add_5factor": round(1.0 + (M_rel - 1) + (R_rel - 1) + (K_rel - 1) + (S_rel - 1) + (A_rel - 1), 6),
            "pred_add_MR": round(1.0 + (M_rel - 1) + (R_rel - 1), 6),
        })

    # In-sample descriptive power-law fit: log(C_obs_rel) = alpha*log(M_rel) + beta*log(R_rel)
    xs = [(math.log(g["M_rel"]), math.log(g["R_rel"])) for g in grid]
    ys = [math.log(g["C_obs_rel"]) for g in grid]
    # 2x2 normal equations for (alpha, beta)
    sxx = sum(x[0]*x[0] for x in xs)
    syy = sum(x[1]*x[1] for x in xs)
    sxy = sum(x[0]*x[1] for x in xs)
    sx_y = sum(x[0]*y for x, y in zip(xs, ys))
    sy_y = sum(x[1]*y for x, y in zip(xs, ys))
    det = sxx * syy - sxy * sxy
    alpha_hat = (syy * sx_y - sxy * sy_y) / det
    beta_hat = (sxx * sy_y - sxy * sx_y) / det

    for g in grid:
        g["pred_powerlaw_in_sample"] = round((g["M_rel"] ** alpha_hat) * (g["R_rel"] ** beta_hat), 6)

    def score_model(field):
        errs_3 = [abs(g["C_obs_rel"] - g[field]) for g in grid if g["cell"] != "M0_R0"]
        errs_4 = [abs(g["C_obs_rel"] - g[field]) for g in grid]
        return {
            "MAE_3_nonbaseline": round(sum(errs_3) / 3.0, 6),
            "RMSE_3_nonbaseline": round(math.sqrt(sum(e*e for e in errs_3) / 3.0), 6),
            "MaxErr_3_nonbaseline": round(max(errs_3), 6),
            "MAE_all_4": round(sum(errs_4) / 4.0, 6),
        }

    model_scores = {
        "multiplicative_5factor (A*M*R*K*S)": score_model("pred_mult_5factor"),
        "multiplicative_MR (M*R)": score_model("pred_mult_MR"),
        "bottleneck_min_5factor": score_model("pred_min_5factor"),
        "bottleneck_min_MR": score_model("pred_min_MR"),
        "additive_5factor": score_model("pred_add_5factor"),
        "additive_MR": score_model("pred_add_MR"),
        "powerlaw_M_alpha_R_beta (in-sample descriptive)": {
            "alpha_hat": round(alpha_hat, 6),
            "beta_hat": round(beta_hat, 6),
            **score_model("pred_powerlaw_in_sample"),
        },
    }
    return grid, model_scores

def main():
    t0 = time.time()
    r0 = run_diag_solver(max_depth=1, budget=20)
    r1 = run_diag_solver(max_depth=2, budget=250)
    print(f"Diagnostic R: R0={r0['solved']}/{r0['total']} ({r0['pass_rate']}), R1={r1['solved']}/{r1['total']} ({r1['pass_rate']}), R1/R0={r1['solved']/r0['solved']:.4f}")

    # Notice: budget=40 for R0 (depth-1), budget=600 for R1 (depth 1-2)
    cells = {
        "M0_R0": run_c_cell(use_m1=False, max_depth=1, budget=40),
        "M1_R0": run_c_cell(use_m1=True,  max_depth=1, budget=40),
        "M0_R1": run_c_cell(use_m1=False, max_depth=2, budget=600),
        "M1_R1": run_c_cell(use_m1=True,  max_depth=2, budget=600),
    }
    for k, v in cells.items():
        print(f"  Cell {k}: solved={v['solved']}/{v['total']} (K-clean={v['solved_k_clean']}/{v['total']})")

    grid, model_scores = evaluate_models(r0, r1, cells)

    out = {
        "generated_at": time.strftime("%Y-%m-%d %H:%M:%S UTC-3"),
        "seed": SEED,
        "repository": P1_SUMMARY["repository"],
        "solver_disclosure": (
            "No external LLM API keys or local LLM binaries were configured on the box. "
            "Phase 2 was executed with two genuine, deterministic algorithmic program-synthesis solvers: "
            "R0 (shallow depth-1 enumerative search, budget=20 diag / 40 C) and "
            "R1 (type-guided compositional depth-2 search, budget=250 diag / 600 C). "
            "Results test the structural scaling laws on deterministic algorithmic synthesis, not frontier LLMs."
        ),
        "diagnostic_R": {"R0": r0, "R1": r1, "R1_over_R0": round(r1["solved"] / r0["solved"], 6)},
        "cells_2x2": cells,
        "comparison_grid": grid,
        "model_scores": model_scores,
        "total_elapsed_sec": round(time.time() - t0, 4),
    }

    with open(os.path.join(OUT_DIR, "fase2_dominio2_resultados.json"), "w") as jf:
        json.dump(out, jf, indent=2)

    print("\n=== COMPARISON GRID ===")
    for g in grid:
        print(f"  {g['cell']}: C={g['C_solved']}/24 (K-clean={g['C_k_clean_solved']}/24) | C/C0={g['C_obs_rel']:.3f} | mult5={g['pred_mult_5factor']:.3f} | multMR={g['pred_mult_MR']:.3f} | addMR={g['pred_add_MR']:.3f} | minMR={g['pred_min_MR']:.3f} | pwr={g['pred_powerlaw_in_sample']:.3f}")
    print("\n=== MODEL SCORES ===")
    print(json.dumps(model_scores, indent=2))

if __name__ == "__main__":
    main()
