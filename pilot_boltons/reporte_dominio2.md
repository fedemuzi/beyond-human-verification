# Piloto Empírico — Segundo Dominio (`mahmoud/boltons`) y Contraste con `more-itertools`

**Fecha de ejecución:** 2026-12-19 (UTC-3)  
**Repositorio:** [`mahmoud/boltons`](https://github.com/mahmoud/boltons)  
**Commit fijado:** `d31d821d56c8f7756af9c30a864077f2e5855321` (`2026-10-25`, *Merge pull request #610*)  
**Semilla fija:** `20261219`  
**Entorno:** Python 3.13.5 · pytest 9.2.0 · mypy 2.5.0 · Hypothesis 6.177.1  
**Regla de integridad:** cero datos fabricados; cada métrica, error de `mypy`, mutante AST y celda 2×2 proviene de ejecución real sobre el repositorio clonado en `/workspace/piloto_dominio2/repo`.

---

## 1. Selección del segundo dominio (sin solapamiento y sin efecto techo en `K`)

Para contrastar si los hallazgos del piloto inicial en `more-itertools` (utilidades puras sobre iterables, 100 % tipadas con archivos `.pyi` y 100 % con doctests) se sostienen fuera de ese dominio, se eligió **`mahmoud/boltons` excluyendo completamente `iterutils.py`**.

El corpus abarca **50 funciones públicas con tests unitarios** distribuidas en **10 módulos de utilidades generales**:
- **Strings & Text** (`strutils`, 20 funciones: `M₀ = 10`, `M₁ = 20`)
- **Time & Dates** (`timeutils`, 6: `M₀ = 3`, `M₁ = 6`)
- **Functions & Introspection** (`funcutils`, 6: `M₀ = 3`, `M₁ = 6`)
- **String Formatting** (`formatutils`, 4: `M₀ = 2`, `M₁ = 4`)
- **URLs & Web** (`urlutils`, 4: `M₀ = 2`, `M₁ = 4`)
- **Math & Stats** (`mathutils` + `statsutils`, 4: `M₀ = 2`, `M₁ = 4`)
- **Paths & Dicts** (`pathutils` + `dictutils`, 4: `M₀ = 2`, `M₁ = 4`)
- **Types & Sentinels** (`typeutils`, 2: `M₀ = 1`, `M₁ = 2`)

Estratificación determinista (`seed = 20261219`): **`M₀ = 25`** y **`M₁ = 50`** (`M₁ / M₀ = 2,0000`).

---

## 2. Fase 1: Medición de `M, K, S, A` (contraste directo con `more-itertools`)

| Dimensión / Métrica | Dominio 1: `more-itertools` (`M₀` / `M₁`) | Dominio 2: `boltons` (`M₀` / `M₁`) | Ratio `M₁ / M₀` (`boltons`) |
|---|---:|---:|---:|
| **`M` (funciones en memoria)** | 25 / 50 | **25 / 50** | **2,0000** |
| **`K` compuesto** (`mypy` + `doctest` sin fallos + `pytest`) | 1,0000 / 1,0000 *(efecto techo)* | **0,8400 (21/25) / 0,8600 (43/50)** | **1,0238** |
| **`K` estricto** (exigiendo ≥1 doctest aprobado) | 1,0000 / 1,0000 | **0,6400 (16/25) / 0,6600 (33/50)** | **1,0313** |
| ↳ `pytest` (suite unitaria por módulo) | 25/25 / 50/50 (1,00) | 25/25 / 50/50 (1,00) | 1,0000 |
| ↳ `mypy --check-untyped-defs` limpio | 25/25 / 50/50 (1,00) | **21/25 (0,84) / 43/50 (0,86)** | 1,0238 |
| ↳ `doctest` sin fallos (con ≥1 ejemplo) | 25/25 / 50/50 (100 %) | **24/25 (19) / 49/50 (39)** | — |
| **`S` mutación AST** (tasa ponderada muertos/probados) | 0,9143 (64/70) / 0,9252 (136/147) | **0,8356 (61/73) / 0,8235 (126/153)** | **0,9855** |
| ↳ Mutantes sobrevivientes reales | 6 / 11 (en 6 funciones) | **12 / 27 (en 17 funciones)** | — |
| ↳ Fuzzing con `Hypothesis` (50 ejemplos/función) | 25/25 / 50/50 (2.500 ej.) | **25/25 / 50/50 (2.500 ej.)** | 1,0000 |
| **`S` combinado medio** (`0,5·mut + 0,5·fuzz`) | 0,9600 / 0,9500 | **0,9567 / 0,9352** | **0,9775** |
| **`A` reuso interno AST** (en los 29 módulos de `boltons`) | 0,0800 (2/25) / 0,1200 (6/50) | **0,4800 (12/25) / 0,3800 (19/50)** | **0,7917** |
| ↳ Exportadas en `__all__` | — | 0,5600 (14/25) / 0,5400 (27/50) | 0,9643 |
| ↳ Descargas PyPI mensuales (`pypistats.org`) | 300.025.479 / mes | **30.546.209 / mes** | — |

### Hallazgos clave de la Fase 1
1. **`K < 1,00` real (sin efecto techo):** en `boltons`, aunque el 100 % pasa `pytest` (280 tests en 1,05 s), **7 de las 50 funciones fallan `mypy --check-untyped-defs`** con errores reales de tipos (`strutils.strip_ansi`, `strutils.args2cmd`, `strutils.format_int_list`, `timeutils.isoparse`, `urlutils.find_all_links`, `urlutils.parse_url` y `formatutils.get_format_args`; por ejemplo, `Item "None" of "Match[str] | None" has no attribute "groupdict"` en `parse_url` y `Value of type "Any | None" is not indexable` en `get_format_args`). Además, `urlutils.find_all_links` falla **2 de 2 doctests** por literales heredados de Python 2 (`u'...'`), y 10 funciones carecen de doctests (`K` estricto = `0,64` en `M₀` y `0,66` en `M₁`).
2. **`S` discriminó con más del doble de brecha que en `more-itertools`:** sobre 153 mutantes AST deterministas (timeout 5 s), **sobrevivieron 27 mutantes reales en 17 funciones** (`82,35 %` de tasa de muerte frente a `92,52 %` en `more-itertools`). Casos notables: `strutils.ellipsize` (solo 2/6 mutantes muertos), `strutils.pluralize` (3/6), `mathutils.clamp` (0/1, sobrevivió cambiar `<` por `<=` en L66) y `timeutils.dt_to_timestamp` (2/3, sobrevivió cambiar `-` por `+` en L92).
3. **Advertencia metodológica sobre `A`:** el reuso interno AST fue mayor en `M₀` (`48 %`) que en `M₁` (`38 %`, ratio `0,7917`). Esto demuestra que un proxy puramente interno de `A` puede fluctuar entre subconjuntos incluso en una librería con más de 30,5 millones de descargas mensuales.

---

## 3. Fase 2: Experimento Factorial 2×2 (`{M₀, M₁} × {R₀, R₁}`)

> **Aclaración metodológica explícita:** al no haber claves de API de LLMs de frontera ni modelos locales instalados en la máquina, la Fase 2 se ejecutó sin simulaciones mediante **dos solucionadores algorítmicos deterministas reales de síntesis de programas**: `R₀` (búsqueda enumerativa superficial de profundidad 1, presupuesto 20/40 candidatos) y `R₁` (búsqueda composicional guiada por tipos de profundidad 1–2, presupuesto 250/600 candidatos). Los resultados evalúan la estructura de las leyes de escala en síntesis algorítmica determinista, no en LLMs de frontera.

### 3.1 Banco diagnóstico independiente `R` (20 tareas en Python puro, cero imports de `boltons`)
- **`R₀`:** `8 / 20` (`0,4000`)
- **`R₁`:** `17 / 20` (`0,8500`)
- **Ratio medido:** **`R₁ / R₀ = 2,1250`**

### 3.2 Matriz 2×2 de `C` (24 tareas sobre `boltons`, evaluadas con tests ocultos + casos borde `S` + compuerta `K`)

| Celda | `M / M₀` | `R / R₀` | `C` resueltas (tests ocultos + borde) | **`C / C₀` observado** | `C` con compuerta `K` limpia (`K = 1`) | `C_K / C_K0` |
|---|---:|---:|---:|---:|---:|---:|
| **`M₀ × R₀`** | 1,000 | 1,000 | 5 / 24 | **1,000×** | 4 / 24 | 1,000× |
| **`M₁ × R₀`** | 2,000 | 1,000 | 10 / 24 | **2,000×** | 8 / 24 | 2,000× |
| **`M₀ × R₁`** | 1,000 | 2,125 | 10 / 24 | **2,000×** | 9 / 24 | 2,250× |
| **`M₁ × R₁`** | 2,000 | 2,125 | **20 / 24** | **4,000×** | **15 / 24** | **3,750×** |

*Notas de honestidad empírica:*
- 4 de las 24 tareas (`C01`, `C08`, `C13`, `C18`) quedaron naturalmente sin resolver incluso en `M₁ × R₁` por comportamientos reales de `boltons` (`strutils.asciify` devuelve `bytes` en lugar de `str`, y `strutils.singularize("boxes")` devuelve `"boxe"`), evitando un efecto techo artificial en `24/24`.
- **Efecto directo de `K < 1,00` sobre `C`:** al exigir además que todas las primitivas de `boltons` usadas en el programa sintetizado hayan pasado `K` en la Fase 1, **5 soluciones funcionalmente correctas en `M₁ × R₁` quedan filtradas** (`20/24 → 15/24`, caída del 25 % en cobertura efectiva) por apoyarse en funciones con errores reales de `mypy` (`strip_ansi`, `format_int_list`, `isoparse` y `parse_url`).

### 3.3 Contraste cuantitativo contra modelos rivales (sobre las 3 celdas no basales)

| Modelo rival | Predicción `M₁×R₀` | Predicción `M₀×R₁` | Predicción `M₁×R₁` | **MAE (3 celdas)** | **RMSE (3 celdas)** | **MaxErr** | MAE en `more-itertools` |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Observado (`C / C₀`)** | **2,000** | **2,000** | **4,000** | — | — | — | — |
| **Multiplicativo `M × R` (exp. 1)** | 2,000 | 2,125 | 4,250 | **0,1250** | **0,1614** | **0,2500** | 0,4028 |
| **Aditivo `M + R`** | 2,000 | 2,125 | 3,125 | 0,3333 | 0,5103 | 0,8750 | 0,3889 |
| **Multiplicativo 5 factores (`A·M·R·K·S`)** | 1,585 | 2,125 | 3,367 | **0,3910** | **0,4429** | **0,6327** | 0,4321 |
| **Aditivo 5 factores** | 1,793 | 2,125 | 2,918 | 0,4713 | 0,6401 | 1,0820 | 0,3625 |
| **Cuello de botella `min(M, R)`** | 1,000 | 1,000 | 2,000 | 1,3333 | 1,4142 | 2,0000 | 1,1667 |
| **Cuello de botella `min` 5 factores** | 0,792 | 1,000 | 0,792 | 1,8056 | 2,0618 | 3,2083 | 1,5069 |
| **Ley de potencias `Mᵅ × Rᵝ`** *(descriptivo in-sample)* | 2,000 | 2,000 | 4,000 | 0,0000 (`α=1,000, β=0,920`) | 0,0000 | 0,0000 | 0,0127 (`α=1,123, β=0,684`) |

---

## 4. Conclusiones comparativas (`more-itertools` vs. `boltons`)

1. **¿Qué ocurrió cuando `K < 1,00`?** Se rompió el efecto techo de `more-itertools`: `K` discriminó 7 funciones con errores reales de tipos y 1 con doctests rotos (`K = 0,84–0,86`, estricto `0,64–0,66`), y al aplicarlo como compuerta en Fase 2 redujo `C` en `M₁ × R₁` de `20/24` a `15/24`. Esto valida empíricamente el rol de `K` como filtro real cuando el repositorio no está completamente tipado.
2. **¿Volvió a quedar refutado `min` (cuello de botella)?** **Sí, de forma categórica.** Tanto en `more-itertools` (MAE `1,17–1,51`) como en `boltons` (MAE `1,33–1,81`), mejorar `M` o `R` por separado duplicó `C`, refutando la predicción de estancamiento del modelo de cuello de botella.
3. **¿Volvió a aparecer la sinergia multiplicativa?** **Sí, y con mayor claridad.** En `boltons`, `M₁ × R₁` alcanzó `4,000×` frente a `3,125×` del modelo aditivo; el producto `M × R` redujo el MAE en **2,7×** respecto al aditivo (`0,1250` vs. `0,3333`), y el multiplicativo de 5 factores también superó al aditivo de 5 factores (`0,3910` vs. `0,4713`).
4. **¿Volvió a transferirse `R` de forma sublineal?** **Sí, en la misma dirección**, aunque más cerca de la linealidad (`β = 0,9196` frente a `β = 0,6844` en `more-itertools`), con `α = 1,0000`. Como sigue siendo una grilla 2×2 (4 celdas), los exponentes `(α, β)` permanecen estrictamente descriptivos *in-sample* hasta escalar a una grilla ≥ 3×3 y replicar con LLMs de frontera reales.

---

## 5. Archivos generados en `/workspace/piloto_dominio2/`

- `run_phase1_dominio2.py` — script reproducible de Fase 1 (`M, K, S, A`).
- `results_dominio2.csv` — tabla completa de las 50 funciones de `boltons`.
- `summary_dominio2.json` — resumen cuantitativo y detalle de fallos `K` y mutantes sobrevivientes.
- `run_fase2_dominio2.py` — script reproducible de Fase 2 (banco `R` + matriz 2×2 `C` + modelos rivales).
- `fase2_dominio2_resultados.json` — resultados completos de Fase 2 y puntajes MAE/RMSE/MaxErr.
- `reporte_dominio2.md` — este informe comparativo.
