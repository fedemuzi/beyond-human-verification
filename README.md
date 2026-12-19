# Beyond Human Verification / Más allá de la verificación humana

**Author / Autor:** Federico Muzi · **Contact / Contacto:** federicomuzi@gmail.com · **Version:** v1.0.0 (2026)

---

## English

This repository contains the paper *Beyond Human Verification* (Spanish original *Más allá de la verificación humana*) and the reproducible empirical pilots reported in its Section 20: the first pilot on `more-itertools`, the second-domain replication on `boltons`, and the pre-registered 3×3 LLM harness (`llm_3x3/`), which has **not** been run with any LLM yet.

The paper proposes the multiplicative framework **C = A × (M × R × K × S)**: knowledge (C) as applicability (A) times memory (M), reasoning (R), consistency (K) and soundness (S). Section 20 states that the formula is today a heuristic framework, not yet a predictive model, and specifies the measurement that would make it falsifiable.

### Repository layout

```
.
├── paper/
│   ├── Mas_alla_de_la_verificacion_humana.md    Spanish source
│   ├── Mas_alla_de_la_verificacion_humana.pdf   Spanish PDF (53 pages)
│   ├── Beyond_Human_Verification.md             English source
│   └── Beyond_Human_Verification.pdf            English PDF (51 pages)
├── pilot_more_itertools/
│   ├── run_M_K_A.py            Phase 1: stratification (M), consistency checks (K), reuse graph (A)
│   ├── run_mutation_fuzz.py    Phase 1: AST mutation testing + Hypothesis fuzzing (S)
│   ├── build_deliverables.py   Phase 1: builds CSV, summary JSON, benchmark and report
│   ├── run_fase2.py            Phase 2: 2×2 factorial experiment (R and C) and rival-model comparison
│   ├── stage_M_K_A.json        Phase 1 intermediate output (M, K, A per function)
│   ├── stage_S.json            Phase 1 intermediate output (S per function)
│   ├── results_50_functions.csv
│   ├── summary_metrics.json
│   ├── benchmark_R_C.json      Pre-registered decoupled R and C banks (Phase 1 version)
│   ├── fase2_preregister.json  Pre-registered Phase 2 manifest (20 R tasks, 24 C tasks)
│   ├── fase2_resultados.json
│   ├── fase2_matriz_2x2.csv
│   ├── reporte_piloto.md       Phase 1 report (Spanish)
│   └── reporte_fase2.md        Phase 2 report (Spanish)
├── pilot_boltons/              Second-domain replication (boltons, iterutils excluded)
│   ├── run_phase1_dominio2.py  Phase 1: M, K, S (mutation + Hypothesis) and A on 50 functions
│   ├── run_fase2_dominio2.py   Phase 2: 2×2 factorial experiment, K gate and rival-model comparison
│   ├── results_dominio2.csv
│   ├── summary_dominio2.json
│   ├── fase2_dominio2_resultados.json
│   └── reporte_dominio2.md     Comparative report, boltons vs. more-itertools (Spanish)
├── llm_3x3/                    Pre-registered 3×3 harness for frontier LLMs (not run with LLMs yet)
│   ├── README.md               Quickstart (ES/EN), design, grading rules
│   ├── .env.example            Copy to .env and fill in ONE provider key (never commit .env)
│   ├── build_preregister.py    Regenerates grid_3x3_preregister.json deterministically
│   ├── grid_3x3_preregister.json  M levels (16 / 33 / 50), 20 R tasks, 24 C tasks with hidden tests
│   ├── prompts.py, llm_clients.py, grade_worker.py, run_llm_3x3.py
│   ├── evaluate_models_oos.py  Leave-one-cell-out evaluation of rival models
│   └── dry_run_smoke_test/     Stub smoke-test output only (NOT LLM results); per-task logs not included
├── outreach/
│   ├── zenodo_metadata.md
│   ├── post_lesswrong_en.md
│   └── post_espanol.md
├── requirements.txt
├── CITATION.cff
├── LICENSE
└── README.md
```

The upstream library clones (`pilot_more_itertools/repo/`, `pilot_boltons/repo/`) and the virtual environment (`.venv/`) are intentionally not included.

### Reproduction

Both pilots were run with Python 3.13.5, pytest 9.2.0, mypy 2.5.0 and hypothesis 6.177.1, seed `20261219`.

Pinned upstream commits:

```
more-itertools (v11.2.1):  38a26e64cb4527d8130cc1c64bb182cd3841946e
boltons:                  d31d821d56c8f7756af9c30a864077f2e5855321
```

From the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Domain 1: more-itertools
cd pilot_more_itertools
git clone https://github.com/more-itertools/more-itertools repo
git -C repo checkout 38a26e64cb4527d8130cc1c64bb182cd3841946e
pip install -e ./repo

python run_M_K_A.py          # writes stage_M_K_A.json
python run_mutation_fuzz.py  # writes stage_S.json
python build_deliverables.py # writes results_50_functions.csv, summary_metrics.json, benchmark_R_C.json, reporte_piloto.md
python run_fase2.py          # writes fase2_preregister.json, fase2_resultados.json, fase2_matriz_2x2.csv

# Domain 2: boltons
cd ../pilot_boltons
git clone https://github.com/mahmoud/boltons repo
git -C repo checkout d31d821d56c8f7756af9c30a864077f2e5855321

python run_phase1_dominio2.py  # writes results_dominio2.csv, summary_dominio2.json, reporte_dominio2.md
python run_fase2_dominio2.py   # writes fase2_dominio2_resultados.json
```

Run the scripts with the virtual environment's Python, because the Phase 1 scripts look for `mypy` and `pytest` next to the interpreter that runs them. The scripts resolve paths relative to their own directory, so the repository can live anywhere.

**3×3 LLM harness (not run yet).** Requires the more-itertools clone above in `pilot_more_itertools/repo/`:

```bash
cd llm_3x3
python build_preregister.py     # optional: regenerates grid_3x3_preregister.json
python run_llm_3x3.py --dry-run # stub client, no network, output labelled as smoke test
cp .env.example .env            # fill in ONE API key
python run_llm_3x3.py --provider openai --models r0,r1,r2 --max-tokens 512 --timeout 30
python evaluate_models_oos.py results/llm_3x3_resultados.json
```

Other providers: `--provider anthropic`, `--provider xai`, `--provider custom` (any OpenAI-compatible endpoint). See `llm_3x3/README.md`. No LLM results exist in this repository; the included dry run is a stub smoke test and solves 0 tasks.

**What to expect when re-running.** In clean re-runs of this bundle, `results_50_functions.csv`, `fase2_matriz_2x2.csv`, `reporte_fase2.md`, `results_dominio2.csv` and `reporte_dominio2.md` were identical to the committed files, and all scientific values in the other files matched. Differences were limited to run timestamps (`generated_at`, `created_at`, the date line of `reporte_piloto.md`), elapsed-time fields, and, for more-itertools, the list of local `site-packages` directories scanned for external imports (which depends on the machine).

The Phase 1 scripts also query the GitHub and pypistats APIs for package-level adoption figures (GitHub stars and monthly PyPI downloads). Those figures change over time; the committed values are the ones recorded on 2026-12-19.

### Pilot summary

**Domain 1: more-itertools.** Phase 1 (50 functions, M₀ = 25 vs M₁ = 50):

| Factor | M₀ | M₁ | M₁ / M₀ |
|---|---:|---:|---:|
| M | 25 | 50 | 2.0000 |
| K (mypy + doctest + pytest) | 1.0000 | 1.0000 | 1.0000 |
| S (combined mean) | 0.9600 | 0.9500 | 0.9896 |
| A (combined signal) | 0.4000 | 0.4200 | 1.0500 |

Phase 2 (deterministic program-synthesis solvers, **not** frontier LLMs), verified C on 24 tasks: M₀ × R₀ = 6/24, M₁ × R₀ = 13/24, M₀ × R₁ = 10/24, M₁ × R₁ = 22/24.

**Domain 2: boltons** (50 functions across 10 modules, `iterutils` excluded, same seed). Phase 1: K = 0.8400 (M₀) / 0.8600 (M₁), with 7 real mypy failures and 2 broken doctests in `find_all_links` (strict K: 0.6400 / 0.6600); AST mutation kill rate 0.8356 / 0.8235 (M₁: 126/153 killed, 27 real surviving mutants across 17 functions; 2,500 Hypothesis examples passed); internal AST reuse 0.4800 / 0.3800; 30,546,209 monthly PyPI downloads. Phase 2 (same kinds of deterministic solvers, not frontier LLMs; diagnostic R₁ / R₀ = 2.125): verified C = 5/24, 10/24, 10/24, 20/24 (1.000×, 2.000×, 2.000×, 4.000×); with the K gate: 4, 8, 9, 15/24 (the gate filters 25% of the M₁ × R₁ solutions).

| Metric | more-itertools | boltons |
|---|---:|---:|
| K (M₁) | 1.0000 | 0.8600 |
| S: mutation kill rate (M₁) | 0.9252 | 0.8235 |
| C(M₁ × R₁) / C₀ | 3.667× | 4.000× |
| MAE multiplicative M × R | 0.4028 | 0.1250 |
| MAE additive M + R | 0.3889 | 0.3333 |
| MAE min(M, R) | 1.1667 | 1.3333 |
| Descriptive β | 0.6844 | 0.9196 |

In boltons, the 5-factor product (MAE 0.3910) also beat the additive 5-factor model (0.4713).

### Honest limitations

- Phase 2 in both domains used two deterministic algorithmic solvers, not frontier LLMs. In boltons the budgets differed (R₀: 20 candidates on the diagnostic and 40 on C; R₁: 250 and 600) from more-itertools (150; 2,500). Replication with frontier LLMs is open; the `llm_3x3/` harness is prepared but has not been run with LLMs.
- The 2×2 grid (4 cells) is enough to refute the bottleneck model `min` and to detect superadditive synergy, but not to estimate exponents out of sample. That needs at least a 3×3 grid.
- The power-law fits Mᵅ × Rᵝ (more-itertools: α = 1.1228, β = 0.6844; boltons: α = 1.0000, β = 0.9196) are descriptive and in-sample only.
- K saturated at 1.0000 in more-itertools, a mature fully typed library, so it did not discriminate there; in boltons K < 1 and acted as a gate.
- The per-function applicability signal uses only internal reuse (plus stdlib recipe adoption for more-itertools); per-function external GitHub code search was not done. Internal reuse can vary between subsets (boltons: 0.4800 in M₀ vs 0.3800 in M₁).
- Two Python libraries, small task counts (20 and 24 per grid).

### License

Code and pilot data: MIT (see `LICENSE`). Paper text and PDFs: CC BY 4.0.

---

## Español

Este repositorio contiene el paper *Más allá de la verificación humana* (traducción al inglés: *Beyond Human Verification*) y los pilotos empíricos reproducibles que se presentan en su Sección 20: el primer piloto sobre `more-itertools`, la réplica en un segundo dominio sobre `boltons`, y el arnés 3×3 preregistrado para LLMs (`llm_3x3/`), que **todavía no se corrió** con ningún LLM.

El paper propone el marco multiplicativo **C = A × (M × R × K × S)**: el conocimiento (C) como aplicabilidad (A) por memoria (M), razonamiento (R), consistencia (K) y solidez (S). La Sección 20 reconoce que hoy la fórmula es un marco heurístico, todavía no un modelo predictivo, y especifica la medición que la volvería falsable.

### Cómo reproducir los pilotos

Los pilotos se corrieron con Python 3.13.5, pytest 9.2.0, mypy 2.5.0 y hypothesis 6.177.1, con semilla `20261219`. Los commits fijados son `38a26e64cb4527d8130cc1c64bb182cd3841946e` para more-itertools (v11.2.1) y `d31d821d56c8f7756af9c30a864077f2e5855321` para boltons.

Desde la raíz del repositorio:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Dominio 1: more-itertools
cd pilot_more_itertools
git clone https://github.com/more-itertools/more-itertools repo
git -C repo checkout 38a26e64cb4527d8130cc1c64bb182cd3841946e
pip install -e ./repo

python run_M_K_A.py
python run_mutation_fuzz.py
python build_deliverables.py
python run_fase2.py

# Dominio 2: boltons
cd ../pilot_boltons
git clone https://github.com/mahmoud/boltons repo
git -C repo checkout d31d821d56c8f7756af9c30a864077f2e5855321

python run_phase1_dominio2.py
python run_fase2_dominio2.py
```

Hay que correr los scripts con el Python del entorno virtual, porque los scripts de la Fase 1 buscan `mypy` y `pytest` junto al intérprete que los ejecuta. Los scripts resuelven las rutas relativas a su propia carpeta, así que el repositorio puede estar en cualquier lugar. Los clones de las bibliotecas (`pilot_more_itertools/repo/`, `pilot_boltons/repo/`) y el entorno virtual (`.venv/`) no se incluyen a propósito.

**Arnés 3×3 para LLMs (todavía sin correr).** Necesita el clon de more-itertools en `pilot_more_itertools/repo/`. Desde `llm_3x3/`: `python run_llm_3x3.py --dry-run` hace una prueba en seco con un cliente simulado, sin red y marcada como smoke test. La corrida real requiere copiar `.env.example` a `.env`, completar una clave de API y ejecutar `python run_llm_3x3.py --provider openai --models r0,r1,r2`, y después `python evaluate_models_oos.py results/llm_3x3_resultados.json`. En este repositorio no hay resultados de LLMs: la prueba en seco incluida es solo un smoke test y resuelve 0 tareas.

**Qué esperar al volver a correrlos.** En re-ejecuciones limpias de este paquete, `results_50_functions.csv`, `fase2_matriz_2x2.csv`, `reporte_fase2.md`, `results_dominio2.csv` y `reporte_dominio2.md` salieron idénticos a los archivos incluidos, y todos los valores científicos de los demás archivos coincidieron. Las diferencias se limitaron a marcas de tiempo de ejecución, campos de tiempo transcurrido y, en more-itertools, la lista de carpetas `site-packages` locales revisadas en busca de importaciones externas, que depende de la máquina.

### Resumen de los pilotos

- **more-itertools.** Fase 2 (solucionadores algorítmicos deterministas, no LLMs de frontera), C verificado sobre 24 tareas: 6/24, 13/24, 10/24 y 22/24 (M₁ × R₁ = 3,667×). K saturó en 1,0000.
- **boltons.** Fase 1: K = 0,8400 (M₀) / 0,8600 (M₁), con 7 fallos reales de mypy; tasa de eliminación de mutantes 0,8356 / 0,8235. Fase 2: C verificado 5/24, 10/24, 10/24 y 20/24 (M₁ × R₁ = 4,000×); con la compuerta K: 4, 8, 9 y 15/24, porque la compuerta filtra el 25 % de las soluciones de M₁ × R₁. El MAE de M × R fue 0,1250, frente a 0,3333 del aditivo M + R; β descriptivo = 0,9196.

### Limitaciones honestas

- La Fase 2, en los dos dominios, usó dos solucionadores algorítmicos deterministas, no LLMs de frontera. En boltons los presupuestos fueron distintos (R₀: 20 candidatos en el diagnóstico y 40 en C; R₁: 250 y 600) de los de more-itertools (150; 2.500). La replicación con LLMs de frontera queda abierta; el arnés `llm_3x3/` está preparado pero no se corrió con LLMs.
- La grilla 2×2 (4 celdas) alcanza para refutar el modelo de cuello de botella `min` y detectar sinergia superaditiva, pero no para estimar exponentes fuera de muestra. Para eso hace falta al menos una grilla 3×3.
- Los ajustes Mᵅ × Rᵝ (more-itertools: α = 1,1228, β = 0,6844; boltons: α = 1,0000, β = 0,9196) son solo descriptivos, dentro de la muestra.
- K saturó en 1,0000 en more-itertools, una biblioteca madura y completamente tipada, así que ahí no discriminó; en boltons K < 1 y actuó como compuerta.
- La señal de aplicabilidad por función usa solo la reutilización interna (más la adopción como receta de la biblioteca estándar en more-itertools); no se hizo la búsqueda de código externo por función en GitHub. La reutilización interna puede variar entre subconjuntos (boltons: 0,4800 en M₀ frente a 0,3800 en M₁).
- Dos bibliotecas de Python, con pocas tareas (20 y 24 por grilla).

### Licencia

Código y datos de los pilotos: MIT (ver `LICENSE`). Texto y PDFs del paper: CC BY 4.0.
