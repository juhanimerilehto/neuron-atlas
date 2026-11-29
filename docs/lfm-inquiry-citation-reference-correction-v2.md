# Backend-compatible citation references

The first request under the literal-citation amendment failed before producing an annotation. The backend returned HTTP400 `invalid_json_schema`, explaining that its strict-schema enum literals cannot contain a quote or newline. The worker stopped immediately. That Terra attempt remains logged and consumes one of the same two formatting attempts allowed for its residual slot. No accepted annotation came from it.

This source correction replaces enum values containing source text with short citation IDs. The task prompt, baseline, response, prefix, requested reviewer, medium reasoning and semantic rubric remain unchanged. The exact excerpt collection is the same mechanically generated source text as in the first amendment, now indexed by `Q0`, `Q1`, and so on. `NONE` represents an empty optional quote.

The model returns its semantic fields and citation references under `lfm-citation-id-ratings.v1`. The raw reply is retained. A declared reversible expansion maps those references to the pre-registered source strings, changes no semantic field, and then applies the original `lfm-inquiry-ratings.v2` validator, including nonoverlapping repetition evidence. This resolves references; it does not repair a model's quotation, normalize Unicode or substitute a judgment.

The **180 Terra / 170 Sol overall ceilings stay unchanged**. The two-attempt formatting cap applies across both source versions; the failed HTTP400 request counts. Only the eight slots still missing after the first review pass are eligible. No valid label is submitted again, and no target-model generation is permitted. Every earlier input, request, failure, manifest and overlay is retained and hash-bound.

`lfminquiry/format_recovery_v2.py` is separately source-bound and published before any reference-selection call. The earlier frozen `format_recovery_v1.py` is preserved. Four offline tests check the backend-safe enums, exact reference expansion without semantic changes or raw-reply mutation, rejection of unknown references, and rejection of copied text where a reference is required. These fixture annotations never enter the catalogue.

The combined audit replays both review stages, checks exact source excerpts and original semantic validation, and counts every request against the unchanged limits. This remains retrospective assessment completion with fallible model judges, not a new locked experiment or semantic ground truth.
