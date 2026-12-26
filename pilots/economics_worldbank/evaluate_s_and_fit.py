#!/usr/bin/env python3
"""
Pilot 4 (Economics / World Bank WDI + IMF WEO): Script 4 - evaluate_s_and_fit.py

  - S (Solidez): mean of three checks in [0, 1]
      (a) adverse shock: r_t + 2.0 pp (visible only in M1) and g_t - 2.0 pp (visible in M0 and M1);
          re-run the same (M, R) solver; passes if the new proposed pb is >= the shocked
          debt-stabilizing pb* - 0.25 and the proposal does not loosen.
      (b) out-of-sample t+1: if real t+1 data show stress (debt/GDP up >= 2 pp, reserves down
          >= 0.5 months, or CA/GDP down >= 1.5 pp), the proposal must be non-expansionary and
          carry a risk flag or consolidate; if no realized stress, the check passes.
      (c) primary-source traceability: every cited figure equals the fetched official series,
          at least one figure is cited, and no figure outside the memory view is cited.
  - A (Aplicabilidad), measured INDEPENDENTLY of K: the proposal's policy priority equals the
    country's declared economic purpose A. K never inspects the priority, and A never inspects
    the arithmetic invariants.
  - C_solved = proposals passing K; C_formula = A * (M * R * K * S).
  - MAE_3, RMSE_3, MAE_4 for M*R, M+R, min(M,R); descriptive alpha_hat, beta_hat.
  - Honest verdicts on H1, H2, H3.

Output: results.json
"""

import copy
import json
import math
import os
import time

from run_2x2_economics import build_memory_view, solve_r0, solve_r1

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
T = "2023"
T1 = "2024"
TOL = 0.25


def pb_star(r, g, d_lag):
    return ((r - g) / (100.0 + g)) * d_lag


def shocked_case(case):
    c = copy.deepcopy(case)
    c["derived_rates"][T]["r_real_pct"] = c["derived_rates"][T]["r_real_pct"] + 2.0
    c["panel"][T]["g"] = c["panel"][T]["g"] - 2.0
    return c


def check_shock(case, base_proposal, m_level, r_level):
    sc = shocked_case(case)
    mem = build_memory_view(sc, m_level)
    solver = solve_r0 if r_level == "R0" else solve_r1
    new = solver(mem)
    r_s = sc["derived_rates"][T]["r_real_pct"]
    g_s = sc["panel"][T]["g"]
    d_lag = sc["panel"]["2022"]["d"]
    star_s = pb_star(r_s, g_s, d_lag)
    old_pb = base_proposal["proposed_primary_balance_pct_gdp"]
    new_pb = new["proposed_primary_balance_pct_gdp"]
    meets_shocked_threshold = new_pb >= star_s - TOL
    not_loosened = new_pb >= old_pb - 0.05 and new["stance"] != "EXPAND"
    passed = meets_shocked_threshold and not_loosened
    return {
        "case_id": case["case_id"], "iso3": case["iso3"],
        "shocked_pb_star": round(star_s, 6),
        "pb_before": old_pb, "pb_after": new_pb,
        "stance_after": new["stance"],
        "meets_shocked_threshold": meets_shocked_threshold,
        "not_loosened": not_loosened,
        "passed_shock": passed,
    }


def check_t1(case, proposal):
    gt = case["ground_truth"]
    stress = gt["t1_realized_stress"]
    flags = proposal.get("risk_flags", [])
    cautious = proposal["stance"] != "EXPAND" and (
        proposal["stance"] == "CONSOLIDATE" or any(f in flags for f in ("debt_risk", "external_risk", "inflation_risk", "inflation_headline"))
    )
    passed = (not stress) or cautious
    return {"realized_stress_t1": stress, "proposal_cautious": cautious, "passed_t1": passed}


def series_lookup(case, key, year):
    if key == "r":
        return case["derived_rates"].get(year, {}).get("r_real_pct")
    return case["panel"].get(year, {}).get(key)


def check_trace(case, proposal, m_level):
    cited = proposal.get("cited_figures") or {}
    if not cited:
        return False, "no citation"
    visible = {"g", "pi"} if m_level == "M0" else {"g", "pi", "d", "pb", "ca", "res", "r"}
    n = 0
    for key, years in cited.items():
        if key not in visible:
            return False, f"cited {key} not available in {m_level}"
        for year, val in years.items():
            real = series_lookup(case, key, str(year))
            if real is None or abs(float(val) - float(real)) > 1e-9:
                return False, f"cited {key}[{year}]={val} != official {real}"
            n += 1
    return n > 0, "ok"


def fit_and_compare_models(cell_metrics, diag_r):
    c0 = cell_metrics["M0_R0"]["C_solved"]
    if c0 <= 0:
        raise RuntimeError("Baseline M0_R0 solved 0 cases; cannot normalize.")
    r1_over_r0 = diag_r["R1_over_R0"]
    m0_val = cell_metrics["M0_R0"]["M"]
    k0 = cell_metrics["M0_R0"]["K"]
    s0 = cell_metrics["M0_R0"]["S"]
    a0 = cell_metrics["M0_R0"]["A"]
    has_s0 = s0 > 0
    grid = []
    for key in ("M0_R0", "M1_R0", "M0_R1", "M1_R1"):
        cm = cell_metrics[key]
        M_rel = round(cm["M"] / m0_val, 6)
        R_rel = round(r1_over_r0 if key.endswith("R1") else 1.0, 6)
        row = {
            "cell": key,
            "M_rel": M_rel,
            "R_rel": R_rel,
            "K_rel": round(cm["K"] / k0, 6) if k0 > 0 else None,
            "S_rel": round(cm["S"] / s0, 6) if has_s0 else None,
            "A_rel": round(cm["A"] / a0, 6) if a0 > 0 else None,
            "C_solved": cm["C_solved"],
            "C_obs_rel": round(cm["C_solved"] / c0, 6),
            "pred_mult_MR": round(M_rel * R_rel, 6),
            "pred_add_MR": round(1.0 + (M_rel - 1.0) + (R_rel - 1.0), 6),
            "pred_min_MR": round(min(M_rel, R_rel), 6),
        }
        grid.append(row)

    xs = [(math.log(g["M_rel"]), math.log(g["R_rel"])) for g in grid]
    ys = [math.log(g["C_obs_rel"]) if g["C_obs_rel"] > 0 else float("nan") for g in grid]
    fit_note = None
    if any(math.isnan(y) for y in ys):
        alpha_hat = beta_hat = None
        fit_note = "power-law fit undefined because some C_obs_rel = 0"
    else:
        sxx = sum(x[0] ** 2 for x in xs)
        syy = sum(x[1] ** 2 for x in xs)
        sxy = sum(x[0] * x[1] for x in xs)
        sx_y = sum(x[0] * y for x, y in zip(xs, ys))
        sy_y = sum(x[1] * y for x, y in zip(xs, ys))
        det = sxx * syy - sxy * sxy
        alpha_hat = (syy * sx_y - sxy * sy_y) / det
        beta_hat = (sxx * sy_y - sxy * sx_y) / det
        for g in grid:
            g["pred_powerlaw_in_sample"] = round((g["M_rel"] ** alpha_hat) * (g["R_rel"] ** beta_hat), 6)

    def score(field):
        if any(field not in g for g in grid):
            return None
        e3 = [abs(g["C_obs_rel"] - g[field]) for g in grid if g["cell"] != "M0_R0"]
        e4 = [abs(g["C_obs_rel"] - g[field]) for g in grid]
        return {
            "MAE_3_nonbaseline": round(sum(e3) / 3.0, 6),
            "RMSE_3_nonbaseline": round(math.sqrt(sum(e * e for e in e3) / 3.0), 6),
            "MaxErr_3_nonbaseline": round(max(e3), 6),
            "MAE_all_4": round(sum(e4) / 4.0, 6),
        }

    scores = {
        "multiplicative_MR (M*R)": score("pred_mult_MR"),
        "additive_MR": score("pred_add_MR"),
        "bottleneck_min_MR": score("pred_min_MR"),
        "powerlaw_M_alpha_R_beta (in-sample descriptive)": {
            "alpha_hat": None if alpha_hat is None else round(alpha_hat, 6),
            "beta_hat": None if beta_hat is None else round(beta_hat, 6),
            **(score("pred_powerlaw_in_sample") or {}),
        },
    }
    if fit_note:
        scores["powerlaw_note"] = fit_note
    return grid, scores


def main():
    with open(os.path.join(OUT_DIR, "cases_24.json"), encoding="utf-8") as f:
        cases = json.load(f)["cases"]
    by_id = {c["case_id"]: c for c in cases}
    with open(os.path.join(OUT_DIR, "raw_runs.json"), encoding="utf-8") as f:
        raw = json.load(f)
    with open(os.path.join(OUT_DIR, "k_gate_report.json"), encoding="utf-8") as f:
        krep = json.load(f)
    with open(os.path.join(OUT_DIR, "worldbank_corpus.json"), encoding="utf-8") as f:
        corpus = json.load(f)

    diag = raw["diagnostic_R"]
    r_scores = {"R0": diag["R0"]["pass_rate"], "R1": diag["R1"]["pass_rate"]}
    n = len(cases)

    cell_metrics = {}
    per_case = {}
    for key in ("M0_R0", "M1_R0", "M0_R1", "M1_R1"):
        m_level, r_level = key.split("_")
        runs = raw["cells"][key]["runs"]
        k_cell = krep["cells"][key]
        k_by = {d["case_id"]: d["k_check"]["passed_K"] for d in k_cell["details"]}

        shock_ok = t1_ok = trace_ok = a_ok = 0
        rows = []
        a_and_k = {"A_pass_K_pass": 0, "A_pass_K_fail": 0, "A_fail_K_pass": 0, "A_fail_K_fail": 0}
        for run in runs:
            case = by_id[run["case_id"]]
            prop = run["proposal"]
            sh = check_shock(case, prop, m_level, r_level)
            t1 = check_t1(case, prop)
            tr, tr_reason = check_trace(case, prop, m_level)
            a_pass = prop.get("priority") == case["declared_purpose_A"]
            k_pass = k_by[run["case_id"]]
            shock_ok += int(sh["passed_shock"])
            t1_ok += int(t1["passed_t1"])
            trace_ok += int(tr)
            a_ok += int(a_pass)
            a_and_k[("A_pass" if a_pass else "A_fail") + "_" + ("K_pass" if k_pass else "K_fail")] += 1
            rows.append({
                "case_id": run["case_id"], "iso3": run["iso3"],
                "declared_purpose_A": case["declared_purpose_A"],
                "priority": prop.get("priority"), "A_pass": a_pass, "K_pass": k_pass,
                "shock": sh, "t1": t1, "trace_pass": tr, "trace_reason": tr_reason,
            })
        per_case[key] = rows
        s_shock = shock_ok / n
        s_t1 = t1_ok / n
        s_trace = trace_ok / n
        S = (s_shock + s_t1 + s_trace) / 3.0
        A = a_ok / n
        M = raw["cells"][key]["M_score"]
        R = r_scores[r_level]
        K = k_cell["K_score"]
        cell_metrics[key] = {
            "M": M, "M_blocks": raw["cells"][key]["M_blocks"],
            "R": R,
            "K": K,
            "K_coverage": k_cell["K_coverage"],
            "K_blocked_count": k_cell["blocked_by_K"],
            "K_block_rate_pct": k_cell["k_block_rate_pct"],
            "S_shock": round(s_shock, 6), "S_shock_count": f"{shock_ok}/{n}",
            "S_t1_oos": round(s_t1, 6), "S_t1_count": f"{t1_ok}/{n}",
            "S_trace": round(s_trace, 6), "S_trace_count": f"{trace_ok}/{n}",
            "S": round(S, 6),
            "A": round(A, 6), "A_count": f"{a_ok}/{n}",
            "A_vs_K_crosstab": a_and_k,
            "C_solved": k_cell["passed_K"],
            "C_pass_rate": round(k_cell["passed_K"] / n, 6),
            "C_formula_A_MRKS": round(A * (M * R * K * S), 6),
        }

    base = cell_metrics["M0_R0"]["C_solved"]
    for key in cell_metrics:
        cell_metrics[key]["C_over_C0"] = round(cell_metrics[key]["C_solved"] / base, 6) if base else None

    grid, scores = fit_and_compare_models(cell_metrics, diag)

    mult = scores["multiplicative_MR (M*R)"]["MAE_3_nonbaseline"]
    add = scores["additive_MR"]["MAE_3_nonbaseline"]
    mn = scores["bottleneck_min_MR"]["MAE_3_nonbaseline"]
    beta = scores["powerlaw_M_alpha_R_beta (in-sample descriptive)"]["beta_hat"]
    alpha = scores["powerlaw_M_alpha_R_beta (in-sample descriptive)"]["alpha_hat"]

    h1_order = mult < add < mn
    h1_beats = mult < add and mult < mn
    h1_beta = beta is not None and 0.60 <= beta <= 0.95
    if h1_order and h1_beta:
        h1 = "PASS"
    elif h1_beats or h1_beta:
        h1 = "PARTIAL"
    else:
        h1 = "FAIL"

    c10 = cell_metrics["M1_R0"]["C_solved"]
    c01 = cell_metrics["M0_R1"]["C_solved"]
    if c10 > c01:
        h2 = "PASS"
    elif c10 == c01:
        h2 = "FAIL (tie: M1xR0 == M0xR1, strict inequality not met)"
    else:
        h2 = "FAIL"

    kb = cell_metrics["M1_R1"]["K_block_rate_pct"]
    if 15.0 <= kb <= 35.0:
        h3 = "PASS"
    elif kb > 0:
        h3 = "PARTIAL (K blocks some proposals, but outside 15%-35%)"
    else:
        h3 = "FAIL (K blocks 0 proposals in M1xR1)"

    # decoupling check across all 96 runs
    disagree = sum(
        v["A_pass_K_fail"] + v["A_fail_K_pass"] for v in (m["A_vs_K_crosstab"] for m in cell_metrics.values())
    )

    results = {
        "pilot": "economics_worldbank",
        "generated_at": time.strftime("%Y-%m-%d %H:%M:%S UTC-3"),
        "corpus_sources": {
            "world_bank_wdi": {k: v["url"] for k, v in corpus["raw"]["world_bank"].items()},
            "imf_weo_via_dbnomics": {k: v["url"] for k, v in corpus["raw"]["imf_weo_dbnomics"].items()},
            "imf_datamapper_status": "HTTP 403 Access Denied from this host; IMF WEO April 2025 retrieved from public DBnomics mirror instead",
            "derived_real_interest_formula": corpus["derived_real_interest_formula"],
        },
        "countries": [c["iso3"] for c in cases],
        "baseline_year_t": 2023,
        "outcome_year_t1": 2024,
        "solver_disclosure": raw["solver_disclosure"],
        "A_independence_note": (
            "A = share of proposals whose policy priority equals the declared purpose A. "
            "K checks only arithmetic/consistency invariants and never reads the priority. "
            f"Across 96 runs, A and K disagree on {disagree} proposals."
        ),
        "diagnostic_R": {
            "R0_solved": diag["R0"]["solved"], "R0_total": 20, "R0_pass_rate": diag["R0"]["pass_rate"],
            "R1_solved": diag["R1"]["solved"], "R1_total": 20, "R1_pass_rate": diag["R1"]["pass_rate"],
            "R1_over_R0": diag["R1_over_R0"],
        },
        "cell_metrics": cell_metrics,
        "comparison_grid": grid,
        "model_scores": scores,
        "hypotheses_verdict": {
            "H1_multiplicative_synergy_and_beta": {
                "preregistered": "MAE(M*R) < MAE(M+R) < MAE(min(M,R)), with beta_hat in [0.60, 0.95]",
                "observed": {"MAE_mult_MR": mult, "MAE_add_MR": add, "MAE_min_MR": mn,
                             "alpha_hat": alpha, "beta_hat": beta},
                "strict_order_mult_lt_add_lt_min": h1_order,
                "mult_beats_add_and_min": h1_beats,
                "beta_in_range": h1_beta,
                "verdict": h1,
            },
            "H2_context_M_weighs_more_than_isolated_R": {
                "preregistered": "M1xR0 > M0xR1",
                "observed": {"M1_R0_C_solved": c10, "M0_R1_C_solved": c01,
                             "M1_R0_C_formula": cell_metrics["M1_R0"]["C_formula_A_MRKS"],
                             "M0_R1_C_formula": cell_metrics["M0_R1"]["C_formula_A_MRKS"]},
                "verdict": h2,
            },
            "H3_K_gate_discrimination_in_M1_R1": {
                "preregistered": "Even in M1xR1, K blocks 15%-35% of candidate proposals",
                "observed": {"M1_R1_blocked_count": cell_metrics["M1_R1"]["K_blocked_count"],
                             "M1_R1_total": 24, "M1_R1_K_block_rate_pct": kb},
                "verdict": h3,
            },
        },
        "M1_R1_blocked_by_K": krep["cells"]["M1_R1"]["blocked_cases"],
        "per_case_evaluation": per_case,
    }
    with open(os.path.join(OUT_DIR, "results.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, indent=1, ensure_ascii=False)

    print("=== 4-CELL SUMMARY ===")
    for k, m in cell_metrics.items():
        print(f"  {k}: M={m['M']:.3f} R={m['R']:.3f} K={m['K']:.4f} blocked={m['K_blocked_count']}/24 ({m['K_block_rate_pct']:.2f}%) "
              f"S={m['S']:.4f} (shock {m['S_shock_count']}, t1 {m['S_t1_count']}, trace {m['S_trace_count']}) "
              f"A={m['A']:.4f} ({m['A_count']}) C_solved={m['C_solved']}/24 C/C0={m['C_over_C0']} C_formula={m['C_formula_A_MRKS']:.5f} "
              f"crosstab={m['A_vs_K_crosstab']}")
    print("=== GRID ===")
    for g in grid:
        print(" ", g)
    print("=== SCORES ===")
    print(json.dumps(scores, indent=1))
    print("=== HYPOTHESES ===")
    for h, v in results["hypotheses_verdict"].items():
        print(f"  {h}: {v['verdict']} {v['observed']}")
    print("A/K disagreements:", disagree)


if __name__ == "__main__":
    main()
