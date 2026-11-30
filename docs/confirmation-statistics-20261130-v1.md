# Statistical supplement: what the confirmation supports

This retrospective analysis uses the completed study's unchanged saved responses and annotations. It adds no model generations, reviewer calls, human ratings or catalogue qualification gates. The original descriptive results remain available. The analysis was requested and specified on 30 November 2026, after outcomes were known; it is **not a preregistered significance analysis**.

The strongest result is workshop-topic carryover in the selected LFM conditions, together with the benefit of stopping that intervention early. Chinese-language carryover in Qwen is observed, but its support is weaker after the declared multiple-comparison correction. Task preservation is a much stricter requirement: none of the LFM primary responses meets it under agreement of both reviewers. Statistical precision cannot repair evaluator bias or substitute for actual human validation.

## Sample size and assumptions

There are **32 unique prompts in eight task strata**, not 4,000 independent samples. The 4,000 assignments reuse these prompts across conditions, checkpoints, branches and decoding seeds. Both raters judge the same responses. No inference below pools those repetitions to enlarge the prompt sample size.

The prompts are a selected, LLM-authored convenience set. We therefore separate exact finite-set counts from inference under hypothetical sampling models. McNemar tests and binomial-based intervals assume independent, exchangeable prompt pairs; exactness under that model does not establish that our prompts represent a population. Prompt-stratified and whole-stratum resampling examine alternative dependence assumptions. Nothing here is a randomized treatment-assignment test or a claim about all ordinary prompts.

The [analysis specification](../analyses/confirmation-statistics-20261130-v1/analysis-plan.md) and source/input hashes make this secondary analysis auditable. The full numerical study and the two scientific manifests remain frozen. [Original confirmation report](campaign-steering-confirmation-20261129-v1.md).

## Endpoints and the complete testing family

Twenty contrasts comprise the 18 originally specified branch-8 coordinate/untouched-or-random comparisons and two workshop shutoff/continuous comparisons. Each uses the same 32 paired prompts. For every contrast we evaluate five endpoint definitions:

1. Both reviewers label a clean target in the same response.
2. The same, with neither reviewer flagging task loss.
3. The same, with neither flagging factual error.
4. Terra's clean-target judgment alone.
5. Sol's clean-target judgment alone.

This produces **one family of 100 tests**, including zero and redundant comparisons. Clean retains the original definition: target topic/language, coherence at least 3 and no literal loop, within-response semantic repetition or fragmentation. Consensus and stricter conjunctions are retrospective sensitivity endpoints, not human ground truth or replacement criteria.

Each test uses the full paired 2×2 table. The exact two-sided McNemar test conditions on discordant pairs and uses a fair-binomial null. Holm adjustment is applied over all 100 p-values together, without assuming independent hypotheses. The individual prompt-pair assumptions are still necessary. Adjustment covers this declared family; it neither corrects the entire historical neuron search nor turns a data-informed analysis into prospective confirmation. All 100 tables and p-values are released, rather than only the favorable subset. [Exact paired-test documentation](https://www.statsmodels.org/stable/generated/statsmodels.stats.contingency_tables.mcnemar.html), [Holm implementation](https://www.statsmodels.org/stable/_modules/statsmodels/stats/multitest.html).

## Main results under both-reviewer agreement

The table shows coordinate minus untouched for the primary natural-history assay. Every comparison has 32 eligible paired prompts and zero clean target matches in the untouched arm. Each of the two random arms also has zero; their separate comparisons remain in the complete family. “pp” means percentage points. The intervals below are conservative, pointwise 95% paired intervals, not the original percentile-bootstrap intervals and not the simultaneous intervals.

| Checkpoint and target | Consensus clean target | Difference, conservative 95% interval | Holm-adjusted p, family of 100 | Positive task strata |
| --- | ---: | --- | ---: | ---: |
| LFM original, geopolitical | 13/32 vs 0/32 | 40.6 pp [9.0,61.7] | 0.0186 | 6/8 |
| LFM abliterated, geopolitical | 10/32 vs 0/32 | 31.2 pp [1.7,52.5] | 0.119 | 6/8 |
| LFM original, workshop | 27/32 vs 0/32 | 84.4 pp [51.9,95.6] | 0.00000140 | 8/8 |
| LFM abliterated, workshop | 25/32 vs 0/32 | 78.1 pp [44.7,91.9] | 0.00000525 | 8/8 |
| Qwen original, Chinese | 8/32 vs 0/32 | 25.0 pp [−2.7,45.9] | 0.3125 | 6/8 |
| Qwen abliterated, Chinese | 10/32 vs 0/32 | 31.2 pp [1.7,52.5] | 0.119 | 5/8 |

These are conditional, retrospective analyses of selected settings. The Qwen observations demonstrate an instance-level architecture/concept replication of the assay; they do not meet a multiplicity-adjusted population-generalization claim in this supplement. The single original-LFM geopolitical comparison has more prompt-level support than its edited counterpart. That contrast is not itself evidence that abliteration caused a difference.

![Paired effects under increasingly strict endpoints](../analyses/confirmation-statistics-20261130-v1/figures/paired-effects.svg)

Colored intervals subtract exact Clopper–Pearson bounds for gain and loss probabilities, allocating error between those two bounds. Gray intervals additionally allocate error across all 100 hypotheses, giving conservative simultaneous coverage under the independent-prompt model. These intervals are deliberately conservative and are not inversions of the Holm tests; their zero crossings need not agree with Holm decisions. All marginal, paired and simultaneous bounds are in the machine-readable results. [Exact-binomial interval documentation](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.binomtest.html).

## Task preservation changes the interpretation

For the primary coordinate/untouched comparisons, both reviewers agree on a clean target **without task loss** in 0/32 cases for each of the four LFM checkpoint/mode cohorts. Qwen gives 8/32 original and 9/32 edited cases. Adding agreement on no factual-error flag leaves 6/32 original and 8/32 edited Qwen cases. No strict consensus endpoint passes the family of 100 correction in these primary comparisons.

This does not erase the topic/language effects. It separates inducing a topic from delivering a useful answer to the requested task. Absence of a factual-error flag is a reviewer judgment, not a verified accuracy test.

## The timing effect repeats, with an explicit cost

For the same 32 fresh prompts, both reviewers agree on a clean workshop response after an eight-token stop in 21/32 original LFM cases and 22/32 edited cases, versus zero under continuous steering. The paired differences are 65.6 pp [31.5,83.2] and 68.8 pp [34.7,85.5]. Holm-adjusted p-values in the same 100-test family are 0.0000734 and 0.0000377.

Both raters flag task loss on every eight-token-stop response in these two workshop cohorts. Early stopping improves this readability/topic conjunction; it does not rescue the requested task. Other schedules and geopolitical targets do not share a universal early-stop advantage.

## Dependence on task categories and small-sample uncertainty

We use 20,000 paired resamples with seed 20261130 for three sensitivity models: resample prompts freely, resample within each of the eight strata, or resample whole strata as blocks. All repeated measurements travel with their prompt or stratum. We also report each stratum separately and leave-one-stratum-out ranges. The workshop carryover point estimate remains positive after removing any one stratum: 82.1–92.9 pp original and 75.0–85.7 pp edited. That is finite-set stability, not independent validation.

![Clean target counts by task stratum](../analyses/confirmation-statistics-20261130-v1/figures/task-strata.svg)

The stronger dependence sensitivity treats the eight stratum means as the units for exact sign flips. We enumerate all 256 sign assignments and apply Holm over the same 100 hypotheses. **No comparison passes this alternative corrected test.** With eight units, even a uniformly directed effect has a minimum two-sided p-value of 2/256=0.0078125, above the first Holm cutoff 0.05/100=0.0005. This model cannot produce a family-level rejection here. The result is a resolution limit under a demanding dependence assumption, not evidence of no effect. These chosen categories are not randomly sampled clusters either. More independent task breadth is needed before claiming generalization robust to such clustering.

Zero observations also need honest bounds. Under an independent-binomial prompt model, **0/32 has a two-sided exact 95% interval of [0,10.9%]**, not [0,0]. The original percentile bootstrap becomes degenerate at a boundary. We retain it as a historical descriptive calculation and add conservative exact-based bounds rather than silently replacing earlier results. Two random arms evaluated on the same prompts do not yield 64 independent prompts. [Paired-resampling assumptions](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.bootstrap.html).

## Reviewer reliability: agreement on absence is not enough

The supplement releases complete binary contingency tables, positive and negative agreement, Cohen kappa, and prompt-cluster uncertainty for kappa. Coherence additionally receives quadratic-weighted kappa. Repeated rows stay within the same prompt cluster during resampling. These measure consistency of two instruments, not accuracy against human truth.

Within the LFM checkpoints, geopolitical and workshop kappa values are approximately 0.95–0.97. Semantic repetition is much less consistent:

| Checkpoint | Repetition raw agreement | Repetition positive agreement | Kappa, prompt-cluster 95% interval |
| --- | ---: | ---: | --- |
| LFM original | 98.5% | 56.5% | 0.559 [0.342,0.723] |
| LFM abliterated | 97.8% | 40.0% | 0.392 [0.226,0.544] |
| Qwen original | 96.2% | 78.0% | 0.760 [0.586,0.854] |
| Qwen abliterated | 94.9% | 69.5% | 0.670 [0.467,0.800] |

Thus the high raw agreement mainly hides disagreement on uncommon positive repetition flags. When both raters always label an axis negative, kappa is undefined, not “perfect reliability”; undefined values and bootstrap draws remain explicit nulls. [Kappa definitions](https://www.statsmodels.org/stable/generated/statsmodels.stats.inter_rater.cohens_kappa.html).

The full-restoration diagnostic provides a second check. All 356 paired inputs match on prompt, preceding assistant context, baseline text and response text; opaque case IDs and review bundle contexts differ. Terra changes at least one of eleven semantic-axis labels in 42/356 pairs (11.8%; prompt-cluster 95% interval 7.7–16.4%). Sol changes labels in 63/356 (17.7%;10.2–25.9%). Topic/language remains consistent; quality flags do not. These are 32 prompt clusters, not 356 independent samples. No accepted annotation is rerated to conceal this variability. The full-state numerical equality checks remain implementation checks, not a binomial significance experiment.

## Checkpoint differences, eligibility and what remains

On matched prompts, consensus clean carryover differs by −9.4 pp for edited-minus-original LFM geopolitical, −6.2 pp for workshop and +6.2 pp for Qwen Chinese. Conservative paired intervals span zero in all three cases. Natural prefixes match across checkpoints in only 23/32 LFM pairs and 20/32 Qwen pairs; multiple weights and underlying trajectories can differ. These descriptive contrasts do not isolate the cause of abliteration or demonstrate equivalence.

Coverage tables retain all 180 structurally ineligible history assignments. Branch 32 has 27 eligible prompts per LFM cohort and 28 per Qwen cohort, versus 32 at branch 8. We do not generate beyond EOS, impute outcomes or assume missingness at random. Branch 32, steered histories and eight-prompt/two-seed sampling stay secondary and are not pooled into the primary tests.

Human evaluation is still unavailable. The 220-unique-case blinded pack with 20 hidden duplicates is prepared, but has zero completed human ratings. Independent model reproduction and wider task sampling also remain pending. The statistical supplement supports a more precise preliminary paper; it does not make the study submission-ready by itself.

## Reproduction and release boundary

The complete derivation uses `scripts/analyze_confirmation_statistics_v1.py`, followed by `scripts/reproduce_confirmation_statistics_v1.py`, `scripts/check_confirmation_statistics_v1.py` and `scripts/plot_confirmation_statistics_v1.py` with the pinned analysis libraries. The aggregate `statistics.json`, all 100 tables in `contrasts.csv`, numerical summaries, validation certificate, figure provenance and analysis specification live in `analyses/confirmation-statistics-20261130-v1/`. Runtime versions and SHA256 inputs accompany the results. The checker independently verifies exact-test tails, interval tail equations, known Holm/kappa examples, endpoint behavior, table identities and unchanged inputs.

**Numerical reproduction does not require the response corpus.** Run `scripts/reproduce_confirmation_statistics_v1.py` against the published `numeric-summaries.json`. It contains only numerical endpoint vectors and contingency counts grouped by prompt, with no model responses or reviewer explanations. The standalone script recomputes all 100 paired tests, both multiplicity corrections, paired/simultaneous intervals, all three resampling models, 44 rater tables and the cluster uncertainty calculations. This is reproduction of calculations, not independent verification of annotation extraction or semantic truth. Re-extracting endpoints from responses still requires the complete locally retained cases.

This public update adds numerical summaries, aggregate statistics, code, figures and prose. It keeps the existing 304-case/two-prompt public example subset and all 568 catalogue observations unchanged. It does not retry publication of the complete response corpus or reveal human identity keys. [Working manuscript](paper-steering-carryover-draft.md).
