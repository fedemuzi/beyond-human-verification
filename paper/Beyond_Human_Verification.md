# Beyond Human Verification

**Author:** Federico Muzi

**Contact:** federicomuzi@gmail.com

## Knowledge = Applicability × (Memory × Reasoning × Consistency × Soundness)

## Prologue

This paper did not start as a paper. It starts from an observation: knowledge does not grow evenly, it accelerates. Each new layer of technology compresses the time until the next leap, and what used to take a generation now takes years, and what took years now takes months. That observation has the shape of an equation: **C = M × R**. Knowledge is memory times reasoning. (C stands for knowledge, from the Spanish *conocimiento*; we keep the original symbol throughout.) It is not a sum but a product, and that difference is everything: if both things double, knowledge does not double, it quadruples. Nonlinear acceleration stops being an intuition and becomes a consequence of the shape of the equation.

What follows is what happened when that formula was taken seriously and pushed until we saw where it broke.

**The journey**

- **Section 1** presents the original formula, C = M × R, and why the product gives nonlinear acceleration.
- **Section 2** explains what really accelerates: not the raw amount of knowledge, but the drop in friction between having an idea and verifying it.
- **Sections 3 to 5** introduce the consistency factor K: its definition, anchored in the principle of non-contradiction, its three components and the extended equation C = M × R × K.
- **Section 6** tests the formula against cryptography, starting from what Sam Altman said about models that find flaws in current encryption.
- **Sections 7 and 8** review the prior work and conclude that the formula, as stated, does not appear formulated that way in any of it.
- **Section 9** adds the factor S of cryptographic soundness, with its six components and their weights.
- **Section 10** makes explicit the assumption of human accessibility: what happens when nobody can read what is in M.
- **Section 11** marks the volume limit: even with access, human judgment does not scale.
- **Section 12** raises the problem of trusting knowledge we cannot verify, and the migration of trust from the result to the process.
- **Section 13** brings in applicability as a factor that multiplies the product: C = A × (M × R × K × S). The exponent form, C = (M × R × K × S)^A, remains as the conceptual reading in logarithms.
- **Section 14** quantifies, tentatively, four risks: cryptographic collapse, false confidence, concentration and self-fulfilling prophecy.
- **Section 15** shows that R is a portfolio of algorithms and that its progress is measured on a logarithmic scale.
- **Section 16** identifies competition among artificial intelligences as the engine of that pace.
- **Section 17** applies the formula to itself and proposes how to subject it to external criticism, with historical cases and a quasi-experimental design.
- **Section 18** faces the problem of AI as a black box and proposes the provenance chain to turn it gray.
- **Section 19** operationalizes M, R, K, S and A: a measurement protocol for each factor in a bounded domain, with units and illustrative examples.
- **Section 20** accepts the falsifiability objection: today the formula is a heuristic framework, and it lists the minimum measurement that would make it falsifiable in practice.
- **Section 21** closes with the thesis that human verification is not only a structural role: it is what defines the limit of A, because whoever sets the purpose sets the ceiling of knowledge.

**The question**

All the sections, in one way or another, come back to the same question. If knowledge accelerates faster than the human capacity to verify it, what holds up trust? This paper does not promise to close it. It tries, instead, to show as precisely as possible where it lies, why it cannot be sidestepped and who has to take charge of it.

## Table of Contents

- **Prologue**
- **1.** The original formula: C = M × R
- **2.** Why knowledge accelerates: less friction between idea and verification
- **3.** The consistency factor K
- **4.** The three components of K
- **5.** The extended equation: C = M × R × K
- **6.** The connection with Sam Altman and cryptography
- **7.** Prior work found
- **8.** Conclusion on the prior work
- **9.** The factor S: cryptographic soundness and its weights
- **10.** The assumption of human accessibility
- **11.** The volume limit
- **12.** Trust in knowledge that humans cannot verify
- **13.** Applicability as factor A
- **14.** Assessment of quantified risks
- **15.** Algorithmic diversification and logarithmic scale
- **16.** Competition among artificial intelligences
- **17.** The formula applied to itself: external criticism and quasi-experimental design
- **18.** The black box and the provenance chain
- **19.** Operationalization of M, R, K, S and A in a bounded domain
- **20.** The falsifiability objection: a heuristic framework, not a predictive model
- **21.** Closing: human verification as the limit of A
- Notes and references

## 1. The original formula: C = M × R
- **C** is knowledge.
- **M** is memory, that is, everything accumulated and available.
- **R** is reasoning, the capacity to combine, infer and draw conclusions.

The key is that the variables multiply, they do not add up. If it were a sum, doubling M and R would double C. Since it is a product, doubling both quadruples C: (2M) × (2R) = 4 × (M × R). Improving both at once pays off much more than improving each one separately, and that is where nonlinear acceleration comes from.

## 2. Why knowledge accelerates: less friction between idea and verification
The curve does not measure how much knowledge is produced per day. What falls is the friction between having an idea and checking whether it is true. In the 1960s, synthesizing a new molecule to test a hypothesis took months of lab work. Today a language model lets you explore, filter and discard hypotheses in minutes. The leap comes from the fact that the cycle of testing and correcting got much shorter. Each new layer of technology compresses the time until the next leap.

**Prior work.** The idea that progress accelerates is not new. Ray Kurzweil formulated it as the "law of accelerating returns", in which even the rate of growth grows.[^kurzweil] Derek de Solla Price showed that science grows exponentially, though he warned that this curve eventually saturates, like a logistic curve.[^price] On the other side, William Nordhaus found that acceleration depends on how far information can substitute for conventional inputs, and concluded that the singularity is not close.[^nordhaus] And Bloom, Jones, Van Reenen and Webb showed that each new idea costs more and more research effort.[^bloom] The literature on economic growth debates precisely whether knowledge has a scale effect (Romer) or whether diminishing returns hold it back (Jones).[^jones] What is distinctive about this paper is deriving acceleration from the product form of M × R, and that derivation has to face this evidence.

### The tension with the economics of ideas

Bloom, Jones, Van Reenen and Webb show that research productivity falls: more and more researchers are needed to sustain the same pace of progress. That strikes right at the heart of C = M × R. If more memory and more reasoning quadrupled knowledge, the empirical curve should go up, not down.

The verbal way out is easy: a low K or a low A absorbs the blow. But section 20 condemns explanations that are fitted after looking at the result. If K and A are the answer, they have to predict something before it is measured.

Section 15 already has the piece: R advances on a logarithmic scale, each improvement multiplies, and the steps arrive more and more often. Bloom says that each idea costs more effort. They do not contradict each other, if we separate two things: the pace at which the steps arrive and the cost of each step. The steps can arrive more often because the total effort and compute invested grow, not because each step is cheaper. In one line: the product M × R does not claim that knowledge grows without cost. It claims that it grows faster than the sum. The rising cost of each idea is the price of that multiple, not its refutation.

**A testable prediction.** Here it pays to be precise about K. Since K ranges from 0 to 1, a high and constant K cannot, literally, "compensate" a rising cost per idea. What can be compared is the trajectory of K over time. The prediction is this: in domains where K stays stable by design, such as verified formal mathematics or code with automated tests, the drop in research productivity should be smaller than in domains where K degrades, such as science with publication incentives or institutional knowledge. There the product M × R is filtered by a K that falls. If productivity falls less where K is stable, and falls more where K degrades, the formula gains a test that does not depend on fitting factors to measure.

One hard condition remains: comparing domains with the same growth rate of M and R. In practice this cannot be controlled. It is an uncontrollable variable, like those listed in section 17, and it has to be reported rather than taken as met.

**Romer and Jones.** Romer argues that knowledge has a scale effect: more prior knowledge makes the next researcher more productive. Jones argues diminishing returns. The formula does not take sides in the abstract. It says that the scale effect exists in M × R, but runs through K. When prior knowledge is consistent, the next researcher starts from a base that multiplies. When it is contradictory or fragmented, they start from a base that dilutes. Thus the two positions are unified under a measurable condition, instead of remaining rival theses.

## 3. The consistency factor K
**Definition:** K is the proportion of claims in M that do not contradict each other.

- **The foundation** is Aristotle's principle of non-contradiction: something cannot be and not be at the same time and in the same respect. A memory full of contradictions does not add knowledge, it dilutes it.
- **The possible refinement** comes from information theory. Instead of a simple proportion, K can be measured with entropy: the more uncertain or contradictory the stored information, the higher the entropy and the lower K.

**Prior work.** The logic of knowledge bases already has rigorous measures of inconsistency, for example those based on minimal inconsistent subsets and Shapley values.[^hunter] The K of this paper is a simple version of that idea. What did not show up in the search is its use as a multiplicative factor of knowledge.

## 4. The three components of K
1. **Contradiction detection:** finding the pairs of claims of the type P and not-P within M.
2. **Resolution:** deciding which of the two prevails, whether by evidence, by source or by verification.
3. **Coverage:** measuring what part of M has already passed through that filter. If you only checked a fraction of the memory, K only holds for that fraction.

## 5. The extended equation: C = M × R × K
K ranges from 0 to 1.

- With **K = 1**, memory is completely consistent and the formula goes back to C = M × R.
- With **K close to 0**, memory is full of contradictions and real knowledge approaches zero, however much memory and reasoning there is.

K works as a quality multiplier: it does not add knowledge, but it decides how much of M × R is really worth.

**The normalization of K and S.** K is already defined as a proportion between 0 and 1. This is not a secondary detail, it is structural. S, which enters in section 9, is too. In the operationalization of section 19, K = 1 − (claims with an open contradiction / claims in the sample), and coverage is reported separately. S, in that same section, is (claims that survive both attacks / claims attacked). In the cryptographic version of section 9, S is a weighted product of components between 0 and 1, so it also falls between 0 and 1. M and R, by contrast, have no natural ceiling.

Four effects follow from this:

1. **K and S act as multiplicative brakes.** If both are at 0.8, the product is reduced to 64%, even if M and R are enormous. Nonlinear growth can only come from M and R.
2. **The problem of the exponent A gets worse.** With K and S less than or equal to 1, and with M and R normalized in a bounded domain, the base B = M × R × K × S tends to fall between 0 and 1. In that range, B^A expands instead of compressing, as the technical note in section 13 shows.
3. **There is no compensation between factors.** An S with s₁ close to zero collapses the whole product.
4. **Measuring is easier, comparing is harder.** K and S are unitless proportions, easy to measure. But comparing different domains requires normalizing M and R as well, and the paper does not define how.

**Conclusion.** As long as K and S are proportions between 0 and 1, the only form that does not behave counterintuitively under the measurement protocols is C effective = A × (M × R × K × S). The B^A version remains as a description of the intent.

## 6. The connection with Sam Altman and cryptography
On Sunday, December 6, 2026, on the podcast *The a16z Show*, Sam Altman said:

- *"Currently, encryption is based on, like, the limits of human intelligence. So, like, we didn't prove these work, we just haven't figured out how to crack them."*
- *"I expect models that are very good at math to find serious flaws in current cryptographic systems."*

This came after OpenAI and Anthropic reported that their models had found weaknesses in part of the cryptography that protects the internet.

**How C = M × R applies to that scenario:**

- **More M:** the models have memory of all known attacks, flaws and cryptanalysis techniques.
- **More R:** they reason better and better in mathematics and can generate new attacks, not just repeat the old ones.
- **The result:** since M and R grow together and multiply, the capacity to find flaws accelerates nonlinearly. Thus, the half-life of a "secure" system gets shorter. An encryption scheme that used to hold for decades because nobody managed to break it can fall much sooner. Altman called it "a canary in the coal mine", a first warning of something broader: machines work at machine time and people at people time.

**Context and background of the AI cryptographic attack.** The use of machine learning against encryption predates these statements: Aron Gohr used neural networks to attack the Speck cipher in 2019,[^gohr] and the SALSA project attacked, as a proof of concept on small instances, the LWE problem on which part of post-quantum cryptography rests.[^salsa] The joint statement by OpenAI and Anthropic confirms that their models found weaknesses, though it clarifies that these are pre-existing flaws, that they do not affect NIST's post-quantum standards and that they are not an immediate threat.[^comunicado] Those post-quantum standards were published in August 2024.[^nist]

## 7. Prior work found
- **Arcus's R/K/G framework:** proposes that quality is approximately f(R) · g(K), with reasoning and knowledge multiplied, because "anything times almost-nothing is almost-nothing". [Source](https://arcusx.ai/library/rkg-derivation.html)
- **The preprint "Plasticity-Weighted Intelligence" (Zenodo):** I = K × P, intelligence equal to accumulated knowledge times plasticity. It has the same multiplicative structure, with other variables. [Source](https://doi.org/10.5281/zenodo.19665887)
- **The preprint "A Mathematical Model of Multiplicative Knowledge Growth" (Zenodo):** if the probability of having an insight grows with what you already know, knowledge grows in an accelerated exponential way. [Source](https://doi.org/10.5281/zenodo.16949869)
- **Raymond Cattell (1943, and his 1987 book):** according to his investment theory, fluid intelligence, which is reasoning, is invested to form crystallized intelligence, which is knowledge. Cattell left open the question of whether the effects add up or multiply, and the empirical evidence is still divided.

There are two close relatives in the literature. One is the idea production functions in economics, such as those of Romer, Jones or Bloom and collaborators, which model the generation of knowledge from accumulated inputs. The other is the series reliability models, where the total probability of a system is the product of the reliability of each link. The difference lies in scope: none of them integrates consistency (K), adversarial soundness (S) and applicability anchored in human purpose (A) in a single framework designed for the problem of verification in the age of AI.

## 8. Conclusion on the prior work
In the search we ran, no prior work appeared that formulates exactly C = M × R, with memory and reasoning as factors and the nonlinear acceleration of knowledge as a direct consequence of the product. Neighboring ideas exist: the multiplicative structure in R/K/G and in I = K × P, the acceleration in the multiplicative growth model and the underlying question in Cattell. But none puts the three things together like this. The extension with K, which models consistency as a factor between 0 and 1 anchored in non-contradiction, did not appear formulated in those terms either. Note that this was a quick web search, not an exhaustive review of the literature.

## 9. The factor S: cryptographic soundness

S measures how sound a cryptographic system is against an attack capacity that grows like M × R. It ranges from 0 to 1 and is built from six components, each with its own score between 0 and 1 and a weight.

**The six components and their weights**

| # | Component | What it measures | Weight | Proposed weight |
|---|---|---|---|---|
| s₁ | Mathematical foundation | Whether security reduces to a hard mathematical problem or only rests on nobody having found an attack | High | 0.22 |
| s₂ | Analysis maturity | The years and volume of public cryptanalysis without flaws | Medium-high | 0.18 |
| s₃ | Attacker diversity | How many different teams and paradigms tried to break it: classical, quantum and AI cryptography | Medium | 0.13 |
| s₄ | Transparency | Whether the algorithm is public and audited, or proprietary | Medium | 0.13 |
| s₅ | Dependence on secrets | Whether security rests on long, well-managed keys or on the obscurity of the design | Low-medium | 0.12 |
| s₆ | Resistance to new paradigms | Whether it was explicitly evaluated against quantum computing and against AI models | High | 0.22 |

The numerical weights are an initial proposal that translates the categories high, medium and low, and they add up to 1. They can be recalibrated. These weights are an initial calibration based on structural judgment, not an empirical estimate, and they must be adjusted once real measurements exist in each domain.

**Why do s₁ and s₆ weigh more?** Mathematical foundation is what separates something proven from something that has not yet been broken. That is exactly what Altman pointed out: *"we didn't prove these work, we just haven't figured out how to crack them"*. Resistance to new paradigms weighs high because of the current context, in which AI models have already found real weaknesses in the cryptography that protects the internet.

**S versus standard cryptographic metrics.** The factor S is our own construct. Standard cryptographic metrics are more formal and more comparable: the security level in bits, the reduction to a hard problem (in the random oracle model, in the standard model or in its quantum version), NIST's post-quantum categories, the maturity of public cryptanalysis, transparency and auditing, cryptographic agility, and resistance to implementation attacks and side channels. But they do not cover s₃, attacker diversity, or s₆, resistance to new paradigms, including AI. The weighted product of S is also more sensitive to a weak link than the "level in bits". In exchange, S loses precision and comparability: its weights are a proposal and are not calibrated against historical breaks or against NIST's categories. S complements standard metrics, it does not replace them. Calibrating the weights remains future work.

**How to compute S: two options**

1. **Weighted average:** S = w₁·s₁ + w₂·s₂ + … + w₆·s₆. It is simple and intuitive, but a component at zero does not sink the total. A system with a broken mathematical base could still score, for example, 0.7.

2. **Weighted product (geometric mean):** S = s₁^w₁ × s₂^w₂ × … × s₆^w₆. Here, if any component falls to zero, S becomes zero.

**We propose the weighted product**, for the same reason that C = M × R is a product and not a sum: a broken link is not compensated by the others. If a proof appears that a quantum computer solves the underlying mathematical problem, as happens with RSA and Shor's algorithm, s₁ falls to zero and S collapses, however many years of analysis, transparency or long keys the system has.

**How it connects with the rest of the formula**

- C = M × R measures the capacity to generate knowledge, which includes knowledge for attacking.
- K filters how much of that is consistent.
- S measures how much a system resists that capacity.

When M × R grows nonlinearly, s₂ (maturity) loses value faster, because five years without flaws against human attackers are not equivalent to five years against models that reason at machine time. And s₆ becomes decisive. That is the formal way of saying that the half-life of secure systems gets shorter.

## 10. The assumption of human accessibility

**The assumption.** The formula takes for granted something that until now was not written down: the knowledge it produces has to be within reach of a human being. Someone has to be able to read it, validate it and verify it. As long as this holds, the formula works as we have been stating it.

**What happens when it does not hold.** Imagine a scenario in which M contains outputs that no human can read, validate or verify. For example, mathematical proofs of millions of steps, the internal representations of a model, or results that only another machine can check.

- **R shuts down.** Human reasoning cannot operate on a memory it cannot access. Without being able to read or combine those outputs, effective R tends to zero.
- **K stops being measurable.** If nobody can check the internal coherence of M, the P and not-P pairs cannot be detected, it cannot be decided which one prevails, and coverage cannot be measured. The consistency factor is left undefined, and in practice it cannot be treated as close to 1.
- **The product collapses.** Since C = M × R × K × S is a product, it is enough for R to fall to zero for C to fall to zero, even if M is enormous. An infinite library written in a language nobody can read is not knowledge for us.

**Why no new index is needed.** One might think of adding an accessibility factor on the side of C, something like C × A. It is not needed. Human inaccessibility already shows up in the drop of R and in K becoming unmeasurable. Adding a separate index would count the same effect twice.

**Conclusion.** Human accessibility is an assumption of the model, not a new variable. The formula measures knowledge as something a human can reason about and verify. When that assumption stops holding, the equation does not need to be corrected: the product structure itself makes C plummet.

This connects with the cryptography section. Machines work at machine time and people at people time. If the production of M accelerates faster than humans can verify it, the real C left to us grows much less than M.

## 11. The volume limit

**The setup.** Even with full access to M, the knowledge produced can be so much that it becomes impossible for a human being to weigh it. The problem is not that they cannot read it, but that their capacity for judgment does not grow at the same pace as M. One person, or even an entire community, has a limit on what they can evaluate, compare and rank in a given time.

**The difference with section ten**

| | Section 10: accessibility | Section 11: volume |
|---|---|---|
| Is there access to M? | No | Yes |
| Why does R fail? | It has nothing to operate on, because M is illegible or cannot be verified | It has access, but the amount exceeds what it can evaluate |
| Image | A library written in a language nobody understands | A library in your language, but with more books than you could read in a thousand lifetimes |
| Effect on R | Effective R tends to zero | Effective R hits a ceiling |

**How the ceiling works.** Let J be the capacity of human judgment, that is, how much can be evaluated and ranked in a period. While M is small relative to J, R operates normally. When M exceeds J, reasoning no longer reaches everything: each new unit of memory gets less attention and less judgment. A simple way to write it is:

**R effective = min(R, J / M)**

Thus, M × effective R never exceeds J. However much M grows, the knowledge a human can really weigh is bounded by their capacity for judgment. The nonlinear acceleration of section one flattens against that ceiling.

**Consequence for K.** If not all of M can be weighed, its full consistency cannot be checked either. The coverage of K, which is the part of M that passed the filter, falls as M grows faster than J.

**Conclusion.** The volume limit does not need a new index on the side of C either. It is not one more variable, but a ceiling on R. Section ten describes an R that shuts down because there is no access, and this one an R that saturates because there is too much. In both cases the formula C = M × R × K × S already captures the effect, because if R does not keep up with M, the product stops growing.

## 12. Closing: trust in knowledge that humans cannot verify

**The problem.** Sections ten and eleven show two ways in which M can leave the human being behind: because there is no access, or because the volume overwhelms them. What lies ahead in practice is an uncomfortable scenario. There will be proofs, results and claims made by artificial intelligence whose content no human can follow, and yet we will have to assume they are right. The question stops being whether it is true and becomes on what grounds we accept it.

It is not entirely new. In 1976, the four color theorem was proved with the help of a computer, with thousands of cases that nobody checked by hand, and the mathematical community took years to accept it. The difference is that now it will happen at scale and all the time.

**The resolution, in three layers**

**1. Reproducibility.** A result is not accepted because a system said it, but because another independent system, with a different architecture, arrives at the same thing. If two models trained differently agree, the probability that both are wrong in the same way drops a lot. It is the old rule of science, that an experiment counts when another lab replicates it, applied to machines.

**2. Partial verification.** The human does not check everything, because they cannot, but checks where an error would show most: the edge cases, the extremes and the boundary situations. If the result holds up there, it gains credibility in the rest. It is like quality control in a factory: not every box is opened, the most demanding samples are tested.

**3. Migration of trust.** This is the underlying change. We move from "I understood the proof" to "I understood the process that generated it". The conclusion is no longer verified; what is verified is that the verifier is reliable.

**The compiler analogy.** Nobody reads a program's binary, those millions of ones and zeros that the computer executes. The programmer reads the source code and trusts the compiler that translates it. That trust is not blind: the compiler has been tested, audited and used millions of times, and in some cases it is even formally verified. Proof assistants like Lean or Coq do the same with mathematics: the proof can be huge, but one only has to trust a small verification kernel that can be reviewed.

The same will happen with AI. The human will not read the proof, which would be the binary. They will understand and audit the method that produces it and the verifier that checks it, which would be the source code and the compiler.

**Connection with the formula**

- In section ten, R shuts down because there is no access to M.
- In section eleven, R hits the ceiling of human judgment.
- The migration of trust is the only way for R to keep operating when M exceeds the human scale. R no longer reasons about each content of M, but about the processes that generate and verify it, and that does fit the human scale.

The same holds for K: consistency is guaranteed by reliable verifiers, not by a line-by-line human review. And for S: the soundness of a system comes to depend largely on the soundness of whoever evaluated it.

**Final conclusion.** Without this migration of trust, C = M × R × K × S loses its real anchor: M can grow without limit, but human knowledge does not keep up with it. With it, the nonlinear acceleration of section one can continue, as long as the trust link is well built. The knowledge of the future will not rest on our understanding each result, but on our knowing which processes to trust and why.

**Prior work.** The problem of a proof that no human can take in was already discussed in depth with the four color theorem.[^tymoczko] The formalization of the proof of the Kepler conjecture, the Flyspeck project, was done with the HOL Light and Isabelle assistants.[^flyspeck] Paul Humphreys called "epistemic opacity" the situation in which a computational process cannot be reviewed by a human.[^humphreys] On the compiler analogy, Ken Thompson showed that trusting the compiler is precisely the problem, because a compiler can hide a backdoor that does not appear in any source code.[^thompson] There are two answers: compile with a second independent compiler and compare, which is the same logic of reproducibility with another architecture,[^wheeler] or use a formally verified compiler, such as CompCert.[^compcert] In AI, the line of scalable oversight, with proposals such as debate between models and iterated amplification, attacks the same problem with a human judge in the loop.[^debate]

## 13. Applicability as factor A

**The idea.** So far, the formula measures how much knowledge is produced, how consistent it is and how sound it is. It is missing a question: is that knowledge good for anything in the world? Applicability is not one more ingredient of knowledge, but the bridge between what is known and what can be done. That is why it enters as a factor that multiplies the whole product:

**C = A × (M × R × K × S),   0 ≤ A ≤ 1**

**How it works**

- **With A = 1** the equation stays the same. All knowledge lands, and C = M × R × K × S.
- **With a low A** the whole result shrinks in the same proportion, even if M, R, K and S are perfect. Applicability does not correct one particular factor: it modulates the whole product.
- **Why a factor, and what remains of the exponent reading.** As a factor, A can be measured with the protocol of section 19 and does not depend on the scale in which M and R are measured. There was an alternative reading with an exponent, C = (M × R × K × S)^A. In logarithms, log C = A × log(M × R × K × S), so A decides how many orders of magnitude of the knowledge produced actually reach the world. That reading remains as a conceptual description.

**The example of the flawless proof.** Imagine a perfect mathematical proof: it is complete in memory (M), it has no contradiction (K = 1) and it is unassailable (high S). But it does not connect with any real problem, whether in physics, engineering or another branch of mathematics. M, K and S are intact, but A is close to zero. The product can be enormous and yet the final result is crushed. It is knowledge that exists, but has not landed yet.

There is an interesting nuance: A is not fixed over time. Number theory seemed the most useless branch of mathematics until, in the 1970s, it became the basis of public-key cryptography, the same one we are discussing today with Altman. Its A went from almost zero to almost one without a single line of the proof changing. Applicability depends on what the world can do with knowledge, not only on the knowledge.

**Technical note to polish the formula.** The formula of the paper is C = A × (M × R × K × S), with A as a factor. Before adopting it, there was a proposal to treat applicability as an exponent. That reading had a correct intuition: A is not one more factor of the same kind as M, R, K or S. It does not add or multiply in the same way. It decides how much of the scale of the knowledge produced actually reaches the world. The reading in logarithms is explained above, in "Why a factor, and what remains of the exponent reading". The problem was that the exponent form only behaves as we want under strict scale conditions that the paper had not fixed.

**Where it works and where it reverses.** The effect of an exponent A between 0 and 1 depends on the value of the base B = M × R × K × S.

- If **B > 1**, an A less than 1 compresses.
- If **0 < B < 1**, the same A less than 1 expands: raising 0.5 to the power 0.1 gives about 0.93.
- If **A = 0**, any positive base raised to zero gives 1, not 0. The flawless proof without application is left at a floor of one unit, not at zero.

**Three ways to solve it, in order of preference.**

1. **Use A as a factor.** C = A × (M × R × K × S). It is easy to interpret, it does not behave counterintuitively under the measurement protocols, and the protocol of section 19 can use it. It is the formula the paper adopts.
2. **Hybrid.** A × B as the formula for computing, and the B^A form only as a conceptual description.
3. **Fix the scale first.** Define B in units where the full knowledge of a domain is a large number. On that scale the exponent form works, and A = 0 is reinterpreted as "exists but does not propagate". It remains as an alternative for the conceptual reading, not as the form of the formula.

**Recommendation.** The formula is C = A × (M × R × K × S), both for the conceptual framework and for any concrete measurement (sections 17 and 19). The reading in logarithms and the B^A form remain only as a conceptual description, useful for the thesis of section 21. The scale of M and R has to be fixed before running the experiment, to avoid the post hoc fitting to the data that section 20 condemns.

**Conclusion.** A does not compete with the other variables; it modulates the whole result. It measures how much of the knowledge produced turns into the capacity to do. Knowledge that is enormous, consistent and sound, but without applicability, is left compressed. And since A can change over time, the same knowledge can go from not landing to changing the world.

## 14. Risk assessment of C = A × (M × R × K × S)

**Warning about the numbers.** The ranges in this section are our own tentative estimates, meant to give the discussion an order of magnitude. They are not measurements and do not come from a source. Only the anchors that are cited (Altman, the OpenAI and Anthropic statement, the Herfindahl index thresholds) are real data. Each range could be refined with data.

### Summary

| # | Risk | Variable it hits | Tentative metric | Indicative range |
|---|---|---|---|---|
| 1 | Cryptographic collapse | S | P(S < 0.5) in 5 to 10 years | 20% to 50% |
| 2 | False confidence | K and the trust of section 12 | Declared certainty minus real verifiable certainty | 10 to 40 percentage points |
| 3 | Concentration | M and R | Herfindahl index (HHI) of model and data providers | 2,500 to 4,000 |
| 4 | Self-fulfilling prophecy | The ceiling of R (section 11) | Ratio of production to verification | Greater than 10, rising |

### 1. Cryptographic collapse
- **Mechanism.** S does not erode little by little: it can fall all at once. Since it is computed as a weighted product (section 9), it is enough for s₁ (the mathematical base) or s₆ (resistance to new paradigms) to approach zero for S to collapse. The anchor is real: OpenAI and Anthropic reported that models not yet released found weaknesses in part of the internet's cryptography, and Altman said he expects models that are good at math to find "serious flaws in current cryptographic systems". Even so, he clarified that he is not aware of an immediate crisis.
- **Tentative metric.** The probability that an advance in AI or quantum computing brings the S of systems in use below 0.5 within 5 to 10 years.
- **Indicative range.** Between 20% and 50% for classical systems that have not migrated, such as RSA or elliptic curves. It is much lower for those that have already migrated to post-quantum cryptography.
- **Mitigation.** Migrate now to post-quantum cryptography, as companies and the NSA have called for. Design with cryptographic agility, to be able to change algorithms without rebuilding systems. And test new algorithms against AI models before deploying them, so that s₆ is measured explicitly.

### 2. False confidence
- **Mechanism.** A system declares "verified" something nobody could check. The migration of trust (section 12) works only if the verifier is reliable. If it is not, K looks high but is fictitious, and C is inflated without support.
- **Tentative metric.** The gap between the certainty the system declares and the real certainty a human can measure on a sample, expressed as a percentage difference. For example, if the system says 99% and in partial verification (edge cases) it is right 80% of the time, the gap is 19 points.
- **Indicative range.** Between 10 and 40 percentage points on tasks outside the usual distribution, and much less on routine tasks.
- **Mitigation.** Calibrate systems so that declared certainty matches measured certainty. Use reproducibility with different architectures (section 12). Audit samples on edge cases and publish the measured gap as one more metric.

### 3. Concentration
- **Mechanism.** Whoever controls M (the data) and R (the models) defines what counts as knowledge. If a few actors concentrate both, they also concentrate K (what is consistent) and the trust of section 12 (which verifier counts).
- **Tentative metric.** The Herfindahl-Hirschman index (HHI): the sum of the squares of the market shares of model and data providers, which ranges from 0 to 10,000. As a real reference, the 2023 U.S. merger guidelines consider a market with an HHI above 1,800 highly concentrated.
- **Indicative range.** Between 2,500 and 4,000 for frontier models on a global scale. It is our assumption, not a measurement: it is equivalent to a market dominated by three or four companies.
- **Mitigation.** Open models and independent verifiers. Mandatory diversity of providers in critical verifications. And high-quality public data that does not depend on a single actor.

### 4. Self-fulfilling prophecy
- **Mechanism.** If everyone uses the formula to bet on infinite acceleration, they invest in M and R (compute and data) and not in verification. Thus they hit the ceiling of section 11 and the access problem of section 10: M grows, effective R saturates and real C does not keep up. The bet on acceleration ends up breaking acceleration.
- **Tentative metric.** The ratio between the rate of knowledge production and the rate of human or reliable verification, that is, how many units are produced for each unit verified.
- **Indicative range.** A ratio close to 1 is healthy. Above 10, most of what is produced is left unverified. Our tentative estimate is that today it is already above 10 in several areas and that it is rising.
- **Mitigation.** Invest in verification at the same pace as in production: formal verifiers, independent auditors and human training. Set deployment caps when the ratio exceeds a threshold. And measure effective C, not raw M.

### Conclusion on the risks
The four risks attack the same weakness: the formula works only if its factors are really measured. Cryptographic collapse breaks S, false confidence inflates K, concentration captures M and R, and the self-fulfilling prophecy saturates R. Since the equation is a product, any one of them is enough for real knowledge to plummet, even if the other variables seem intact.

## 15. Algorithmic diversification and the logarithmic scale of knowledge

### 1. Algorithmic diversification: R is not a single mechanism
So far we have treated R as if it were a single capacity. In practice, R is a set of algorithms with different logics that attack the same problem: exhaustive search, statistical inference, formal deduction, reinforcement learning, language models, simulation. Each one fails in different places.

That diversity is a source of robustness. If one approach gets stuck or goes wrong, another with a different logic can arrive by another path or detect the error. It is the same thing that happens with component s₃ of factor S (section 9), attacker diversity: a cryptographic system is more trustworthy the more different paradigms have tried to break it, and a reasoning process is more trustworthy the more different algorithms reach the same result. It also connects with the reproducibility of section 12: two different architectures that agree are worth more than one repeated twice.

### 2. Logarithmic scale: each improvement multiplies, not adds
An algorithm improvement does not add a fixed amount to R; it multiplies it. An algorithm ten times more efficient does not add ten units of capacity: it multiplies by ten what can be done with the same resources.

That is why the natural scale for looking at the progress of R is the logarithmic one. On that scale, each multiplicative improvement looks like a step of the same height. What changes is the time between steps: each leap provides tools for the next one, so the steps arrive more and more often. They are perceived as steps that shrink in time. It is the idea of section 2: each new layer of technology compresses the time until the next leap.

**A precision of language.** What is logarithmic is the scale with which it is convenient to measure progress, not the growth itself. Growth that, on a logarithmic scale, advances in regular steps, and more and more often, is, on a normal scale, a nonlinear acceleration, even faster than exponential. The two ways of saying it describe the same phenomenon.

### 3. Connection with the formula
- **Algorithmic diversification pushes the ceiling of R.** More different logics make it possible to solve more types of problems and to verify results better. That raises the limit of what R can do and softens the judgment ceiling of section 11, because part of the judgment can be delegated to algorithms that check each other.
- **The logarithmic scale decides how often that ceiling is hit.** If improvements arrive more and more often, R reaches its ceiling sooner and more frequently, and the pressure on human verification (risk 4 of section 14) grows at the same pace.
- **Neither of the two is a new variable.** Both describe how R is built and how it evolves. They reinforce the multiplicative effect of C = A × (M × R × K × S): an improvement in R is multiplied by everything else, and if they arrive often, the acceleration of the whole compounds.

**Conclusion.** R is a portfolio of algorithms, not a single piece. Its diversity gives it robustness and its progress is measured in multiples. That explains why knowledge accelerates and also why, without verification keeping up, that acceleration hits the human limits of sections 10 and 11 sooner.

**Prior work.** The scaling laws of language models already describe progress on a logarithmic scale: loss falls as a power law of parameters, data and compute.[^kaplan] The Chinchilla work writes it as a sum of terms, one for parameters and one for data, and not as a pure product.[^chinchilla] That difference is a tension that the form C = M × R has to resolve. On diminishing returns in the production of ideas, see Bloom et al.[^bloom]

## 16. Competition among artificial intelligences as the engine of the logarithmic scale

Section fifteen showed that the progress of R is measured in multiples and that the steps arrive more and more often. What remains to be explained is what drives that pace. There are two ways to look at the ecosystem of artificial intelligences, and both are true at once.

### 1. First reading: AI as a whole
The different AIs are trained largely on the same data, such as the internet, books, code and papers, and share the same underlying paradigms: neural networks, similar architectures and training techniques that are copied and published. Seen this way, M and R are at bottom one single thing with many mouths. Each model is a different window onto the same collective memory and onto a reasoning of a common family.

**Consequence.** This reading relativizes the algorithmic diversification of section fifteen. If all AIs share a base, their errors may also be shared. Two models that agree are not always two independent verifications: they may be the same bias repeated. This hits directly at the reproducibility of section 12 and at the concentration risk of section 14.

### 2. Second reading: AIs as competitors
At the same time, AIs compete. Each lab wants to surpass the previous one, and what one discovers becomes the floor for the next: a new result, a more efficient technique or a record on a benchmark forces the others to go further. Nobody can stand still, because the standard rises with each release.

**This push is the engine of the logarithmic scale.** Each improvement by a competitor multiplies the available capacity and sets a new starting point for everyone. Because competitors push each other, the time between steps shortens: it is the compression of time of section fifteen, explained by its cause.

### 3. How the two readings coexist
- **As a whole, the ecosystem defines the level.** The common base of data and paradigms sets how much M and how much R are available in total.
- **As competition, the ecosystem defines the speed.** Rivalry decides how often that level rises.
- **The tension between the two is useful.** The more AIs share, the faster each advance spreads. The more they compete, the faster the next one is produced. But too common a base reduces real diversity, and too accelerated a competition pushes the ratio between production and verification (risk 4 of section 14).

### Conclusion
Competition among artificial intelligences does not add a new variable to C = A × (M × R × K × S). It is not another factor, but what gives R its pace: it determines how often a step is climbed on the logarithmic scale. The shared base says how much R there is, and competition says how fast it grows. Together they explain why knowledge accelerates and why, without verification that keeps up with that pace, acceleration again hits the human limits of sections 10 and 11.

## 17. The self-referential status of the formula

### The setup
C = A × (M × R × K × S) is knowledge about knowledge. If the formula describes how any knowledge is produced, it also has to describe how it was produced itself. It should be able to apply to itself.

### The formula applied to the formula

| Factor | What it means applied to this paper | Honest assessment today |
|---|---|---|
| **M**: memory | Prior frameworks about knowledge: Aristotle and non-contradiction, information theory, Cattell, the R/K/G framework, the multiplicative preprints (section 7) and what Altman said | Reasonable. It rests on real prior work, though the search was quick and not exhaustive |
| **R**: reasoning | The work of combining those pieces into a new structure: the product, the factors K and S, the assumptions and the limits | High. It is the most original part of the paper |
| **K**: consistency | Whether it is coherent with what is already known in epistemology and information theory | Good. The tension of the exponent A (technical note of section 13) was resolved by adopting A as a factor |
| **S**: soundness | Whether it withstands critical attack: peer review, counterexamples, attempts at refutation | Low for now. No outsider has attacked it yet, and by section 9, without attacker diversity, S cannot be high |
| **A**: applicability | Whether it lands in something usable: measuring risks, guiding investment in verification, evaluating cryptographic systems | Promising but not proven. Section 14 proposes metrics that still have to be measured |

Applied to itself, the formula gives a concrete diagnosis: M and R are fine, K is acceptable, S is the weak link and A is pending. Since the equation is a product, that low S limits the whole result. The next step for the paper to be worth more is not adding sections, but subjecting it to external criticism.

### The loop
By applying to itself, the formula stops being a tool that describes the phenomenon from outside and becomes part of the phenomenon. It is one more case of knowledge produced by memory and reasoning, filtered by consistency, put to the test by soundness and modulated by applicability.

That loop has a limit, and the paper itself anticipates it. A system cannot fully certify itself: the formula can say what it lacks, but it cannot give itself S or A on its own. It needs external verifiers and real applications, which is exactly what section 12 raises about the migration of trust. Self-reference does not replace verification; it demands it.

### Conclusion: the system closes
This section ties the whole paper together:

- Sections 1 to 5 build the formula.
- Sections 6 and 9 test it against cryptography.
- Sections 10 to 12 mark its human limits and how to get past them.
- Sections 13 to 16 modulate it with applicability, risks, diversity and pace.
- Section 17 applies it to itself.

The formula ends up being a case of itself. It explains knowledge and, at the same time, explains itself as knowledge: incomplete, improvable and subject to the same rules it describes. That coherence is what closes the system. And it leaves it open at the only point where it has to be: verification from outside.

### How to subject the formula to external criticism
The previous diagnosis left S as the weak link. To raise it, writing more is not enough: the formula has to be attacked from outside. We propose three concrete routes.

#### Route 1: deliberate search for refutations
**What to do.** Deliberately look for historical cases where there were improvements in memory or reasoning and, nevertheless, the acceleration of knowledge did not happen. Then see whether the formula explains the failure with K, S or A, or whether it is exposed.

**Candidate cases to test against**

- **The Needham question.** China had printing, paper and a huge literate bureaucracy, that is, a lot of M, and yet the modern scientific revolution happened in Europe. Does the formula explain it with a low A or with institutions that held back verification? Or does it fail?
- **Lysenkoism in the Soviet Union.** There were trained scientists and resources, but biology was subordinated to an official doctrine that contradicted genetics. It is an ideal test case for K and for concentration (risk 3 of section 14): does a K imposed from power make C collapse, as the formula predicts?
- **The productivity paradox.** In 1987 Robert Solow wrote that "you can see the computer age everywhere but in the productivity statistics". There was more memory and more computing, but the visible improvement did not arrive right away. Is it a case of low and delayed A, or does it contradict the multiplicative effect?
- **"Are Ideas Getting Harder to Find?"** The paper by Bloom, Jones, Van Reenen and Webb (2020) finds that research productivity falls: more and more researchers are needed to sustain the same pace of progress. It is the strongest counterexample, because more M and more R would not be quadrupling C.

**Criterion.** If the formula explains these cases only after fitting the factors to measure, that is not a confirmation but a sign that it is unfalsifiable. The explanations have to be anticipatable before looking at the result.

#### Route 2: simulated external attack
**What to do.** Subject the formula to critics from rival traditions, real or simulated rigorously, and see whether S holds up.

- **Strict empiricism.** An empiricist would say that M, R, K and A are not directly observable: they are theoretical constructs without a unit of measurement. If they cannot be measured, the formula is a metaphor in the shape of an equation. **The possible defense** is to propose operational measures for each factor, such as databases for M, benchmark performance for R or the rate of detected contradictions for K. If they do not appear, the attack wins.
- **Reductionism.** A reductionist would say that memory and reasoning are not two things: in a neural network, what is remembered and how it reasons are in the same parameters. If M and R collapse into a single variable, the product M × R becomes a square and the argument of acceleration from multiplying two independent factors loses force. **The possible defense** is to show cases where M and R vary separately, such as more data with the same model or a better model with the same data, with distinguishable effects.
- **Other fronts to add.** The critique from the sociology of science (knowledge is defined by the community, not by an equation) and that from information theory (C should be measured in bits, not in arbitrary units).

**Criterion.** S rises if the formula withstands attacks from different traditions, which is component s₃ of section 9 applied to the paper itself.

#### Route 3: empirical measurement

**What to do.** Fix in advance which observation would confirm or refute the formula, and in which domain.

**Why the original experiment does not work.** The first version of this section proposed doubling M without touching R and vice versa. In practice that is impossible for two reasons. The first is that doubling M is not adding more of the same: the new documents have a different distribution of topics, quality and period, so the quantity changes and so does the composition. The second is that, in an AI model, M and R are not separate: what the model learned in its training is memory and at the same time shaped its way of reasoning. Moreover, the criterion that had been proposed had an arithmetic error. If C = M × R, the signature of the product is not that the joint effect comes out "around 4", but that the joint effect equals the product of the separate effects. And an additive effect does not predict 3: with C = M + R and even contributions, doubling one alone gives 1.5 and doubling both gives 2.

**The quasi-experimental design.** Instead of doubling, M and R are varied in a controlled way within a bounded domain, and each combination is compared against a baseline.

1. **The domain.** A closed repository of about 500 papers on a single topic, with a cutoff date. On that topic, a fixed set of 100 open questions is built, written by specialists before running anything.
2. **How M is varied.** Instead of enlarging the repository, it is shrunk: the low level is a random 50% subsample, stratified by year and by subtopic, and the high level is the full repository. Shrinking with stratification changes the quantity without changing the composition as much, which adding new papers does not guarantee.
3. **How R is varied.** Two models of the same family, one smaller and one larger, or the same model with a low and a high reasoning budget. What matters is that the level of R is fixed without looking at the repository.
4. **The four cells.** Low M with low R (the baseline), high M with low R, low M with high R, and high M with high R. Each cell is run at least five times to measure variability.
5. **How C is measured.** The number of answers to the question set that a panel of specialists, without knowing which cell they come from, rates as correct and grounded in the repository. It is a "before and after" measure: each cell is compared with the baseline.

**What would confirm and what would refute the product form.** A regression in logarithms with an interaction term is estimated: log C = a + α·log M + β·log R + γ·(log M × log R).

- **It supports it** if α and β come out positive and γ is not distinguishable from zero. Put simply: if the joint increase is, within a margin fixed in advance (for example ±15%), equal to the product of the separate increases.
- **It refutes it** if γ comes out clearly different from zero, because there is an interaction that the product form does not have, or if α or β is not distinguishable from zero, because one of the two factors does not contribute.
- **It does not refine it** if a result forces parameters to be added after looking at the data. That, as route 1 warns, would be fitting the formula to measure.

**What cannot be controlled, and has to be said.**

- **Training contamination.** The model has probably already seen many of those papers. Part of its M is inside the model and cannot be switched off. It is mitigated by choosing papers after the training cutoff date, but it is not eliminated.
- **The entanglement between M and R.** A larger model does not only reason better: it also remembers more. Varying R moves M a little.
- **The evaluation panel.** The specialists are not a neutral instrument. Their agreement with each other has to be reported (for example, with Cohen's kappa) and the result not accepted if it is low.
- **The ceiling of the question set.** If the high cells answer almost everything correctly, C saturates and the interaction stays hidden.
- **Generalization.** A result on one topic does not hold for knowledge in general. It needs to be repeated in a second domain, for example a code corpus.

**Key condition.** The domain, the question set, the levels of M and R, the tolerance margin and the refutation criterion are registered before measuring. Otherwise, any result can be accommodated.

### Conclusion of section 17
Until these three routes are carried out, the S of the formula itself remains low. The self-referential loop, the formula applied to itself, is for now a hypothesis and not a closure: it shows that the system is coherent with its own rules, but internal coherence is K, not S. For the loop to really close, the formula has to go through the same thing it demands of any knowledge: looking for refutations, withstanding external attacks and getting right a measurement that could have disproved it. If it succeeds, the paper gains soundness. If not, the result is also knowledge.

## 18. AI as a black box: from the black box to the gray box

### The problem
With an artificial intelligence we see what goes in and what comes out. M goes in, the memory it was trained on and the information we give it. C comes out, the result. The middle, the process by which R combined that memory and reached the conclusion, stays in the dark: billions of parameters that nobody can read the way a reasoning process is read. It is the black box.

This is not a technical detail. The formula C = A × (M × R × K × S) assumes that we can say something about each factor. But if R is invisible, what are we really measuring?

### 1. K and S measure from outside, they do not guarantee the mechanism
K and S, as we defined them, are external measurements:

- **K** checks whether the outputs contradict each other: it looks for P and not-P pairs in what the system produces.
- **S** checks whether the outputs resist attack: whether they withstand refutations, counterexamples and stress tests.

Neither of them looks inside. A system can give consistent and sound outputs for the wrong reasons: because it memorized answers, because of a statistical shortcut that works on the tested cases and fails on the untested ones, or because of a shared bias that goes unnoticed because the contradiction that would expose it never appears. A high K says that we did not find contradictions, not that there are none. A high S says that it withstood the attacks we made, not that it withstands all of them.

It is the same thing Altman pointed out about cryptography: "we didn't prove these work, we just haven't figured out how to crack them". With the black box, K and S have that same status: they are the absence of detected flaws, not a guarantee of the mechanism.

### 2. The proposal: a provenance chain
If we cannot open the box, we can require it to leave a trail. Each output should be auditable with a provenance chain that answers three questions:

1. **Which pieces of M did it come from?** Which sources, documents, data or previous results were used. It is the traceability of memory, like a bibliographic citation but mandatory and verifiable.
2. **Which steps of R did it use?** Which inferences, calculations, comparisons or tools it applied, and in what order. It is the traceability of reasoning.
3. **Which conflicts did K resolve?** Which contradictory claims it found along the way and why it chose one over another. It is the traceability of consistency, the P and not-P pairs of section 4 made explicit.

With that chain, an output stops being a result without a history and becomes a result with a case file.

**A necessary warning.** The provenance chain a system gives can also be a reconstruction made after the fact: a tidy explanation that does not reflect what really happened inside. That is why the chain is not accepted on faith either. It has to be checked: if I cite a piece of M, that piece has to exist and say what it says. If I declare a step of R, redoing it has to give the same thing. If I remove a source from the chain, the conclusion should change. A chain that cannot be checked against the facts is decoration, not provenance.

### 3. From the black box to the gray box
Auditing does not open the box, but it changes its color:

| | Black box | Gray box | White box |
|---|---|---|---|
| What is seen | Inputs and outputs | Inputs, outputs and a verifiable provenance chain | The whole internal mechanism |
| How it is trusted | By accumulated results | By results plus an auditable trail | By complete understanding |
| Is it achievable today? | It is the starting point | Yes, with traceability and auditing | Not at scale; interpretability attempts it in parts |

The gray box is the realistic goal. It does not aim to understand every parameter, which would run into the limits of sections 10 and 11, but to reconstruct the path enough to audit it. It is the same logic as section 12 and the compiler analogy: we do not read the binary, but we do demand to be able to trace which source code it came from.

In terms of the formula, the gray box raises the quality of the measurement of K and S. K is no longer measured only by the absence of contradictions in the outputs, but also by the resolved conflicts that were recorded. S no longer depends only on the attacks the result withstood, but also on its chain standing up to review. And R stops being an act of faith: it still cannot be seen inside, but it leaves traces that can be followed.

### 4. Connection with section 17: verifying without opening the model
Section 17 concluded that the formula needs external criticism for its S to stop being low. Traceability is a concrete way of doing this without opening the model:

- **For the search for refutations (route 1):** with provenance chains, when an output fails it is possible to trace which factor it failed in. A wrong M, a defective step of R or a conflict badly resolved by K. Thus, each error becomes a test of the formula and not just an error.
- **For the external attack (route 2):** it partly answers the empiricist critique. The factors stop being invisible constructs and come to have observable traces: cited sources, declared steps and recorded conflicts.
- **For empirical measurement (route 3):** provenance makes it possible to separate, in each answer, what came from the repository and what came from the model's reasoning. That helps detect the entanglement between M and R that the quasi-experimental design recognizes as uncontrollable.

### Conclusion
The black box does not invalidate the formula, but it sets a clear limit: as long as we only see inputs and outputs, K and S are measurements from outside, useful but not guarantees. The provenance chain does not open the box, but it turns it gray: it leaves enough of a trail to audit where each conclusion came from, which steps produced it and which conflicts were resolved along the way. That passage to the gray box is, at once, the way to trust AI without fully understanding it and the way to subject the formula itself to the external verification that section 17 left pending.

**Prior work.** The provenance chain has already-published standards. The W3C standardized in 2013 a model for recording data provenance (PROV).[^prov] For AI models there are the dataset fact sheets ("Datasheets for Datasets")[^datasheets] and the model sheets ("Model Cards"),[^modelcards] and for generated content, the C2PA content credentials specification.[^c2pa] Zachary Lipton distinguished between the transparency of a model and the explanation constructed afterwards, a distinction that organizes the passage from the black box to the gray box.[^lipton] The term "gray box" in this sense did not appear in the search.

## 19. Operationalization of M, R, K, S and A in a bounded domain

External criticism pointed out, rightly, that M, R, K, S and A were letters with good intentions but without a way of measuring them. This section proposes a protocol for each one within the same domain as the experiment of section 17: a closed repository of about 500 papers on a single topic. At the end of each one, the equivalent version for a code corpus is given. **The numbers in the examples are illustrative, not measurements**: they serve to show how the calculation is done, not to claim real values. What is seriously proposed is the protocol.

### M: memory

**What is measured.** The useful volume of knowledge accumulated and accessible within the closed repository, expressed in countable units of the domain and relative to a baseline fixed before measuring.

**Protocol.**

1. **Define the atomic unit and the cut.** Before running the experiment, fix what counts as a unit of M within the repository of 500 papers: atomic claims extracted with the same criterion used for K (subject, condition and conclusion), cleaned of exact duplicates.
2. **Stratify the composition.** Since doubling the volume by adding noise is not the same as doubling useful memory, the repository is divided into equivalent strata by subtopic, date and type of evidence (section 17, route 3). A higher level of M must respect that same distribution.
3. **Verify effective accessibility.** Only units that the system can retrieve on query count (section 10). What is stored but cannot be retrieved does not add to M.
4. **Fix the baseline M₀.** Take an initial state of the repository (for example, the stratified half of the papers) as the reference M₀ = 1, so that comparisons can be made without carrying arbitrary units.

**The calculation.** Raw M = number of unique and retrievable atomic claims in the repository. To combine it in the formula without mixing units, the relative index **M = raw M / M₀** is used, always reported together with the absolute size of M₀ and the stratification criterion.

**Illustrative example.** The baseline M₀ has 1,000 unique atomic claims (250 stratified papers). When the repository is expanded to the full set of 500 papers, 2,000 unique and retrievable claims are obtained with the same topic distribution. Raw M = 2,000; relative index **M = 2,000 / 1,000 = 2.0**.

**Quality control.** Two annotators review a random sample of 100 extracted claims to verify that there are no semantic duplicates or badly cut claims. If the error or duplication rate exceeds 10%, the extraction is redone before fixing M.

**In a code corpus.** The atomic unit is the documented, typed and indexed function contract (or, in formal mathematics such as Lean, each theorem and definition formalized in the library). Raw M is the number of unique contracts accessible to the system, and M = raw M / M₀ its multiple relative to the base version of the repository.

### R: reasoning

**What is measured.** The capacity of the system to combine, infer and solve new problems from M within a fixed budget of compute and time.

**Protocol.**

1. **Build a closed set of new problems.** Before measuring, domain specialists write a fixed set of questions or inference problems that require combining at least two claims from M and whose answer does not appear copied in any paper of the repository.
2. **Fix the compute budget and the portfolio.** Fix in advance the cap on compute, time or tokens per problem and which algorithm or portfolio of algorithms is evaluated (section 15). Changing the budget midway invalidates the comparison.
3. **Evaluate blind.** The system answers each problem using only the repository M and leaving a trace of the steps and sources (provenance chain, section 18). Two human evaluators grade each answer as correct and grounded or incorrect, without knowing which model produced it.
4. **Fix the baseline R₀.** Measure a reference model or configuration on the same set and with the same budget to obtain R₀.

**The calculation.** Raw R = (problems in the set solved correctly and with grounding) / (total problems in the set), a proportion between 0 and 1 always reported together with the compute budget. To capture the multiples of the logarithmic scale (section 15), the relative index **R = raw R / R₀** is used.

**Illustrative example.** The set has 100 inference problems with a cap of 5 minutes of compute per problem. The base system solves 25 (R₀ = 0.25). A more capable system, on the same M and with the same budget, solves 50 (raw R = 0.50). Relative index **R = 0.50 / 0.25 = 2.0**.

**Quality control.** If the agreement between the two human evaluators (Cohen's kappa) falls below 0.6, the measurement is discarded. In addition, a sample of correct answers is reviewed to rule out contamination: if the model answered from prior memory outside the repository and not by inference over M, the item is excluded from the set.

**In a code corpus.** The set is a fixed collection of new tasks (fixing bugs, writing tests or implementing functions that combine several modules of the repository) evaluated against a hidden suite of automated tests with fixed compute time. In formal mathematics (Lean), raw R is the proportion of statements in a fixed set that the prover proves and gets the verification kernel to accept with a fixed budget.

### K: consistency

**What is measured.** The proportion of claims in the repository that are not caught in an unresolved contradiction.

**Protocol.**

1. **Extract claims.** From each paper, its main claims are extracted in atomic form: a subject, a condition and a conclusion, such as "compound X reduces Y in adult mice". A model does it and two human annotators review it.
2. **Sample.** Since reviewing everything does not scale (section 11), a random sample of claims is taken. The sample size divided by the total is the **coverage**, the third component of K from section 4.
3. **Look for contradictions.** For each claim in the sample, the repository is searched for those that speak about the same subject under the same condition with an opposite conclusion. Two annotators decide whether it is a real contradiction or a difference of conditions.
4. **Resolve.** For each real contradiction, an attempt is made to decide which one prevails, by quality of evidence or by later replication. Those that cannot be resolved remain open contradictions.

**The calculation.** K = 1 − (claims in the sample with an open contradiction) / (claims in the sample). It is a proportion between 0 and 1, unitless, and **it is always reported together with coverage**: a K without coverage says nothing.

**Illustrative example.** The repository has 2,000 claims and 400 are reviewed, a coverage of 20%. 50 claims with contradictions appear, of which 14 are resolved by later evidence and 36 remain open. K = 1 − 36/400 = 0.91, with coverage of 0.20.

**Quality control.** If the agreement between the two annotators, measured with Cohen's kappa, is below 0.6, the measurement is not accepted, because what would be measured is the annotators' disagreement and not the consistency of the repository.

**In a code corpus.** The claims are the contracts of the functions: their documentation, their types and their tests. A contradiction is a test that asserts a behavior that another part of the code or its documentation denies. K is the proportion of contracts in the sample without open conflicts.

### S: soundness

**A prior clarification.** In section 9, S was born as the soundness of a cryptographic system, with six components specific to that domain. In sections 17 and 18 it was used as resistance to criticism and refutation. External criticism pointed out that these were three things with the same letter. The way to unify them and generalize them to any bounded domain is this: **S is the proportion of what is produced that survives independent attack attempts with a fixed budget**. The cryptography of section 9 is a particular case, in which what is attacked is a cipher and the six components describe how independent and demanding the attacks were.

**Protocol.**

1. **Sample.** Claims that passed the K filter are taken at random.
2. **Attack.** Each claim is assigned to two independent attackers: a human specialist and a model from a family different from the one that produced or summarized the material. Each one has a fixed budget, for example 30 minutes per claim, to find a counterexample, a methodological flaw or a published failed replication.
3. **Arbitrate.** A third party decides whether the attack succeeded.

**The calculation.** S = (claims that survive both attacks) / (claims attacked). It is a proportion between 0 and 1. It is reported together with the attack budget and the diversity of the attackers, because a high S with similar attackers is worth little: it is the shared-base problem of section 16.

**Illustrative example.** 100 claims are attacked. The specialist brings down 12, the model brings down 15, and 5 fall to both. 100 − (12 + 15 − 5) = 78 survive. S = 0.78.

**In a code corpus.** The attack is automated and budgeted in compute time: mutation testing (errors are introduced on purpose and we see whether the tests detect them) and fuzzing (random or extreme inputs are given to see whether it fails). S is the proportion of functions that survive without failures.

### A: applicability

**What is measured.** The proportion of what is produced that, within a time window, lands in a use outside the text itself.

**Protocol.**

1. **Fix the window and what counts as use.** Before measuring, define, for example, a three-year window, and what counts as landing: that the claim is used in a patent, in a practical guide, in a clinical protocol or in an applied work that puts it to the test outside the original lab. An academic citation alone does not count.
2. **Trace.** For each claim in the sample, check whether it had any use of that kind.
3. **Judge.** A panel of three people who work in the field, not researchers on the same topic, decides by majority whether each use found is a real landing or a decorative mention.

**The calculation.** A = (claims with at least one landing validated by the panel) / (claims in the sample). It is a proportion between 0 and 1, always reported with its time window.

**Illustrative example.** Of 400 claims in the sample, possible uses are found for 85, and the panel validates 60 as real landings. A = 60/400 = 0.15 in a three-year window.

**A warning about how it is combined.** Since A is a proportion between 0 and 1, and the technical note of section 13 showed that raising a normalized product to an exponent less than 1 enlarges it instead of shrinking it, in practical measurement it is better to use A as a factor and not as an exponent: C effective = A × M × R × K × S. The exponent form remains only as a conceptual reading in logarithms (section 13).

**In a code corpus.** A is the proportion of functions that, in the fixed window, run in production or are used by other projects. It is measured with usage logs and the dependency graph.

### How the five factors are combined without mixing units

With K, S and A measured as proportions between 0 and 1, and with M and R expressed as indices relative to a baseline fixed before the experiment, the formula stops mixing different units and is computed in relative form with respect to the base state C₀:

**C effective / C₀ = (A / A₀) × (M / M₀) × (R / R₀) × (K / K₀) × (S / S₀)**

Each ratio is a unitless number that measures how much each factor multiplied relative to the baseline. In the experiment of section 17 (two levels of M by two levels of R), the result C is measured independently in countable units of the domain —new problems solved, consistent, sound and landed— and compared against the product of the five ratios. Thus the scale is fixed before running the test, with no room for the post hoc fitting to the data that section 20 condemns.

**R and C separately.** In the experiment, R is measured on an **independent diagnostic set**: the raw capacity for inference, before filtering for consistency, soundness or landing. C, by contrast, is measured on the **final output of the repository**: new solutions or claims that also pass K, S and A. Thus R and C do not measure the same variable, and no filter is counted twice.

**Exponents equal to 1.** Giving exponent 1 to the five factors is the simplest null hypothesis: a multiplicative form with no free parameters. When testing the formula against real data, it should be explicitly compared against two rival models. One is the **bottleneck** model, where the result is the minimum among the factors. The other is the **diminishing returns or different elasticities** model, of the form Mᵅ × Rᵝ × …, in line with the scaling laws of Kaplan and of Chinchilla.

**Coupled factors.** In practice, the factors are not strictly independent: raising M with noise can lower K, and improving R can move K and S at the same time. That is why the protocol requires stratifying M and fixing the budget of R before measuring, to isolate each effect as much as possible.

### What this section does not solve
The protocols depend on human judgment at some step: annotators for M and K, evaluators for R, arbiters for S and a panel for A. That is not a flaw to be hidden. In the case of A, it is precisely the thesis of section 21.

## 20. The falsifiability objection: a heuristic framework, not yet a predictive model

It has to be said plainly. Today C = A × (M × R × K × S) is a heuristic framework and not a predictive model. It serves to organize questions, such as what fails when knowledge accelerates, where the weak link is or what breaks first, and for that it is useful. But it does not yet allow predicting a value and being wrong. A formula that cannot be wrong says nothing about the world.

**Why it is today falsifiable only in principle.**

- M, R and C are only defined in relative units within a bounded domain, not on a universal scale.
- M, K, S and A, and a 2×2 factorial Phase 2 (R and C with deterministic algorithmic solvers, not frontier LLMs), have now been measured in two Python domains, more-itertools and boltons (detailed at the end of this section). Frontier-LLM runs and an out-of-sample 3×3 grid remain open.
- The experiment of section 17 is designed but not run.
- The exponent version had a mathematical tension. It was resolved by adopting the form with A as a factor, C = A × (M × R × K × S) (section 13), but that form has not yet been put to the test with a measurement.

**The minimum that would make it falsifiable in practice.**

1. **A chosen and closed domain**, with C defined in countable units before measuring, such as correct and grounded answers to a fixed set of questions.
2. **Two levels of M and two of R**, varied separately and with the composition of M controlled by stratification (section 17, route 3).
3. **A prediction registered in advance**: that the joint increase equals the product of the separate increases within a fixed margin, that is, that the interaction term γ is not distinguishable from zero.
4. **K, S and A measured with the protocols of section 19**, with their coverage, their attack budget, their time window and an acceptable agreement between evaluators.
5. **A result that refutes it, written before measuring**: γ clearly different from zero, or α or β indistinguishable from zero.
6. **A replication in a second domain**, of a different nature, such as a code corpus.
7. **A bounded pilot.** A small pilot, for example of 50 items in a closed repository of code or formal mathematics, would already be enough to see whether the protocols discriminate and to test the product against the rival models: the minimum, the sum and the asymmetric exponents.

**Two objections that remain standing.** The first is that the paper does not yet engage with the economics of ideas, which has used multiplicative knowledge production functions for decades: Romer's 1990 model, Jones's 1995 model and the 2020 work by Bloom, Jones, Van Reenen and Webb, "Are Ideas Getting Harder to Find?". The last of these shows that more and more research effort is needed to sustain the same pace of progress, which challenges the idea of easy acceleration. The formula has to explain why its prediction differs from that evidence, or under what conditions they coincide. The subsection "The tension with the economics of ideas", at the end of section 2, proposes an answer and a prediction to test it, but both are still pending measurement. The second is that the cryptographic connection rests on statements by the very companies that develop the models, and needs independent technical sources.

**What the paper can claim today.** It can claim a structure (that the factors combine as a product and that a weak link drags down the rest), a set of explicit assumptions and a measurement program. It cannot yet claim that this structure describes how knowledge is produced in any real domain. The step from one to the other is not made by argument, but by measurement.

**A note: the measurable domain already exists in pieces.** There is a place where M, R, K and S can already be measured for real, even though nobody has thought of it with this formula: formal mathematics. In a proof assistant such as Lean, Coq or Isabelle, each step of a proof is verified by a small, audited kernel, and the finished proof can be checked again by an independent verifier, written by other people and with other code. There the letters stop being metaphors:

- **M** is the corpus of already formalized theorems, like the large mathematical libraries of these assistants. It can be counted in theorems and definitions.
- **R** is the prover: the tool or model that searches for new proofs. It is measured by the proportion of statements in a fixed set that it manages to prove with a given compute budget.
- **K** is the coherence of the axiomatic system. It is the most delicate piece, because by Gödel's second incompleteness theorem a sufficiently strong system cannot prove its own consistency from within. So even in the cleanest domain, K rests on something external: on the accumulated trust in the axioms or on a proof made in a stronger system. It is the same lesson as section 21, which appears already at the base of mathematics.
- **S** is the soundness of the proof: that the kernel accepts it and that an independent verifier accepts it again. In this domain S comes close to a yes-or-no question, and that is precisely what makes it measurable.

This is the experiment of section 17 in its cleanest version. One can vary the size of the library and the capacity of the prover, measure how many new theorems are proved and verified, and test whether the joint effect behaves like a product.

What remains is to go beyond that. In formal mathematics truth is syntactic: a proof is correct if each step respects the rules, and that can be checked without looking at the world. In the clinical domain syntax is not enough. A trial can be flawless in its method and still be wrong because of a biased sample, an effect that does not replicate or a population that does not resemble the real one. Something similar happens in the cryptographic domain: proven security holds under an attack model, and real attacks almost always come in where the model was not looking, such as an implementation, a side channel or an assumption nobody wrote down. In those domains K and S depend on the world, not only on the rules, and A, which formal mathematics can ignore, becomes central.

That is why formal mathematics does not prove the formula, but gives it something it does not have today: a laboratory where it can be wrong. If the joint effect does not behave like a product even there, the formula has a serious problem. If it does, the challenge becomes building, for the clinic and for cryptography, something like a verification kernel, even if it will never be as clean.

### First empirical pilot: 50 functions from more-itertools

**The domain.** The bounded pilot of item 7 was run on the Python library more-itertools (https://github.com/more-itertools/more-itertools), version v11.2.1, pinned at commit `38a26e64cb4527d8130cc1c64bb182cd3841946e`. From the 125 eligible pure functions, a stratified sample of 50 was drawn with seed `20261219`: M₀ is 25 functions and M₁ is all 50, so M₁ / M₀ = 2.00. The environment was Python 3.13.5, pytest 9.2.0, mypy 2.5.0 and hypothesis 6.177.1. M, K, S and A were measured. R and C were not yet.

| Factor | M₀ (n = 25) | M₁ (n = 50) | M₁ / M₀ |
|---|---:|---:|---:|
| **M**: indexed functions | 25 | 50 | 2.0000 |
| **K**: mypy + doctest + pytest | 25/25 (1.0000) | 50/50 (1.0000) | 1.0000 |
| **S**: AST mutants killed | 64/70 (0.9143) | 136/147 (0.9252) | 1.0119 |
| **S**: Hypothesis fuzzing | 25/25 (1,250 examples) | 50/50 (2,500 examples) | 1.0000 |
| **S**: combined mean per function | 0.9600 | 0.9500 | 0.9896 |
| **A**: internal reuse (AST graph) | 2/25 (0.0800) | 6/50 (0.1200) | 1.5000 |
| **A**: official itertools recipes | 8/25 (0.3200) | 19/50 (0.3800) | 1.1875 |
| **A**: combined signal | 10/25 (0.4000) | 21/50 (0.4200) | 1.0500 |

**Three findings.**

1. **Ceiling effect in K (1.0000).** In a mature library, static typing, doctests and unit tests saturate at 1.00 in both splits. K works as a floor, not as a discriminator on its own.
2. **S did discriminate.** AST mutation testing killed 136 of 147 mutants (0.9252 weighted), with a combined mean S of 0.9600 in M₀ and 0.9500 in M₁. It left 11 real surviving mutants across 6 functions: `chunked_even`, `matmul`, `iter_index`, `unique_in_window`, `is_sorted` and `windowed_complete`. For example, in `matmul` mutating `len(m2[0])` to `len(m2[1])` survived because the official test suite has no 1 × k matrix test. Hypothesis fuzzing, with 2,500 examples in M₁, passed on all 50 functions.
3. **A avoided the ceiling effect (0.40 vs 0.42).** The combined signal joins internal reuse in the AST graph (8% in M₀ and 12% in M₁) and adoption as an official recipe of the standard library's itertools (32% and 38%). At package level, more-itertools had 300,025,479 monthly downloads on PyPI. To be honest: per-function external code search on GitHub requires authenticated tokens and was not done, so it was not estimated.

**Phase 2: 2×2 factorial experiment (R and C) with algorithmic solvers.**

**Transparency.** No frontier LLM APIs or local LLMs were used. Phase 2 ran two genuinely distinct deterministic program-synthesis solvers: R₀, a depth-1 enumerative search with a maximum budget of 150 candidates, and R₁, a type-guided compositional search of depth 1 to 2 with a maximum budget of 2,500 candidates. They are algorithmic solvers, not frontier LLMs.

**Decoupled diagnostic R.** On 20 pure-Python tasks, with no `more_itertools` functions, R₀ solved 8/20 (0.40) and R₁ solved 17/20 (0.85). So R₁ / R₀ = 2.125.

**2×2 matrix of C.** There are 24 tasks on more-itertools. A program only counts if it passes the hidden tests, K, S (50 Hypothesis examples plus pipeline mutation) and A.

| Cell | Verified C | C / C₀ |
|---|---:|---:|
| M₀ × R₀ (C₀) | 6/24 (25.0%) | 1.000× |
| M₁ × R₀ | 13/24 (54.2%) | 2.167× |
| M₀ × R₁ | 10/24 (41.7%) | 1.667× |
| M₁ × R₁ | 22/24 (91.7%) | 3.667× |

The hidden tests caught 1 or 2 real overfitting cases per cell, on `C05` and `C14`.

**Comparison with the rival models.** Predictions of C / C₀ on the 3 non-base cells, and mean absolute error (MAE) over those 3 cells.

| Model | M₁ × R₀ | M₀ × R₁ | M₁ × R₁ | MAE |
|---|---:|---:|---:|---:|
| **Observed C / C₀** | **2.167** | **1.667** | **3.667** | — |
| Bottleneck min(M, R) | 1.000 | 1.000 | 2.000 | 1.1667 |
| Bottleneck min, 5 factors | 0.990 | 1.000 | 0.990 | 1.5069 |
| Additive, 5 factors | 2.040 | 2.125 | 3.165 | 0.3625 |
| Additive M + R | 2.000 | 2.125 | 3.125 | 0.3889 |
| Multiplicative M × R, exp. 1 | 2.000 | 2.125 | 4.250 | 0.4028 |
| Multiplicative, 5 factors, exp. 1 | 2.078 | 2.125 | 4.416 | 0.4321 |
| Mᵅ × Rᵝ (α = 1.1228, β = 0.6844), descriptive | 2.178 | 1.675 | 3.648 | 0.0127 |

The power law Mᵅ × Rᵝ is descriptive in-sample only. Testing it out of sample needs at least a 3×3 grid.

**Three conclusions.**

1. **The bottleneck (min) is clearly refuted.** Improving only M or only R raised C for real, even with the other factor held fixed.
2. **The multiplicative synergy between M and R is real.** The sum of the observed marginal gains gives 2.833×, but M₁ × R₁ reached 3.667×. That is within 1.5% of the product of the marginal gains, 2.167 × 1.667 = 3.611.
3. **Equal exponents of 1 slightly overestimated M₁ × R₁:** 4.416× against 3.667× observed, with an MAE of 0.4321 against 0.3625 for the additive model. The reason is that diagnostic R (2.125×) transferred sublinearly (β = 0.68) to C (1.667×). This points directly to asymmetric exponents, on a future 3×3 grid with frontier LLMs.

### Replication in a second domain: 50 functions from boltons

**The domain.** To see whether the more-itertools results hold outside that library, the pilot was repeated on boltons (https://github.com/mahmoud/boltons), pinned at commit `d31d821d56c8f7756af9c30a864077f2e5855321`. It used 50 public functions with unit tests, spread across 10 modules and excluding `iterutils` entirely, with seed `20261219`: M₀ = 25 and M₁ = 50.

**Phase 1: M, K, S and A.**

- **K without a ceiling effect (0.8400 in M₀ and 0.8600 in M₁).** All 50 functions pass pytest, but 7 fail mypy with real type errors, and `find_all_links` fails its 2 doctests because of legacy Python 2 literals. Strict K, which requires at least one passing doctest, is 0.6400 in M₀ and 0.6600 in M₁.
- **S discriminated more.** The AST mutation kill rate was 0.8356 in M₀ and 0.8235 in M₁ (126/153 killed). 27 real mutants survived across 17 functions, and the 2,500 Hypothesis examples passed on all 50 functions.
- **A.** Internal reuse in the AST graph was 0.4800 in M₀ and 0.3800 in M₁: a purely internal proxy for A can vary between subsets. At package level, boltons had 30,546,209 monthly downloads on PyPI.

**Phase 2: the same 2×2 matrix, with algorithmic solvers.** The same two kinds of deterministic program-synthesis solvers were used, not frontier LLMs: R₀, a depth-1 enumerative search, and R₁, a type-guided compositional search of depth 1 to 2. In this domain the budgets were different: R₀ with 20 candidates on the diagnostic and 40 on C, and R₁ with 250 and 600. On the decoupled diagnostic R, 20 pure-Python tasks with no boltons imports, R₀ solved 8/20 and R₁ solved 17/20, so R₁ / R₀ = 2.125.

| Cell | Verified C | C / C₀ | C with K gate |
|---|---:|---:|---:|
| M₀ × R₀ (C₀) | 5/24 | 1.000× | 4/24 |
| M₁ × R₀ | 10/24 | 2.000× | 8/24 |
| M₀ × R₁ | 10/24 | 2.000× | 9/24 |
| M₁ × R₁ | 20/24 | 4.000× | 15/24 |

The K gate additionally requires that every boltons primitive used in the program passed K in Phase 1. In M₁ × R₁ it filters out 5 of the 20 functionally correct solutions, 25%, because they rely on functions with real mypy errors. Four tasks (`C01`, `C08`, `C13` and `C18`) were not solved in any cell, because of real boltons behavior.

**Comparison between the two domains.**

| Metric | more-itertools | boltons |
|---|---:|---:|
| K (M₁) | 1.0000 | 0.8600 |
| S: mutation kill rate (M₁) | 0.9252 | 0.8235 |
| C(M₁ × R₁) / C₀ | 3.667× | 4.000× |
| MAE multiplicative M × R | 0.4028 | 0.1250 |
| MAE additive M + R | 0.3889 | 0.3333 |
| MAE min(M, R) | 1.1667 | 1.3333 |
| Descriptive β | 0.6844 | 0.9196 |

**Three conclusions from the replication.**

1. **Without a ceiling effect, K acted as a filter.** Requiring K discarded 25% of the M₁ × R₁ solutions because of real mypy errors.
2. **min was refuted in both domains.** Its MAE was 1.1667–1.5069 in more-itertools and 1.3333–1.8056 in boltons.
3. **Multiplicative synergy appeared in both domains.** In boltons, both M × R (MAE 0.1250) and the 5-factor product (MAE 0.3910) clearly beat their additive rivals (0.3333 and 0.4713), and R again transferred sublinearly (β = 0.9196). This is still a 2×2 grid: the exponents are descriptive, and an out-of-sample 3×3 grid and replication with frontier LLMs are still missing.

## 21. Closing: human verification as the limit of A

### From inside the machine
Seen from inside an artificial intelligence, the formula loses its outside. M is not a library that the AI consults, but what it is made of. R is not a tool it uses, but the way it processes. K and S, which from outside are checks, from inside are measured with the same yardstick that is to be measured. The machine can improve the four factors almost without limit. But there is one it cannot even begin to compute on its own: A.

### A is not a property of the answer
Section 19 measured A as the proportion of what is produced that lands in the world. But the protocol brought to light something that goes beyond a detail of method: to measure A, it was necessary to decide what counts as landing. A time window had to be chosen, a real use distinguished from a decorative mention, and a panel convened. None of those decisions comes from the data.

This is because applicability is not a property of an answer, like its length or its coherence. It is a relation between an answer and a purpose. A flawless proof can have a high A for a mathematician and none for a doctor, and an exact prediction can serve to cure or to attack. A cannot be measured without first saying for what and for whom.

### Whoever sets the purpose sets the ceiling
This is the thesis of the closing. Human verification is not only the structural role of whoever reviews from outside. It is what **defines the limit of A**. And since A governs the whole formula, whether as an exponent or as a factor, whoever sets the purpose sets the ceiling of knowledge.

A machine can estimate A, but only against goals that someone gave it. If it set its own goals, A would become self-referential: knowledge that lands in the purposes of the same system that produced it. That formally satisfies the formula, but it is no longer knowledge for anyone.

### Beyond verifying lies deciding
From this follows a consequence that the rest of the paper did not see. While M × R × K × S grows, what becomes scarce is no longer the capacity to produce knowledge, and over time it also stops being the capacity to verify it, which can be delegated to formal verifiers, to other models and to provenance chains. What remains scarce is the judgment about what is worth knowing. The pressure of the system shifts from the question "is this true?" to the question "does this matter, and for whom?".

That shift gives the title another meaning. Going "beyond human verification" is not leaving it behind or putting it somewhere else. It is discovering that verifying was never the deepest human function in the formula. The deepest one is deciding where knowledge has to land.

### The risk this opens
If that is true, the greatest risk is not that machines are wrong or that nobody can review them. It is that humans delegate, out of convenience or speed, the definition of purposes, and that A starts to be measured against what the system already does well instead of against what is needed. In that scenario, C can grow in all its numbers and shrink in the only thing that matters.

### A thesis, not a measurement
This is a philosophical thesis, not a measured result, and section 20 forces us to say so. But it has a consequence that can be observed. In the protocol for A of section 19, the human panel is not a methodological convenience that will one day be automated. It is the exact place where the formula touches the world. If one day that panel is replaced completely, the formula will keep giving numbers, but those numbers will no longer measure knowledge. They will measure the efficiency of a system that answers itself.

## Notes and references

[^kurzweil]: Ray Kurzweil, "The Law of Accelerating Returns", 2001. [Link](https://web.archive.org/web/20150114213500/http:/www.kurzweilai.net/the-law-of-accelerating-returns)
[^price]: Derek J. de Solla Price, *Little Science, Big Science*, 1963. [Link](https://garfield.library.upenn.edu/lilscibi.html)
[^nordhaus]: William D. Nordhaus, "Are We Approaching an Economic Singularity?", NBER Working Paper 21547, 2015. [Link](https://www.nber.org/papers/w21547)
[^bloom]: Nicholas Bloom, Charles I. Jones, John Van Reenen and Michael Webb, "Are Ideas Getting Harder to Find?", *American Economic Review*, 2020. [Link](https://doi.org/10.1257/aer.20180338)
[^jones]: Charles I. Jones, work on scale effects in growth models, which summarizes the debate between Romer (1990) and Jones (1995). [Link](https://web.stanford.edu/~chadj/scaleff10.pdf)
[^hunter]: Anthony Hunter and Sébastien Konieczny, "Measuring Inconsistency through Minimal Inconsistent Sets", KR 2008. [Link](http://www0.cs.ucl.ac.uk/staff/A.Hunter/papers/kr08.pdf)
[^gohr]: Aron Gohr, "Improving Attacks on Round-Reduced Speck32/64 Using Deep Learning", CRYPTO 2019. [Link](https://eprint.iacr.org/2019/037)
[^salsa]: Emily Wenger et al., "SALSA: Attacking Lattice Cryptography with Transformers", NeurIPS 2022. [Link](https://arxiv.org/abs/2207.04785)
[^comunicado]: OpenAI and Anthropic, joint statement on recent advances in cryptography, December 5, 2026. [Link](https://openai.com/index/joint-statement-recent-advances-cryptography/)
[^nist]: NIST, publication of the first three post-quantum encryption standards, August 2024. [Link](https://www.nist.gov/news-events/news/2024/08/nist-releases-first-3-finalized-post-quantum-encryption-standards)
[^tymoczko]: Thomas Tymoczko, "The Four-Color Problem and Its Philosophical Significance", *The Journal of Philosophy*, 1979. [Link](https://patio.fadu.edu.uy/wp-content/uploads/2014/10/Tymoczko.pdf)
[^flyspeck]: Thomas Hales et al., "A Formal Proof of the Kepler Conjecture", *Forum of Mathematics, Pi*, 2017. [Link](https://doi.org/10.1017/fmp.2017.1)
[^humphreys]: Paul Humphreys, "The Philosophical Novelty of Computer Simulation Methods", *Synthese*, 2009. [Link](https://www.filosoficas.unam.mx/docs/1870/files/Humphreys.pdf)
[^thompson]: Ken Thompson, "Reflections on Trusting Trust", *Communications of the ACM*, 1984. [Link](https://cacm.acm.org/research/reflections-on-trusting-trust/)
[^wheeler]: David A. Wheeler, "Fully Countering Trusting Trust through Diverse Double-Compiling", 2009. [Link](https://arxiv.org/abs/1004.5548)
[^compcert]: Xavier Leroy, "Formal Verification of a Realistic Compiler", *Communications of the ACM*, 2009. [Link](https://cacm.acm.org/research/formal-verification-of-a-realistic-compiler/)
[^debate]: Geoffrey Irving, Paul Christiano and Dario Amodei, "AI Safety via Debate", 2018 ([link](https://arxiv.org/abs/1805.00899)); Paul Christiano, Buck Shlegeris and Dario Amodei, "Supervising Strong Learners by Amplifying Weak Experts", 2018 ([link](https://arxiv.org/abs/1810.08575)).
[^kaplan]: Jared Kaplan et al., "Scaling Laws for Neural Language Models", 2020. [Link](https://arxiv.org/abs/2001.08361)
[^chinchilla]: Jordan Hoffmann et al., "Training Compute-Optimal Large Language Models", 2022. [Link](https://arxiv.org/abs/2203.15556)
[^prov]: W3C, PROV family of documents, 2013 recommendation. [Link](https://www.w3.org/news/2013/the-prov-family-of-documents-are-w3c-recommendations/)
[^datasheets]: Timnit Gebru et al., "Datasheets for Datasets", 2018. [Link](https://arxiv.org/abs/1803.09010)
[^modelcards]: Margaret Mitchell et al., "Model Cards for Model Reporting", 2018. [Link](https://arxiv.org/abs/1810.03993)
[^c2pa]: Coalition for Content Provenance and Authenticity, C2PA technical specification 2.1. [Link](https://spec.c2pa.org/specifications/specifications/2.1/specs/C2PA_Specification.html)
[^lipton]: Zachary C. Lipton, "The Mythos of Model Interpretability", 2016. [Link](https://arxiv.org/abs/1606.03490)
