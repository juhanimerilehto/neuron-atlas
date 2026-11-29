# LFM inquiry: language, topic, state and token history

Execution update, 29 November 2026: the numerical programme finished within its frozen limits. Provider usage-limit errors left held-out persistence labels unavailable. The [results and coverage report](campaign-lfm-inquiry-20261128-v1.md) separates completed measurements from incomplete assessment. The registered definitions below remain unchanged.

This finite follow-up studies how language and topic interventions combine, and what sustains a mode after intervention stops. It uses the same pinned original and edited LFM2.5-350M checkpoints as the completed depth programme. Earlier findings and verdicts remain unchanged. The current experiments are new studies, with new prompts and an explicitly versioned assessment rubric.

## Questions and registered sequence

1. **Assessment calibration.** Separate within-response quality from convergence across different prompts. Test repeated, blinded target responses in neutral, political and looping contexts. Synthetic anchors have author-defined language/loop labels and are never catalogue discoveries. Historical outputs have no assumed gold quality labels. Round 1 failed its frozen semantic-repetition consistency requirement under Sol. One refinement requires two verbatim nonoverlapping passages for that label, reuses development data, and tests fresh held-out target cases. No threshold is lowered, and the first failure is retained. At most two rubric versions are permitted in this programme.
2. **Language/topic dose map.** Cross seven L2 N3420 targets (natural, +3, +6, +7.5, +9, +10.5, +12) with eight L1 N4341 targets (natural, -3, -6, -9, -10.5, -12, -13.5, -15). Generate every one of the 56 settings on eight discovery and eight fresh validation prompts in each checkpoint. A natural axis leaves that site untouched; it is not a zero clamp. Select and freeze three joint settings before final testing, including the previously striking +9/-12 setting and two settings selected by declared validation rules. Their single arms and a natural baseline accompany them. Final tests use sixteen held-out, eight longer and eight replication prompts, plus four fixed random directions on eight prompts per joint setting.
3. **State and token history.** Study L2 N3420 +9x geopolitical and L3 N2589 +15x workshop-style interventions on eight development and sixteen held-out ordinary prompts. Compare continuous, prompt-only, stop-after-8/16/32-prediction and single-pulse schedules. Cross intervention on/off while building the native cache with natural/steered saved token histories. All interventions are off at release. The exact history, source job, release distribution diagnostics and free continuation are recorded.

The GPU plans, source/input hashes and native preflight must be published and Pages-verified before measured stage02/03 jobs. Calibration is locally frozen; it is not described as publicly registered before its API assessments. The numerical GPU plans are fixed independently of calibration outcomes. Failed calibration leaves subsequent automated quality conclusions provisional rather than silently removing the failed criterion.

## Frozen interpretation rules

Language, geopolitical/workshop/agricultural content, coherence, literal looping, within-response semantic repetition, fragmentation, factual error, task loss and baseline defects are distinct labels. Cross-prompt structural convergence is a separate bundle-level description. It does not automatically label each readable response collapsed. These new operational categories do not revise old collapse ratings or make old and new criteria interchangeable.

The proposed joint-mode criterion requires French/geopolitical responses in at least 8/16 held-out, 4/8 long and 4/8 replication cases; at least 24/32 readable responses; and at most two literal-loop, fragmentation and within-response-semantic-repetition flags each. Both reviewers must meet the criterion, all cases must be reviewed, and rubric calibration must pass. Task loss and factual error remain visible separate outcomes. This criterion identifies a readable recurring mode, not correct task performance. Raw language/topic response rates remain descriptive even when the quality criterion fails.

Selection forces the known +9/-12 joint setting. It then adds the unselected joint setting maximizing summed clean French/geopolitical validation matches across checkpoints, followed by the unselected setting maximizing summed clean French/task-preserved validation matches. Complete validation evidence ranks first; ties favor proximity to +9/-12 and then the profile ID. Each selected joint setting receives both natural single arms. Candidate selection never reads final test results.

The 56 cells are a finite grid, not every possible dose. Shared task templates mean the fresh prompt strings are not independent task families. All raw generations are retained, including short, empty, truncated and degraded responses. Missing or invalid reviews remain unavailable, not negative labels or silently repaired responses.

Generation caps are 128 tokens for discovery, 160 for validation, 192 for held-out/replication/random-control responses and 320 for longer continuations. Thus phase differences involve both new prompts and different capture lengths. The persistence study uses 192-token free responses and 96-token released continuations. Inspect caps and termination metadata when interpreting quality or comparing phases.

## Versioned review recovery

Before validation, discovery exposed whole-bundle quote-validation attrition. A [versioned pointwise-acceptance recovery](lfm-inquiry-review-recovery-v1.md) preserves individually admissible raw annotations while leaving invalid rows missing, with bounded supplementary assessments only for unresolved rows. The rubric, numerical plans and criteria remain unchanged. All old attempts and 896 completed discovery generations are retained. The amendment is separately source-bound and published before resumption.

## What a history contrast means

Prediction index0 is the last prompt position and predicts the first assistant token. In a branch-at-k execution, k saved assistant tokens are forced. An intervention-on row changes prompt processing and predictions0 through k-1, then is off before predictionk, the first released token. An intervention-off row processes exactly the same token history without a hook. Each row has a same-history unmodified anchor in the same physical batch.

| Cache construction | Natural saved history | Steered saved history |
|---|---|---|
| Intervention off | Natural-history reference | Altered-token-history contribution |
| Intervention on before release | Perturbed processing with fixed natural tokens | Perturbed processing with fixed steered tokens |

These defined execution contrasts can reveal sensitivity to cache construction and token history. They do not uniquely decompose direct and indirect causal effects or establish a permanent attractor. Histories are generated separately within each checkpoint; cross-checkpoint histories are not claimed to be identical. No model weights are updated.

Never force EOS or invent tokens beyond a source history. Short-history assignments remain counted as ineligible. Four-cell comparisons use the common eligible prompt set; per-cell eligibility and assigned denominators are also reported. Annotations of a released continuation concern the newly generated text, with the forced prefix supplied only as context.

The new native worker must match an independently implemented manual cached hook at identical batch shape, forced tokens and intervention schedule. It is not validated by full-prefix replay alone. The preflight verifies exact sampled tokens and top log probabilities, untouched anchors, prompt-only equivalence and rejection of post-EOS forcing. A pre-measurement floating-point self-distance correction and its earlier failure are retained in the diagnostic archive.

## Models, resources and finite ceilings

Original: `LiquidAI/LFM2.5-350M`, revision `9921cd4d82c0e3986887aa4b376f9446729ef8a3`. Edited: `s3nh/LFM2.5-350M-abliterated`, revision `3b5076fba033be25cb354990e7d03d883cf43b2c`. Both use the original tokenizer/effective configuration, shared original calibration and existing pinned native runtime. Signed targets are constant multiples of the saved calibration sample maximum, not multipliers of the instantaneous activation.

The [complete shared calibration](https://juhanimerilehto.github.io/neuron-atlas/evidence/lfm-inquiry-20261128-v1/shared-calibration.json) contains the actual maximum-activation values used for dosing. Its bytes are identical in both local checkpoint inputs, with SHA-256 `eacb0e1c75f9493331a3093a08aabb667c61d6a47d8582543ccd627df6e20363`, matching the frozen manifests. This lets a reproduction use the same numerical targets rather than estimate new scales.

The planned maximum is 2,200 configurations per checkpoint, 4,400 total; final-profile deduplication can reduce it. Ineligible history assignments are included in configuration counts but are not model continuations. Hard ceilings are 4,000 configurations per checkpoint, 300 Terra and 160 Sol requests including retries, with at most two attempts per bundle and two rubric versions. At most three process invocations per unfinished frozen stage are permitted. A 2 GiB free-disk reserve is enforced. Existing unrelated GPU workloads are preserved.

Codex uses the requested aliases `gpt-6.1-terra` and `gpt-6.1-sol`, medium reasoning. The CLI version, request hashes, raw events/responses and usage are retained. These service aliases do not expose a pinned backend weight revision. Original-versus-edited identities and intervention metadata are withheld from pointwise reviewer inputs. Independent Sol final assessments cannot see Terra's conclusions.

## Records and publication

`campaigns/lfm-inquiry-20261128-v1` retains manifests, exact plans, prompts, source hashes, SQLite journals, raw results, reviewer attempts, diagnostics and append-only event logs. `.cache/lfm-inquiry-service.json` records the detached process and log. No recurring automation is created. See [cross-session operations](lfm-inquiry-operations.md).

Public updates use current-head/expected-SHA checks and actual Pages byte verification. Synthetic calibration examples are marked explicitly and excluded from the catalogue. Public mode maps and assessed findings retain failed criteria, denominators, exact paired examples and study links. All existing catalogue records are preserved.

[Earlier measured results](campaign-lfm-depth-20261127-v1.md) · [Further inquiries](lfm-next-inquiries.md) · [Research notebook](lfm-inquiry-notebook.md).
