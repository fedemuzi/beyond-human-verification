# Fase 2 del Piloto Empírico sobre `more-itertools`: Experimento Factorial 2×2 (`{M₀, M₁} × {R₀, R₁}`) y Contraste de Modelos (Secciones 19 y 20)

**Fecha de ejecución:** 2026-12-19 (UTC-3)  
**Repositorio y commit fijado:** `https://github.com/more-itertools/more-itertools` v11.2.1 — commit `38a26e64cb4527d8130cc1c64bb182cd3841946e`  
**Semilla determinista:** `20261219`  
**Transparencia sobre los evaluadores (`R₀` y `R₁`):** En la máquina no había claves de API de LLMs externos ni modelos locales instalados (`OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `XAI_API_KEY`, `GEMINI_API_KEY`, `ollama` ausentes). Para mantener la regla de **cero datos fabricados ni simulados**, la Fase 2 se ejecutó con **dos solucionadores reales, deterministas y ejecutables de síntesis algorítmica de programas** (NO LLMs de frontera).

---

## 1. Diseño experimental prerregistrado y desacoplamiento estricto

Antes de ejecutar los solucionadores se fijó el manifiesto `/workspace/piloto_more_itertools/fase2_preregister.json` sin ajuste *post-hoc*:

- **Solucionadores (`R₀` vs. `R₁`):** ambos reciben únicamente 4 pares de entrenamiento `(entrada, salida)` y el conjunto de primitivas tipadas permitido (nunca las pruebas ocultas ni el nombre de la tarea):
  - **`R₀` (línea base):** búsqueda enumerativa superficial de profundidad 1 (una sola primitiva, presupuesto máximo de 150 candidatos).
  - **`R₁` (composicional):** búsqueda guiada por tipos de profundidad 1 y 2 (`op2(op1(x))`, preferencia por programas más cortos, presupuesto máximo de 2.500 candidatos).
- **Banco diagnóstico independiente `R` (20 tareas, cero `more_itertools`):** tareas puras de síntesis en Python estándar (`sorted`, `reversed`, `accumulate`, `pairwise`, `filter`, `map`, etc.) evaluadas sobre 5 entradas ocultas (incluyendo listas vacías, unitarias y negativos). Garantiza desacoplamiento total entre `R` y `C`.
- **Banco de síntesis sobre el repositorio `C` (24 tareas sobre `more_itertools`):** repartidas de forma equilibrada en 4 cuadrantes (6 de `M₀` profundidad 1; 6 de `M₁ \ M₀` profundidad 1; 6 de `M₀` profundidad 2; 6 de `M₁` profundidad 2). Un programa sintetizado solo cuenta como resuelto en `C` si supera simultáneamente:
  1. **Pruebas funcionales ocultas** (5 casos ocultos con bordes).
  2. **Consistencia `K`** (equivalencia exacta entre listas y generadores de un solo uso).
  3. **Solidez adversarial `S`** (50 ejemplos de *fuzzing* con `Hypothesis` + prueba de mutación de pipeline verificando que cada paso sintetizado sea necesario).
  4. **Aplicabilidad `A`** (uso efectivo de al menos una primitiva real dentro del corpus permitido `M₀` o `M₁`).

---

## 2. Resultados empíricos exactos

### 2.1 Banco diagnóstico independiente `R` (20 tareas sin `more_itertools`)
- **`R₀`:** **8 / 20 (0,4000)** (resolvió las 8 tareas de profundidad 1).
- **`R₁`:** **17 / 20 (0,8500)** (resolvió las 8 de profundidad 1 y 9 de profundidad 2; falló genuinamente `R18`, `R19` y `R20`, que requerían 3 pasos).
- **Cociente diagnóstico empírico:** **`R₁ / R₀ = 17 / 8 = 2,1250`**.

### 2.2 Matriz factorial 2×2 de producción verificada `C` (24 tareas sobre `more_itertools`)

| Celda | `M` | `R` diagnóstico | Encontradas en entrenamiento | Pasan pruebas ocultas | `K`, `S`, `A` (sobre encontradas) | **`C` verificado** | **Cociente observado `C / C₀`** |
|---|---:|---:|---:|---:|---:|---:|---:|
| **`M₀ × R₀` (base `C₀`)** | 25 | 0,4000 | 7/24 | 6/24 | 7/7, 7/7, 7/7 | **6/24 (25,0 %)** | **1,0000** |
| **`M₁ × R₀`** | 50 | 0,4000 | 14/24 | 13/24 | 14/14, 14/14, 14/14 | **13/24 (54,2 %)** | **2,1667** |
| **`M₀ × R₁`** | 25 | 0,8500 | 12/24 | 10/24 | 12/12, 12/12, 12/12 | **10/24 (41,7 %)** | **1,6667** |
| **`M₁ × R₁`** | 50 | 0,8500 | 24/24 | 22/24 | 24/24, 24/24, 24/24 | **22/24 (91,7 %)** | **3,6667** |

*(Fallo real de generalización detectado por pruebas ocultas: en `C05` y `C14`, las 4 entradas de entrenamiento coincidían para `unique_in_window(..., 2)` y `unique_in_window(..., 3)`; los solucionadores sobreajustaron a ventana 2 y fueron descartados por el caso oculto `[-5, 0, 2, 7, 2, 0, 9, 1]`).*

---

## 3. Contraste cuantitativo de modelos rivales (Secciones 19 y 20)

Usando los cocientes empíricos medidos en Fase 1 (`M₁/M₀ = 2,0000`, `K₁/K₀ = 1,0000`, `S₁/S₀ = 0,9896`, `A₁/A₀ = 1,0500`) y Fase 2 (`R₁/R₀ = 2,1250`), comparamos las predicciones frente a `C_obs / C₀` sobre las **3 celdas no-base** (`M₁×R₀`, `M₀×R₁`, `M₁×R₁`):

| Celda | **Observado `C/C₀`** | Producto 5 factores (`A·M·R·K·S`) | Producto `M·R` (exp. 1) | Aditivo 5 factores | Cuello de botella `min(M, R)` | Ley de potencias `Mᵅ·Rᵝ` *(descriptivo in-sample)* |
|---|---:|---:|---:|---:|---:|---:|
| `M₀ × R₀` | **1,000** | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 |
| `M₁ × R₀` | **2,167** | 2,078 | 2,000 | 2,040 | 1,000 | 2,178 |
| `M₀ × R₁` | **1,667** | 2,125 | 2,125 | 2,125 | 1,000 | 1,675 |
| `M₁ × R₁` | **3,667** | 4,416 | 4,250 | 3,165 | 2,000 | 3,648 |

| Modelo | MAE (3 celdas no-base) | RMSE (3 celdas no-base) | Error máximo |
|---|---:|---:|---:|
| **Aditivo 5 factores** | **0,3625** | **0,3993** | **0,5021** |
| **Aditivo `M + R`** | 0,3889 | 0,4208 | 0,5417 |
| **Multiplicativo `M × R` (exponente 1)** | 0,4028 | 0,4390 | 0,5833 |
| **Multiplicativo 5 factores (`A·M·R·K·S`, exp. 1)** | 0,4321 | 0,5097 | 0,7493 |
| **Cuello de botella `min(M, R)`** | 1,1667 | 1,2360 | 1,6667 |
| **Cuello de botella `min(A,M,R,K,S)`** | 1,5069 | 1,7317 | 2,6771 |
| **Ley de potencias `Mᵅ × Rᵝ` (`α = 1,1228`, `β = 0,6844`)** *(ajuste descriptivo in-sample sobre 4 celdas)* | *0,0127* | *0,0134* | *0,0186* |

---

## 4. Qué mostraron honestamente los datos (tres conclusiones clave)

1. **El modelo de cuello de botella (`min`) queda rotundamente refutado en este piloto** (MAE `1,1667`–`1,5069`): mejorar solo `M` (`2,167×`) o solo `R` (`1,667×`) produjo aumentos grandes y reales de `C` incluso manteniendo fijo el otro factor.
2. **La interacción multiplicativa (sinergia superaditiva) entre `M` y `R` sí apareció en los datos:** a partir de las ganancias individuales observadas (`+1,167` por `M` y `+0,667` por `R`), una suma aditiva predeciría `1 + 1,167 + 0,667 = 2,833` en `M₁ × R₁`, mientras que el valor observado saltó a **`3,667`**. En cambio, el producto de las dos ganancias observadas da **`2,167 × 1,667 = 3,611`**, a solo **1,5 %** del valor real (`3,667`).
3. **Pero la hipótesis nula de exponentes iguales a 1 (`α = β = 1`) sobrestimó la transferencia de `R`:** el cociente diagnóstico `R₁ / R₀ = 2,125` se transfirió de manera **sublineal** (`β = 0,6844`) al repositorio `C` (`1,667`), en parte por los 2 sobreajustes detectados por pruebas ocultas. Por eso, al enchufar `R₁/R₀ = 2,125` con exponente 1, el producto ingenuo (`4,416`) sobrestimó `M₁ × R₁` (`3,667`) y tuvo un MAE ligeramente mayor (`0,4321`) que el modelo aditivo (`0,3625`), aunque el aditivo subestimó la esquina sinérgica (`3,165` vs. `3,667`). La forma **multiplicativa con exponentes asimétricos (`Mᵅ × Rᵝ`)** captura la física exacta del experimento (nota: con 2 parámetros sobre 3 grados de libertad no-base, el ajuste `α = 1,1228, β = 0,6844` es **descriptivo**, no predictivo *out-of-sample*).

### Limitaciones honestas del piloto
- **Solucionadores deterministas vs. LLMs de frontera:** los solucionadores `R₀` y `R₁` son sintetizadores algorítmicos deterministas sobre primitivas tipadas; no capturan fenómenos propios de LLMs como *hallucinations* de sintaxis, razonamiento en lenguaje natural o transferencia semántica abierta. Replicar esta misma matriz 2×2 con dos LLMs reales (por ejemplo, un modelo chico y uno grande vía API) usando exactamente el mismo protocolo y `benchmark_R_C.json` queda listo como siguiente paso.
- **Tamaño de la grilla (4 celdas):** alcanza para refutar `min` y detectar sinergia superaditiva, pero estimar exponentes `(α, β)` fuera de muestra requiere al menos una grilla 3×3 (`{M₀, M₁, M₂} × {R₀, R₁, R₂}`).

---

## 5. Artefactos reproducibles generados en Fase 2
- `/workspace/piloto_more_itertools/run_fase2.py` — script completo de prerregistro, ejecución de `R₀`/`R₁`, verificación `K`/`S`/`A` y contraste de modelos.
- `/workspace/piloto_more_itertools/fase2_preregister.json` — manifiesto prerregistrado de las 20 tareas `R` y 24 tareas `C`.
- `/workspace/piloto_more_itertools/fase2_resultados.json` — resultados crudos, programas sintetizados, logs de candidatos y errores de cada modelo.
- `/workspace/piloto_more_itertools/fase2_matriz_2x2.csv` — tabla 2×2 lista para graficar o importar.
- `/workspace/piloto_more_itertools/reporte_fase2.md` — este informe.
