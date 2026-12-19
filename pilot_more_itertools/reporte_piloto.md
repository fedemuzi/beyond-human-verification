# Piloto Empírico de 50 Funciones sobre `more-itertools` (Secciones 19 y 20)

**Fecha de ejecución:** 2026-12-19 14:59:21 UTC-3  
**Repositorio evaluado:** `https://github.com/more-itertools/more-itertools` (versión `11.2.1`)  
**Commit fijado:** `38a26e64cb4527d8130cc1c64bb182cd3841946e` (`2026-12-17 14:50:27 -0600` — *Merge pull request #1403 from pochmann/patch-17*)  
**Entorno:** Python `3.13.5`, `pytest 9.2.0`, `mypy 2.5.0`, `hypothesis 6.177.1`  
**Semilla determinista:** `20261219`

---

## 1. Diseño del corpus estratificado (`M₀ = 25` vs. `M₁ = 50`)

Se catalogaron todas las funciones puras públicas de `more_itertools` (`more.py` y `recipes.py`) que cuentan simultáneamente con firma verificable, docstring, archivo de tipos `.pyi` y clase de pruebas unitarias dedicada en `tests/test_more.py` o `tests/test_recipes.py`: **125 funciones elegibles** en total.

Con semilla fija (`20261219`), se extrajo una muestra estratificada proporcional de **50 funciones (`M₁ = 50`)** distribuidas en **9 estratos funcionales** derivados de la taxonomía oficial del `README.rst`, divididas de forma exactamente balanceada 50/50 por estrato entre la línea base **`M₀ = 25`** y la extensión **`M₁ \ M₀ = 25`** (`M₁ / M₀ = 2,00`):

| Estrato funcional | Elegibles | Total `M₁` | En `M₀` | Solo en `M₁` |
|---|---:|---:|---:|---:|
| Selecting | 24 | 8 | 4 | 4 |
| Grouping | 11 | 6 | 3 | 3 |
| Combining | 10 | 6 | 3 | 3 |
| Summarizing | 12 | 6 | 3 | 3 |
| Math & Statistics | 14 | 6 | 3 | 3 |
| Combinatorics | 21 | 6 | 3 | 3 |
| Windowing | 7 | 4 | 2 | 2 |
| Augmenting | 8 | 4 | 2 | 2 |
| Others & Utilities | 18 | 4 | 2 | 2 |
| **Total** | **125** | **50** | **25** | **25** |

Todas las 50 funciones verificaron recuperabilidad e indexación completa (50/50 con firma, docstring, stub `.pyi` y suite unitaria mapeada).

---

## 2. Resultados empíricos consolidados (`M`, `K`, `S`, `A`)

Todos los valores de la tabla provienen de ejecuciones reales sobre el commit fijado (sin datos sintéticos ni estimaciones):

| Factor / Sub-métrica | `M₀` (n = 25) | `M₁` (n = 50) | Cociente `M₁ / M₀` |
|---|---:|---:|---:|
| **M — Memoria (contratos indexados)** | **25** | **50** | **2,0000** |
| **K — Consistencia total (`mypy` ∧ `doctest` ∧ `pytest`)** | **25/25 (1,0000)** | **50/50 (1,0000)** | **1,0000** |
| · `mypy` sobre `more_itertools` (errores = 0) | 25/25 (1,0000) | 50/50 (1,0000) | 1,0000 |
| · `doctest` (en espacio de nombres del módulo/paquete) | 25/25 (76 ejemplos, 0 fallos) | 50/50 (172 ejemplos, 0 fallos) | 1,0000 |
| · `pytest` (suites unitarias mapeadas) | 25/25 (108 tests, 191 subtests) | 50/50 (226 tests, 296 subtests) | 1,0000 |
| **S — Solidez adversarial (Mutation Testing + Hypothesis)** | | | |
| · Mutantes AST eliminados / probados (tasa ponderada) | **64/70 (0,9143)** | **136/147 (0,9252)** | **1,0119** |
| · Mutantes eliminados por timeout (bucles infinitos, 5 s) | 1 | 4 | — |
| · Mutantes sobrevivientes | 6 | 11 | — |
| · Media de tasa de eliminación por función (funciones con sitios AST) | 0,9500 (n = 20) | 0,9342 (n = 38) | 0,9834 |
| · Funciones compactas con 0 sitios AST mutables | 5/25 | 12/50 | — |
| · Fuzzing basado en propiedades (`Hypothesis`, 50 ejemplos/función) | 25/25 (1.250 ejemplos, 1,0000) | 50/50 (2.500 ejemplos, 1,0000) | 1,0000 |
| · **`S` combinado medio por función** | **0,9600** | **0,9500** | **0,9896** |
| **A — Aplicabilidad (señales verificables)** | | | |
| · Reutilización interna en el grafo AST de `more_itertools` | **2/25 (0,0800)** | **6/50 (0,1200)** | **1,5000** |
| · Correspondencia con recetas oficiales de stdlib `itertools` (`recipes.py`) | 8/25 (0,3200) | 19/50 (0,3800) | 1,1875 |
| · **Señal combinada verificable `A` (reuso interno ∨ receta stdlib)** | **10/25 (0,4000)** | **21/50 (0,4200)** | **1,0500** |

**Adopción externa verificable a nivel de paquete (PyPI y GitHub):**  
- PyPI (`pypistats.org`): **300.025.479 descargas en el último mes** (74.738.144 en la última semana; 11.831.649 en el último día).  
- GitHub: **4.113 estrellas**, 447 forks, licencia MIT.  
- *Transparencia sobre `A` externo por función:* la búsqueda de código por función en la API de GitHub requiere token autenticado y los `site-packages` locales de esta máquina no tenían paquetes externos que importaran `more_itertools` (0/50). Por eso, la métrica `A` por función reportada se limita estrictamente a dos señales verificables sin supuestos: el grafo AST interno de llamadas y la correspondencia oficial con las recetas de la biblioteca estándar `itertools`.

---

## 3. Hallazgos metodológicos: dónde discriminó el protocolo y dónde hubo efecto techo

1. **Efecto techo claro en `K` (`1,0000`) en una librería madura:**  
   En un repositorio de producción altamente maduro como `more-itertools` v11.2.1, los tres controles automáticos de `K` (`mypy`, `doctest` y `pytest`) saturan en `1,0000` tanto en `M₀` como en `M₁`. Esto confirma empíricamente una advertencia clave de las Secciones 19 y 20: `K` es necesario como filtro mínimo, pero sobre código maduro no discrimina entre funciones ni mide profundidad adversarial.  
   *(Observación secundaria de `doctest`: 4 de las 50 funciones —`chunked_even`, `totient`, `iterate` e `ilen`— referencian en sus docstrings auxiliares del módulo o de `math` como `chunked`, `gcd`, `take` o `sieve`, por lo que fallan si se ejecutan en un entorno completamente aislado sin el espacio de nombres del paquete, pero pasan al 100 % bajo ejecución estándar de módulo).*

2. **`S` sí discriminó y expuso huecos reales en las pruebas unitarias:**  
   Con un presupuesto acotado y determinista (hasta 8 mutantes AST por función, timeout de 5 s por mutante, tiempo total de ejecución 42,0 s), el *mutation testing* eliminó **136 de 147 mutantes (92,52 %)** —incluyendo **4 mutantes que indujeron bucles infinitos** atrapados por el timeout— y dejó al descubierto **11 mutantes sobrevivientes reales** en 6 funciones:
- `chunked_even` (solo M₁): 5/8 mutantes eliminados; sobrevivieron: `L4688: int 0->1`, `L4694: cmp Gt->GtE`, `L4699: int 0->1`.
- `matmul` (solo M₁): 0/1 mutantes eliminados; sobrevivieron: `L1052: int 0->1`.
- `iter_index` (solo M₁): 7/8 mutantes eliminados; sobrevivieron: `L902: boolop Or->And`.
- `unique_in_window` (M₀ y M₁): 5/8 mutantes eliminados; sobrevivieron: `L4794: int 1->0`, `L4797: int 1->0`, `L4797: binop Sub->Add`.
- `is_sorted` (M₀ y M₁): 2/4 mutantes eliminados; sobrevivieron: `L4082: bool False->True`, `L4082: bool False->True`.
- `windowed_complete` (M₀ y M₁): 7/8 mutantes eliminados; sobrevivieron: `L4281: cmp Gt->GtE`.
   Un caso ilustrativo es `matmul`: al mutar `n = len(m2[0])` por `n = len(m2[1])`, la suite unitaria oficial siguió pasando porque todas las matrices de prueba tienen al menos 2 filas; una matriz de 1 sola fila (`1 × k`) habría roto la mutación. Además, 12 de las 50 funciones son envoltorios muy breves o composiciones directas de `itertools` sin operadores mutables bajo el conjunto básico de operadores AST (un límite real del protocolo que conviene documentar).  
   Por su parte, el *fuzzing* basado en propiedades con `Hypothesis` (2.500 ejemplos en total, probando listas vacías, unitarias, equivalencia lista vs. generador de un solo uso y cotas numéricas) arrojó **50/50 (100 %)** una vez alineados los oráculos con el contrato documentado de cada función.

3. **`A` discriminó con claridad sin efecto techo:**  
   Solo el **12 %** de las funciones (6/50) son reutilizadas internamente por otras funciones de `more_itertools`, y el **38 %** (19/50) corresponden a recetas oficiales de `itertools` (unión verificable: **40 %** en `M₀` y **42 %** en `M₁`). Esto ofrece variabilidad real para contrastar funciones de alta vs. baja aplicabilidad en la Fase 2.

---

## 4. Estado de `R` y `C` y cómo ejecutar la Fase 2

En esta etapa se midieron empíricamente **`M`, `K`, `S` y `A`** sobre el repositorio real. **No se midieron aún `R` ni `C`**, ya que requieren ejecutar al menos dos modelos de razonamiento distintos (`R₀` y `R₁`) bajo el diseño factorial `{M₀, M₁} × {R₀, R₁}`.

Para evitar el solapamiento entre `R` y `C` señalado en la Sección 19, quedó prerregistrado el archivo `/workspace/piloto_more_itertools/benchmark_R_C.json` con dos bancos estrictamente desacoplados:
- **Banco diagnóstico independiente `R` (12 ítems):** razonamiento algorítmico, semántica de iteradores perezosos, combinatoria y casos borde **sin acceso ni dependencia de `more_itertools`**.
- **Banco de síntesis sobre el repositorio `C` (12 ítems):** tareas nuevas de composición (6 resolubles con `M₀` y 6 que aprovechan primitivas exclusivas de `M₁`) que solo cuentan como éxito si pasan simultáneamente `K` (`mypy` + `pytest`), `S` (tasa de eliminación de mutantes ≥ 0,80 + 50 ejemplos de `Hypothesis`) y `A` (reutilización limpia de primitivas documentadas).

Con los 4 puntos del diseño factorial `{M₀, M₁} × {R₀, R₁}` medidos sobre ese banco, se podrá contrastar empíricamente la hipótesis nula multiplicativa `C₁/C₀ = (A₁/A₀)(M₁/M₀)(R₁/R₀)(K₁/K₀)(S₁/S₀)` frente a los modelos rivales de cuello de botella (`min`) y de rendimientos decrecientes (`Mᵅ × Rᵝ`).

---

## 5. Artefactos reproducibles generados

- `/workspace/piloto_more_itertools/repo/` — clon fijado en commit `38a26e64cb4527d8130cc1c64bb182cd3841946e`.
- `/workspace/piloto_more_itertools/run_M_K_A.py` — script reproducible de estratificación (`M`), verificación (`K`) y grafo de uso (`A`).
- `/workspace/piloto_more_itertools/run_mutation_fuzz.py` — arnés determinista de *mutation testing* AST y *fuzzing* con `Hypothesis` (`S`).
- `/workspace/piloto_more_itertools/results_50_functions.csv` — tabla completa por función (50 filas × 29 columnas).
- `/workspace/piloto_more_itertools/summary_metrics.json` — métricas agregadas exactas (`M₀`, `M₁`, cocientes, versiones y mutantes sobrevivientes).
- `/workspace/piloto_more_itertools/benchmark_R_C.json` — bancos prerregistrados y desacoplados para la Fase 2 (`R` y `C`).
- `/workspace/piloto_more_itertools/reporte_piloto.md` — este informe.
