# Zenodo upload sheet — v1.0.0

Ready-to-paste metadata for a Zenodo deposit. Nothing has been uploaded.

## Basic information

- **Resource type:** Publication → Preprint (alternatively: Publication → Working paper)
- **Version:** v1.0.0
- **Publication date:** 2026-12-19
- **Language:** Spanish (original) and English (translation); deposit both

## Title

- **English:** Beyond Human Verification: Knowledge = Applicability × (Memory × Reasoning × Consistency × Soundness)
- **Spanish:** Más allá de la verificación humana: Conocimiento = Aplicabilidad × (Memoria × Razonamiento × Consistencia × Solidez)

Suggested single title field (bilingual):

> Beyond Human Verification / Más allá de la verificación humana: C = A × (M × R × K × S)

## Authors

| Name | Affiliation | Contact |
|---|---|---|
| Muzi, Federico | Independent researcher | federicomuzi@gmail.com |

## Abstract (English)

This paper proposes a multiplicative framework for knowledge: C = A × (M × R × K × S), where M is memory, R reasoning, K consistency, S soundness and A applicability. Section 20 states that the formula is today a heuristic framework, not a predictive model. Two bounded pilots, on more-itertools (commit 38a26e64) and boltons (commit d31d821d), each used 50 functions split into M₀ = 25 and M₁ = 50. In Phase 1, K saturated at 1.0000 in more-itertools but not in boltons (0.8600 in M₁), where 7 functions had real mypy errors; the mutation kill rate in M₁ was 0.9252 and 0.8235. In Phase 2, a 2×2 design with deterministic program-synthesis solvers, not frontier LLMs, gave verified C of 6, 13, 10 and 22 of 24 tasks in more-itertools and 5, 10, 10 and 20 in boltons. In boltons, requiring K filtered 25% of the M₁ × R₁ solutions. The bottleneck model min was refuted in both domains, and multiplicative synergy appeared in both; in boltons, M × R (MAE 0.1250) beat additive M + R (0.3333). Frontier-LLM runs, for which a pre-registered 3×3 harness is included, and out-of-sample exponent tests remain open.

## Resumen (español)

Este paper propone un marco multiplicativo del conocimiento: C = A × (M × R × K × S), donde M es memoria, R razonamiento, K consistencia, S solidez y A aplicabilidad. Según la sección 20, la fórmula es hoy un marco heurístico, no predictivo. Los pilotos sobre more-itertools (commit 38a26e64) y boltons (commit d31d821d) usaron 50 funciones: M₀ = 25 y M₁ = 50. En la Fase 1, K saturó en 1,0000 en more-itertools, pero no en boltons (0,8600 en M₁), con 7 errores reales de mypy; la tasa de eliminación de mutantes en M₁ fue 0,9252 y 0,8235. La Fase 2, un diseño 2×2 con solucionadores deterministas (no LLMs de frontera), dio un C verificado de 6, 13, 10 y 22 sobre 24 tareas en more-itertools, y de 5, 10, 10 y 20 en boltons. En boltons, exigir K filtró el 25 % de las soluciones de M₁ × R₁. El modelo min quedó refutado en los dos dominios, y la sinergia multiplicativa apareció en los dos; en boltons, M × R (MAE 0,1250) superó al aditivo M + R (0,3333). Faltan corridas con LLMs de frontera, con su arnés 3×3 preregistrado, y pruebas fuera de muestra.

## Keywords

- knowledge production
- epistemology
- human verification
- AI verification
- applicability
- falsifiability
- mutation testing
- program synthesis
- more-itertools
- boltons
- replication
- producción de conocimiento
- verificación humana
- aplicabilidad

## Licenses

- **Paper (Markdown sources and PDFs in `paper/`):** Creative Commons Attribution 4.0 International (CC BY 4.0)
- **Code and pilot data (scripts and result files in `pilot_more_itertools/`, `pilot_boltons/` and `llm_3x3/`):** MIT License

On Zenodo, if only one license can be selected for the record, choose **CC BY 4.0** for the paper deposit and state the MIT license for the code in the description (or deposit the code separately / link the GitHub repository).

## Related identifiers (optional)

- GitHub repository: `[GITHUB_REPO_LINK]` (relation: is supplemented by)
- Upstream library: https://github.com/more-itertools/more-itertools (relation: references), pinned commit `38a26e64cb4527d8130cc1c64bb182cd3841946e`
- Upstream library: https://github.com/mahmoud/boltons (relation: references), pinned commit `d31d821d56c8f7756af9c30a864077f2e5855321`

## Files to upload

- `paper/Mas_alla_de_la_verificacion_humana.pdf`
- `paper/Beyond_Human_Verification.pdf`
- `paper/Mas_alla_de_la_verificacion_humana.md`
- `paper/Beyond_Human_Verification.md`
- Optionally, an archive of `pilot_more_itertools/`, `pilot_boltons/` and `llm_3x3/` with the scripts and result files.

## Version note

**v1.0.0** — First public deposit. Includes the final polished Spanish and English versions of the paper, with the Phase 1 pilot and the Phase 2 2×2 factorial pilot on more-itertools, and the second-domain replication on boltons, integrated in Section 20. The accompanying code bundle adds `pilot_boltons/` and the pre-registered `llm_3x3/` harness (not yet run with LLMs).
