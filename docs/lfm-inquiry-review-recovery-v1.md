# Pointwise evidence acceptance: versioned transport recovery

The dose-map discovery responses exposed a validity problem in the original transport policy: one unsupported quote could reject a whole bundle of 32 otherwise separately assessed responses. The issue concerned admissibility of annotations, not the model generations. The worker was stopped before any validation jobs or final selection. All 896 completed discovery generations remain bound to their original job IDs, configurations, outputs and baselines.

The semantic rubric remains **lfm-inquiry-ratings.v2**. Its language, topic, coherence and quality definitions, quote checks and calibration thresholds are unchanged. The 56-cell grid, prompts, selection rules, model revisions, decoding and numerical source identities are unchanged. This is an explicitly logged acceptance-policy amendment before validation, not a third rubric version or a reinterpretation of earlier catalogue verdicts.

## Acceptance rules

1. Retain every previously accepted whole-bundle analysis unchanged.
2. For a rejected bundle, inspect raw attempts in chronological order. Before accepting any row, require the matching request/prompt/wire identity, successful process return, completed-turn evidence and no prohibited tool use.
3. Validate each raw row using the exact existing schema, evidence-ID mapping, verbatim quote and nonoverlapping repetition-passage checks. Choose the first individually valid row. Never edit its labels, quote text or scores. Duplicate aliases are rejected rather than selected arbitrarily.
4. Keep invalid rows explicitly missing. Only missing rows may receive a fresh blinded supplementary assessment, in groups of at most 8, with at most two attempts per distinct bundle. Already valid but unfavorable annotations are never reassessed through this recovery.
5. Supplementary requests have a dedicated ceiling of 32 per reviewer, including retries, and also count against the original global 300 Terra/160 Sol ceilings. Original attempts are never reset. If checks or budgets fail, the row stays missing and cannot silently become a negative label or satisfy a complete-review criterion.
6. Do not promote cross-prompt template groups from rejected responses through pointwise extraction. Raw group claims remain retained for inspection. Full accepted bundles remain available in their original form.

For a new bundle, the unchanged transport first tries its normal whole-bundle validation, with at most two attempts. If one whole attempt passes, that winning analysis is retained intact. First-valid-row extraction applies when no whole attempt passes. Thus a second winning whole attempt can contain different judgments from individually valid rows in an earlier rejected attempt; the archive retains both. The recovery does not select labels according to whether they favor the intervention.

An offline diagnosis of already saved discovery bundles found 474 individually valid rows among 512 rows represented in those bundles. Some remaining cases belonged to interrupted requests. These figures describe the saved subset at diagnosis time, not all 896 generated discovery responses or a final response rate. The original bundle failures remain in the archive alongside the pointwise recovery evidence.

## Provenance and recovery

`review-acceptance-recovery-v1.json` binds the new source files and preserved generation hashes. Each accepted row identifies its original bundle, raw attempt, alias, raw-response hash and raw-row hash. IDs are expanded through the saved reference map; label content is unchanged. The independent audit replays admissibility and deterministic first-valid selection, checks supplemental/global ceilings and verifies that all preserved generations remain exact.

The controlled stop and two incomplete requests are recorded separately; incomplete execution evidence is never fabricated as success. `programme_v3` and `guard_v2` retain the original per-stage locks and durable three-invocation ceiling. The resumed map worker is invocation 2. Use `scripts/launch_lfm_inquiry_v3.py` for this recovery, preserving all prior launchers and manifests.

[Frozen study protocol](lfm-inquiry-20261128-v1.md) · [Operations](lfm-inquiry-operations.md) · [Research notebook](lfm-inquiry-notebook.md).
