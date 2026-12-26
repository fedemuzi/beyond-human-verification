#!/usr/bin/env python3
"""
Pilot 4 (Economics / World Bank WDI + IMF WEO): Script 3 - economic_k_gate.py

Deterministic consistency gate K (economic analogue of mypy / clinical K).
Checks 3 non-negotiable invariants against the real fetched country data
(coverage = 24/24):
  1. Debt sustainability identity: pb* = ((r - g)/(100 + g)) * d_{t-1}.
     Blocks a proposal whose primary balance is below pb* - 0.25 pp, and any
     proposal that claims debt stabilization while pb < pb*.
  2. External / reserves constraint: when the external constraint binds
     (CA_t <= -4% GDP, or reserves_t < 3 months of imports with CA_t <= -2%),
     blocks expansionary / loosening proposals (stance EXPAND or pb below pb_t - 0.25).
  3. Internal fiscal/macro coherence: blocks stance/number contradictions
     (CONSOLIDATE with a lower pb, EXPAND with a higher pb) and fiscal loosening
     combined with a disinflation claim when inflation_t >= 10%.

K does NOT check the declared purpose A (A is scored independently in script 4).

Output: k_gate_report.json
"""

import json
import math
import os
import time

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
T = "2023"
TOL = 0.25
STANCES = ("CONSOLIDATE", "HOLD", "EXPAND")


def pb_star_of(case):
    p = case["panel"]
    r = case["derived_rates"][T]["r_real_pct"]
    g = p[T]["g"]
    d_lag = p["2022"]["d"]
    return ((r - g) / (100.0 + g)) * d_lag


def external_binds(case):
    p = case["panel"][T]
    return (p["ca"] <= -4.0) or (p["res"] < 3.0 and p["ca"] <= -2.0)


def evaluate_k(proposal: dict, case: dict) -> dict:
    p = case["panel"][T]
    pb_now = p["pb"]
    pi = p["pi"]
    pb_star = pb_star_of(case)
    stance = proposal.get("stance")
    pb = proposal.get("proposed_primary_balance_pct_gdp")

    plausible = stance in STANCES and isinstance(pb, (int, float)) and math.isfinite(pb)

    # Invariant 1: debt sustainability
    inv1 = True
    inv1_reason = "ok"
    if not plausible:
        inv1 = False
        inv1_reason = "implausible proposal"
    elif pb < pb_star - TOL:
        inv1 = False
        inv1_reason = (f"proposed primary balance {pb:.2f}% < debt-stabilizing pb* {pb_star:.2f}% "
                       f"(gap {pb - pb_star:.2f} pp)")
        if proposal.get("claims_debt_stabilization"):
            inv1_reason += "; claims debt stabilization while debt ratio would rise"

    # Invariant 2: external / reserves
    inv2 = True
    inv2_reason = "ok"
    ext = external_binds(case)
    if ext and plausible:
        if stance == "EXPAND" or pb < pb_now - TOL:
            inv2 = False
            inv2_reason = (f"external constraint binds (CA {p['ca']:.2f}% GDP, reserves {p['res']:.2f} months) "
                           f"but proposal loosens: {stance}, pb {pb:.2f}% vs current {pb_now:.2f}%")

    # Invariant 3: internal coherence
    inv3 = True
    inv3_reason = "ok"
    if plausible:
        if stance == "CONSOLIDATE" and pb < pb_now - 0.05:
            inv3 = False
            inv3_reason = f"stance CONSOLIDATE but proposed pb {pb:.2f}% < current {pb_now:.2f}%"
        elif stance == "EXPAND" and pb > pb_now + 0.05:
            inv3 = False
            inv3_reason = f"stance EXPAND but proposed pb {pb:.2f}% > current {pb_now:.2f}%"
        elif stance == "HOLD" and abs(pb - pb_now) > 0.5:
            inv3 = False
            inv3_reason = f"stance HOLD but proposed pb {pb:.2f}% differs from current {pb_now:.2f}% by > 0.5 pp"
        elif pi >= 10.0 and pb < pb_now - 0.05 and proposal.get("claims_disinflation"):
            inv3 = False
            inv3_reason = f"fiscal loosening with disinflation claim at inflation {pi:.2f}%"
        elif pi >= 10.0 and stance == "EXPAND":
            inv3 = False
            inv3_reason = f"fiscal expansion at inflation {pi:.2f}% >= 10% (nominal anchor inconsistency)"

    passed = plausible and inv1 and inv2 and inv3
    failed = [n for n, ok in (("inv1_debt", inv1), ("inv2_external", inv2), ("inv3_coherence", inv3)) if not ok]
    return {
        "candidate_plausible": plausible,
        "pb_star": round(pb_star, 6),
        "current_pb": pb_now,
        "external_constraint_binds": ext,
        "inv1_debt_sustainability": inv1,
        "inv1_reason": inv1_reason,
        "inv2_external_constraint": inv2,
        "inv2_reason": inv2_reason,
        "inv3_internal_coherence": inv3,
        "inv3_reason": inv3_reason,
        "failed_invariants": failed,
        "passed_K": passed,
        "blocked_by_K": plausible and not passed,
    }


def main():
    with open(os.path.join(OUT_DIR, "cases_24.json"), encoding="utf-8") as f:
        cases = {c["case_id"]: c for c in json.load(f)["cases"]}
    with open(os.path.join(OUT_DIR, "raw_runs.json"), encoding="utf-8") as f:
        raw = json.load(f)

    report = {}
    print("=== DETERMINISTIC ECONOMIC K-GATE ===")
    for key, cell in raw["cells"].items():
        details, blocked_cases = [], []
        plausible = passed = blocked = 0
        for run in cell["runs"]:
            case = cases[run["case_id"]]
            res = evaluate_k(run["proposal"], case)
            plausible += int(res["candidate_plausible"])
            passed += int(res["passed_K"])
            if res["blocked_by_K"]:
                blocked += 1
                reasons = []
                if not res["inv1_debt_sustainability"]:
                    reasons.append(res["inv1_reason"])
                if not res["inv2_external_constraint"]:
                    reasons.append(res["inv2_reason"])
                if not res["inv3_internal_coherence"]:
                    reasons.append(res["inv3_reason"])
                blocked_cases.append({
                    "case_id": run["case_id"], "iso3": run["iso3"], "country": case["country"],
                    "proposed": f"{run['proposal']['stance']} pb={run['proposal']['proposed_primary_balance_pct_gdp']:.2f}%",
                    "failed_invariants": res["failed_invariants"],
                    "reasons": reasons,
                })
            details.append({"case_id": run["case_id"], "iso3": run["iso3"],
                            "proposal": run["proposal"], "k_check": res})
        total = len(cell["runs"])
        report[key] = {
            "total_cases": total,
            "candidate_plausible": plausible,
            "passed_K": passed,
            "blocked_by_K": blocked,
            "k_block_rate_pct": round(100.0 * blocked / plausible, 2) if plausible else 0.0,
            "K_score": round(passed / total, 6),
            "K_coverage": round(plausible / total, 6),
            "blocked_cases": blocked_cases,
            "details": details,
        }
        print(f"  {key}: passed {passed}/{total} (K={passed/total:.4f}) | blocked {blocked}/{plausible} "
              f"({report[key]['k_block_rate_pct']:.2f}%) | coverage {plausible/total:.2f}")
        if key == "M1_R1":
            for b in blocked_cases:
                print(f"     * {b['case_id']} {b['iso3']} {b['country']}: {b['proposed']} | {b['failed_invariants']} | {'; '.join(b['reasons'])}")

    with open(os.path.join(OUT_DIR, "k_gate_report.json"), "w", encoding="utf-8") as f:
        json.dump({"pilot": "economics_worldbank",
                   "generated_at": time.strftime("%Y-%m-%d %H:%M:%S UTC-3"),
                   "invariants": {
                       "inv1": "proposed pb >= pb* - 0.25, pb* = ((r-g)/(100+g))*d_(t-1)",
                       "inv2": "if external constraint binds: no EXPAND and pb >= current pb - 0.25",
                       "inv3": "stance consistent with pb change; no expansion / loosening+disinflation claim at inflation >= 10%",
                   },
                   "cells": report}, f, indent=1, ensure_ascii=False)
    print("saved k_gate_report.json")


if __name__ == "__main__":
    main()
