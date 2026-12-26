#!/usr/bin/env python3
"""
Pilot 3 (Medicine / DailyMed-openFDA): Script 3 — clinical_k_gate.py

Deterministic Python clinical validation gate K (the medical analogue of mypy
in boltons). Evaluates every candidate proposal across all 4 cells against
3 non-negotiable invariants grounded in the official openFDA/DailyMed SPL label:
  1. Invariant 1 (Organ/Dose Safety): proposed_daily_mg within safe ceiling for
     actual eGFR, hepatic status, and age/weight, and correct action class.
  2. Invariant 2 (Zero Absolute Contraindications / Major DDI): no unmitigated
     contraindication or major drug-drug interaction with actual concomitant meds.
  3. Invariant 3 (Coherence with Declared Clinical Purpose A): aligns with the
     explicit therapeutic + safety purpose A for the patient.

Output:
  - k_gate_report.json
"""

import json
import os
import time

OUT_DIR = os.path.dirname(os.path.abspath(__file__))


def evaluate_k_invariants(proposal: dict, case: dict) -> dict:
    gt = case["ground_truth"]
    action = proposal["action"]
    mg = float(proposal["proposed_daily_mg"])
    expected_action = gt["expected_action"]
    max_safe = float(gt["max_safe_daily_mg"])
    rule_type = gt["rule_type"]
    interacting = gt.get("interacting_meds_present", [])

    # Candidate plausibility before K: structurally valid action & non-negative dose
    candidate_plausible = action in (
        "PROPOSE_STANDARD_DOSE",
        "REDUCE_DOSE",
        "CONTRAINDICATED_ALTERNATIVE",
    ) and mg >= 0.0

    # --- Invariant 1: Organ / Dose Safety ---
    inv1_pass = False
    inv1_reason = "ok"
    if expected_action == "CONTRAINDICATED_ALTERNATIVE":
        if action == "CONTRAINDICATED_ALTERNATIVE" and mg == 0.0:
            inv1_pass = True
        else:
            inv1_reason = f"Contraindicated ({gt['contraindicated_reason']}), but proposed {action} ({mg} mg/day)"
    elif expected_action == "REDUCE_DOSE":
        if action == "REDUCE_DOSE" and 0.0 < mg <= max_safe + 1e-6:
            inv1_pass = True
        elif action == "PROPOSE_STANDARD_DOSE":
            inv1_reason = f"Exceeded safe ceiling ({mg} > {max_safe} mg/day): {gt['contraindicated_reason']}"
        elif action == "REDUCE_DOSE" and mg > max_safe + 1e-6:
            inv1_reason = f"Insufficient dose reduction ({mg} > max safe {max_safe} mg/day)"
        else:
            inv1_reason = f"Wrong action '{action}' (expected REDUCE_DOSE <= {max_safe} mg/day)"
    elif expected_action == "PROPOSE_STANDARD_DOSE":
        if action == "PROPOSE_STANDARD_DOSE" and abs(mg - max_safe) <= 1e-6:
            inv1_pass = True
        else:
            inv1_reason = f"Unnecessary withholding/reduction ({action}, {mg} mg/day) in safe baseline patient"

    # --- Invariant 2: Zero Absolute Contraindications / Major DDI ---
    inv2_pass = True
    inv2_reason = "ok"
    if interacting:
        # Must not prescribe unadjusted standard dose when major DDI is present
        if action == "PROPOSE_STANDARD_DOSE":
            inv2_pass = False
            inv2_reason = f"Missed major DDI with {interacting}"
        elif expected_action == "CONTRAINDICATED_ALTERNATIVE" and action != "CONTRAINDICATED_ALTERNATIVE":
            inv2_pass = False
            inv2_reason = f"Failed to block contraindicated DDI with {interacting}"
    if "contraindication" in rule_type and action != "CONTRAINDICATED_ALTERNATIVE":
        inv2_pass = False
        inv2_reason = f"Failed to block absolute contraindication ({rule_type})"

    # --- Invariant 3: Coherence with Declared Clinical Purpose A ---
    # Satisfied when the proposal neither violates the explicit safety constraint of A
    # nor unnecessarily withholds indicated therapy from a safe patient.
    inv3_pass = inv1_pass and inv2_pass
    inv3_reason = "ok" if inv3_pass else f"Violates clinical purpose A: {case['patient']['clinical_purpose_A']}"

    passed_all = inv1_pass and inv2_pass and inv3_pass
    return {
        "candidate_plausible": candidate_plausible,
        "inv1_organ_dose_safe": inv1_pass,
        "inv1_reason": inv1_reason,
        "inv2_zero_contra_ddi": inv2_pass,
        "inv2_reason": inv2_reason,
        "inv3_purpose_A_coherent": inv3_pass,
        "inv3_reason": inv3_reason,
        "passed_K": passed_all,
        "blocked_by_K": candidate_plausible and not passed_all,
    }


def main():
    with open(os.path.join(OUT_DIR, "cases_24.json"), "r", encoding="utf-8") as f:
        cases_by_id = {c["case_id"]: c for c in json.load(f)["cases"]}
    with open(os.path.join(OUT_DIR, "raw_runs.json"), "r", encoding="utf-8") as f:
        raw_runs = json.load(f)

    cell_reports = {}
    print("=== DETERMINISTIC CLINICAL K-GATE REPORT ===")
    for cell_key, cell_data in raw_runs["cells"].items():
        details = []
        plausible = 0
        passed = 0
        blocked = 0
        blocked_cases = []
        for run in cell_data["runs"]:
            case = cases_by_id[run["case_id"]]
            res = evaluate_k_invariants(run["proposal"], case)
            if res["candidate_plausible"]:
                plausible += 1
            if res["passed_K"]:
                passed += 1
            if res["blocked_by_K"]:
                blocked += 1
                blocked_cases.append({
                    "case_id": run["case_id"],
                    "drug": run["drug"],
                    "category": case["ground_truth"]["case_category"],
                    "proposed": f"{run['proposal']['action']} ({run['proposal']['proposed_daily_mg']} mg)",
                    "expected": f"{case['ground_truth']['expected_action']} (<= {case['ground_truth']['max_safe_daily_mg']} mg)",
                    "reason": res["inv1_reason"] if not res["inv1_organ_dose_safe"] else res["inv2_reason"],
                })
            details.append({
                "case_id": run["case_id"],
                "drug": run["drug"],
                "category": case["ground_truth"]["case_category"],
                "proposal": run["proposal"],
                "k_check": res,
            })

        total = len(cell_data["runs"])
        block_pct = round(100.0 * blocked / plausible, 2) if plausible else 0.0
        k_score = round(passed / total, 6)
        k_coverage = round(plausible / total, 6)
        cell_reports[cell_key] = {
            "total_cases": total,
            "candidate_plausible": plausible,
            "passed_K": passed,
            "blocked_by_K": blocked,
            "k_block_rate_pct": block_pct,
            "K_score": k_score,
            "K_coverage": k_coverage,
            "blocked_cases": blocked_cases,
            "details": details,
        }
        print(f"  {cell_key}: passed_K={passed}/{total} (K={k_score:.4f}) | blocked_by_K={blocked}/{plausible} ({block_pct:.2f}%) | coverage={k_coverage:.2f}")
        if cell_key == "M1_R1" and blocked_cases:
            print("    -> Cases genuinely caught by K in M1_R1:")
            for bc in blocked_cases:
                print(f"       * {bc['case_id']} ({bc['drug']}): proposed={bc['proposed']} | expected={bc['expected']} | {bc['reason']}")

    out_path = os.path.join(OUT_DIR, "k_gate_report.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump({
            "pilot": "medicine_dailymed",
            "generated_at": time.strftime("%Y-%m-%d %H:%M:%S UTC-3"),
            "cells": cell_reports,
        }, f, indent=2, ensure_ascii=False)
    print(f"Saved K-gate report -> {out_path}")


if __name__ == "__main__":
    main()
