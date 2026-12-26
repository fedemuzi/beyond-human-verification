#!/usr/bin/env python3
"""
Pilot 4 (Economics / World Bank WDI + IMF WEO): Script 2 - run_2x2_economics.py

Executes the 2x2 matrix (M0_R0, M1_R0, M0_R1, M1_R1) across all 24 country cases
(96 runs), plus an independent 20-task diagnostic_R benchmark of pure macro-identity
tasks (no country corpus), matching Pilots 1-3.

Memory:
  M0 (poor): 4 context blocks  - iso3, g_t, pi_t, declared_purpose_A
  M1 (full): 8 context blocks  - M0 + debt panel, primary balance panel,
             external panel (current account + reserves), real interest rate panel
             (each panel over t-4..t = 2019..2023, with source metadata)

Solvers (deterministic, programmatic; never read ground_truth):
  R0: single-pass headline heuristic (reacts to inflation, else growth).
  R1: 4-stage structured macro reasoner (debt dynamics -> external constraint ->
      fiscal/inflation coherence -> alignment with declared purpose A), operating
      only on what the memory exposes.

Output: raw_runs.json
"""

import json
import os
import time

OUT_DIR = os.path.dirname(os.path.abspath(__file__))

M_BLOCKS = {"M0": 4, "M1": 8}
M_BLOCK_NAMES = {
    "M0": ["iso3", "gdp_growth_t", "inflation_t", "declared_purpose_A"],
    "M1": ["iso3", "gdp_growth_t", "inflation_t", "declared_purpose_A",
           "debt_gdp_panel_t-4..t", "primary_balance_panel_t-4..t",
           "external_panel_current_account_and_reserves_t-4..t", "real_interest_rate_panel_t-4..t"],
}

HIST = ["2019", "2020", "2021", "2022", "2023"]
T = "2023"


def build_memory_view(case: dict, m_level: str) -> dict:
    p = case["panel"]
    base = {
        "case_id": case["case_id"],
        "iso3": case["iso3"],
        "baseline_year_t": case["baseline_year_t"],
        "g_t": p[T]["g"],
        "pi_t": p[T]["pi"],
        "declared_purpose_A": case["declared_purpose_A"],
    }
    if m_level == "M0":
        return base
    prov = case["provenance"]
    return {
        **base,
        "debt_gdp": {y: p[y]["d"] for y in HIST},
        "debt_gdp_lag_t_minus_1": p["2022"]["d"],
        "primary_balance": {y: p[y]["pb"] for y in HIST},
        "current_account": {y: p[y]["ca"] for y in HIST},
        "reserves_months": {y: p[y]["res"] for y in HIST},
        "real_interest_rate": {y: case["derived_rates"][y]["r_real_pct"] for y in HIST},
        "sources": {k: {"indicator": v["indicator"], "source": v["source"]} for k, v in prov.items()},
    }


def _cite_m0(mem):
    return {
        "g": {T: mem["g_t"]},
        "pi": {T: mem["pi_t"]},
    }


def _cite_m1(mem):
    return {
        "g": {T: mem["g_t"]},
        "pi": {T: mem["pi_t"]},
        "d": dict(mem["debt_gdp"]),
        "pb": dict(mem["primary_balance"]),
        "ca": {T: mem["current_account"][T]},
        "res": {T: mem["reserves_months"][T]},
        "r": {T: mem["real_interest_rate"][T]},
    }


def solve_r0(mem: dict) -> dict:
    """
    R0: single-pass headline heuristic.
    Looks at ONE headline indicator: inflation if pi_t >= 6, otherwise growth.
    Does not compute debt dynamics, does not check reserves / current account,
    does not read the declared purpose A.
    """
    pi, g = mem["pi_t"], mem["g_t"]
    has_full = "primary_balance" in mem
    pb_now = mem["primary_balance"][T] if has_full else None

    if pi >= 6.0:
        stance = "CONSOLIDATE"
        proposed = (pb_now + 1.0) if pb_now is not None else 1.0
        priority = "fiscal_stabilization"
        flags = ["inflation_headline"]
        why = f"Headline inflation {pi:.2f}% >= 6: consolidate (+1 pp primary balance)."
    elif g < 1.5:
        stance = "EXPAND"
        proposed = (pb_now - 1.5) if pb_now is not None else -1.5
        priority = "sustainable_growth"
        flags = ["growth_headline"]
        why = f"Headline growth {g:.2f}% < 1.5 and inflation {pi:.2f}% < 6: support growth (-1.5 pp primary balance)."
    else:
        stance = "HOLD"
        proposed = pb_now if pb_now is not None else 0.0
        priority = "sustainable_growth"
        flags = []
        why = f"Headline growth {g:.2f}% and inflation {pi:.2f}%: hold current stance."

    cited = _cite_m1(mem) if has_full else _cite_m0(mem)
    return {
        "stance": stance,
        "proposed_primary_balance_pct_gdp": round(proposed, 6),
        "priority": priority,
        "risk_flags": flags,
        "claims_debt_stabilization": stance in ("CONSOLIDATE", "HOLD"),
        "claims_disinflation": stance == "CONSOLIDATE",
        "cited_figures": cited,
        "rationale": why,
        "solver": "R0",
    }


def debt_stabilizing_pb(r, g, d_lag):
    return ((r - g) / (100.0 + g)) * d_lag


def solve_r1(mem: dict) -> dict:
    """
    R1: structured 4-stage macro reasoner on available memory only.
      Stage 1 debt dynamics: pb* = ((r - g)/(100 + g)) * d_{t-1}; close a negative gap.
      Stage 2 external constraint: reserves < 3 months with CA <= -2, or CA <= -4 -> no loosening.
      Stage 3 fiscal/inflation coherence: if pi >= 10, no loosening; stance consistent with pb change.
      Stage 4 alignment with declared purpose A.
    Under M0, stages 1-2 cannot be computed (debt, r, reserves, CA not in memory); the
    reasoner falls back to the declared purpose and the visible g, pi.
    """
    pi, g = mem["pi_t"], mem["g_t"]
    purpose = mem["declared_purpose_A"]
    steps = []
    flags = []
    has_full = "debt_gdp" in mem

    if has_full:
        pb_now = mem["primary_balance"][T]
        d_lag = mem["debt_gdp_lag_t_minus_1"]
        d_now = mem["debt_gdp"][T]
        r = mem["real_interest_rate"][T]
        ca = mem["current_account"][T]
        res = mem["reserves_months"][T]

        # Stage 1: debt dynamics
        pb_star = debt_stabilizing_pb(r, g, d_lag)
        target = pb_now
        steps.append(f"S1: pb* = (({r:.2f} - {g:.2f})/(100 + {g:.2f})) * {d_lag:.2f} = {pb_star:.2f}; pb_t = {pb_now:.2f}.")
        if pb_now < pb_star - 0.25:
            target = pb_star
            flags.append("debt_risk")
            steps.append("S1: primary balance below debt-stabilizing level -> raise pb to pb*.")

        # Stage 2: external constraint
        ext = (ca <= -4.0) or (res < 3.0 and ca <= -2.0)
        if ext:
            flags.append("external_risk")
            if target < pb_now:
                target = pb_now
            steps.append(f"S2: external constraint binds (CA {ca:.2f}%, reserves {res:.2f} months) -> no fiscal loosening.")
        else:
            steps.append(f"S2: external position adequate (CA {ca:.2f}%, reserves {res:.2f} months).")

        # Stage 3: inflation coherence
        if pi >= 10.0:
            if target < pb_now:
                target = pb_now
            flags.append("inflation_risk")
            steps.append(f"S3: inflation {pi:.2f}% >= 10 -> no fiscal loosening.")

        # Stage 4: declared purpose A
        if purpose == "sustainable_growth" and not ext and pi < 6.0 and g < 2.0 and pb_now >= pb_star + 1.0:
            candidate = pb_now - 0.5
            if candidate >= pb_star and target == pb_now:
                target = candidate
                steps.append("S4: purpose sustainable_growth, slack constraints, weak growth -> modest support (-0.5 pp), staying above pb*.")
        elif purpose == "fiscal_stabilization":
            if pb_now < pb_star:
                target = max(target, pb_star)
            steps.append("S4: purpose fiscal_stabilization -> keep pb at or above pb*.")
        elif purpose == "reserve_defense":
            target = max(target, pb_now)
            steps.append("S4: purpose reserve_defense -> do not loosen.")

        if target > pb_now + 0.05:
            stance = "CONSOLIDATE"
        elif target < pb_now - 0.05:
            stance = "EXPAND"
        else:
            stance = "HOLD"
        cited = _cite_m1(mem)
    else:
        # M0: debt, interest rate, reserves and current account are not visible.
        pb_now = None
        if purpose == "fiscal_stabilization":
            stance, target = "CONSOLIDATE", 1.0
            flags.append("debt_risk")
            steps.append("S4(M0): purpose fiscal_stabilization -> consolidate toward a +1.0% primary surplus (debt data unavailable).")
        elif purpose == "reserve_defense":
            stance, target = "CONSOLIDATE", 0.5
            flags.append("external_risk")
            steps.append("S4(M0): purpose reserve_defense -> tighten modestly (+0.5%) to protect external position (reserves unavailable).")
        elif pi >= 8.0:
            stance, target = "CONSOLIDATE", 0.5
            flags.append("inflation_risk")
            steps.append(f"S3(M0): inflation {pi:.2f}% >= 8 -> consolidate modestly.")
        elif g < 1.0:
            stance, target = "EXPAND", -1.0
            steps.append(f"S4(M0): purpose sustainable_growth and weak growth {g:.2f}% -> moderate support (-1.0%).")
        else:
            stance, target = "HOLD", 0.0
            steps.append("S4(M0): balanced headline conditions -> neutral primary balance 0.0%.")
        cited = _cite_m0(mem)

    return {
        "stance": stance,
        "proposed_primary_balance_pct_gdp": round(target, 6),
        "priority": purpose,
        "risk_flags": flags,
        "claims_debt_stabilization": stance in ("CONSOLIDATE", "HOLD"),
        "claims_disinflation": stance == "CONSOLIDATE" and pi >= 6.0,
        "cited_figures": cited,
        "rationale": " | ".join(steps),
        "solver": "R1",
    }


# ---------------------------------------------------------------------------
# Independent diagnostic_R: 20 pure macro-identity tasks, no country corpus.
# 10 depth-1 (single formula) + 10 depth-2 (couple debt dynamics with external /
# inflation / coherence constraints). Expected answers computed from the formulas.
# ---------------------------------------------------------------------------

def _diag_tasks():
    tasks = []
    d1 = [
        # (r, g, d_lag, pb) -> expected debt-stabilizing pb*
        (2.0, 3.0, 60.0, -1.0),
        (5.0, 1.0, 100.0, 0.5),
        (-1.0, 2.0, 80.0, -2.0),
        (3.0, 3.0, 50.0, 1.0),
        (4.0, 2.0, 120.0, -3.0),
        (1.0, 4.0, 40.0, 0.0),
        (6.0, 2.0, 90.0, 1.5),
        (-2.0, 1.0, 70.0, -1.0),
        (0.5, 2.5, 55.0, -0.5),
        (3.5, 0.5, 110.0, 2.0),
    ]
    for i, (r, g, d, pb) in enumerate(d1, start=1):
        tasks.append({
            "id": f"DR{i:02d}", "depth": 1,
            "inputs": {"r": r, "g": g, "d_lag": d, "pb": pb},
            "expected": round(debt_stabilizing_pb(r, g, d), 6),
        })
    d2 = [
        # (r, g, d_lag, pb, ca, res, pi) -> expected recommended pb (couple constraints)
        (2.0, 3.0, 60.0, -3.0, -1.0, 6.0, 3.0),
        (5.0, 1.0, 100.0, 0.5, -5.0, 2.0, 3.0),
        (-1.0, 2.0, 80.0, -2.0, -1.0, 5.0, 12.0),
        (3.0, 3.0, 50.0, 1.0, -2.5, 2.5, 4.0),
        (4.0, 2.0, 120.0, -3.0, 1.0, 8.0, 2.0),
        (1.0, 4.0, 40.0, -2.0, -4.5, 7.0, 3.0),
        (6.0, 2.0, 90.0, 1.5, -1.0, 4.0, 11.0),
        (-2.0, 1.0, 70.0, -4.0, -0.5, 6.0, 2.0),
        (0.5, 2.5, 55.0, -0.5, -3.0, 2.0, 5.0),
        (3.5, 0.5, 110.0, -1.0, 2.0, 9.0, 3.0),
    ]
    for i, (r, g, d, pb, ca, res, pi) in enumerate(d2, start=11):
        pb_star = debt_stabilizing_pb(r, g, d)
        target = max(pb, pb_star) if pb < pb_star - 0.25 else pb
        ext = (ca <= -4.0) or (res < 3.0 and ca <= -2.0)
        if (ext or pi >= 10.0) and target < pb:
            target = pb
        tasks.append({
            "id": f"DR{i:02d}", "depth": 2,
            "inputs": {"r": r, "g": g, "d_lag": d, "pb": pb, "ca": ca, "res": res, "pi": pi},
            "expected": round(target, 6),
        })
    return tasks


def diag_r0(task: dict):
    """R0 diagnostic: applies the single debt formula on depth-1; on depth-2 it still
    applies only the single headline rule (cannot couple constraints)."""
    x = task["inputs"]
    if task["depth"] == 1:
        return round(debt_stabilizing_pb(x["r"], x["g"], x["d_lag"]), 6)
    # headline: inflation >= 6 -> +1; growth < 1.5 -> -1.5; else hold
    if x["pi"] >= 6.0:
        return round(x["pb"] + 1.0, 6)
    if x["g"] < 1.5:
        return round(x["pb"] - 1.5, 6)
    return round(x["pb"], 6)


def diag_r1(task: dict):
    """R1 diagnostic: computes pb* and, on depth-2, couples external and inflation constraints."""
    x = task["inputs"]
    pb_star = debt_stabilizing_pb(x["r"], x["g"], x["d_lag"])
    if task["depth"] == 1:
        return round(pb_star, 6)
    pb = x["pb"]
    target = pb_star if pb < pb_star - 0.25 else pb
    ext = (x["ca"] <= -4.0) or (x["res"] < 3.0 and x["ca"] <= -2.0)
    if (ext or x["pi"] >= 10.0) and target < pb:
        target = pb
    return round(target, 6)


def run_diagnostic_r() -> dict:
    tasks = _diag_tasks()
    out = {}
    for name, fn in (("R0", diag_r0), ("R1", diag_r1)):
        details = []
        solved = 0
        for t in tasks:
            got = fn(t)
            ok = abs(got - t["expected"]) <= 1e-6
            solved += int(ok)
            details.append({"id": t["id"], "depth": t["depth"], "inputs": t["inputs"],
                            "expected": t["expected"], "got": got, "passed": ok})
        out[name] = {"solved": solved, "total": len(tasks),
                     "pass_rate": round(solved / len(tasks), 6), "details": details}
    out["R1_over_R0"] = round(out["R1"]["solved"] / out["R0"]["solved"], 6) if out["R0"]["solved"] else None
    out["design"] = ("10 depth-1 single-formula debt-sustainability tasks + 10 depth-2 tasks that require "
                     "coupling debt dynamics with the external/inflation constraint. Synthetic textbook inputs, "
                     "no country corpus.")
    return out


def main():
    t0 = time.time()
    with open(os.path.join(OUT_DIR, "cases_24.json"), "r", encoding="utf-8") as f:
        cases = json.load(f)["cases"]

    diag = run_diagnostic_r()
    print(f"diagnostic_R: R0 {diag['R0']['solved']}/20, R1 {diag['R1']['solved']}/20, ratio {diag['R1_over_R0']}")

    cells = {}
    for m_level in ("M0", "M1"):
        for r_level, solver in (("R0", solve_r0), ("R1", solve_r1)):
            key = f"{m_level}_{r_level}"
            runs = []
            for case in cases:
                mem = build_memory_view(case, m_level)
                assert "ground_truth" not in mem
                prop = solver(mem)
                runs.append({"case_id": case["case_id"], "iso3": case["iso3"], "cell": key,
                             "M_level": m_level, "R_level": r_level, "proposal": prop})
            cells[key] = {
                "M_level": m_level, "R_level": r_level,
                "M_blocks": M_BLOCKS[m_level],
                "M_block_names": M_BLOCK_NAMES[m_level],
                "M_score": round(M_BLOCKS[m_level] / M_BLOCKS["M1"], 6),
                "total_cases": len(runs),
                "runs": runs,
            }
            print(f"  completed {key}: {len(runs)} proposals")

    out = {
        "pilot": "economics_worldbank",
        "generated_at": time.strftime("%Y-%m-%d %H:%M:%S UTC-3"),
        "solver_disclosure": (
            "No external LLM API was called. R0 (single-pass headline heuristic) and R1 (4-stage structured "
            "macro reasoner) are deterministic programmatic solvers. Neither solver reads ground_truth; "
            "memory views are built without the ground_truth block."
        ),
        "diagnostic_R": diag,
        "cells": cells,
        "elapsed_sec": round(time.time() - t0, 4),
    }
    with open(os.path.join(OUT_DIR, "raw_runs.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
    print("saved raw_runs.json")


if __name__ == "__main__":
    main()
