# Más allá de la verificación humana: una fórmula multiplicativa para el conocimiento, un piloto sobre more-itertools y una réplica en boltons

*Borrador para X / Substack / Menéame. No publicado.*

**Autor:** Federico Muzi · **Contacto:** federicomuzi@gmail.com

---

El conocimiento parece acelerarse. En este paper propongo una estructura simple para explicar por qué, y qué lo limita:

**C = A × (M × R × K × S)**

- **M**: memoria, el conocimiento acumulado.
- **R**: razonamiento, la capacidad de combinarlo y ampliarlo.
- **K**: consistencia, la parte de las afirmaciones que no se contradicen.
- **S**: solidez, cuánto aguanta el conocimiento el ataque crítico.
- **A**: aplicabilidad, la parte que de verdad aterriza en el mundo, para un propósito que alguien fija.

Todo arranca de C = M × R: un producto, no una suma. Si crecen los dos factores, el efecto se multiplica. Después el paper suma K, S y A, discute los límites de accesibilidad y de volumen de la verificación humana, la confianza en conocimiento que no podemos verificar y la IA como caja negra. Y cierra con una tesis: la verificación humana no es el rol humano más profundo de la fórmula. Lo es decidir dónde tiene que aterrizar el conocimiento, que es lo que fija A.

**Lo digo de entrada, como lo dice el paper.** La sección 20 reconoce que hoy esto es un marco heurístico, no un modelo predictivo. Sirve para ordenar preguntas, pero todavía no permite predecir un valor y equivocarse. La pregunta interesante es si se puede volver falsable.

## Un piloto acotado

Para ver si los protocolos de medición discriminan, corrí un piloto sobre la biblioteca de Python [more-itertools](https://github.com/more-itertools/more-itertools), v11.2.1, fijada en el commit `38a26e64cb4527d8130cc1c64bb182cd3841946e`, con semilla `20261219`. De 125 funciones puras elegibles saqué una muestra estratificada de 50: M₀ = 25 y M₁ = 50.

### Fase 1: M, K, S y A

| Factor | M₀ (n = 25) | M₁ (n = 50) | M₁ / M₀ |
|---|---:|---:|---:|
| M: funciones indexadas | 25 | 50 | 2,0000 |
| K: mypy + doctest + pytest | 25/25 (1,0000) | 50/50 (1,0000) | 1,0000 |
| S: mutantes AST eliminados | 64/70 (0,9143) | 136/147 (0,9252) | 1,0119 |
| S: media combinada por función | 0,9600 | 0,9500 | 0,9896 |
| A: señal combinada | 10/25 (0,4000) | 21/50 (0,4200) | 1,0500 |

- **K tuvo efecto techo.** En una biblioteca madura, el tipado, los doctests y las pruebas unitarias pasan en todas las funciones de la muestra. K funciona como un piso, no como un discriminador por sí solo.
- **S sí discriminó.** El mutation testing dejó 11 mutantes sobrevivientes reales en 6 funciones. Por ejemplo, en `matmul`, mutar `len(m2[0])` por `len(m2[1])` sobrevivió porque la suite oficial no prueba ninguna matriz de 1 × k.
- **A evitó el efecto techo:** 0,40 frente a 0,42, combinando la reutilización interna en el grafo AST y la adopción como receta oficial de `itertools`. La búsqueda de código externo por función en GitHub requiere tokens autenticados y no se hizo, así que no se estimó.

### Fase 2: un diseño factorial 2×2 (R y C)

**Transparencia:** no había APIs de LLMs de frontera ni LLMs locales, así que la Fase 2 usó dos solucionadores de síntesis de programas **deterministas y realmente distintos, no LLMs de frontera**:

- **R₀:** búsqueda enumerativa de profundidad 1, con un presupuesto máximo de 150 candidatos.
- **R₁:** búsqueda composicional guiada por tipos, de profundidad 1 a 2, con un presupuesto máximo de 2.500 candidatos.

En un banco diagnóstico desacoplado de 20 tareas de Python puro (sin more_itertools), R₀ resolvió 8/20 (0,40) y R₁ resolvió 17/20 (0,85). Entonces R₁ / R₀ = 2,125.

Un programa sintetizado solo cuenta para C si pasa las pruebas ocultas, K, S (50 ejemplos de Hypothesis más mutación del pipeline) y A. Sobre 24 tareas:

| Celda | C verificado | C / C₀ |
|---|---:|---:|
| M₀ × R₀ (C₀) | 6/24 (25,0 %) | 1,000× |
| M₁ × R₀ | 13/24 (54,2 %) | 2,167× |
| M₀ × R₁ | 10/24 (41,7 %) | 1,667× |
| M₁ × R₁ | 22/24 (91,7 %) | 3,667× |

Las pruebas ocultas detectaron 1 o 2 sobreajustes reales por celda, en C05 y C14.

Modelos rivales, error absoluto medio (MAE) sobre las 3 celdas que no son la base:

| Modelo | MAE |
|---|---:|
| Cuello de botella min(M, R) | 1,1667 |
| Cuello de botella min, 5 factores | 1,5069 |
| Aditivo, 5 factores | 0,3625 |
| Aditivo M + R | 0,3889 |
| Multiplicativo M × R, exponente 1 | 0,4028 |
| Multiplicativo, 5 factores, exponente 1 | 0,4321 |
| Mᵅ × Rᵝ, descriptivo dentro de la muestra (α = 1,1228, β = 0,6844) | 0,0127 |

## Qué creo que dicen los datos

1. **El cuello de botella (min) queda claramente refutado.** Mejorar solo M o solo R subió C de verdad, incluso con el otro factor fijo.
2. **La sinergia multiplicativa entre M y R es real.** La suma de las ganancias marginales observadas da 2,833×, pero M₁ × R₁ llegó a 3,667×, a menos del 1,5 % del producto de las ganancias marginales: 2,167 × 1,667 = 3,611.
3. **Los exponentes iguales a 1 sobrestimaron un poco M₁ × R₁** (4,416× frente a 3,667× observado; MAE 0,4321 frente a 0,3625 del modelo aditivo), porque el R diagnóstico (2,125×) se transfirió de forma sublineal (β = 0,68) a C (1,667×). Esto apunta a exponentes asimétricos, que habrá que probar en una futura grilla 3×3.

El ajuste de la ley de potencias es solo descriptivo, dentro de la muestra: 2 parámetros sobre 3 grados de libertad. No es una predicción fuera de muestra.

## Réplica en un segundo dominio: 50 funciones de boltons

Para ver si estos resultados se sostienen fuera de more-itertools, repetí el piloto sobre [boltons](https://github.com/mahmoud/boltons), fijada en el commit `d31d821d56c8f7756af9c30a864077f2e5855321`: 50 funciones públicas con pruebas unitarias, repartidas en 10 módulos y excluyendo por completo `iterutils`, con la misma semilla `20261219` (M₀ = 25, M₁ = 50).

**Fase 1.** Acá K no tuvo efecto techo: 0,8400 en M₀ y 0,8600 en M₁. Las 50 funciones pasan pytest, pero 7 fallan mypy con errores reales de tipos, y `find_all_links` falla sus 2 doctests por literales heredados de Python 2 (K estricto: 0,6400 y 0,6600). La tasa de eliminación de mutantes AST fue 0,8356 en M₀ y 0,8235 en M₁ (126/153 eliminados), con 27 mutantes reales sobrevivientes en 17 funciones; los 2.500 ejemplos de Hypothesis pasaron. La reutilización interna en el grafo AST fue 0,4800 en M₀ y 0,3800 en M₁, un recordatorio de que un proxy puramente interno de A puede variar entre subconjuntos. A nivel de paquete, boltons tuvo 30.546.209 descargas mensuales en PyPI.

**Fase 2.** Los mismos dos tipos de solucionadores algorítmicos deterministas, no LLMs de frontera, acá con otros presupuestos (R₀: 20 candidatos en el diagnóstico y 40 en C; R₁: 250 y 600). En el R diagnóstico desacoplado, R₀ resolvió 8/20 y R₁ 17/20, así que R₁ / R₀ = 2,125.

| Celda | C verificado | C / C₀ | C con compuerta K |
|---|---:|---:|---:|
| M₀ × R₀ (C₀) | 5/24 | 1,000× | 4/24 |
| M₁ × R₀ | 10/24 | 2,000× | 8/24 |
| M₀ × R₁ | 10/24 | 2,000× | 9/24 |
| M₁ × R₁ | 20/24 | 4,000× | 15/24 |

La compuerta K exige además que todas las primitivas de boltons usadas en el programa hayan pasado K en la Fase 1. En M₁ × R₁ filtra 5 de las 20 soluciones funcionalmente correctas, el 25 %, porque se apoyan en funciones con errores reales de mypy.

| Métrica | more-itertools | boltons |
|---|---:|---:|
| K (M₁) | 1,0000 | 0,8600 |
| S: tasa de eliminación de mutantes (M₁) | 0,9252 | 0,8235 |
| C(M₁ × R₁) / C₀ | 3,667× | 4,000× |
| MAE multiplicativo M × R | 0,4028 | 0,1250 |
| MAE aditivo M + R | 0,3889 | 0,3333 |
| MAE min(M, R) | 1,1667 | 1,3333 |
| β descriptivo | 0,6844 | 0,9196 |

1. **Sin efecto techo, K actuó como filtro.** Al exigir K, se descartó el 25 % de las soluciones de M₁ × R₁ por errores reales de mypy.
2. **min quedó refutado en los dos dominios** (MAE 1,1667–1,5069 en more-itertools, 1,3333–1,8056 en boltons).
3. **La sinergia multiplicativa apareció en los dos dominios.** En boltons, tanto M × R (MAE 0,1250) como el producto de 5 factores (MAE 0,3910) superaron con claridad a sus rivales aditivos (0,3333 y 0,4713), y R volvió a transferirse de forma sublineal (β = 0,9196).

## Próximo paso: una grilla 3×3 preregistrada con LLMs de frontera

El repositorio incluye `llm_3x3/`, un arnés para una grilla 3×3 preregistrada sobre more-itertools: niveles de M de 16, 33 y 50 funciones, tres niveles de modelo (R₀, R₁, R₂), las mismas 20 tareas diagnósticas de R y 24 tareas de C con tests ocultos, y una evaluación leave-one-cell-out de los modelos rivales. **Todavía no se corrió** con ningún LLM; la única corrida incluida es una prueba en seco con un cliente simulado, que no es un resultado de LLM.

## Limitaciones

- Los solucionadores de la Fase 2, en los dos dominios, son algorítmicos, no LLMs de frontera.
- Cuatro celdas alcanzan para refutar min y detectar sinergia superaditiva, pero no para estimar exponentes fuera de muestra.
- Dos bibliotecas de Python, con pocas tareas (20 y 24 por grilla). Las dos grillas son 2×2, así que los exponentes siguen siendo descriptivos.

## Enlaces

- Paper (español e inglés) y datos del piloto: [ZENODO_DOI_LINK]
- Código y scripts reproducibles: [GITHUB_REPO_LINK]

## Invitación

Antes de mandar esto a una revista, quiero la crítica técnica más dura que se pueda. ¿Dónde está mal el diseño? ¿La forma de medir C, R o A perjudica a algún modelo rival? ¿La sinergia se sostiene si se tienen en cuenta las pocas tareas y los casos de sobreajuste? ¿Cómo sería una prueba decisiva? Sean directos.
