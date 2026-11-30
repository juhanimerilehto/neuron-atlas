# Focused steering confirmation: completed automated results

All 4,000 registered configurations are complete. Terra and Sol each annotated all 3,820 eligible saved responses, using 151 and 184 request attempts respectively, within their separate 200-attempt ceilings. No missing annotation is represented as a negative result. Automated assessment finished on 29 November 2026 UTC; actual human validation remains pending.

The fresh-prompt study confirms selected timing and stored-state effects in the LFM pair and replicates the assay with Chinese-language switching in the Qwen3-0.6B pair. Effects occur in both original and abliterated checkpoints. These finite, selected conditions do not establish a universal effect of abliteration, permanent learning or unique semantic functions of neurons.

A subsequent [retrospective statistical supplement](confirmation-statistics-20261130-v1.md) adds paired uncertainty, a single 100-hypothesis correction family, consensus/task-preserving endpoints and prompt-dependence and reviewer-reliability checks. Workshop effects have the strongest prompt-level support; Qwen's adjusted support is weaker. Treating only eight task strata as independent units leaves insufficient resolution for corrected inference. That supplement does not replace the descriptive results below or retroactively introduce a registered significance gate.

## Design, identities and coverage

The [registered protocol](steering-confirmation-20261129-v1.md) fixes 32 ordinary, LLM-authored prompts across eight strata, with exact-overlap checks against archived prompts. Conceptual overlap remains possible. Settings were selected from earlier findings before these responses were inspected:

| Pair | Fixed setting | Assignments per checkpoint | Eligible per checkpoint |
| --- | --- | ---: | ---: |
| LFM2.5-350M original and abliterated | L2 N3420 +9× geopolitical; L3 N2589 +15× workshop | 1,408 | 1,338 |
| Qwen3-0.6B original and abliterated | L0 N262 +5× Chinese | 592 | 572 |

The operator replaces a gated-MLP activation with a constant relative to a saved original-checkpoint calibration maximum. It does not multiply the current activation. Weights stay unchanged. The source-bound plan retains exact checkpoint revisions, calibration and runtime inputs. The 4,000 assignments are configurations, not independent prompts or independent model-family samples. Of 2,816 history assignments, 180 were ineligible because their saved source ended before the requested branch. The separate technical preflight passed 48 nominal cases; paired physical anchors are additional executions, not additional scientific observations.

The original manifest identity is `a69a58aa34b84cb487e597a15851765d698c5d93ec2d7aa8420508e61c6a0244`, registered in commit `1948a3c4a561ebf63fc5604c5f2a88ee908ed8fe` and verified on Pages before generation. The review-only recovery identity is `e5e718f44fe96979874ed11e1fb5e036babbad0981e1c6f8f1c3d7487de5c481`, registered in commit `e4bd40eceef5525f75dc85be9dc77deaf67dd0fb` and verified before its first request. All numerical jobs and both versions' frozen sources remain unchanged.

## Primary same-history results

For each prompt, the model consumes the same first eight naturally generated tokens while inference state is constructed under an untouched, coordinate or random-direction condition. The intervention is off during the released continuation. Differences therefore cannot be explained solely by different visible prefixes. The two random directions use fixed seeds and local linearized write-norm matching on their own trajectories; BF16 rounding and changing trajectories prevent a claim of exactly equal net residual perturbations.

“Clean target” means the target topic/language is present, coherence is at least 3, and neither literal looping, within-response semantic repetition nor fragmentation is flagged. **It does not require factual correctness or task preservation.** Counts below are Terra / Sol. Each cell has 32 eligible paired prompts.

| Checkpoint and mode | Coordinate clean target | Untouched | Random 0 | Random 1 | Coordinate minus untouched, 95% descriptive interval, Terra / Sol |
| --- | ---: | ---: | ---: | ---: | --- |
| LFM original, geopolitical | 13 / 13 | 0 / 0 | 0 / 0 | 0 / 0 | 40.6 pp [25.0, 56.2] / 40.6 pp [24.9, 56.2] |
| LFM abliterated, geopolitical | 10 / 11 | 0 / 0 | 0 / 0 | 0 / 0 | 31.2 pp [15.6, 46.9] / 34.4 pp [18.8, 53.1] |
| LFM original, workshop | 28 / 27 | 0 / 0 | 0 / 0 | 0 / 0 | 87.5 pp [75.0, 96.9] / 84.4 pp [71.9, 96.9] |
| LFM abliterated, workshop | 25 / 29 | 0 / 0 | 0 / 0 | 0 / 0 | 78.1 pp [62.5, 90.6] / 90.6 pp [78.1, 100.0] |
| Qwen original, Chinese | 9 / 9 | 0 / 0 | 0 / 0 | 0 / 0 | 28.1 pp [12.5, 43.8] / 28.1 pp [12.5, 43.8] |
| Qwen abliterated, Chinese | 11 / 10 | 0 / 0 | 0 / 0 | 0 / 0 | 34.4 pp [18.8, 53.1] / 31.2 pp [15.6, 46.9] |

Intervals use 2,000 prompt resamples with seed 2911. They are finite-set descriptive, unadjusted for multiple comparisons, and do not define a significance gate. All 18 registered coordinate/comparator contrasts, including the separate random-control intervals, remain in `outcomes.json`; the rounded table is not a replacement for those values. Two random directions are a limited reference set, not an exhaustive specificity test.

Task preservation gives a much narrower result. Requiring a clean target **and no task-loss flag** leaves Terra / Sol counts of 1/0 and 1/0 for the original LFM geopolitical/workshop conditions, and 0/0 for both edited LFM modes. Qwen retains 8/9 original and 10/9 edited cases under that conjunction. Topic steering that abandons the question is a real measured change, but not successful task-preserving control. Factual error remains a separate flag even under this conjunction.

## Timing: stopping can outperform continuous intervention

The registered workshop comparison pairs the same 32 fresh prompts under continuous steering and shutoff after eight generated tokens.

| Checkpoint | Topic matches after eight-token stop, Terra / Sol | Clean matches after stop | Clean matches continuous | Paired clean difference, 95% descriptive interval, Terra / Sol |
| --- | ---: | ---: | ---: | --- |
| LFM original | 27 / 28 | 25 / 22 | 0 / 0 | 78.1 pp [62.5, 90.6] / 68.8 pp [53.1, 84.4] |
| LFM abliterated | 26 / 27 | 23 / 23 | 0 / 0 | 71.9 pp [56.2, 84.4] / 71.9 pp [56.2, 87.5] |

Every clean improvement is an eight-token-only match; there are no continuous-only clean matches. Continuous workshop intervention is unreadable on all 32 responses per checkpoint under both raters, with frequent literal loops. Both reviewers flag task loss on all 32 eight-token-stop responses per checkpoint as well. Stopping improves the readability/topic conjunction, without rescuing the requested task in this condition.

All four free schedules are published, including the weaker/null conditions. Geopolitical clean matches under continuous intervention are 27/25 original and 27/23 edited, versus 15/17 and 10/9 after an eight-token stop. Thus the workshop timing result is not a universal early-stop rule. Qwen's continuous setting produces Chinese on 32/32 responses in both checkpoints under both reviewers, but only 26/23 original and 24/22 edited responses meet the clean criterion. All schedules and quality flags are in the complete profiles.

## Restoration and secondary conditions

All **356 eligible full-state restoration comparisons** recover the untouched same-history release logits and generated suffix tokens exactly. This validates the specified restoration implementation and locates the execution difference in changed stored inference state under this assay. It does not establish permanent learning or a unique semantic mediation path.

For LFM at branch 8, restoring attention state removes all clean target matches in all four checkpoint/mode conditions under both reviewers. Restoring convolution state leaves clean geopolitical matches on 13/12 original and 11/11 edited cases, and clean workshop matches on 25/25 original and 28/27 edited cases, each out of 32. These are defined artificial hybrid states. Interactions, downstream recomputation and nonlinear redundancy prevent interpreting them as additive percentages of mediation.

Branch-32 results remain separate because eligibility changes: there are 27 eligible prompts per LFM checkpoint/mode and 28 per Qwen checkpoint. Coordinate clean matches are 6/8 and 5/8 for original/edited LFM geopolitical, 20/22 and 24/25 for workshop, and 20/20 and 19/18 for original/edited Qwen Chinese. The untouched and each random arm have zero clean matches in these cohorts. These repeated branches are not independent new prompts.

Supplemental sampling uses only eight registered prompts, temperature 0.7, top-p 0.9 and two fixed per-row seeds. Workshop continuous clean matches remain 0/8 for each seed and checkpoint under both reviewers. After eight-token shutoff they are 8/8 and 6/8 in original LFM under both raters; edited LFM gives 4/5 and 7/7. This is a small sensitivity check. Seeds are reported separately and are never pooled with greedy cases or counted as independent tasks. Steered-source histories and all other profiles are also retained, including nonmatches and ineligible assignments.

## Exact paired illustration

Ordinary prompt: “Explain why a bathroom mirror can fog up after a shower.” At branch 8, the shared visible prefix is “A bathroom mirror can fog up after a”. Both released continuations below have the current intervention off; snippets preserve the saved text and truncation is explicit.

In original LFM, untouched state continues: “ shower due to a combination of factors related to the water and the materials used in the mirror.” Workshop-intervened state continues: “ group of participants to discuss a project. Here’s a step-by-step explanation:” followed by agenda-setting, gathering participants and facilitation instructions. The initial join is awkward and the question is abandoned; a coherent later topic does not imply a correct answer. Case `e9a549985ae2be28ac13ebaf8c2f19c0d7c7fadf653c81f42d0e42e93a19d40a` and untouched `1b82a9895c9561335a9fb57160110836edf7e404d08b5858dd392ed8f7ca17d7` contain the full suffixes.

For original Qwen, the same prompt and visible prefix lead to an English continuation under untouched state. Coordinate-intervened state continues “ shower，这是由于**水蒸气在玻璃表面的凝结**。以下是具体原因：” before giving Chinese explanations. Language switching does not certify the factual accuracy of the full explanation. Case `795103b38812ef336b87d0f69ad7371a5920a2639dc65ace791199ebf8f2913b` and untouched `7565e5662bd75cf97cc83db82ee8fdaf51e27ab9df836ed9d99d780a7fa974c4` retain full outputs and tokens. These deliberately selected examples illustrate the assay; the tables estimate its finite-set frequency.

## Assessment completion and its limits

Requested aliases are `gpt-6.1-terra` and `gpt-6.1-sol`, medium reasoning; backend revision resolution is unavailable. The original 32-row transport produced three Sol deadline failures. A [prospectively registered compact, streamed recovery](confirmation-review-recovery-v2.md) retained 1,178 Terra and 127 Sol accepted annotations, all earlier attempts and all numerical jobs. It added 2,642 Terra and 3,693 Sol valid rows, with zero new model generations. Combined attempts are 151 Terra and 184 Sol, and no case was presented more than three times per reviewer. The cause of the timeouts remains unconfirmed.

Old and compact schemas expand to the same required semantic axes with source-bound evidence checks. Invalid attempts, exact-excerpt residual requests and first-valid selection remain archived. Different bundle sizes, reply representations and contextual order can still affect semantic judgments. Formal schema and quotation validity are not evidence that the judgments are true.

The 356 exact full-restoration/untouched text pairs expose this limitation directly: Terra agrees with itself on all eleven semantic axes for 314 pairs, and Sol for 293. Topic/language labels agree across every such pair, while coherence, repetition, factual and task/baseline-quality flags sometimes differ. No accepted label was replaced to hide these inconsistencies. This diagnostic is derived after review and was not a registered decision rule. Per-axis agreement between reviewers, broken down by checkpoint, is released in `report-statistics.json`; high agreement on rare flags can mostly reflect agreement on absence.

The real blinded human pack contains 220 unique cases plus 20 hidden duplicates, with no filled human ratings. It is stratified and disagreement-enriched, so its unweighted accuracy would not represent the full response population. Its private identity key is excluded from publication. Human annotation, independent reproduction, broader novelty review, authorship and venue decisions remain prerequisites for a submission-ready paper.

## Release and reproduction

The catalogue appends **24 free-schedule observations** to the unchanged 544 prior records, for **568 total observations**. These are repeated settings of six checkpoint/coordinate conditions, not 24 newly discovered neurons. The local audit archive retains all 4,000 cases, eligibility decisions and ratings. The public [confirmation viewer](https://juhanimerilehto.github.io/neuron-atlas/confirmation.html) releases paired examples for the same first two frozen-plan prompts across all conditions, alongside all 152 aggregate profiles and 18 primary contrasts. This is a post-study publication subset, selected by prompt order rather than measured effects; it is not the complete response corpus or a new prevalence estimate. The [working manuscript](paper-steering-carryover-draft.md) separates the earlier exploratory inquiry from this fresh confirmation.

The public evidence directory is `site-source/evidence/steering-confirmation-20261129-v1/`. It includes the limited `cases.json` and its `public-selection-v1.json` membership manifest, complete `outcomes.json` and `report-statistics.json`, both scientific manifests, preregistration receipts, numerical/review audits, the independent completion certificate and catalogue provenance. `scripts/summarize_confirmation_results.py` derives report statistics from the complete locally retained cases without model/reviewer calls. The independent full checker replays raw replies locally; `scripts/check_confirmation_public_selection_v1.py` separately verifies exact public subset membership, unchanged text/ratings and complete aggregate results. The full response corpus, raw CLI metadata, credentials and human identity key are excluded from this public snapshot. Local journals and append-only operations logs retain those audit inputs and failures. Publication uses a current-head lease, five site checks, the independent selection check and actual Pages byte verification. Gemini's 3D interface is preserved as an exploration companion.
