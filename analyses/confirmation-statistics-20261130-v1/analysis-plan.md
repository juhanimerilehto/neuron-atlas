# Retrospective statistical supplement, version 1

Requested 30 November 2026, after the confirmation results and model annotations were inspected. This is a new secondary analysis of immutable saved measurements, not a prospective registration, new experiment, new review or change to the original descriptive decision rules. Keep the original outcomes, catalogue states and accepted annotations unchanged.

## Units and scope

Use all 4,000 local canonical assignments and 3,820 eligible rows. The primary statistical units are the same 32 prompts, grouped into eight task strata of four prompts each. Conditions, branches, seeds, two reviewers and related checkpoints are repeated measurements, not independent sample-size multipliers. Prompts were authored by an LLM and were not probability-sampled. All intervals and tests therefore require explicit hypothetical prompt-sampling assumptions; none establishes representative population performance or a randomized treatment effect.

## Single reported multiplicity family: 100 paired hypotheses

Use the 18 originally specified branch-8 natural-history coordinate/comparator contrasts (six checkpoint/mode cohorts times untouched/random0/random1), plus the two workshop eight-token-stop/continuous contrasts. Each has 32 paired prompts.

Evaluate five endpoint definitions on each contrast, for one 100-test family:

1. Both reviewers independently label a clean target in the same response.
2. Endpoint1 plus neither reviewer flags task loss.
3. Endpoint2 plus neither reviewer flags factual error.
4. Terra clean target alone.
5. Sol clean target alone.

Clean target retains the original meaning: target topic/language, coherence>=3 and no literal loop, within-response semantic repetition or fragmentation. Consensus is agreement of fallible instruments, not human ground truth. Strict endpoints are post-hoc sensitivity measures, not replacements for the original criterion.

Report the complete paired 2x2 tables, risk differences, two-sided exact McNemar/binomial p-values and Holm adjustment over all100 tests together (including redundant controls and zeros). Do not select only favorable endpoints or split the family by rater. Do not turn adjusted p-values into new catalogue qualification gates. Interpret them only under independent prompt-pair and discordance-null assumptions.

## Uncertainty and prompt dependence

Report conservative 95% paired risk-difference intervals by subtracting exact Clopper-Pearson bounds for gain and loss probabilities, allocating alpha/2 to each probability interval. Also report simultaneous intervals using alpha/100 across hypotheses (Bonferroni); they may be conservative. This avoids presenting a zero-width percentile-bootstrap interval at zero successes as evidence of certainty. Give exact marginal95% bounds, including0/32.

Use20,000 paired resamples with a fixed seed20261130: unstratified prompts, within-stratum prompts preserving four per stratum, and whole-stratum block resampling. Reuse draws across contrasts. Include per-stratum gains/losses, leave-one-stratum-out ranges and exact enumeration of all256 sign flips of the eight stratum means. Apply Holm100 again under this alternative cluster-symmetry sensitivity model; it tests the same family under different dependence assumptions, not independent replication. Eight chosen task strata are not random population clusters; describe this as a sensitivity analysis, not distribution-free validation. Do not pool seeds, branches or checkpoints to enlarge n.

## Reliability and coverage

For both reviewers, publish binary contingency tables, observed agreement, positive/negative agreement and Cohen kappa by checkpoint. Report quadratic-weighted kappa for coherence and unweighted kappa for language. Undefined coefficients remain null. For binary kappa, use prompt-cluster bootstrap intervals and report undefined resamples; all repeated conditions for a prompt travel together.

For exact full-restoration/untouched duplicates, compare actual prompt, preceding assistant context, baseline and response before treating them as equivalent semantic inputs (opaque IDs differ). Report within-rater inconsistency, with prompt-cluster uncertainty, not356 independent observations. Preserve all accepted labels. Also report endpoint agreement in the192 primary coordinate responses.

Tabulate branch eligibility by prompt stratum and checkpoint. Branch-32 and sampled-decoding conditions remain secondary, with actual denominators and no imputation across EOS. Report checkpoint differences descriptively on matched prompts; do not attribute them causally to abliteration. Full restoration equality is an implementation check and receives no binomial significance claim.

## Reproducibility and publication

Use the existing system Python numerical/plotting libraries, record versions, input SHA256 values, source hashes and this plan's hash. Add meaningful independent checks of formulas and case pairing. Produce a machine-readable aggregate supplement, reproducible tables and standard scientific figures. Preserve every scientific source/input from the two original manifests.

The prior complete-corpus commit was rejected by automatic approval review. Do not retry it. Publish aggregate statistics, analysis code, figures, paper/report updates and the already approved304-case/two-prompt public subset only. Keep full cases and human identity keys private. Human labels remain unavailable. No new model/reviewer requests or recurring automation are part of this work.

## Primary method references

- Exact paired tests: https://www.statsmodels.org/stable/generated/statsmodels.stats.contingency_tables.mcnemar.html
- Exact binomial intervals: https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.binomtest.html
- Holm adjustment: https://www.statsmodels.org/stable/_modules/statsmodels/stats/multitest.html
- Kappa definitions: https://www.statsmodels.org/stable/generated/statsmodels.stats.inter_rater.cohens_kappa.html
- Resampling assumptions and paired sampling: https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.bootstrap.html
