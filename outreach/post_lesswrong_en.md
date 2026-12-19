# Beyond Human Verification: a multiplicative framework for knowledge, a pilot on more-itertools, and a replication on boltons

*Draft for LessWrong / ResearchHub / Hacker News. Not published.*

**Author:** Federico Muzi · **Contact:** federicomuzi@gmail.com

---

Knowledge seems to accelerate. This paper proposes a simple structure for why, and for what limits it:

**C = A × (M × R × K × S)**

- **M** — memory: the accumulated stock of knowledge.
- **R** — reasoning: the capacity to combine and extend it.
- **K** — consistency: the share of claims that do not contradict each other.
- **S** — soundness: how well knowledge withstands critical attack.
- **A** — applicability: the share that actually lands in the world, for a purpose someone sets.

The starting point is C = M × R: a product, not a sum, so growth in both factors compounds. The paper then adds K, S and A, discusses human accessibility and volume limits on verification, trust in knowledge humans cannot verify, and AI as a black box. It closes with a thesis: human verification is not the deepest human role in the formula. Deciding where knowledge should land, which sets A, is.

**The paper's own caveat, up front.** Section 20 says plainly that today this is a heuristic framework, not a predictive model. It is useful for organizing questions, but it does not yet predict a value and risk being wrong. The interesting question is whether it can be made falsifiable.

## A bounded pilot

To see whether the measurement protocols discriminate at all, I ran a pilot on the Python library [more-itertools](https://github.com/more-itertools/more-itertools), v11.2.1, pinned at commit `38a26e64cb4527d8130cc1c64bb182cd3841946e`, with seed `20261219`. From 125 eligible pure functions, a stratified sample of 50 was drawn: M₀ = 25 and M₁ = 50.

### Phase 1: M, K, S and A

| Factor | M₀ (n = 25) | M₁ (n = 50) | M₁ / M₀ |
|---|---:|---:|---:|
| M: indexed functions | 25 | 50 | 2.0000 |
| K: mypy + doctest + pytest | 25/25 (1.0000) | 50/50 (1.0000) | 1.0000 |
| S: AST mutants killed | 64/70 (0.9143) | 136/147 (0.9252) | 1.0119 |
| S: combined mean per function | 0.9600 | 0.9500 | 0.9896 |
| A: combined signal | 10/25 (0.4000) | 21/50 (0.4200) | 1.0500 |

- **K hit a ceiling.** In a mature library, typing, doctests and unit tests pass for every sampled function. K works as a floor, not as a discriminator on its own.
- **S did discriminate.** Mutation testing left 11 real surviving mutants across 6 functions. For example, in `matmul`, mutating `len(m2[0])` to `len(m2[1])` survived because the official test suite has no 1 × k matrix test.
- **A avoided the ceiling:** 0.40 vs 0.42, combining internal AST reuse and adoption as an official stdlib `itertools` recipe. Per-function external GitHub code search needs authenticated tokens and was not done, so it was not estimated.

### Phase 2: a 2×2 factorial design (R and C)

**Transparency:** no frontier LLM APIs or local LLMs were available, so Phase 2 used two genuinely distinct **deterministic program-synthesis solvers, not frontier LLMs**:

- **R₀:** depth-1 enumerative search, maximum budget 150 candidates.
- **R₁:** type-guided compositional search of depth 1–2, maximum budget 2,500 candidates.

On a decoupled diagnostic benchmark of 20 pure-Python tasks (no more_itertools), R₀ solved 8/20 (0.40) and R₁ solved 17/20 (0.85), so R₁ / R₀ = 2.125.

A synthesized program counts toward C only if it passes hidden tests, K, S (50 Hypothesis examples plus pipeline mutation) and A. On 24 tasks:

| Cell | Verified C | C / C₀ |
|---|---:|---:|
| M₀ × R₀ (C₀) | 6/24 (25.0%) | 1.000× |
| M₁ × R₀ | 13/24 (54.2%) | 2.167× |
| M₀ × R₁ | 10/24 (41.7%) | 1.667× |
| M₁ × R₁ | 22/24 (91.7%) | 3.667× |

The hidden tests caught 1 or 2 real overfitting cases per cell, on C05 and C14.

Rival models, mean absolute error over the 3 non-base cells:

| Model | MAE |
|---|---:|
| Bottleneck min(M, R) | 1.1667 |
| Bottleneck min, 5 factors | 1.5069 |
| Additive, 5 factors | 0.3625 |
| Additive M + R | 0.3889 |
| Multiplicative M × R, exponent 1 | 0.4028 |
| Multiplicative, 5 factors, exponent 1 | 0.4321 |
| Mᵅ × Rᵝ, descriptive in-sample (α = 1.1228, β = 0.6844) | 0.0127 |

## What I think the data say

1. **The bottleneck model (min) is clearly refuted.** Improving only M or only R raised C for real, even with the other factor held fixed.
2. **The multiplicative synergy between M and R is real.** The sum of the observed marginal gains gives 2.833×, but M₁ × R₁ reached 3.667×, within 1.5% of the product of the marginal gains, 2.167 × 1.667 = 3.611.
3. **Equal exponents of 1 slightly overestimated M₁ × R₁** (4.416× vs 3.667× observed; MAE 0.4321 vs 0.3625 for the additive model), because diagnostic R (2.125×) transferred sublinearly (β = 0.68) to C (1.667×). This points to asymmetric exponents, to be tested on a future 3×3 grid.

The power-law fit is descriptive and in-sample only: 2 parameters on 3 non-base degrees of freedom. It is not an out-of-sample prediction.

## Replication in a second domain: 50 functions from boltons

To see whether these results hold outside more-itertools, I repeated the pilot on [boltons](https://github.com/mahmoud/boltons), pinned at commit `d31d821d56c8f7756af9c30a864077f2e5855321`: 50 public functions with unit tests across 10 modules, excluding `iterutils` entirely, same seed `20261219` (M₀ = 25, M₁ = 50).

**Phase 1.** Here K had no ceiling effect: 0.8400 in M₀ and 0.8600 in M₁. All 50 functions pass pytest, but 7 fail mypy with real type errors, and `find_all_links` fails its 2 doctests because of legacy Python 2 literals (strict K: 0.6400 and 0.6600). The AST mutation kill rate was 0.8356 in M₀ and 0.8235 in M₁ (126/153 killed), with 27 real surviving mutants across 17 functions; the 2,500 Hypothesis examples passed. Internal AST reuse was 0.4800 in M₀ and 0.3800 in M₁, a reminder that a purely internal proxy for A can vary between subsets. At package level, boltons had 30,546,209 monthly PyPI downloads.

**Phase 2.** The same two kinds of deterministic algorithmic solvers, not frontier LLMs, with different budgets here (R₀: 20 candidates on the diagnostic and 40 on C; R₁: 250 and 600). On the decoupled diagnostic R, R₀ solved 8/20 and R₁ 17/20, so R₁ / R₀ = 2.125.

| Cell | Verified C | C / C₀ | C with K gate |
|---|---:|---:|---:|
| M₀ × R₀ (C₀) | 5/24 | 1.000× | 4/24 |
| M₁ × R₀ | 10/24 | 2.000× | 8/24 |
| M₀ × R₁ | 10/24 | 2.000× | 9/24 |
| M₁ × R₁ | 20/24 | 4.000× | 15/24 |

The K gate additionally requires that every boltons primitive used in the program passed K in Phase 1. In M₁ × R₁ it filters out 5 of the 20 functionally correct solutions, 25%, because they rely on functions with real mypy errors.

| Metric | more-itertools | boltons |
|---|---:|---:|
| K (M₁) | 1.0000 | 0.8600 |
| S: mutation kill rate (M₁) | 0.9252 | 0.8235 |
| C(M₁ × R₁) / C₀ | 3.667× | 4.000× |
| MAE multiplicative M × R | 0.4028 | 0.1250 |
| MAE additive M + R | 0.3889 | 0.3333 |
| MAE min(M, R) | 1.1667 | 1.3333 |
| Descriptive β | 0.6844 | 0.9196 |

1. **Without a ceiling effect, K acted as a filter.** Requiring K discarded 25% of the M₁ × R₁ solutions because of real mypy errors.
2. **min was refuted in both domains** (MAE 1.1667–1.5069 in more-itertools, 1.3333–1.8056 in boltons).
3. **Multiplicative synergy appeared in both domains.** In boltons, both M × R (MAE 0.1250) and the 5-factor product (MAE 0.3910) clearly beat their additive rivals (0.3333 and 0.4713), and R again transferred sublinearly (β = 0.9196).

## Next step: a pre-registered 3×3 grid with frontier LLMs

The repository includes `llm_3x3/`, a harness for a pre-registered 3×3 grid on more-itertools: M levels of 16, 33 and 50 functions, three model levels (R₀, R₁, R₂), the same 20 diagnostic R and 24 repository C tasks with hidden tests, and a leave-one-cell-out evaluation of the rival models. It has **not** been run with any LLM yet; the only included run is a stub dry-run smoke test, which is not an LLM result.

## Limitations

- The Phase 2 solvers in both domains are algorithmic, not frontier LLMs. They do not capture phenomena specific to LLMs.
- Four cells are enough to refute min and detect superadditive synergy, but not to estimate exponents out of sample.
- Two Python libraries, small task counts (20 and 24 per grid). Both grids are 2×2, so the exponents remain descriptive.

## Links

- Paper (Spanish and English) and pilot data: [ZENODO_DOI_LINK]
- Code and reproducible scripts: [GITHUB_REPO_LINK]

## Invitation

Before submitting this to a journal, I want the harshest technical critique I can get. Where is the design flawed? Is the operationalization of C, R or A unfair to any rival model? Does the synergy survive once you account for the small task counts and the overfitting cases? What would a decisive test look like? Please be blunt.
