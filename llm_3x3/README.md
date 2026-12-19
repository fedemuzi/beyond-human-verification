# Arnés LLM 3×3 — `{M₀, M₁, M₂} × {R₀, R₁, R₂}` / 3×3 LLM harness

Piloto *more-itertools* (commit `38a26e64cb4527d8130cc1c64bb182cd3841946e`), Secciones 19 y 20 del paper *Más allá de la verificación humana*.

## Español — inicio rápido

1. Copiá `.env.example` a `.env` y completá **una** clave (`OPENAI_API_KEY`, `ANTHROPIC_API_KEY` o `XAI_API_KEY`; para un endpoint compatible con OpenAI usá además `OPENAI_BASE_URL` y `--provider custom`).
2. Prueba en seco (sin red, sin LLM, salida marcada como smoke test):

```bash
cd llm_3x3   # from the repository root; needs pilot_more_itertools/repo cloned (see root README)
python run_llm_3x3.py --dry-run
python evaluate_models_oos.py dry_run_smoke_test/dry_run_smoke_test.json
```

3. Corrida real (un solo comando para las 3 evaluaciones diagnósticas `R` + las 9 celdas `C`):

```bash
python run_llm_3x3.py --provider openai --models r0,r1,r2 --max-tokens 512 --timeout 30
python evaluate_models_oos.py results/llm_3x3_resultados.json
```

Otros proveedores: `--provider anthropic`, `--provider xai`, `--provider custom`. Podés pasar nombres explícitos: `--models grok-3-mini,grok-4-fast,grok-4`.

## English — quickstart

1. Copy `.env.example` to `.env` and fill in one API key.
2. Dry run (no network, stub client, output labelled as a smoke test): `python run_llm_3x3.py --dry-run`
3. Real run: `python run_llm_3x3.py --provider openai|anthropic|xai|custom --models r0,r1,r2 --max-tokens 512 --timeout 30`, then `python evaluate_models_oos.py results/llm_3x3_resultados.json`.

## Diseño / Design

- **M levels (nested, seed 20261219, balanced across the 9 strata):** `M₀ = 16`, `M₁ = 33`, `M₂ = 50` functions (`M/M₀` = 1.000, 2.0625, 3.125). The 3×3 `M₀` is **not** the Phase 1/2 `M₀ = 25`.
- **Diagnostic R (20 pure-Python tasks):** the prompt forbids third-party imports; importing `more_itertools` fails the task. Pass = all 5 hidden tests.
- **Repository C (24 tasks):** the prompt includes only the exact signatures and docstrings of the cell's allowed `M` level. A solution counts only if it passes:
  - hidden tests (5 cases, including empty/singleton/repeated values);
  - **K**: identical output for a list and a one-shot generator input (lazy outputs are materialised);
  - **S**: 50 derandomised Hypothesis examples (no crash, oracle agreement where the input is a stored test, list/generator equivalence) **and** a candidate-AST mutation check (up to 5 deterministic mutants; passes if there are no mutable sites or at least one mutant is killed by the train+hidden tests);
  - **A**: at least one call to a `more_itertools` function from the cell's allowed `M` set and no call to a `more_itertools` function outside it.
- Candidate code runs in a subprocess per task with a grading timeout. This isolates crashes and timeouts; it is **not** a security sandbox, so only run outputs from providers you trust.
- **OOS evaluation:** leave-one-cell-out over the 8 non-base cells. Models with no fitted parameters are simply scored; the power law `M^α × R^β` is refitted on the other non-base cells for each held-out cell. Reports LOOCV MAE, RMSE and Spearman rank correlation.
- `library_metrics_by_M_level` in the preregistration stores the Phase 1 K/S/A values recomputed per 3×3 level.

## Archivos / Files

- `.env.example` — keys, optional base URLs, default model presets.
- `grid_3x3_preregister.json` — M levels, R and C banks with train examples, hidden tests and `min_M_level` tags.
- `build_preregister.py` — regenerates the preregistration deterministically.
- `prompts.py`, `llm_clients.py`, `grade_worker.py`, `run_llm_3x3.py`, `evaluate_models_oos.py`.
- `dry_run_smoke_test/` — smoke-test output only (**not LLM results**).
