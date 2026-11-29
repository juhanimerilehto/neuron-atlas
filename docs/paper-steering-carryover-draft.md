# Topic carryover and intervention timing in tiny language models

**Working manuscript, version 0.1 — 29 November 2026.** Unsubmitted draft. Authorship and venue remain to be agreed. Results below distinguish completed exploratory evidence from the separately registered confirmation study. No confirmation result is assumed in advance. Human evaluation has not yet been completed.

## Abstract

Activation interventions can produce large changes in small language-model outputs, but a striking continuation does not establish a stable behavioral control or a neuron's natural function. We study selected gated-MLP coordinates in original and abliterated LFM2.5-350M checkpoints using ordinary prompts, fixed activation targets, dose combinations, shutoff schedules and native cached inference. A completed inquiry contains 4,336 assigned configurations, including 124 ineligible history assignments. In same-token-history comparisons, altered cache construction changes 319 of 320 generated suffix token sequences after the intervention is removed. Model-based semantic assessment identifies topic carryover in both checkpoints. Timing matters: at a workshop-associated coordinate, an eight-token shutoff yields topic matches on 16/16 original-checkpoint responses under both reviewers, compared with 0/16 and 1/16 under continuous intervention. The edited checkpoint gives 13/16 versus 0/16. Quality and task preservation remain separate, and readable mode changes often abandon the requested task. Six selected joint language/topic settings all fail the registered readable French/geopolitical criterion. We release exact paired responses, source and model identities, annotation provenance, failed attempts and an interactive catalogue. A new prospective study adds fresh prompts, random-direction cache controls, selective stored-state restoration and a Qwen3-0.6B architecture replication; its results are pending. These data support narrowly defined intervention effects and motivate further evaluation, without establishing permanent learning, unique neuron functions or a universal effect of abliteration.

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

**Numerical execution is complete; semantic results are pending.** On 29 November 2026, the registered study completed all 4,000 assigned configurations: 1,408 per LFM checkpoint and 592 per Qwen checkpoint. Of 2,816 history assignments, 180 were ineligible because the saved source ended before the branch, leaving 3,820 eligible responses overall for each reviewer. Independent numerical checks reconciled all assignments and 356 exact full-state restorations. These are implementation and coverage results, not completed semantic confirmation or human validation.

The registered study is `steering-confirmation-20261129-v1`. Thirty-two fresh ordinary prompts cover eight task strata. They are LLM-authored, with exact overlap checks against retained datasets; conceptual similarity remains possible. Previously observed settings were fixed before response inspection. Terra and Sol are assessing the saved responses; subsequent scientific design text retains the registered plan.

Three Sol requests reached a 720-second deadline amid successful replies. A separately published review-only transport amendment retained 1,178 Terra and 127 Sol accepted rows, all earlier attempts and every numerical assignment. It reduces reply volume using short keys and nine explicit ordered booleans, expands them reversibly to the unchanged pointwise schema, and streams execution logs to preserve timeout evidence. The reviewer aliases and combined request ceilings remain fixed. Smaller bundles and changed representation may affect model judgments; mixed assessment contexts remain a limitation, and the timeout cause is not established. [Recovery protocol](confirmation-review-recovery-v2.md).

The study repeats the two LFM modes in both checkpoints and adds Chinese-language switching at Qwen3-0.6B L0 N262, +5× in its original and previously pinned abliterated checkpoint. This is a replication of the timing/stored-state assay across architectures and concepts, not a claim that matching coordinate numbers implement matching topics.

Four shutoff schedules, natural and steered histories, two new random directions and full cache restoration are assigned in advance. LFM additionally receives attention-only and convolution-only cache restoration. Immediately before the final forced token at branch k, the selected stored-state components are copied from a same-history untouched anchor; the release forward call has no active intervention. Exact equality after full restoration is an implementation check. Partial restorations test defined contributions under artificial hybrid states and do not establish a unique mediation decomposition.

The plan contains 4,000 study assignments, at most 128 technical preflight executions, separate 200-request ceilings per reviewer, and a 2 GiB free-disk reserve. Supplemental sampled decoding uses two fixed per-row seeds on eight registered prompts. Primary tables report each checkpoint/mode's k8 natural-history contrast against untouched and random-direction construction. Prompt-cluster bootstrap intervals are descriptive and unadjusted across conditions. Results, exclusions and null outcomes will all be added without changing the shortlist or thresholds.

A blinded human pack will contain 220 stratified unique cases plus 20 hidden duplicates. Disagreement-enriched selection is useful for reliability diagnosis but is not an unweighted estimate of population annotation accuracy. No human judgments will be inferred from an LLM or entered before actual readers return them.

## 7. Discussion and limitations

The completed data support recurring topic changes and topic carryover in selected conditions. The timing comparison challenges the assumption that longer or stronger steering always improves a readable target mode. It also illustrates why task loss, repetition and topic frequency must be reported separately.

The same-history contrast supports an effect of altered stored inference state under the specified executions. It does not establish permanent parameter learning, a new personality, subjective experience, unique semantic storage in one neuron, or a complete causal decomposition. The proposed state restorations and random controls may narrow the interpretation, including by weakening it.

The evidence comes from selected coordinates, related checkpoints, finite prompt sets, capped continuations and particular numerical runtimes. Shared prompt structures and repeated branches limit effective independence. BF16 and batch sensitivity require explicit repeatability checks. Large activation clamps may create unnatural states. Reviewer aliases can drift, evaluators can disagree or repeat errors, and a completed review is not an independent human replication. Abliterated derivatives can differ in multiple tensors simultaneously; checkpoint comparisons alone do not identify which edit caused a difference.

## 8. Reproducibility and release

The Neuron Atlas repository and static site publish exact paired examples and selected complete study evidence. Local append-only logs retain numerical journals, raw reviewer attempts, execution failures, source/input identities, preregistration receipts and publication verification. Private CLI metadata and credentials are excluded from public snapshots. The catalogue distinguishes settings and repeated observations from independent neurons or model-family samples. The interactive 3D view is a companion exploration interface, not evidence that spatial proximity establishes functional similarity.

Before submission, the manuscript needs completed prospective results, a broader priority search, final figure/table reconciliation, an independently exercised reproduction path, a clear human-evaluation status, and agreement on authorship and venue. Acceptance and novelty are not presumed.

## References

1. Turner et al. *Steering Language Models With Activation Engineering.* https://arxiv.org/abs/2308.10248
2. Panickssery et al. *Steering Llama 2 via Contrastive Activation Addition.* https://arxiv.org/abs/2312.06681
3. Zhang and Nanda. *Towards Best Practices of Activation Patching in Language Models: Metrics and Methods.* https://arxiv.org/abs/2309.16042
4. Tan et al. *Analyzing the Generalization and Reliability of Steering Vectors.* https://arxiv.org/abs/2407.12404
5. Belitsky et al. *KV Cache Steering for Controlling Frozen LLMs.* https://arxiv.org/abs/2507.08799
6. Pearson-Vogel et al. *Latent Introspection: Models Can Detect Prior Concept Injections.* https://arxiv.org/abs/2602.20031
7. Kang et al. *Prompt-Activation Duality: Improving Activation Steering via Attention-Level Interventions.* https://arxiv.org/abs/2605.10664
8. Pres et al. *Towards Reliable Evaluation of Behavior Steering Interventions in LLMs.* https://arxiv.org/abs/2410.17245

## Evidence index

- [Completed LFM semantic results and exact examples](campaign-lfm-inquiry-review-only-20261129-v1.md)
- [Original numerical inquiry and historical assessment gaps](campaign-lfm-inquiry-20261128-v1.md)
- [Prior-work distinctions](lfm-inquiry-related-work.md)
- [Prospective confirmation protocol and operations](steering-confirmation-20261129-v1.md)
- [Public catalogue](https://juhanimerilehto.github.io/neuron-atlas/)
