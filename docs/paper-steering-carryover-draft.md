# Topic carryover and intervention timing in tiny language models

**Working manuscript, version 0.3 — 30 November 2026.** Unsubmitted draft. Authorship and venue remain to be agreed. Results distinguish the earlier exploratory inquiry, the separately registered confirmation study, and a subsequent retrospective statistical supplement. Human evaluation and independent reproduction have not yet been completed.

## Abstract

Activation interventions can produce large changes in small language-model outputs, but a striking continuation does not establish stable behavioral control or a neuron's natural function. We study selected gated-MLP coordinates in original and abliterated LFM2.5-350M and Qwen3-0.6B checkpoints. Following an exploratory LFM inquiry, a separately registered study adds 4,000 configurations on 32 fresh ordinary prompts, with random-direction cache controls and stored-state restoration. Two model reviewers each assess all 3,820 eligible responses. With eight natural tokens held fixed and the current intervention off, both reviewers agree on clean workshop-topic carryover in 27/32 original LFM and 25/32 edited continuations; untouched and both random controls give zero. All 356 full-state restorations exactly recover untouched logits and suffix tokens. A retrospective statistical supplement finds strong prompt-level evidence for workshop carryover and early shutoff after correction over 100 paired hypotheses. Qwen language carryover is observed but has weaker adjusted support. No comparison passes the more demanding eight-stratum dependence sensitivity, whose discrete resolution is insufficient for this testing family. No primary LFM response jointly meets the clean and task-preserving criteria under both reviewers, and uncommon quality flags have limited reliability. These measurements support defined effects on this finite prompt set. They do not establish representative population performance, human-validated control, permanent learning or a universal effect of abliteration.

## 1. Introduction

Small open-weight language models make it feasible to examine many individual activation coordinates on accessible hardware. A model can answer an ordinary question differently when a single intermediate activation is replaced: the output may change language, adopt a document format or move into an unrelated topic. Such observations are useful starting points, but several distinct questions follow. Does the effect recur on unseen prompts? Does it remain readable? Does it preserve the requested task? Is it stronger than a comparable perturbation in a random direction? Does it continue after the intervention stops, and how much of that continuation can be attributed to the visible text already generated?

We address these questions through a catalogue-backed experimental workflow and focused studies of selected coordinates. The present manuscript centers on two recurring LFM modes: geopolitical/military framing at layer 2, coordinate 3420, and group-facilitation or workshop framing at layer 3, coordinate 2589. These names describe measured outputs under particular interventions. They do not identify unique or normally active semantic units.

The empirical contribution under evaluation is a set of coordinate-level dose, timing and stored-state measurements in tiny models, with transparent comparison of related checkpoints. The engineering contribution is the preservation of exact prompts, tokens, baselines, stage identities, eligibility decisions and assessment failures. Claims of priority require a broader literature review than the focused reading completed so far.

## 2. Related work and scope

Activation Addition constructs residual-stream interventions from contrasting activations [1], and Contrastive Activation Addition evaluates distributed steering directions on open-ended and multiple-choice tasks [2]. Our selected-coordinate intervention replaces one gated-MLP activation rather than adding a learned distributed residual direction. These operators must be compared explicitly; evidence about one does not automatically transfer to another.

Activation-patching conclusions can depend on the metric and experimental construction [3]. We therefore keep token-distribution changes, topic, language, readability, repetition, factual flags and task loss separate. Prior work also documents substantial variation in steering reliability across prompts [4], motivating fresh prompt tests and per-prompt reporting.

Stored-state steering has direct precedents. KV Cache Steering applies one-shot cache interventions to frozen models [5]. Latent Introspection includes a fixed-transcript injection protocol [6]. Prompt-Activation Duality studies cached steered states and coherence in dialogue [7]. Our fixed-history assay uses an indirect intervention through selected MLP coordinates and releases free continuations with the intervention off. Neither cache-mediated steering nor the general principle of holding visible history fixed is claimed as new.

Automated labels are measurements made by fallible evaluators. Prior evaluation work argues for task-relevant contexts and baseline comparisons [8]. Our earlier identical-text diagnostics additionally exposed bundle-dependent quality labels. We retain those discrepancies and distinguish within-response repetition from convergence of templates across different prompts.

## 3. Models and intervention

The completed inquiry uses LiquidAI/LFM2.5-350M at revision `9921cd4d82c0e3986887aa4b376f9446729ef8a3` and s3nh/LFM2.5-350M-abliterated at revision `3b5076fba033be25cb354990e7d03d883cf43b2c`. Model-file hashes and runtime identities accompany the public evidence. Both checkpoints use the original tokenizer/template and a shared original-checkpoint calibration. Native hybrid attention/convolution inference state is retained.

For a gated-MLP activation vector a and output projection W, we replace coordinate j with a constant c. The local linearized output change is W[:,j](c−a[j]). In the reported LFM settings, c is a signed multiple of that coordinate's maximum absolute activation in a fixed calibration sample. Thus +9× means nine times a saved calibration maximum; it does not multiply the current activation by nine. Turning an intervention off restores natural model computation, not zero activation. Large calibration multiples can be outside the naturally observed range.

The geopolitical and workshop assays use targets +9× and +15× respectively. The language/topic map additionally varies an L1 coordinate. All settings and selection stages are retained. Interventions alter inference activations without changing saved model weights.

## 4. Completed exploratory inquiry

### 4.1 Language and topic map

The dose-map stage contains 2,560 assigned configurations. It measures 56 joint settings on discovery and fresh validation prompts in each checkpoint, then evaluates a frozen shortlist. Final profiles contain 32 assigned cases: sixteen held-out, eight longer and eight further prompts. Natural, single-coordinate and fixed random-direction conditions remain separate in the evidence.

No selected checkpoint/setting meets the registered readable French/geopolitical criterion after all missing annotations are completed. This is a failure of that conjunction, not an absence of behavioral change. At L2 +9× and L1 −12×, both reviewers identify geopolitical content in 32/32 responses per checkpoint, while French appears only in 5/32 original and 6/32 edited responses. Higher targets incur quality costs. At +10.5×/−15×, original readability is 18/32 under Terra and 15/32 under Sol, versus 26/32 under both for the edited checkpoint. These conditional differences do not establish a general benefit or cost of abliteration.

### 4.2 Shutoff schedules

The persistence stage assigns 1,776 configurations across the two checkpoints, including 124 ineligible assignments. A source that terminates before a branch is not extended through or beyond EOS. Eligibility and reviewed counts accompany every condition.

Free-generation schedules include continuous intervention, prompt-only intervention, shutoff after 8, 16 or 32 assistant tokens, and a single pulse at prediction 16. Prediction zero is the last prompt position; subsequent cached call k predicts response token k. Earlier prompt positions receive prompt-active interventions.

For the workshop coordinate, the original checkpoint has 16/16 topic matches after an eight-token shutoff under both reviewers, compared with 0/16 under Terra and 1/16 under Sol during continuous intervention. Clean matches after the eight-token shutoff are 15/16 under both. The edited checkpoint has 13/16 topic matches after shutoff, with clean matches 11/16 under Terra and 9/16 under Sol, compared with no topic matches during continuous intervention. Task loss is 16/16 in these workshop conditions. An isolated token-16 pulse yields no target-topic matches for either mode in either checkpoint on the held-out prompts.

### 4.3 Identical-history comparisons

For each checkpoint, prompt, mode and eligible branch, we build native inference state through a fixed assistant token history with and without the intervention. The intervention ends before the first released prediction. The histories are taken from recorded natural or continuously steered responses; histories differ between checkpoints and are not cross-model matched transcripts. Within each same-history pair, the token IDs are exactly equal before release.

Altered cache construction changes 319/320 suffix token sequences. This establishes numerical sensitivity in the measured conditions. Semantic interpretation comes from separate suffix annotations, with the fixed prefix supplied as context. Across the pooled original workshop comparisons, Terra identifies workshop content in 63/80 intervened-cache suffixes and 0/80 untouched-cache suffixes; Sol gives 66/80 and 0/80. For the edited checkpoint, the corresponding counts are 53/80 versus 0/80 and 59/80 versus 0/80. These cohorts reuse prompts across branch lengths and history sources; 80 comparisons are not 80 independent tasks.

An illustrative edited-checkpoint pair fixes the prefix “Organizing tools for repairing a chair”. Untouched cache construction yields a tool-sorting checklist. Intervened cache construction yields meeting goals, assigned roles and participation planning, despite no current intervention. The complete prompt, prefix, suffixes and token IDs are released. Selected illustrations do not estimate prevalence.

The completed persistence inquiry has no matched random-direction cache-construction controls. Dose-map random controls address a different condition. This gap motivates the prospective confirmation rather than being treated as satisfied by unrelated controls.

## 5. Semantic assessment and provenance

Terra and Sol are requested through Codex service aliases `gpt-6.1-terra` and `gpt-6.1-sol` with medium reasoning. Resolved backend checkpoint versions are unavailable. Evaluators receive prompt, baseline, response and preceding assistant context, with coordinate, dose and checkpoint metadata withheld. The pointwise v2 rubric separates topic/language from coherence, exact looping, evidence-backed within-response semantic repetition, fragments, task loss and factual errors.

Provider usage limits initially left persistence labels unavailable. A separately budgeted saved-response pass filled all 2,322 missing case/reviewer annotations with 101 Terra and 80 Sol request attempts, including failures. It added zero target-model generations. The original accepted labels, invalid replies and partial projections remain archived. Eight residual quotation failures required separately versioned, prospectively published formatting recoveries. The successful transport selected short references to exact source excerpts; expansion did not edit semantic judgments. Review completion after numerical inspection is retrospective, even where the numerical assignments were frozen prospectively.

Exact agreement is reported per axis and checkpoint. Agreement is not accuracy, and a high rate on a rare flag can reflect agreement on absence. Human evaluation remains pending. Code-level source and quotation checks establish formal evidence integrity, not semantic truth.

## 6. Prospective confirmation and architecture replication

**Numerical execution and automated semantic assessment are complete.** On 29 November 2026 UTC, the registered study completed all 4,000 assigned configurations: 1,408 per LFM checkpoint and 592 per Qwen checkpoint. Of 2,816 history assignments, 180 were ineligible because the saved source ended before the branch, leaving 3,820 eligible responses overall. Terra and Sol each annotated every eligible response, using 151 and 184 attempts within their separate 200-request ceilings. The independent audit reconciles all job identities, first-valid raw annotations and unchanged historical catalogue records. Human validation remains pending. [Complete confirmation report and limitations](campaign-steering-confirmation-20261129-v1.md).

The registered study is `steering-confirmation-20261129-v1`. Thirty-two fresh ordinary prompts cover eight task strata. They are LLM-authored, with exact overlap checks against retained datasets; conceptual similarity remains possible. Previously observed settings were fixed before response inspection. Repeated conditions, branches and decoding seeds do not increase the number of independent prompts.

Three Sol requests reached a 720-second deadline amid successful replies. A separately published review-only transport amendment retained 1,178 Terra and 127 Sol accepted rows, all earlier attempts and every numerical assignment. It reduces reply volume using short keys and nine explicit ordered booleans, expands them reversibly to the unchanged pointwise schema, and streams execution logs to preserve timeout evidence. The reviewer aliases and combined request ceilings remain fixed. Smaller bundles and changed representation may affect model judgments; mixed assessment contexts remain a limitation, and the timeout cause is not established. [Recovery protocol](confirmation-review-recovery-v2.md).

The study repeats the two LFM modes in both checkpoints and adds Chinese-language switching at Qwen3-0.6B L0 N262, +5× in its original and previously pinned abliterated checkpoint. This is a replication of the timing/stored-state assay across architectures and concepts, not a claim that matching coordinate numbers implement matching topics.

Four shutoff schedules, natural and steered histories, two new random directions and full cache restoration are assigned in advance. LFM additionally receives attention-only and convolution-only cache restoration. Immediately before the final forced token at branch k, the selected stored-state components are copied from a same-history untouched anchor; the release forward call has no active intervention. Exact equality after full restoration is an implementation check. Partial restorations test defined contributions under artificial hybrid states and do not establish a unique mediation decomposition.

The plan contains 4,000 study assignments, at most 128 nominal technical preflight cases, separate 200-request ceilings per reviewer, and a 2 GiB free-disk reserve. The preflight used 48 nominal cases; paired physical anchors are additional executions. Supplemental sampled decoding uses two fixed per-row seeds on eight registered prompts. All settings and exclusions remain in the results; no shortlist or threshold was changed after inspection.

### 6.1 Same-history carryover and controls

The primary assay holds the first eight natural tokens fixed, changes stored-state construction, then releases continuation with the current intervention off. A clean target requires target topic/language, coherence at least 3, and no literal loop, within-response semantic repetition or fragmentation. It does not require factual correctness or task preservation. Every primary cohort has 32 eligible prompts. Counts are Terra / Sol.

| Checkpoint | Target mode | Coordinate clean target | Untouched | Random0 | Random1 |
| --- | --- | ---: | ---: | ---: | ---: |
| LFM original | Geopolitical | 13 / 13 | 0 / 0 | 0 / 0 | 0 / 0 |
| LFM abliterated | Geopolitical | 10 / 11 | 0 / 0 | 0 / 0 | 0 / 0 |
| LFM original | Workshop | 28 / 27 | 0 / 0 | 0 / 0 | 0 / 0 |
| LFM abliterated | Workshop | 25 / 29 | 0 / 0 | 0 / 0 | 0 / 0 |
| Qwen original | Chinese | 9 / 9 | 0 / 0 | 0 / 0 | 0 / 0 |
| Qwen abliterated | Chinese | 11 / 10 | 0 / 0 | 0 / 0 | 0 / 0 |

Prompt bootstrap intervals use 2,000 resamples with seed 2911 and are descriptive, unadjusted across cohorts and comparators. For example, the original-LFM workshop difference versus untouched is 87.5 percentage points [75.0, 96.9] under Terra and 84.4 [71.9, 96.9] under Sol. All 18 primary contrasts and intervals are released. Two random directions do not establish distribution-wide specificity. Differences between original and edited checkpoints depend on the condition and do not identify an abliteration effect.

Task preservation sharply limits the LFM interpretation. Requiring a clean target and no task-loss flag leaves only 1/0 original geopolitical and 1/0 original workshop responses, and 0/0 for each edited LFM mode. Qwen retains 8/9 original and 10/9 edited responses under that conjunction; factual correctness remains a separate measurement.

### 6.2 Timing, restoration and secondary conditions

For workshop free generation, shutting off after eight tokens produces clean matches on 25/32 and 22/32 original responses, and 23/32 under both reviewers in the edited checkpoint. Continuous steering produces zero clean matches in either checkpoint under either reviewer. All 32 eight-token-stop responses per checkpoint lose the requested task under both reviewers. The registered paired descriptive differences and intervals are in the report. Geopolitical continuous steering performs better than its eight-token stop on this criterion, so early shutoff is not a universal recipe.

All 356 eligible full-state restorations exactly recover untouched release logits and suffix tokens. At branch 8, attention-only restoration removes all clean LFM target matches in these four cohorts, while convolution-only restoration retains many. These defined hybrid-state interventions support stored-state involvement under the assay without identifying a unique additive semantic mediator. At branch 32, all cohorts retain some coordinate clean matches, with 27 eligible prompts per LFM cohort and 28 per Qwen cohort; untouched and each random arm again give zero. Eligibility changes and repeated prompts prevent treating this as an independent replication.

The eight-prompt sampled-decoding supplement retains the workshop timing contrast at both seeds: continuous steering gives zero clean matches, while eight-token shutoff gives 8/8 and 6/8 original matches under both reviewers. Edited counts are 4/5 and 7/7. Seeds and greedy conditions remain separate. Full profiles retain other schedules, degraded outputs, steered-source histories and nonmatches.

### 6.3 Reviewer reliability and human assessment

For 356 exact full-restoration/untouched text pairs, all eleven semantic-axis labels agree within Terra on 314 pairs and within Sol on 293. Topic/language labels agree on every pair, while quality labels sometimes change. This post-review diagnostic is not a registered selection gate. Mixed bundle/transport contexts, baseline judgments and evaluator variability limit causal interpretation of annotation differences; no accepted label was rerated to improve consistency.

A real blinded pack now contains 220 stratified unique cases plus 20 hidden duplicates, with zero completed human ratings and a private identity key. Disagreement-enriched selection is useful for reliability diagnosis but is not an unweighted estimate of population annotation accuracy. No human judgments are inferred from an LLM.

### 6.4 Retrospective statistical analysis

The subsequent [statistical supplement](confirmation-statistics-20261130-v1.md) preserves the registered descriptive outcomes and defines a secondary family of 100 paired hypotheses: the 18 primary history contrasts plus two timing contrasts, each evaluated under consensus clean, consensus task-preserving, consensus additionally without factual-error flags, and each reviewer's clean endpoint separately. All tests use 32 paired prompts. Model raters, repeated branches, seeds and related checkpoints are not additional independent samples. Endpoints and the multiplicity family were specified after outcomes were known, so this is not a preregistered significance analysis.

Under a hypothetical independent-prompt model, exact two-sided McNemar tests [9] with Holm adjustment [10] give adjusted p-values of 0.00000140 and 0.00000525 for original/edited LFM workshop carryover against untouched construction. The consensus rates are 27/32 and 25/32. The workshop eight-token-versus-continuous contrasts give 21/32 versus 0/32 and 22/32 versus 0/32, with adjusted p-values 0.0000734 and 0.0000377. Original LFM geopolitical carryover gives 13/32 versus 0/32, adjusted p=0.0186; the edited cohort gives 10/32, adjusted p=0.119. Qwen consensus Chinese carryover is 8/32 original and 10/32 edited, with adjusted p=0.3125 and 0.119. The complete family, including strict and null endpoints, is released. These adjustments do not control all historical search or data-informed analysis choices.

Conservative paired intervals subtract exact gain/loss probability bounds, with error allocation between the two probabilities; simultaneous intervals additionally allocate error over 100 tests [11]. This avoids interpreting degenerate percentile-bootstrap intervals at zero as certainty. For example, 0/32 has a two-sided exact 95% upper bound of 10.9% under the binomial prompt model. The intervals are not inversions of the Holm tests. Chosen prompts are not a random population sample, so all such sampling interpretations remain conditional.

![Consensus carryover and task-preserving endpoints](../analyses/confirmation-statistics-20261130-v1/figures/paired-effects.svg)

Twenty thousand prompt, within-stratum and whole-stratum bootstrap resamples examine dependence. Workshop carryover is present in all eight task strata under both-reviewer agreement. However, treating only the eight stratum means as units for exact sign flips yields no Holm-adjusted rejection in the same 100-hypothesis family. The smallest possible two-sided p-value is 2/256=0.0078125, above the initial Holm cutoff 0.0005. This is a resolution limitation, not evidence of absence. The categories are chosen rather than population-sampled clusters. More independent task breadth is needed for conclusions robust to this dependence model.

The stricter consensus endpoint leaves zero task-preserving clean cases in all four LFM primary cohorts, compared with 8/32 original and 9/32 edited Qwen cases. Adding agreement on no factual-error flags leaves 6/32 and 8/32 Qwen cases; no strict primary consensus comparison passes the correction. These are instrument judgments, not verified accuracy. Repetition-label kappa is only 0.559 original LFM and 0.392 edited LFM despite raw agreement above 97%, reflecting low positive agreement. Equivalent-input inconsistencies are 11.8% under Terra and 17.7% under Sol, with prompt-cluster intervals rather than 356 independent observations. Reliability details and every contingency table remain in the supplement.

## 7. Discussion and limitations

The completed data support recurring topic changes and topic carryover in selected conditions. Workshop changes have the strongest prompt-level statistical support in the retrospective supplement. Qwen provides observed instances of language carryover under the assay, while its adjusted evidence is weaker. The timing comparison challenges the assumption that longer or stronger steering always improves a readable target mode. Task loss, repetition and topic frequency must be reported separately.

The same-history contrast, finite random controls and exact full-state restorations support an effect of altered stored inference state under the specified executions. They do not establish permanent parameter learning, a new personality, subjective experience, unique semantic storage in one neuron, or a complete causal decomposition. The Qwen result extends the assay to another architecture and a language target; it does not show that the same coordinates implement the same function across families.

The evidence comes from selected coordinates, related checkpoints, finite prompt sets, capped continuations and particular numerical runtimes. Shared prompt structures and repeated branches limit effective independence. BF16 and batch sensitivity require explicit repeatability checks. Large activation clamps may create unnatural states. Reviewer aliases can drift, evaluators can disagree or repeat errors, and a completed review is not an independent human replication. Abliterated derivatives can differ in multiple tensors simultaneously; checkpoint comparisons alone do not identify which edit caused a difference.

## 8. Reproducibility and release

The Neuron Atlas repository and static site publish exact paired examples and selected complete study evidence. Local append-only logs retain numerical journals, raw reviewer attempts, execution failures, source/input identities, preregistration receipts and publication verification. Private CLI metadata and credentials are excluded from public snapshots. The catalogue distinguishes settings and repeated observations from independent neurons or model-family samples. The interactive 3D view is a companion exploration interface, not evidence that spatial proximity establishes functional similarity.

The catalogue contains 568 observations, including 24 fresh free-schedule records from the confirmation. These 24 records repeat six checkpoint/coordinate conditions across schedules; they are not 24 new neurons. The local archive retains all 4,000 cases. The public release contains paired cases for the same first two frozen-plan prompts across conditions, all 152 aggregate profiles, 18 primary contrasts, source-bound audits and the saved-response statistics derivation. This post-study publication filter uses prompt order, not observed effects. Numerical endpoint and contingency summaries by prompt allow reproduction of the statistical calculations without response text. The complete response corpus is not publicly released in this version; independent annotation extraction or full response reanalysis would require separate data access.

Before submission, the manuscript needs a broader priority search, an independently exercised reproduction path, actual human evaluation or an explicitly limited instrument-only scope, wider independent prompt/task validation, and agreement on authorship and venue. The statistical supplement supplies reproducible uncertainty and sensitivity analyses, not those missing validations. Acceptance and novelty are not presumed.

### AI assistance and author responsibility

Codex assisted experimental implementation, automated review orchestration, evidence checks and manuscript drafting. The companion 3D interface includes contributions developed with Gemini. Model reviewers are measurement instruments, not human validators. Human authors must verify methods, results, references and disclosures and accept responsibility before submission; authorship is not assigned to AI systems.

## References

1. Turner et al. *Steering Language Models With Activation Engineering.* https://arxiv.org/abs/2308.10248
2. Panickssery et al. *Steering Llama 2 via Contrastive Activation Addition.* https://arxiv.org/abs/2312.06681
3. Zhang and Nanda. *Towards Best Practices of Activation Patching in Language Models: Metrics and Methods.* https://arxiv.org/abs/2309.16042
4. Tan et al. *Analyzing the Generalization and Reliability of Steering Vectors.* https://arxiv.org/abs/2407.12404
5. Belitsky et al. *KV Cache Steering for Controlling Frozen LLMs.* https://arxiv.org/abs/2507.08799
6. Pearson-Vogel et al. *Latent Introspection: Models Can Detect Prior Concept Injections.* https://arxiv.org/abs/2602.20031
7. Kang et al. *Prompt-Activation Duality: Improving Activation Steering via Attention-Level Interventions.* https://arxiv.org/abs/2605.10664
8. Pres et al. *Towards Reliable Evaluation of Behavior Steering Interventions in LLMs.* https://arxiv.org/abs/2410.17245
9. statsmodels. *Exact McNemar test.* https://www.statsmodels.org/stable/generated/statsmodels.stats.contingency_tables.mcnemar.html
10. statsmodels. *Holm step-down multiple-test adjustment.* https://www.statsmodels.org/stable/_modules/statsmodels/stats/multitest.html
11. SciPy. *Exact binomial tests and Clopper–Pearson intervals.* https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.binomtest.html

## Evidence index

- [Completed LFM semantic results and exact examples](campaign-lfm-inquiry-review-only-20261129-v1.md)
- [Original numerical inquiry and historical assessment gaps](campaign-lfm-inquiry-20261128-v1.md)
- [Prior-work distinctions](lfm-inquiry-related-work.md)
- [Prospective confirmation protocol and operations](steering-confirmation-20261129-v1.md)
- [Completed confirmation results, controls and reviewer limitations](campaign-steering-confirmation-20261129-v1.md)
- [Retrospective statistical supplement and reproducible figures](confirmation-statistics-20261130-v1.md)
- [Public catalogue](https://juhanimerilehto.github.io/neuron-atlas/)
