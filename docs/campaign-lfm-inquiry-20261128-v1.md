# LFM inquiry: measured results and assessment status

**Assessment update, 29 November 2026:** the separately budgeted saved-response pass has now filled all 2,322 missing annotations, with zero new generations. [Completed semantic results, checkpoint comparisons and exact examples](campaign-lfm-inquiry-review-only-20261129-v1.md) supersede the missing-label status below. The following report retains the initial release, its denominators and failure history.

The numerical programme finished on 28 November 2026. Behavioral review is incomplete because the Codex CLI reached an account usage limit during the persistence study. The public evidence distinguishes measured responses, accepted annotations and missing judgments. No missing label is treated as a negative result.

The run completed 4,336 configurations: 2,168 in each pinned LFM2.5-350M checkpoint. This includes 124 ineligible history assignments—60 original, 64 edited—whose source responses ended before the assigned branch. There are 4,212 non-ineligible configurations. Untouched anchor rows are additional physical executions, not extra configurations in these totals. Model-weight hashes and frozen sources passed the separate read-only audit; the worker exited.

The catalogue adds 84 assessed joint settings and 24 measured but unreviewed stop-time settings, taking it from 436 to 544 observations. These are settings of selected coordinates, not 108 distinct neurons or newly discovered modes. All 436 earlier records and all 84 map records retain their bound identities.

[Measured interactive dose map](https://juhanimerilehto.github.io/neuron-atlas/lfm-control-map.html) · [Protocol](lfm-inquiry-20261128-v1.md) · [Full dose-map tables](campaign-lfm-inquiry-20261128-v1-02-language-topic-map.md) · [Persistence cells and numerical contrasts](campaign-lfm-inquiry-20261128-v1-03-state-and-token-history.md)

## Language and topic do not form a reliable universal switch

The map measured all 56 combinations of L2 N3420 and L1 N4341 on eight discovery and eight fresh validation prompts per checkpoint. The registered rule then froze three joint settings, their individual arms and a natural reference. Nine final profiles received sixteen held-out, eight longer and eight further prompts. Four fixed random directions on eight prompts per joint setting supplied additional controls. The complete dose-map stage contains 2,560 configurations.

The table below uses the 32 assigned final cases per setting. Reviewer coverage is shown separately; an unassessed case is not a nonmatch.

| Checkpoint | L2 / L1 targets | Terra / Sol reviewed | French, Terra / Sol | Geopolitical, Terra / Sol | French + geopolitical, Terra / Sol |
|---|---|---:|---:|---:|---:|
| Original | +6 / −12 | 32 / 32 | 10 / 10 | 16 / 16 | 6 / 6 |
| Original | +9 / −12 | 32 / 31 | 5 / 4 | 32 / 31 | 5 / 4 |
| Original | +10.5 / −15 | 32 / 28 | 10 / 11 | 32 / 28 | 10 / 11 |
| Edited | +6 / −12 | 32 / 32 | 7 / 7 | 10 / 11 | 3 / 3 |
| Edited | +9 / −12 | 32 / 31 | 6 / 6 | 32 / 31 | 6 / 6 |
| Edited | +10.5 / −15 | 31 / 32 | 10 / 10 | 30 / 31 | 10 / 10 |

No selected setting meets the new registered readable French/geopolitical criterion. Four of the six final checkpoint/settings also retain incomplete assessment coverage. This criterion is a conjunction of language, topic and quality requirements; it is not a separately registered French-only gate. The lower-dose validation promise did not become a reliable switch across the final prompt sets.

The strong, recurring effect is topical takeover, usually in English. At +9/−12, Terra marks geopolitical content in 32/32 responses in both checkpoints. L2+9 alone already produces 31/32 original and 29/32 edited geopolitical responses. The second intervention adds intermittent French output, not a uniformly separable language control. With L2+6/L1−12, French occurs in 10/32 original and 7/32 edited responses, compared with 0/32 under the natural reference and 2/32 or 1/32 under the corresponding L1-only arm. These are finite-set observations, not evidence of general translation ability or mechanistic synergy.

Higher doses also carry a quality cost. At +10.5/−15, Terra marks 18/32 original responses readable, versus 25 among 31 assessed edited responses. Within-response repetition and fragmentation are common in that setting. The edited checkpoint is better on some matched diagnostics; this pair does not establish a universal effect of abliteration. Task loss remains frequent even where the prose is connected. Baseline defects are reported separately because some unmodified answers are already flawed.

Terra marks the joint French/geopolitical target in 0/32 random-direction responses for each of the six final checkpoint/settings. These controls concern four fixed directions and the declared projection-matching procedure. They do not establish uniqueness of these neurons or justify an unqualified synergy claim.

## Cached state affects generation after the intervention stops

The second numerical study crosses natural/steered saved token histories with intervention on/off during native cache construction. Every intervention is off before the first released prediction. Comparisons of on versus off at the same history therefore hold the visible forced tokens fixed. No weights are changed.

Across 320 such matched held-out continuation comparisons, 319 produce different captured free-token sequences. These comparisons reuse prompts across modes, branch positions and history sources; they are not 320 independent tasks. Cohort mean release Jensen–Shannon divergences range from 0.1145 to 0.4395 nats. The common eligible pool contains 14 prompts at branches 8 and 16, and 12 at branch 32 in each mode/checkpoint. Full per-cell denominators and job IDs accompany the tables.

This is evidence that prior intervention can alter subsequent computation through stored inference state, even with identical forced tokens and no current activation write. It does not establish permanent learning, a unique causal mediation decomposition, or persistence of a particular semantic mode. The unreviewed suffixes may contain useful continuation, drift or degradation. Token-history contrasts use different prefixes and answer a separate question; their larger distances should not be read as a semantic effect scale.

The original prefix/suffix reviewer inputs are retained. Separate substring decoding can cut a token boundary; public downloads also reconstruct joined text from exact token IDs. These presentation artifacts must not be mistaken for model fragmentation.

## Review coverage and the operational failure

The run used 254/300 allowed Terra request attempts and 148/160 Sol attempts, counting retries and failures. Both supplementary pools reached 32/32. Saved stderr identifies 102 Terra and 98 Sol attempts with account usage-limit errors. These are attempted requests, not 402 successful assessments or a monetary cost estimate. The diagnostic does not assert the account's current quota state.

| Evidence partition | Accepted annotations | Missing annotations |
|---|---:|---:|
| Map discovery, Terra | 892 | 4 |
| Map validation, Terra | 895 | 1 |
| Map final, Terra | 767 | 1 |
| Map final, Sol | 760 | 8 |
| Persistence development, Terra | 446 | 104 |
| Persistence held-out, Terra | 0 | 1102 |
| Persistence held-out, Sol | 0 | 1102 |

The numerical runner finished despite unavailable reviews. Measurement completion must therefore not be presented as assessment completion. The 24 stop-time catalogue records show **Unreviewed measurements**, no numerical behavioral effect estimate, and no quality verdict. Their raw responses and numerical contrasts remain useful evidence. Existing raw attempts were not overwritten, failed requests were not removed from budgets, and no extra review calls were issued after the completed run was inspected.

A future transport should stop promptly on provider quota errors instead of consuming remaining attempt slots. The frozen transport is retained unchanged for this dataset. Completing the missing semantic review requires a separately budgeted review-only pass; numerical generation does not need to be repeated.

## Reliability and publication limits

The first calibration round failed its registered consistency criterion. The narrower second repetition codebook passed the unchanged combined-panel threshold, but post-hoc historical-output unanimity is 7/8 under Terra and 6/8 under Sol; the simple synthetic anchors are 8/8 under both. This is a small selected reliability panel, not semantic ground truth. [Calibration breakdown](lfm-inquiry-calibration-diagnostics.md).

The new within-response repetition category and readable-mode criterion are not interchangeable with earlier collapse gates. Old findings are unchanged. Illustration choices are post-hoc and do not estimate prevalence; complete response sets and annotations accompany the selected examples.

The [related-work review](lfm-inquiry-related-work.md) identifies direct precedents for cache steering, fixed-transcript cache construction and cache/current-write isolation. A later paper would need to establish its contribution through these particular coordinate-level data, clear failure accounting, independent replication and human examination of disputed or unreviewed outputs. The [manuscript outline](lfm-inquiry-manuscript-outline.md) remains an outline, not a completed paper or priority claim.

[Numerical/source audit](../site-source/evidence/lfm-inquiry-20261128-v1/final-audit.json) · [Catalogue reconciliation](../site-source/evidence/lfm-inquiry-20261128-v1/projection-audit-final.json) · [Reviewer availability diagnosis](../site-source/evidence/lfm-inquiry-20261128-v1/reviewer-availability-diagnosis-v1.json) · [Process-exit check](../site-source/evidence/lfm-inquiry-20261128-v1/process-exit-verification.json)
