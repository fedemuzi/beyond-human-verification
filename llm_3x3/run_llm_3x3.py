#!/usr/bin/env python3
"""Run the {M0, M1, M2} x {R0, R1, R2} LLM experiment with automated grading.

Examples:
  python run_llm_3x3.py --dry-run
  python run_llm_3x3.py --provider openai --models r0,r1,r2
  python run_llm_3x3.py --provider xai --models grok-3-mini,grok-4-fast,grok-4
"""
import argparse
import csv
import json
import subprocess
import sys
import time
from datetime import datetime, timezone, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from llm_clients import DEFAULT_MODELS, LLMError, load_dotenv, make_client  # noqa: E402
from prompts import build_c_prompt, build_r_prompt  # noqa: E402

PY = sys.executable
WORKER = HERE / "grade_worker.py"
GRADE_TIMEOUT = 90


def now_ba():
    return datetime.now(timezone(timedelta(hours=-3))).strftime("%Y-%m-%d %H:%M:%S UTC-3")


def resolve_models(provider, spec):
    presets = DEFAULT_MODELS.get(provider, DEFAULT_MODELS["custom"])
    parts = [p.strip() for p in spec.split(",")]
    if len(parts) != 3:
        raise SystemExit("--models must list exactly 3 models (r0,r1,r2 or explicit names)")
    return {("R" + str(i)): (presets[p] if p in presets else p) for i, p in enumerate(parts)}


def grade(bank, task_id, code, allowed):
    job = json.dumps({"bank": bank, "task_id": task_id, "code": code, "allowed": allowed})
    try:
        p = subprocess.run([PY, str(WORKER)], input=job, capture_output=True, text=True, timeout=GRADE_TIMEOUT)
    except subprocess.TimeoutExpired:
        return {"task_id": task_id, "bank": bank, "pass": False, "notes": ["grading timeout"]}
    if p.returncode != 0:
        return {"task_id": task_id, "bank": bank, "pass": False, "notes": ["grader error: " + p.stderr[-400:]]}
    try:
        return json.loads(p.stdout.strip().splitlines()[-1])
    except Exception:
        return {"task_id": task_id, "bank": bank, "pass": False, "notes": ["grader produced no JSON"]}


def call(client, model, system, user, max_tokens, timeout):
    t0 = time.time()
    try:
        r = client.complete(model, system, user, max_tokens, timeout)
        return r, None, round(time.time() - t0, 3)
    except LLMError as e:
        return {"text": "", "usage": None, "model": model}, str(e), round(time.time() - t0, 3)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--provider", default="openai", choices=["openai", "anthropic", "xai", "custom"])
    ap.add_argument("--models", default="r0,r1,r2", help="three comma-separated model names or presets r0,r1,r2")
    ap.add_argument("--max-tokens", type=int, default=512)
    ap.add_argument("--timeout", type=float, default=30)
    ap.add_argument("--dry-run", action="store_true", help="use the stub client (no network, no LLM)")
    ap.add_argument("--out-dir", default=None)
    args = ap.parse_args()

    load_dotenv(HERE / ".env")
    prereg = json.loads((HERE / "grid_3x3_preregister.json").read_text(encoding="utf-8"))
    try:
        client = make_client(args.provider, dry_run=args.dry_run)
    except LLMError as e:
        raise SystemExit("ERROR: " + str(e))
    models = resolve_models(args.provider, args.models)
    dry = bool(args.dry_run)
    out_dir = Path(args.out_dir) if args.out_dir else HERE / ("dry_run_smoke_test" if dry else "results")
    logs_dir = out_dir / "task_logs"
    logs_dir.mkdir(parents=True, exist_ok=True)
    t_start = time.time()

    # ---- Diagnostic R ----
    diag = {}
    for rl, model in models.items():
        details = []
        for task in prereg["R_diagnostic_bank"]["tasks"]:
            system, user = build_r_prompt(task)
            resp, err, dt = call(client, model, system, user, args.max_tokens, args.timeout)
            g = grade("R", task["id"], resp["text"], None) if not err else {"task_id": task["id"], "pass": False, "notes": ["api error: " + err]}
            rec = {"level_R": rl, "model": model, "task_id": task["id"], "bank": "R", "api_error": err,
                   "latency_sec": dt, "usage": resp.get("usage"), "raw_response": resp["text"], "grade": g}
            (logs_dir / ("R_" + rl + "_" + task["id"] + ".json")).write_text(json.dumps(rec, indent=2), encoding="utf-8")
            details.append({"task_id": task["id"], "pass": bool(g.get("pass")), "api_error": err})
        solved = sum(d["pass"] for d in details)
        diag[rl] = {"model": model, "solved": solved, "total": len(details),
                    "pass_rate": round(solved / len(details), 6), "details": details}
        print("Diagnostic", rl, "(" + model + "):", str(solved) + "/" + str(len(details)))

    # ---- 9 cells ----
    cells = {}
    for ml in ("M0", "M1", "M2"):
        allowed = prereg["M_levels"][ml]["functions"]
        for rl, model in models.items():
            cid = ml + "_" + rl
            details = []
            for task in prereg["C_synthesis_bank"]["tasks"]:
                system, user = build_c_prompt(task, allowed, ml)
                resp, err, dt = call(client, model, system, user, args.max_tokens, args.timeout)
                g = grade("C", task["id"], resp["text"], allowed) if not err else {"task_id": task["id"], "pass": False, "notes": ["api error: " + err]}
                rec = {"cell": cid, "model": model, "task_id": task["id"], "bank": "C", "api_error": err,
                       "latency_sec": dt, "usage": resp.get("usage"), "raw_response": resp["text"], "grade": g}
                (logs_dir / ("C_" + cid + "_" + task["id"] + ".json")).write_text(json.dumps(rec, indent=2), encoding="utf-8")
                details.append({"task_id": task["id"], "min_M_level": task["min_M_level"],
                                "hidden_pass": bool(g.get("hidden_pass")), "K_pass": bool(g.get("K_pass")),
                                "S_pass": bool(g.get("S_pass")), "A_pass": bool(g.get("A_pass")),
                                "pass": bool(g.get("pass")), "api_error": err})
            solved = sum(d["pass"] for d in details)
            cells[cid] = {"M_level": ml, "R_level": rl, "model": model, "C_solved": solved,
                          "C_total": len(details), "C_rate": round(solved / len(details), 6),
                          "hidden_pass": sum(d["hidden_pass"] for d in details),
                          "api_errors": sum(1 for d in details if d["api_error"]),
                          "details": details}
            print("Cell", cid, ":", str(solved) + "/" + str(len(details)))

    result = {
        "generated_at": now_ba(),
        "dry_run": dry,
        "result_status": "DRY_RUN_SMOKE_TEST_NOT_LLM_RESULTS" if dry else "REAL_LLM_RUN",
        "provider": "dry-run" if dry else args.provider,
        "models": models,
        "max_tokens": args.max_tokens,
        "timeout": args.timeout,
        "preregister_commit_sha": prereg["commit_sha"],
        "diagnostic_R": diag,
        "cells": cells,
        "library_metrics_by_M_level": prereg["library_metrics_by_M_level"],
        "elapsed_sec": round(time.time() - t_start, 2),
    }
    res_name = "dry_run_smoke_test.json" if dry else "llm_3x3_resultados.json"
    (out_dir / res_name).write_text(json.dumps(result, indent=2), encoding="utf-8")

    csv_name = "dry_run_smoke_test_matriz_3x3.csv" if dry else "llm_3x3_matriz.csv"
    with (out_dir / csv_name).open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["cell", "M_level", "R_level", "model", "C_solved", "C_total", "C_rate", "hidden_pass",
                    "R_diagnostic_solved", "R_diagnostic_total", "R_diagnostic_rate", "api_errors", "dry_run"])
        for cid, c in cells.items():
            d = diag[c["R_level"]]
            w.writerow([cid, c["M_level"], c["R_level"], c["model"], c["C_solved"], c["C_total"], c["C_rate"],
                        c["hidden_pass"], d["solved"], d["total"], d["pass_rate"], c["api_errors"], dry])
    print("Saved", out_dir / res_name)
    print("Saved", out_dir / csv_name)
    if dry:
        print("NOTE: dry-run smoke test only. No LLM was called; all grades reflect the stub, not model ability.")


if __name__ == "__main__":
    main()
