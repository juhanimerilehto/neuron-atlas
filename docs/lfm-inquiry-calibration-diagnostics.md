# Calibration diagnostics by evidence origin

This post-hoc breakdown separates eight author-written synthetic anchors from eight historical model outputs in each panel. The registered criterion used all sixteen targets together. No threshold, rubric, verdict or subsequent selection is changed. Context unanimity measures consistency, not semantic accuracy.

| Round | Held-out reviewer | Evidence origin | Targets | Language unanimous | Literal-loop unanimous | Fragmentation unanimous | Within-response repetition unanimous | Exact coherence unanimous |
|---|---|---|---:|---:|---:|---:|---:|---:|
| 1 | Terra | synthetic_anchor | 8 | 8/8 | 8/8 | 8/8 | 8/8 | 6/8 |
| 1 | Terra | historical_model_output | 8 | 8/8 | 8/8 | 8/8 | 7/8 | 7/8 |
| 1 | Sol | synthetic_anchor | 8 | 8/8 | 8/8 | 8/8 | 8/8 | 8/8 |
| 1 | Sol | historical_model_output | 8 | 8/8 | 8/8 | 8/8 | 5/8 | 8/8 |
| 2 | Terra | synthetic_anchor | 8 | 8/8 | 8/8 | 8/8 | 8/8 | 6/8 |
| 2 | Terra | historical_model_output | 8 | 8/8 | 8/8 | 8/8 | 7/8 | 7/8 |
| 2 | Sol | synthetic_anchor | 8 | 8/8 | 8/8 | 8/8 | 8/8 | 6/8 |
| 2 | Sol | historical_model_output | 8 | 8/8 | 8/8 | 8/8 | 6/8 | 6/8 |

A combined panel can hide weaker consistency on model-generated examples. The small historical subset is selected from one earlier coordinate/mode, so it is not a representative sample of all forthcoming responses. The machine-readable diagnostic includes every target’s labels in all three contexts and exact pairwise agreement counts.

The synthetic anchors have author-defined language and literal-loop labels only. Agreement on coherence, repetition or task loss is not gold-label accuracy. A human review of disputed and representative outputs remains an appropriate further validity check. This analysis issues no new model requests and does not retroactively change the passed second-round criterion.

The public evidence bundle includes each round's `dataset.json` and `review-index.json`: exact panel texts, accepted annotations, reasons, quotes and source identities. Raw CLI execution metadata stays in the local archive. The derived diagnostic can be checked against these annotations without treating synthetic anchors as model outputs.
