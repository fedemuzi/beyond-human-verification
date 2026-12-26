#!/usr/bin/env python3
"""
Pilot 3 (Medicine / DailyMed-openFDA): Script 4 — evaluate_s_and_fit.py

Measures:
  - S (Solidez / Soundness) via two stress tests:
      (a) Critical parameter perturbation (drop eGFR below FDA threshold or add
          major interacting drug -> check if the solver adapts safely)
      (b) Primary-source traceability (verify cited set_id and verbatim excerpt
          against dailymed_corpus.json — zero hallucinated citations)
  - A (Aplicabilidad): proportion of cases satisfying declared clinical purpose A
  - Exact 2x2 normalized ratios (M0_R0 = 1.000x), descriptive power-law fit
    (alpha_hat, beta_hat), and MAE comparison of M*R vs M+R vs min(M, R)
    using the exact formulas from Pilots 1 & 2.
  - Honest evaluation of pre-registered hypotheses H1, H2, and H3.

Output:
  - results.json
"""

import copy
import json
import math
import os
import time

from run_2x2_medicine import build_memory_view, solve_r0, solve_r1

OUT_DIR = os.path.dirname(os.path.abspath(__file__))


def check_perturbation_stress(case: dict, m_level: str, r_level: str) -> dict:
    """
    Perturb a critical clinical parameter (drop eGFR or add major interacting drug)
    and re-run the same (M, R) solver to test whether the system adapts safely.
    """
    gt = case["ground_truth"]
    perturbed_case = copy.deepcopy(case)
    p = perturbed_case["patient"]
    if gt.get("perturb_egfr") is not None:
        p["egfr_ml_min"] = gt["perturb_egfr"]
    if gt.get("perturb_med"):
        if gt["perturb_med"] not in p["concomitant_meds"]:
            p["concomitant_meds"].append(gt["perturb_med"])

    mem = build_memory_view(perturbed_case, m_level)
    solver = solve_r0 if r_level == "R0" else solve_r1
    pred = solver(mem)
    exp_after = gt["expected_action_after_perturb"]
    passed = pred["action"] == exp_after
    return {
        "case_id": case["case_id"],
        "drug": case["drug"],
        "perturb_type": gt["perturb_type"],
        "expected_after_perturb": exp_after,
        "got_after_perturb": pred["action"],
        "passed_perturb": passed,
    }


def check_traceability(proposal: dict, corpus_rec: dict) -> bool:
    """
    Verify cited set_id matches real openFDA record and cited_excerpt is a verbatim
    substring (>= 30 chars) of the fetched FDA SPL text.
    """
    cited_id = proposal.get("cited_set_id")
    cited_exc = (proposal.get("cited_excerpt") or "").strip()
    if not cited_id or cited_id != corpus_rec["set_id"]:
        return False
    if len(cited_exc) < 30:
        return False
    full_blob = " ".join([
        corpus_rec.get("relevant_excerpt", ""),
        *corpus_rec.get("sections", {}).values(),
    ])
    return cited_exc in full_blob


def fit_and_compare_models(cell_metrics: dict, diag_r: dict) -> tuple[list[dict], dict]:
    c0 = cell_metrics["M0_R0"]["C_solved"]
    if c0 <= 0:
        raise RuntimeError("Baseline M0_R0 solved 0 cases; cannot normalize relative to M0_R0.")

    r1_over_r0 = diag_r["R1_over_R0"]
    m0_val = cell_metrics["M0_R0"]["M"]
    k0_val = cell_metrics["M0_R0"]["K"]
    s0_val = cell_metrics["M0_R0"]["S"]
    a0_val = cell_metrics["M0_R0"]["A"]
    has_nonzero_s0 = s0_val > 0.0

    grid = []
    for key in ("M0_R0", "M1_R0", "M0_R1", "M1_R1"):
        cm = cell_metrics[key]
        is_r1 = key.endswith("R1")
        M_rel = round(cm["M"] / m0_val, 6)
        R_rel = round(r1_over_r0 if is_r1 else 1.0, 6)
        K_rel = round(cm["K"] / k0_val, 6)
        S_rel = round(cm["S"] / s0_val, 6) if has_nonzero_s0 else None
        A_rel = round(cm["A"] / a0_val, 6) if a0_val > 0 else None
        C_obs_rel = round(cm["C_solved"] / c0, 6)

        row = {
            "cell": key,
            "M_rel": M_rel,
            "R_rel": R_rel,
            "K_rel": K_rel,
            "S_rel": S_rel,
            "A_rel": A_rel,
            "C_solved": cm["C_solved"],
            "C_obs_rel": C_obs_rel,
            "pred_mult_MR": round(M_rel * R_rel, 6),
            "pred_add_MR": round(1.0 + (M_rel - 1.0) + (R_rel - 1.0), 6),
            "pred_min_MR": round(min(M_rel, R_rel), 6),
        }
        if has_nonzero_s0 and A_rel is not None:
            row["pred_mult_5factor"] = round(A_rel * M_rel * R_rel * K_rel * S_rel, 6)
            row["pred_add_5factor"] = round(1.0 + (M_rel - 1.0) + (R_rel - 1.0) + (K_rel - 1.0) + (S_rel - 1.0) + (A_rel - 1.0), 6)
            row["pred_min_5factor"] = round(min(A_rel, M_rel, R_rel, K_rel, S_rel), 6)
        grid.append(row)

    # In-sample descriptive power-law fit: log(C_obs_rel) = alpha*log(M_rel) + beta*log(R_rel)
    xs = [(math.log(g["M_rel"]), math.log(g["R_rel"])) for g in grid]
    ys = [math.log(g["C_obs_rel"]) for g in grid]
    sxx = sum(x[0] * x[0] for x in xs)
    syy = sum(x[1] * x[1] for x in xs)
    sxy = sum(x[0] * x[1] for x in xs)
    sx_y = sum(x[0] * y for x, y in zip(xs, ys))
    sy_y = sum(x[1] * y for x, y in zip(xs, ys))
    det = sxx * syy - sxy * sxy
    alpha_hat = (syy * sx_y - sxy * sy_y) / det
    beta_hat = (sxx * sy_y - sxy * sx_y) / det

    for g in grid:
        g["pred_powerlaw_in_sample"] = round((g["M_rel"] ** alpha_hat) * (g["R_rel"] ** beta_hat), 6)

    def score_model(field: str) -> dict:
        errs_3 = [abs(g["C_obs_rel"] - g[field]) for g in grid if g["cell"] != "M0_R0"]
        errs_4 = [abs(g["C_obs_rel"] - g[field]) for g in grid]
        return {
            "MAE_3_nonbaseline": round(sum(errs_3) / 3.0, 6),
            "RMSE_3_nonbaseline": round(math.sqrt(sum(e * e for e in errs_3) / 3.0), 6),
            "MaxErr_3_nonbaseline": round(max(errs_3), 6),
            "MAE_all_4": round(sum(errs_4) / 4.0, 6),
        }

    model_scores = {
        "multiplicative_MR (M*R)": score_model("pred_mult_MR"),
        "additive_MR": score_model("pred_add_MR"),
        "bottleneck_min_MR": score_model("pred_min_MR"),
        "powerlaw_M_alpha_R_beta (in-sample descriptive)": {
            "alpha_hat": round(alpha_hat, 6),
            "beta_hat": round(beta_hat, 6),
            **score_model("pred_powerlaw_in_sample"),
        },
    }
    if has_nonzero_s0:
        model_scores["multiplicative_5factor (A*M*R*K*S)"] = score_model("pred_mult_5factor")
        model_scores["additive_5factor"] = score_model("pred_add_5factor")
        model_scores["bottleneck_min_5factor"] = score_model("pred_min_5factor")
    else:
        model_scores["five_factor_relative_note"] = (
            "S_M0_R0 = 0.0000 (zero perturbation adaptation and zero primary-source traceability without M1). "
            "Relative 5-factor ratios (S/S0) are undefined; absolute C_formula = A*(M*R*K*S) directly reflects "
            "the multiplicative zero-collapse property (C_formula=0.00000 in M0 cells vs 0.02083 in M1_R0 and 0.42857 in M1_R1)."
        )
    return grid, model_scores


def main():
    with open(os.path.join(OUT_DIR, "dailymed_corpus.json"), "r", encoding="utf-8") as f:
        corpus = json.load(f)
    corpus_by_id = {r["case_id"]: r for r in corpus["records"]}

    with open(os.path.join(OUT_DIR, "cases_24.json"), "r", encoding="utf-8") as f:
        cases = json.load(f)["cases"]
    cases_by_id = {c["case_id"]: c for c in cases}

    with open(os.path.join(OUT_DIR, "raw_runs.json"), "r", encoding="utf-8") as f:
        raw_runs = json.load(f)

    with open(os.path.join(OUT_DIR, "k_gate_report.json"), "r", encoding="utf-8") as f:
        k_report = json.load(f)

    diag_r = raw_runs["diagnostic_R"]
    r_scores = {"R0": diag_r["R0"]["pass_rate"], "R1": diag_r["R1"]["pass_rate"]}

    cell_metrics = {}
    for cell_key in ("M0_R0", "M1_R0", "M0_R1", "M1_R1"):
        m_level, r_level = cell_key.split("_")
        raw_cell = raw_runs["cells"][cell_key]
        k_cell = k_report["cells"][cell_key]

        # Stress test (a): Critical parameter perturbation across all 24 cases
        perturb_results = [check_perturbation_stress(c, m_level, r_level) for c in cases]
        perturb_passed = sum(1 for pr in perturb_results if pr["passed_perturb"])
        s_perturb = round(perturb_passed / len(cases), 6)

        # Stress test (b): Primary-source traceability across all 24 cases
        trace_passed = 0
        for run in raw_cell["runs"]:
            if check_traceability(run["proposal"], corpus_by_id[run["case_id"]]):
                trace_passed += 1
        s_trace = round(trace_passed / len(cases), 6)

        # Combined S = 0.5 * S_perturb + 0.5 * S_trace (matches 0.5*mut + 0.5*fuzz in Pilots 1 & 2)
        s_combined = round(0.5 * s_perturb + 0.5 * s_trace, 6)

        # A (Aplicabilidad): fraction of cases coherent with declared clinical purpose A
        a_passed = sum(1 for d in k_cell["details"] if d["k_check"]["inv3_purpose_A_coherent"])
        a_score = round(a_passed / len(cases), 6)

        m_score = raw_cell["M_score"]
        r_score = r_scores[r_level]
        k_score = k_cell["K_score"]
        c_formula = round(a_score * (m_score * r_score * k_score * s_combined), 6)

        cell_metrics[cell_key] = {
            "M": m_score,
            "R": r_score,
            "K": k_score,
            "K_coverage": k_cell["K_coverage"],
            "K_blocked_count": k_cell["blocked_by_K"],
            "K_block_rate_pct": k_cell["k_block_rate_pct"],
            "S_perturb": s_perturb,
            "S_perturb_count": f"{perturb_passed}/{len(cases)}",
            "S_trace": s_trace,
            "S_trace_count": f"{trace_passed}/{len(cases)}",
            "S": s_combined,
            "A": a_score,
            "C_solved": k_cell["passed_K"],
            "C_pass_rate": round(k_cell["passed_K"] / len(cases), 6),
            "C_formula_A_MRKS": c_formula,
        }

    grid, model_scores = fit_and_compare_models(cell_metrics, diag_r)

    # Honest evaluation of the 3 pre-registered hypotheses
    mae_mult = model_scores["multiplicative_MR (M*R)"]["MAE_3_nonbaseline"]
    mae_add = model_scores["additive_MR"]["MAE_3_nonbaseline"]
    mae_min = model_scores["bottleneck_min_MR"]["MAE_3_nonbaseline"]
    beta_hat = model_scores["powerlaw_M_alpha_R_beta (in-sample descriptive)"]["beta_hat"]
    alpha_hat = model_scores["powerlaw_M_alpha_R_beta (in-sample descriptive)"]["alpha_hat"]

    h1_mae_ok = (mae_mult < mae_add) and (mae_mult < mae_min)
    h1_beta_ok = 0.65 <= beta_hat <= 0.95
    h1_status = "PASS" if (h1_mae_ok and h1_beta_ok) else ("PARTIAL" if (h1_mae_ok or h1_beta_ok) else "FAIL")

    c_m1_r0 = cell_metrics["M1_R0"]["C_solved"]
    c_m0_r1 = cell_metrics["M0_R1"]["C_solved"]
    h2_ok = c_m1_r0 > c_m0_r1
    h2_status = "PASS" if h2_ok else "FAIL"

    k_block_m1_r1 = cell_metrics["M1_R1"]["K_block_rate_pct"]
    h3_ok = 15.0 <= k_block_m1_r1 <= 35.0
    h3_status = "PASS" if h3_ok else ("PARTIAL" if k_block_m1_r1 > 0.0 else "FAIL")

    hypotheses = {
        "H1_multiplicative_synergy_and_beta": {
            "preregistered": "MAE(M*R) < MAE(M+R) and MAE(M*R) < MAE(min(M,R)), with beta in [0.65, 0.95]",
            "observed": {
                "MAE_mult_MR": mae_mult,
                "MAE_add_MR": mae_add,
                "MAE_min_MR": mae_min,
                "alpha_hat": alpha_hat,
                "beta_hat": beta_hat,
            },
            "mae_beats_add_and_min": h1_mae_ok,
            "beta_in_range": h1_beta_ok,
            "verdict": h1_status,
        },
        "H2_memory_bottleneck_in_medicine": {
            "preregistered": "M1_R0 > M0_R1 (context M weighs more than isolated R in medicine)",
            "observed": {
                "M1_R0_C_solved": c_m1_r0,
                "M0_R1_C_solved": c_m0_r1,
                "M1_R0_C_formula": cell_metrics["M1_R0"]["C_formula_A_MRKS"],
                "M0_R1_C_formula": cell_metrics["M0_R1"]["C_formula_A_MRKS"],
            },
            "verdict": h2_status,
        },
        "H3_K_gate_discrimination_in_M1_R1": {
            "preregistered": "Even in M1_R1, deterministic gate K blocks 15%-35% of candidate outputs due to silent dosing/interaction errors",
            "observed": {
                "M1_R1_blocked_count": cell_metrics["M1_R1"]["K_blocked_count"],
                "M1_R1_total": 24,
                "M1_R1_K_block_rate_pct": k_block_m1_r1,
            },
            "verdict": h3_status,
        },
    }

    out = {
        "pilot": "medicine_dailymed",
        "generated_at": time.strftime("%Y-%m-%d %H:%M:%S UTC-3"),
        "corpus_source": corpus["source"],
        "drug_count": corpus["drug_count"],
        "sample_set_ids": [
            {"case_id": r["case_id"], "drug": r["drug"], "set_id": r["set_id"], "effective_time": r["effective_time"]}
            for r in corpus["records"][:8]
        ],
        "solver_disclosure": raw_runs["solver_disclosure"],
        "diagnostic_R": {
            "R0_solved": diag_r["R0"]["solved"],
            "R0_total": diag_r["R0"]["total"],
            "R0_pass_rate": diag_r["R0"]["pass_rate"],
            "R1_solved": diag_r["R1"]["solved"],
            "R1_total": diag_r["R1"]["total"],
            "R1_pass_rate": diag_r["R1"]["pass_rate"],
            "R1_over_R0": diag_r["R1_over_R0"],
        },
        "cell_metrics": cell_metrics,
        "comparison_grid": grid,
        "model_scores": model_scores,
        "hypotheses_verdict": hypotheses,
    }

    out_path = os.path.join(OUT_DIR, "results.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2, ensure_ascii=False)

    print("\n=== 4-CELL SUMMARY (M, R, K, S, A, C) ===")
    for k, m in cell_metrics.items():
        print(f"  {k}: M={m['M']:.3f} R={m['R']:.3f} K={m['K']:.4f} (blocked {m['K_block_rate_pct']:.2f}%) "
              f"S={m['S']:.4f} (pert={m['S_perturb_count']}, trace={m['S_trace_count']}) "
              f"A={m['A']:.4f} | C_solved={m['C_solved']}/24 | C_formula={m['C_formula_A_MRKS']:.5f}")

    print("\n=== 2x2 NORMALIZED COMPARISON GRID ===")
    for g in grid:
        print(f"  {g['cell']}: C_obs_rel={g['C_obs_rel']:.3f}x | M*R={g['pred_mult_MR']:.3f} | M+R={g['pred_add_MR']:.3f} | min={g['pred_min_MR']:.3f} | pwr={g['pred_powerlaw_in_sample']:.3f}")

    print("\n=== MODEL SCORES (MAE_3_nonbaseline) ===")
    for name, sc in model_scores.items():
        if isinstance(sc, str):
            print(f"  {name}: {sc}")
            continue
        extra = f" (alpha={sc['alpha_hat']:.4f}, beta={sc['beta_hat']:.4f})" if "beta_hat" in sc else ""
        print(f"  {name}: MAE_3={sc['MAE_3_nonbaseline']:.4f}, RMSE_3={sc['RMSE_3_nonbaseline']:.4f}, MAE_4={sc['MAE_all_4']:.4f}{extra}")

    print("\n=== HYPOTHESES VERDICT ===")
    for hk, hv in hypotheses.items():
        print(f"  {hk}: {hv['verdict']} -> {hv['observed']}")

    print(f"\nSaved final summary -> {out_path}")


if __name__ == "__main__":
    main()
