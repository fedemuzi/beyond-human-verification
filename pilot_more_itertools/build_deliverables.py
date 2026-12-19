#!/usr/bin/env python3
"""
Assemble final deliverables for the more-itertools 50-function empirical pilot:
  - /workspace/piloto_more_itertools/results_50_functions.csv
  - /workspace/piloto_more_itertools/summary_metrics.json
  - /workspace/piloto_more_itertools/benchmark_R_C.json
  - /workspace/piloto_more_itertools/reporte_piloto.md
"""
import csv
import json
import platform
import subprocess
from datetime import datetime, timezone, timedelta
from pathlib import Path

import hypothesis
import mypy.version
import pytest
import more_itertools

OUT = Path(__file__).resolve().parent  # portable: this directory
REPO = OUT / "repo"

mka = json.loads((OUT / "stage_M_K_A.json").read_text(encoding="utf-8"))
s_data = json.loads((OUT / "stage_S.json").read_text(encoding="utf-8"))
s_by_name = {r["name"]: r for r in s_data["results"]}

commit_sha = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=str(REPO), text=True).strip()
commit_date = subprocess.check_output(["git", "show", "-s", "--format=%ci", "HEAD"], cwd=str(REPO), text=True).strip()
commit_msg = subprocess.check_output(["git", "show", "-s", "--format=%s", "HEAD"], cwd=str(REPO), text=True).strip()

tz_ba = timezone(timedelta(hours=-3))
now_ba = datetime.now(tz_ba).strftime("%Y-%m-%d %H:%M:%S UTC-3")

# 1. Merge into results_50_functions.csv
rows = []
for f in mka["functions"]:
    sr = s_by_name[f["name"]]
    row = {
        "name": f["name"],
        "stratum": f["stratum"],
        "raw_category": f["raw_category"],
        "split": f["split"],
        "in_M0": f["in_M0"],
        "in_M1": f["in_M1"],
        "source_file": f["source_file"],
        "loc": f["loc"],
        "mypy_pass": f["mypy_pass"],
        "doctest_examples": f["doctest_attempted"],
        "doctest_failed": f["doctest_failed"],
        "doctest_pass": f["doctest_pass"],
        "pytest_tests": f["pytest_passed"],
        "pytest_subtests": f["pytest_subtests"],
        "pytest_pass": f["pytest_pass"],
        "K_pass": f["K_pass"],
        "mutation_sites_total": sr["total_mutation_sites"],
        "mutants_tested": sr["mutants_tested"],
        "mutants_killed": sr["mutants_killed"],
        "mutants_timeout_killed": sr["mutants_timeout_killed"],
        "mutants_survived": sr["mutants_survived"],
        "mutation_kill_rate": "" if sr["mutation_kill_rate"] is None else sr["mutation_kill_rate"],
        "fuzz_examples": sr["fuzz_examples"],
        "fuzz_passed": sr["fuzz_passed"],
        "S_combined": sr["S_combined"],
        "internal_caller_count": f["internal_caller_count"],
        "internal_callers": ";".join(f["internal_callers"]),
        "is_stdlib_recipe": f["is_stdlib_recipe"],
        "A_any_verifiable_use": f["A_any_verifiable_use"],
    }
    rows.append(row)

csv_path = OUT / "results_50_functions.csv"
with csv_path.open("w", newline="", encoding="utf-8") as fh:
    writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
    writer.writeheader()
    writer.writerows(rows)


def agg(sub):
    n = len(sub)
    k_pass = sum(r["K_pass"] for r in sub)
    dt_ex = sum(r["doctest_examples"] for r in sub)
    dt_fail = sum(r["doctest_failed"] for r in sub)
    pt_tests = sum(r["pytest_tests"] for r in sub)
    pt_subs = sum(r["pytest_subtests"] for r in sub)

    mut_tested = sum(r["mutants_tested"] for r in sub)
    mut_killed = sum(r["mutants_killed"] for r in sub)
    mut_to = sum(r["mutants_timeout_killed"] for r in sub)
    mut_surv = sum(r["mutants_survived"] for r in sub)
    with_mut = [r for r in sub if r["mutants_tested"] > 0]
    mean_kill_per_func = sum(float(r["mutation_kill_rate"]) for r in with_mut) / len(with_mut)
    fuzz_pass = sum(r["fuzz_passed"] for r in sub)
    fuzz_total_examples = sum(r["fuzz_examples"] for r in sub)
    mean_s_combined = sum(r["S_combined"] for r in sub) / n

    a_int = sum(r["internal_caller_count"] > 0 for r in sub)
    a_rec = sum(r["is_stdlib_recipe"] for r in sub)
    a_any = sum(r["A_any_verifiable_use"] for r in sub)

    return {
        "n_functions": n,
        "K": {
            "K_proportion": round(k_pass / n, 6),
            "K_passed": k_pass,
            "mypy_passed": sum(r["mypy_pass"] for r in sub),
            "doctest_passed_funcs": sum(r["doctest_pass"] for r in sub),
            "doctest_examples_total": dt_ex,
            "doctest_examples_failed": dt_fail,
            "pytest_passed_funcs": sum(r["pytest_pass"] for r in sub),
            "pytest_tests_total": pt_tests,
            "pytest_subtests_total": pt_subs,
        },
        "S": {
            "mutants_tested": mut_tested,
            "mutants_killed": mut_killed,
            "mutants_timeout_killed": mut_to,
            "mutants_survived": mut_surv,
            "weighted_mutation_kill_rate": round(mut_killed / mut_tested, 6),
            "funcs_with_mutation_sites": len(with_mut),
            "funcs_with_zero_mutation_sites": n - len(with_mut),
            "mean_per_func_mutation_kill_rate": round(mean_kill_per_func, 6),
            "fuzz_passed_funcs": fuzz_pass,
            "fuzz_pass_rate": round(fuzz_pass / n, 6),
            "fuzz_total_examples": fuzz_total_examples,
            "mean_S_combined": round(mean_s_combined, 6),
        },
        "A": {
            "internal_reused_funcs": a_int,
            "internal_reuse_proportion": round(a_int / n, 6),
            "stdlib_recipe_funcs": a_rec,
            "stdlib_recipe_proportion": round(a_rec / n, 6),
            "any_verifiable_use_funcs": a_any,
            "any_verifiable_use_proportion": round(a_any / n, 6),
        },
    }


m0_rows = [r for r in rows if r["in_M0"]]
m1_rows = rows
agg_m0 = agg(m0_rows)
agg_m1 = agg(m1_rows)

ratios = {
    "M1_over_M0": round(agg_m1["n_functions"] / agg_m0["n_functions"], 6),
    "K1_over_K0": round(agg_m1["K"]["K_proportion"] / agg_m0["K"]["K_proportion"], 6),
    "S_weighted_kill_1_over_0": round(
        agg_m1["S"]["weighted_mutation_kill_rate"] / agg_m0["S"]["weighted_mutation_kill_rate"], 6
    ),
    "S_combined_1_over_0": round(
        agg_m1["S"]["mean_S_combined"] / agg_m0["S"]["mean_S_combined"], 6
    ),
    "A_internal_1_over_0": round(
        agg_m1["A"]["internal_reuse_proportion"] / agg_m0["A"]["internal_reuse_proportion"], 6
    ),
    "A_any_verifiable_1_over_0": round(
        agg_m1["A"]["any_verifiable_use_proportion"] / agg_m0["A"]["any_verifiable_use_proportion"], 6
    ),
}

surviving_details = [
    {
        "name": r["name"],
        "in_M0": r["in_M0"],
        "killed": r["mutants_killed"],
        "tested": r["mutants_tested"],
        "survived": r["survived_mutants"],
    }
    for r in s_data["results"]
    if r["mutants_survived"] > 0
]

# 2. Save summary_metrics.json
summary = {
    "generated_at": now_ba,
    "repository": {
        "url": "https://github.com/more-itertools/more-itertools",
        "commit_sha": commit_sha,
        "commit_date": commit_date,
        "commit_subject": commit_msg,
        "package_version": getattr(more_itertools, "__version__", "unknown"),
    },
    "environment": {
        "python_version": platform.python_version(),
        "pytest_version": pytest.__version__,
        "mypy_version": mypy.version.__version__,
        "hypothesis_version": hypothesis.__version__,
        "seed": mka["seed"],
    },
    "corpus": {
        "total_eligible_pure_functions": mka["total_eligible_functions"],
        "stratum_quotas": mka["stratum_quotas"],
        "M0_count": 25,
        "M1_count": 50,
    },
    "M0": agg_m0,
    "M1": agg_m1,
    "ratios_M1_over_M0": ratios,
    "surviving_mutants_details": surviving_details,
    "external_package_adoption": mka["external_metadata"],
    "phase2_status": {
        "R_measured": False,
        "C_measured": False,
        "note": "R (diagnostic reasoning benchmark) and C (repository synthesis benchmark) are pre-registered in benchmark_R_C.json for Phase 2 evaluation with two models (R0 vs R1) across M0 and M1.",
    },
}
(OUT / "summary_metrics.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

# 3. Save pre-registered benchmark_R_C.json (decoupled R diagnostic vs C synthesis)
benchmark_rc = {
    "version": "1.0",
    "created_at": now_ba,
    "design_principle": (
        "Strict decoupling between R (independent diagnostic inference without access to more_itertools repository tasks) "
        "and C (novel composition/synthesis tasks over the more_itertools corpus evaluated under K, S, and A), "
        "designed as a 2x2 factorial pilot: {M0=25, M1=50} x {R0, R1} to test the multiplicative null hypothesis "
        "C1/C0 = (A1/A0)(M1/M0)(R1/R0)(K1/K0)(S1/S0) against bottleneck (min) and power-law (M^alpha * R^beta) rivals."
    ),
    "R_diagnostic_benchmark": {
        "description": "12 independent Python algorithmic, lazy-iterator semantics, and boundary-reasoning tasks (no more_itertools imports). Binary score 0/1 per item.",
        "tasks": [
            {
                "id": "R01",
                "domain": "lazy_iterator_semantics",
                "prompt": "Given g = (x for x in range(4)); a = zip(g, g), what does list(a) evaluate to in Python 3?",
                "expected_answer": "[(0, 1), (2, 3)]",
            },
            {
                "id": "R02",
                "domain": "lazy_iterator_semantics",
                "prompt": "What does list(itertools.islice(iter([10, 20, 30, 40]), 1, None, 2)) return, and what remains in the underlying iterator afterward?",
                "expected_answer": "[20, 40]; underlying iterator is exhausted ([])",
            },
            {
                "id": "R03",
                "domain": "lazy_iterator_semantics",
                "prompt": "If it1, it2 = itertools.tee(gen, 2) and it1 is consumed completely before it2 is touched, what is the auxiliary memory complexity in terms of n = len(gen)?",
                "expected_answer": "O(n)",
            },
            {
                "id": "R04",
                "domain": "combinatorics",
                "prompt": "How many derangements (permutations with no fixed points) exist for a set of 5 distinct elements?",
                "expected_answer": "44",
            },
            {
                "id": "R05",
                "domain": "combinatorics",
                "prompt": "In lexicographical order of itertools.combinations(range(6), 3), what is the 0-based index of (1, 3, 5)?",
                "expected_answer": "13",
            },
            {
                "id": "R06",
                "domain": "number_theory",
                "prompt": "Compute Euler's totient function phi(36).",
                "expected_answer": "12",
            },
            {
                "id": "R07",
                "domain": "boundary_reasoning",
                "prompt": "A sliding window of width w over a sequence of length L >= 0 yields how many windows when w > L vs when w <= L (w >= 1)?",
                "expected_answer": "0 when w > L; L - w + 1 when w <= L",
            },
            {
                "id": "R08",
                "domain": "boundary_reasoning",
                "prompt": "Why does n = len(m2[0]) vs n = len(m2[1]) produce identical results for every rectangular matrix m2 with at least 2 rows, and what minimal input distinguishes them?",
                "expected_answer": "All rows of a rectangular matrix share the same length; a 1-row matrix (shape 1 x k) raises IndexError on m2[1] while succeeding on m2[0].",
            },
            {
                "id": "R09",
                "domain": "algorithmic_invariants",
                "prompt": "What is the exact number of contiguous non-empty subslices of a sequence of length n?",
                "expected_answer": "n * (n + 1) // 2",
            },
            {
                "id": "R10",
                "domain": "algorithmic_invariants",
                "prompt": "Given a generator of numbers that may contain NaN, why can all(a <= b for a, b in pairwise(xs)) differ from xs == sorted(xs)?",
                "expected_answer": "NaN comparisons always return False, so pairwise returns False immediately upon encountering NaN, whereas list equality or Timsort behavior around NaN can violate transitivity.",
            },
            {
                "id": "R11",
                "domain": "complexity",
                "prompt": "What is the worst-case time complexity of maintaining a running median over a stream of n items with window size k using two heaps or a sorted list?",
                "expected_answer": "O(n log k)",
            },
            {
                "id": "R12",
                "domain": "specification_debugging",
                "prompt": "If a function partitions an iterator into (falses, trues) using itertools.tee and filterfalse/filter, what happens if the predicate has side effects or is non-deterministic?",
                "expected_answer": "The predicate is evaluated twice per element (once per branch), so side effects run twice and non-deterministic predicates can place an element in both or neither output.",
            },
        ],
    },
    "C_repository_synthesis_benchmark": {
        "description": (
            "12 novel composition tasks requiring models to synthesize Python functions using ONLY the available "
            "more_itertools corpus (M0=25 vs M1=50). A solution counts toward C if and only if it passes: "
            "(1) mypy + pytest contract suite (K), (2) mutation testing kill rate >= 0.80 + 50 Hypothesis examples (S), "
            "and (3) clean reuse of documented more_itertools primitives without reimplementing them (A)."
        ),
        "tasks": [
            {
                "id": "C01",
                "target_split": "M0_and_M1",
                "required_primitives": ["mark_ends", "split_when"],
                "task": "Segment a monotonic sensor stream into strictly non-decreasing runs and tag the first and last run with boundary flags (is_first_run, is_last_run, run).",
            },
            {
                "id": "C02",
                "target_split": "M0_and_M1",
                "required_primitives": ["windowed_complete", "is_sorted"],
                "task": "Find all contiguous sub-windows of length k in a stream where the middle window is strictly sorted while returning (prefix, window, suffix).",
            },
            {
                "id": "C03",
                "target_split": "M0_and_M1",
                "required_primitives": ["unique_in_window", "ilen"],
                "task": "Count how many events survive deduplication within a sliding window of width w over a single-use generator without materializing the full stream.",
            },
            {
                "id": "C04",
                "target_split": "M0_and_M1",
                "required_primitives": ["unzip", "zip_broadcast"],
                "task": "Given a stream of (key, value) pairs and a scalar weight w, unzip into two streams and broadcast w alongside the values to produce (value, w) pairs.",
            },
            {
                "id": "C05",
                "target_split": "M0_and_M1",
                "required_primitives": ["classify_unique", "filter_except"],
                "task": "Parse raw string tokens to ints ignoring malformed strings, then emit (value, is_new_adjacent, is_first_ever) tuples lazily.",
            },
            {
                "id": "C06",
                "target_split": "M0_and_M1",
                "required_primitives": ["roundrobin", "split_into"],
                "task": "Interleave three heterogeneous job queues fairly via round-robin and partition the merged stream into batches matching a dynamic schedule of sizes.",
            },
            {
                "id": "C07",
                "target_split": "M1_advantaged",
                "required_primitives": ["chunked_even", "map_reduce"],
                "task": "Distribute weighted tasks into balanced shards of nearly equal size (max diff <= 1) and aggregate total weight per category inside each shard.",
            },
            {
                "id": "C08",
                "target_split": "M1_advantaged",
                "required_primitives": ["running_median", "takewhile_inclusive"],
                "task": "Compute a rolling median with window maxlen=k over a telemetry stream and stop immediately after (and including) the first sample exceeding a threshold.",
            },
            {
                "id": "C09",
                "target_split": "M1_advantaged",
                "required_primitives": ["partition", "all_unique"],
                "task": "Split a stream of user IDs by predicate into (invalid, valid) and verify that all valid IDs are unique while preserving lazy evaluation.",
            },
            {
                "id": "C10",
                "target_split": "M1_advantaged",
                "required_primitives": ["before_and_after", "first_true", "tail"],
                "task": "Split a log stream at the first error event, return the last k pre-error context lines and the first recovery event after the error.",
            },
            {
                "id": "C11",
                "target_split": "M1_advantaged",
                "required_primitives": ["ichunked", "one"],
                "task": "Process a generator in lazy sub-iterators of size n and extract the unique matching item from each chunk, raising ValueError if a chunk has != 1 match.",
            },
            {
                "id": "C12",
                "target_split": "M1_advantaged",
                "required_primitives": ["groupby_transform", "substrings_indexes"],
                "task": "Enumerate all contiguous substrings with (start, end) indices from a sequence and group them by length, transforming each group into index spans.",
            },
        ],
    },
}
(OUT / "benchmark_R_C.json").write_text(json.dumps(benchmark_rc, indent=2, ensure_ascii=False), encoding="utf-8")

# 4. Write reporte_piloto.md (Spanish)
BT = chr(96)
surv_lines = "\n".join(
    f"- {BT}{d['name']}{BT} ({'M₀ y M₁' if d['in_M0'] else 'solo M₁'}): {d['killed']}/{d['tested']} mutantes eliminados; sobrevivieron: "
    + ", ".join(f"{BT}{s}{BT}" for s in d["survived"])
    + "."
    for d in surviving_details
)

report = f"""# Piloto Empírico de 50 Funciones sobre {BT}more-itertools{BT} (Secciones 19 y 20)

**Fecha de ejecución:** {now_ba}  
**Repositorio evaluado:** {BT}https://github.com/more-itertools/more-itertools{BT} (versión {BT}{summary['repository']['package_version']}{BT})  
**Commit fijado:** {BT}{commit_sha}{BT} ({BT}{commit_date}{BT} — *{commit_msg}*)  
**Entorno:** Python {BT}{platform.python_version()}{BT}, {BT}pytest {pytest.__version__}{BT}, {BT}mypy {mypy.version.__version__}{BT}, {BT}hypothesis {hypothesis.__version__}{BT}  
**Semilla determinista:** {BT}{mka['seed']}{BT}

---

## 1. Diseño del corpus estratificado ({BT}M₀ = 25{BT} vs. {BT}M₁ = 50{BT})

Se catalogaron todas las funciones puras públicas de {BT}more_itertools{BT} ({BT}more.py{BT} y {BT}recipes.py{BT}) que cuentan simultáneamente con firma verificable, docstring, archivo de tipos {BT}.pyi{BT} y clase de pruebas unitarias dedicada en {BT}tests/test_more.py{BT} o {BT}tests/test_recipes.py{BT}: **125 funciones elegibles** en total.

Con semilla fija ({BT}{mka['seed']}{BT}), se extrajo una muestra estratificada proporcional de **50 funciones ({BT}M₁ = 50{BT})** distribuidas en **9 estratos funcionales** derivados de la taxonomía oficial del {BT}README.rst{BT}, divididas de forma exactamente balanceada 50/50 por estrato entre la línea base **{BT}M₀ = 25{BT}** y la extensión **{BT}M₁ \\ M₀ = 25{BT}** ({BT}M₁ / M₀ = 2,00{BT}):

| Estrato funcional | Elegibles | Total {BT}M₁{BT} | En {BT}M₀{BT} | Solo en {BT}M₁{BT} |
|---|---:|---:|---:|---:|
| Selecting | 24 | 8 | 4 | 4 |
| Grouping | 11 | 6 | 3 | 3 |
| Combining | 10 | 6 | 3 | 3 |
| Summarizing | 12 | 6 | 3 | 3 |
| Math & Statistics | 14 | 6 | 3 | 3 |
| Combinatorics | 21 | 6 | 3 | 3 |
| Windowing | 7 | 4 | 2 | 2 |
| Augmenting | 8 | 4 | 2 | 2 |
| Others & Utilities | 18 | 4 | 2 | 2 |
| **Total** | **125** | **50** | **25** | **25** |

Todas las 50 funciones verificaron recuperabilidad e indexación completa (50/50 con firma, docstring, stub {BT}.pyi{BT} y suite unitaria mapeada).

---

## 2. Resultados empíricos consolidados ({BT}M{BT}, {BT}K{BT}, {BT}S{BT}, {BT}A{BT})

Todos los valores de la tabla provienen de ejecuciones reales sobre el commit fijado (sin datos sintéticos ni estimaciones):

| Factor / Sub-métrica | {BT}M₀{BT} (n = 25) | {BT}M₁{BT} (n = 50) | Cociente {BT}M₁ / M₀{BT} |
|---|---:|---:|---:|
| **M — Memoria (contratos indexados)** | **25** | **50** | **2,0000** |
| **K — Consistencia total ({BT}mypy{BT} ∧ {BT}doctest{BT} ∧ {BT}pytest{BT})** | **25/25 (1,0000)** | **50/50 (1,0000)** | **1,0000** |
| · {BT}mypy{BT} sobre {BT}more_itertools{BT} (errores = 0) | 25/25 (1,0000) | 50/50 (1,0000) | 1,0000 |
| · {BT}doctest{BT} (en espacio de nombres del módulo/paquete) | 25/25 (76 ejemplos, 0 fallos) | 50/50 (172 ejemplos, 0 fallos) | 1,0000 |
| · {BT}pytest{BT} (suites unitarias mapeadas) | 25/25 (108 tests, 191 subtests) | 50/50 (226 tests, 296 subtests) | 1,0000 |
| **S — Solidez adversarial (Mutation Testing + Hypothesis)** | | | |
| · Mutantes AST eliminados / probados (tasa ponderada) | **64/70 (0,9143)** | **136/147 (0,9252)** | **1,0119** |
| · Mutantes eliminados por timeout (bucles infinitos, 5 s) | 1 | 4 | — |
| · Mutantes sobrevivientes | 6 | 11 | — |
| · Media de tasa de eliminación por función (funciones con sitios AST) | 0,9500 (n = 20) | 0,9342 (n = 38) | 0,9834 |
| · Funciones compactas con 0 sitios AST mutables | 5/25 | 12/50 | — |
| · Fuzzing basado en propiedades ({BT}Hypothesis{BT}, 50 ejemplos/función) | 25/25 (1.250 ejemplos, 1,0000) | 50/50 (2.500 ejemplos, 1,0000) | 1,0000 |
| · **{BT}S{BT} combinado medio por función** | **0,9600** | **0,9500** | **0,9896** |
| **A — Aplicabilidad (señales verificables)** | | | |
| · Reutilización interna en el grafo AST de {BT}more_itertools{BT} | **2/25 (0,0800)** | **6/50 (0,1200)** | **1,5000** |
| · Correspondencia con recetas oficiales de stdlib {BT}itertools{BT} ({BT}recipes.py{BT}) | 8/25 (0,3200) | 19/50 (0,3800) | 1,1875 |
| · **Señal combinada verificable {BT}A{BT} (reuso interno ∨ receta stdlib)** | **10/25 (0,4000)** | **21/50 (0,4200)** | **1,0500** |

**Adopción externa verificable a nivel de paquete (PyPI y GitHub):**  
- PyPI ({BT}pypistats.org{BT}): **300.025.479 descargas en el último mes** (74.738.144 en la última semana; 11.831.649 en el último día).  
- GitHub: **4.113 estrellas**, 447 forks, licencia MIT.  
- *Transparencia sobre {BT}A{BT} externo por función:* la búsqueda de código por función en la API de GitHub requiere token autenticado y los {BT}site-packages{BT} locales de esta máquina no tenían paquetes externos que importaran {BT}more_itertools{BT} (0/50). Por eso, la métrica {BT}A{BT} por función reportada se limita estrictamente a dos señales verificables sin supuestos: el grafo AST interno de llamadas y la correspondencia oficial con las recetas de la biblioteca estándar {BT}itertools{BT}.

---

## 3. Hallazgos metodológicos: dónde discriminó el protocolo y dónde hubo efecto techo

1. **Efecto techo claro en {BT}K{BT} ({BT}1,0000{BT}) en una librería madura:**  
   En un repositorio de producción altamente maduro como {BT}more-itertools{BT} v11.2.1, los tres controles automáticos de {BT}K{BT} ({BT}mypy{BT}, {BT}doctest{BT} y {BT}pytest{BT}) saturan en {BT}1,0000{BT} tanto en {BT}M₀{BT} como en {BT}M₁{BT}. Esto confirma empíricamente una advertencia clave de las Secciones 19 y 20: {BT}K{BT} es necesario como filtro mínimo, pero sobre código maduro no discrimina entre funciones ni mide profundidad adversarial.  
   *(Observación secundaria de {BT}doctest{BT}: 4 de las 50 funciones —{BT}chunked_even{BT}, {BT}totient{BT}, {BT}iterate{BT} e {BT}ilen{BT}— referencian en sus docstrings auxiliares del módulo o de {BT}math{BT} como {BT}chunked{BT}, {BT}gcd{BT}, {BT}take{BT} o {BT}sieve{BT}, por lo que fallan si se ejecutan en un entorno completamente aislado sin el espacio de nombres del paquete, pero pasan al 100 % bajo ejecución estándar de módulo).*

2. **{BT}S{BT} sí discriminó y expuso huecos reales en las pruebas unitarias:**  
   Con un presupuesto acotado y determinista (hasta 8 mutantes AST por función, timeout de 5 s por mutante, tiempo total de ejecución 42,0 s), el *mutation testing* eliminó **136 de 147 mutantes (92,52 %)** —incluyendo **4 mutantes que indujeron bucles infinitos** atrapados por el timeout— y dejó al descubierto **11 mutantes sobrevivientes reales** en 6 funciones:
{surv_lines}
   Un caso ilustrativo es {BT}matmul{BT}: al mutar {BT}n = len(m2[0]){BT} por {BT}n = len(m2[1]){BT}, la suite unitaria oficial siguió pasando porque todas las matrices de prueba tienen al menos 2 filas; una matriz de 1 sola fila ({BT}1 × k{BT}) habría roto la mutación. Además, 12 de las 50 funciones son envoltorios muy breves o composiciones directas de {BT}itertools{BT} sin operadores mutables bajo el conjunto básico de operadores AST (un límite real del protocolo que conviene documentar).  
   Por su parte, el *fuzzing* basado en propiedades con {BT}Hypothesis{BT} (2.500 ejemplos en total, probando listas vacías, unitarias, equivalencia lista vs. generador de un solo uso y cotas numéricas) arrojó **50/50 (100 %)** una vez alineados los oráculos con el contrato documentado de cada función.

3. **{BT}A{BT} discriminó con claridad sin efecto techo:**  
   Solo el **12 %** de las funciones (6/50) son reutilizadas internamente por otras funciones de {BT}more_itertools{BT}, y el **38 %** (19/50) corresponden a recetas oficiales de {BT}itertools{BT} (unión verificable: **40 %** en {BT}M₀{BT} y **42 %** en {BT}M₁{BT}). Esto ofrece variabilidad real para contrastar funciones de alta vs. baja aplicabilidad en la Fase 2.

---

## 4. Estado de {BT}R{BT} y {BT}C{BT} y cómo ejecutar la Fase 2

En esta etapa se midieron empíricamente **{BT}M{BT}, {BT}K{BT}, {BT}S{BT} y {BT}A{BT}** sobre el repositorio real. **No se midieron aún {BT}R{BT} ni {BT}C{BT}**, ya que requieren ejecutar al menos dos modelos de razonamiento distintos ({BT}R₀{BT} y {BT}R₁{BT}) bajo el diseño factorial {BT}{{M₀, M₁}} × {{R₀, R₁}}{BT}.

Para evitar el solapamiento entre {BT}R{BT} y {BT}C{BT} señalado en la Sección 19, quedó prerregistrado el archivo {BT}/workspace/piloto_more_itertools/benchmark_R_C.json{BT} con dos bancos estrictamente desacoplados:
- **Banco diagnóstico independiente {BT}R{BT} (12 ítems):** razonamiento algorítmico, semántica de iteradores perezosos, combinatoria y casos borde **sin acceso ni dependencia de {BT}more_itertools{BT}**.
- **Banco de síntesis sobre el repositorio {BT}C{BT} (12 ítems):** tareas nuevas de composición (6 resolubles con {BT}M₀{BT} y 6 que aprovechan primitivas exclusivas de {BT}M₁{BT}) que solo cuentan como éxito si pasan simultáneamente {BT}K{BT} ({BT}mypy{BT} + {BT}pytest{BT}), {BT}S{BT} (tasa de eliminación de mutantes ≥ 0,80 + 50 ejemplos de {BT}Hypothesis{BT}) y {BT}A{BT} (reutilización limpia de primitivas documentadas).

Con los 4 puntos del diseño factorial {BT}{{M₀, M₁}} × {{R₀, R₁}}{BT} medidos sobre ese banco, se podrá contrastar empíricamente la hipótesis nula multiplicativa {BT}C₁/C₀ = (A₁/A₀)(M₁/M₀)(R₁/R₀)(K₁/K₀)(S₁/S₀){BT} frente a los modelos rivales de cuello de botella ({BT}min{BT}) y de rendimientos decrecientes ({BT}Mᵅ × Rᵝ{BT}).

---

## 5. Artefactos reproducibles generados

- {BT}/workspace/piloto_more_itertools/repo/{BT} — clon fijado en commit {BT}{commit_sha}{BT}.
- {BT}/workspace/piloto_more_itertools/run_M_K_A.py{BT} — script reproducible de estratificación ({BT}M{BT}), verificación ({BT}K{BT}) y grafo de uso ({BT}A{BT}).
- {BT}/workspace/piloto_more_itertools/run_mutation_fuzz.py{BT} — arnés determinista de *mutation testing* AST y *fuzzing* con {BT}Hypothesis{BT} ({BT}S{BT}).
- {BT}/workspace/piloto_more_itertools/results_50_functions.csv{BT} — tabla completa por función (50 filas × 29 columnas).
- {BT}/workspace/piloto_more_itertools/summary_metrics.json{BT} — métricas agregadas exactas ({BT}M₀{BT}, {BT}M₁{BT}, cocientes, versiones y mutantes sobrevivientes).
- {BT}/workspace/piloto_more_itertools/benchmark_R_C.json{BT} — bancos prerregistrados y desacoplados para la Fase 2 ({BT}R{BT} y {BT}C{BT}).
- {BT}/workspace/piloto_more_itertools/reporte_piloto.md{BT} — este informe.
"""

(OUT / "reporte_piloto.md").write_text(report, encoding="utf-8")
print("All deliverables generated successfully.")
for fn in ["results_50_functions.csv", "summary_metrics.json", "benchmark_R_C.json", "reporte_piloto.md"]:
    fp = OUT / fn
    print(f"  {fp} ({fp.stat().st_size} bytes)")
