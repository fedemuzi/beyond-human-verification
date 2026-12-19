#!/usr/bin/env python3
"""Leave-one-cell-out (LOOCV) comparison of combination models on a completed 3x3 result.

Usage: python evaluate_models_oos.py [result.json]
Models (predictions of C / C_base, with factor ratios relative to M0 / R0):
  1. multiplicative_5factor : A_rel * M_rel * R_rel * K_rel * S_rel   (exponent 1)
  2. multiplicative_MR      : M_rel * R_rel                          (exponent 1)
  3. bottleneck_min_5factor : min(A_rel, M_rel, R_rel, K_rel, S_rel)
  4. bottleneck_min_MR      : min(M_rel, R_rel)
  5. additive_5factor       : 1 + sum(rel_i - 1)
  6. additive_MR            : 1 + (M_rel - 1) + (R_rel - 1)
  7. powerlaw_oos           : M_rel^alpha * R_rel^beta, alpha/beta fitted by log-linear least squares
                              on the other non-base cells only, then evaluated on the held-out cell.
"""
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def fit_powerlaw(points):
    """points: list of (M_rel, R_rel, y_rel). Least squares in log space, no intercept (base fixed at 1)."""
    rows = [(math.log(m), math.log(r), math.log(y)) for m, r, y in points if y > 0]
    smm = sum(a * a for a, b, y in rows)
    srr = sum(b * b for a, b, y in rows)
    smr = sum(a * b for a, b, y in rows)
    smy = sum(a * y for a, b, y in rows)
    sry = sum(b * y for a, b, y in rows)
    det = smm * srr - smr * smr
    if abs(det) < 1e-12 or len(rows) < 2:
        return None
    return (srr * smy - smr * sry) / det, (smm * sry - smr * smy) / det


def rank(vals):
    order = sorted(range(len(vals)), key=lambda i: vals[i])
    ranks = [0.0] * len(vals)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and vals[order[j + 1]] == vals[order[i]]:
            j += 1
        avg = (i + j) / 2.0 + 1
        for k in range(i, j + 1):
            ranks[order[k]] = avg
        i = j + 1
    return ranks


def spearman(x, y):
    if len(x) < 2:
        return None
    rx, ry = rank(x), rank(y)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    dx = math.sqrt(sum((a - mx) ** 2 for a in rx))
    dy = math.sqrt(sum((b - my) ** 2 for b in ry))
    if dx == 0 or dy == 0:
        return None
    return num / (dx * dy)


def main():
    default = HERE / "results" / "llm_3x3_resultados.json"
    if len(sys.argv) < 2 and not default.exists():
        default = HERE / "dry_run_smoke_test" / "dry_run_smoke_test.json"
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else default
    res = json.loads(path.read_text(encoding="utf-8"))
    dry = bool(res.get("dry_run"))
    lib = res["library_metrics_by_M_level"]
    diag = res["diagnostic_R"]
    cells = res["cells"]

    r0 = diag["R0"]["pass_rate"]
    base = cells["M0_R0"]["C_solved"]
    grid = []
    for ml in ("M0", "M1", "M2"):
        for rl in ("R0", "R1", "R2"):
            cid = ml + "_" + rl
            lm = lib[ml]
            r_rel = (diag[rl]["pass_rate"] / r0) if r0 else None
            grid.append({
                "cell": cid, "is_base": cid == "M0_R0",
                "M_rel": lm["M_rel"], "R_rel": r_rel, "K_rel": lm["K_rel"], "S_rel": lm["S_rel"], "A_rel": lm["A_rel"],
                "C_solved": cells[cid]["C_solved"],
                "C_obs_rel": (cells[cid]["C_solved"] / base) if base else None,
            })

    report = {"source": str(path), "dry_run": dry, "result_status": res.get("result_status")}
    problems = []
    if base == 0:
        problems.append("baseline cell M0_R0 solved 0 tasks: C/C0 ratios undefined")
    if not r0:
        problems.append("R0 diagnostic pass rate is 0: R_rel undefined")
    if problems:
        report["status"] = "NOT_EVALUABLE"
        report["reasons"] = problems
        report["grid"] = grid
        out = path.parent / (("dry_run_smoke_test" if dry else "llm_3x3") + "_evaluacion_oos.json")
        out.write_text(json.dumps(report, indent=2), encoding="utf-8")
        print("NOT EVALUABLE:", "; ".join(problems))
        if dry:
            print("(expected for the dry-run stub: no LLM was called)")
        print("Saved", out)
        return

    for g in grid:
        g["pred_multiplicative_5factor"] = g["A_rel"] * g["M_rel"] * g["R_rel"] * g["K_rel"] * g["S_rel"]
        g["pred_multiplicative_MR"] = g["M_rel"] * g["R_rel"]
        g["pred_bottleneck_min_5factor"] = min(g["A_rel"], g["M_rel"], g["R_rel"], g["K_rel"], g["S_rel"])
        g["pred_bottleneck_min_MR"] = min(g["M_rel"], g["R_rel"])
        g["pred_additive_5factor"] = 1 + sum(g[k] - 1 for k in ("A_rel", "M_rel", "R_rel", "K_rel", "S_rel"))
        g["pred_additive_MR"] = 1 + (g["M_rel"] - 1) + (g["R_rel"] - 1)

    nonbase = [g for g in grid if not g["is_base"]]
    fits = {}
    for held in nonbase:
        train = [(g["M_rel"], g["R_rel"], g["C_obs_rel"]) for g in nonbase if g is not held]
        fit = fit_powerlaw(train)
        if fit is None:
            held["pred_powerlaw_oos"] = None
            fits[held["cell"]] = None
        else:
            a, b = fit
            held["pred_powerlaw_oos"] = held["M_rel"] ** a * held["R_rel"] ** b
            fits[held["cell"]] = {"alpha": round(a, 6), "beta": round(b, 6)}

    models = ["multiplicative_5factor", "multiplicative_MR", "bottleneck_min_5factor", "bottleneck_min_MR",
              "additive_5factor", "additive_MR", "powerlaw_oos"]
    scores = {}
    obs = [g["C_obs_rel"] for g in nonbase]
    for m in models:
        preds = [g.get("pred_" + m) for g in nonbase]
        if any(p is None for p in preds):
            scores[m] = {"status": "not_fittable (zero observed cells in some folds)"}
            continue
        errs = [abs(p - o) for p, o in zip(preds, obs)]
        rho = spearman(preds, obs)
        scores[m] = {"LOOCV_MAE": round(sum(errs) / len(errs), 6),
                     "LOOCV_RMSE": round(math.sqrt(sum(e * e for e in errs) / len(errs)), 6),
                     "spearman_rank_corr": None if rho is None else round(rho, 6)}

    for g in grid:
        for k in list(g):
            if isinstance(g[k], float):
                g[k] = round(g[k], 6)
    report.update({"status": "OK", "grid": grid, "powerlaw_fits_by_heldout_cell": fits, "scores": scores})
    out = path.parent / (("dry_run_smoke_test" if dry else "llm_3x3") + "_evaluacion_oos.json")
    out.write_text(json.dumps(report, indent=2), encoding="utf-8")

    print("Source:", path, "| dry_run =", dry)
    print("cell     obs    " + "  ".join(m[:14].rjust(14) for m in models))
    for g in grid:
        vals = []
        for m in models:
            v = g.get("pred_" + m)
            vals.append(("base" if g["is_base"] and m == "powerlaw_oos" else ("-" if v is None else format(v, ".3f"))).rjust(14))
        print(g["cell"].ljust(8), format(g["C_obs_rel"], ".3f").rjust(6), "  ".join(vals))
    print("\nLOOCV scores over the 8 non-base cells:")
    for m, s in scores.items():
        print(" ", m.ljust(26), json.dumps(s))
    print("Saved", out)


if __name__ == "__main__":
    main()
