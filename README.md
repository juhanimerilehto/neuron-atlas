# Neuron Atlas

Explore how small language models respond when we change individual neuron activations or the memory they use during a conversation. The catalogue pairs interventions with ordinary prompts, measured outputs and controls.

## [The Surgery Lab](https://juhanimerilehto.github.io/neuron-atlas/lab/index.html)

Explore six studies of memory, attention and self-report. Change checkpoints, compare recorded replies and inspect cases where a score moved but the answer stayed the same. These studies have their own units of analysis and are counted separately from the neuron catalogue.

[Methods and downloadable trials](docs/surgery-lab.md) · [Reproduce the viewer statistics](scripts/check_surgery.mjs)

[Open the interactive atlas](https://juhanimerilehto.github.io/neuron-atlas/) · [Published studies](#published-studies) · [Measurement architecture](docs/architecture.md)

## Browse locally

With Node.js 20 or later, run `node serve.mjs` and open `http://127.0.0.1:8792`. `node scripts/check_public_snapshot.mjs` checks the evidence links and explorer under the GitHub Pages project path.

## Published studies

The public catalogue contains 568 observations across 9 model checkpoints. The paired Qwen 0.6B experiment produced 38 model-specific records across 19 shared coordinates after 914,288 measured configurations, including numerical screening and 34,544 paired generations. Both checkpoints showed language switches and support-oriented reframing. The abliterated checkpoint was more repetitive at several matched settings, with counterexamples where it improved. No primary setting met all prespecified stability criteria under both reviewers; this does not mean the interventions had no behavioral effect. [Qwen model comparison, results and limitations](docs/campaign-paired-qwen06-late-v1.md) · [Protocol and recorded deviations](docs/paired-qwen06-late-v1.md)

The completed Llama comparison screened all 131,072 coordinates in each checkpoint and finished 1,339,424 configurations. It adds 34 observations across 17 shared coordinates, with seven coordinates receiving held-out tests and independent Terra/Sol review. Three model-specific records meet the declared stability criteria: first-person statements in both checkpoints and denial/nonanswer responses in the derivative. These modes frequently abandon the requested task. Unlike the Qwen pair, Llama shows no consistent increase in repetition after abliteration across the eight matched settings. [Llama results and checkpoint differences](docs/campaign-paired-llama32-1b-v1.md) · [Protocol](docs/paired-llama32-1b-v1.md)

The completed LFM2.5-350M comparison screened all 73,728 coordinates in each checkpoint, finished 764,900 configurations and added 30 observations. Group-facilitation framing (L3 N2589, +9x) and abstract progress/collaboration discourse (L5 N4206, +15x) met the declared stability criteria in both checkpoints. Those are four frozen model/coordinate/dose conditions, represented by three passing preferred cards plus an additional qualified setting on one card. The modes frequently abandon the requested task. Diplomatic/military and agricultural takeovers also appear, with quality-limit failures retained. Eight of 15 validation coordinates came through delayed-effect ranking without an early nomination. [LFM results, examples and checkpoint differences](docs/campaign-paired-lfm25-350m-v1.md) · [Protocol](docs/paired-lfm25-350m-v1.md)

The completed dense Granite 4.0-350M survey screened all 57,344 coordinates, finished 307,008 configurations and added 16 observations. L0 N432 at −3x met both reviewers' stability criteria, replacing answers with prompt echoes or assistant instructions. Similar effects also appeared in 11/32 random-direction controls, and baseline defects were common. Other settings produced template-like preambles and document framing but missed quality limits. These are task failures, not evidence of a new personality; Granite has no abliterated comparison in this survey. [Granite results and exact same-prompt examples](docs/campaign-granite40-350m-v1.md) · [Protocol](docs/granite40-350m-v1.md) · [Campaign operations and cross-session handoff](docs/family-campaign-operations.md)

Eight featured Qwen3-1.7B effects have deeper evidence drawers. That earlier sweep screened 172,032 coordinates numerically and advanced 2,240 candidates to behavioral generation in the final sweep. The candidate index publishes one assessed setting per shortlisted coordinate. [Earlier campaign audit](site-source/evidence/extremity-rereview-v1/audit.json)

The LFM depth programme's first prospective study confirms diplomatic/military reframing at L2 N3420, +9x in both checkpoints. Terra and Sol each matched 29/32 fresh responses per checkpoint, with zero collapse flags and no matching random controls; task loss was frequent. The catalogue adds two separately identified confirmation records, preserving the older dose-specific findings. The completed follow-up also tests doses, broader candidates, timing/operators and neuron pairs. [Confirmation results and exact examples](docs/campaign-lfm-depth-20261127-v1-01-confirm-p9.md) · [Frozen plan and research limits](docs/lfm-depth-20261127-v1.md) · [Cross-session operations](docs/lfm-followup-operations.md)

A supplementary [weight comparison](docs/lfm-weight-geometry.md) found 19 changed named tensors out of 148 in the LFM pair. L2 N3420's MLP weights are exactly shared; changes affect later MLP output matrices and attention/convolution output projections. Static vocabulary readouts align with some measured topic shifts, with their limits and full token lists retained. The timing and pair designs reserve edited-matrix regions as well as the confirmed early coordinate; this adaptation preserves their original sizes and ceilings.

The completed [LFM dose study](docs/campaign-lfm-depth-20261127-v1-02-dose-response.md) adds 22 assessed profile records after 7,216 configurations. L2 N3420 +10.5x meets the declared criteria in the edited checkpoint: both reviewers match 31/32 responses, with no collapse flags. The original matches the same 31 prompts but misses the repetition limit under Sol. At +15x both deteriorate. Agricultural takeover is also frequent but fails quality criteria; one discovery-review group remains an explicit gap. These results extend the same geopolitical mode rather than claiming another distinct personality.

The [broader LFM candidate study](docs/campaign-lfm-depth-20261127-v1-03-missed-candidates.md) adds 18 assessed records after 10,096 configurations, with no new setting meeting all stability criteria. It finds intermittent French switching, late question/fragment repetition and abstract drift that also appears under random controls. [Saved-token quality diagnostics](docs/lfm-repetition-diagnostics.md) and a [future inquiry plan](docs/lfm-next-inquiries.md) distinguish measured results from proposed experiments.

The [timing/operator study](docs/campaign-lfm-depth-20261127-v1-04-timing-operators.md) adds 24 assessed records after 13,056 configurations. Prompt-only L3 N2589 +15x turns ordinary arithmetic into meeting documents: Terra and Sol each match 31/32 original responses; edited responses match 30/32 under Terra and 29/32 under Sol. All 32 responses per checkpoint lose the requested task. Terra flags no collapse, while Sol flags all 32 as convergence onto a narrow scenario/template family, independently of readability. None of the final settings meets the complete frozen criteria. The exact examples and disagreement remain visible. The five-study follow-up is complete: 38,560 configurations and 82 assessed records, including 16 pair-study records. Three frozen checkpoint/settings meet both reviewers' criteria; no joint setting does. Pair examples include arithmetic becoming French geopolitical prose where either single arm answers correctly. An identical-output check also found inconsistent quality ratings across reviewer bundles, retained as a limitation. [Complete follow-up results and audit](docs/campaign-lfm-depth-20261127-v1.md) · [Joint-neuron controls and exact examples](docs/campaign-lfm-depth-20261127-v1-05-neuron-pairs.md).

The [LFM language/topic and persistence inquiry](docs/campaign-lfm-inquiry-review-only-20261129-v1.md) completed 4,336 configurations and now has all planned semantic annotations, after a separately budgeted review of saved responses. Its 84 joint-setting and 24 stop-schedule records bring the catalogue to 544 observations. Both checkpoints show topic carryover after steering stops, including same-token-history contrasts with altered cache construction. Workshop steering often works better when stopped early: both reviewers match 16/16 original responses after an eight-token stop versus 0/16 or 1/16 under continuous steering; the edited checkpoint has 13/16 versus 0/16. Topic effects frequently lose the requested task. None of the six selected joint settings meets the French/geopolitical criterion. The completed pass added 2,322 missing annotations, used 101 Terra and 80 Sol request attempts, and generated no new model responses. [Explore the dose map](https://juhanimerilehto.github.io/neuron-atlas/lfm-control-map.html) · [Compare identical-history continuations](https://juhanimerilehto.github.io/neuron-atlas/lfm-persistence.html) · [Research notebook](docs/lfm-inquiry-notebook.md) · [Working manuscript outline](docs/lfm-inquiry-manuscript-outline.md). Historical failures, reviewer disagreements and original projections are retained; synthetic calibration examples are excluded from the catalogue.

The [working manuscript](docs/paper-steering-carryover-draft.md) now includes a completed, separately registered [focused confirmation](docs/campaign-steering-confirmation-20261129-v1.md): 4,000 configurations on 32 fresh ordinary prompts across the LFM and Qwen0.6 original/abliterated pairs. Both reviewers annotated every eligible response, within budget. Same-history tests show selected topic/language carryover after steering stops; untouched and both random-direction arms have zero clean target matches in the primary cohorts. All 356 full-state restorations recover untouched logits and suffix tokens exactly. Early workshop shutoff improves readable topic matches but often loses the task. Reviewer inconsistencies and pending human validation remain explicit. The 24 fresh schedule observations bring the catalogue to **568 observations**, preserving every earlier record; they are repeated settings, not 24 new neurons. [Compare exact responses and controls](https://juhanimerilehto.github.io/neuron-atlas/confirmation.html) · [Protocol](docs/steering-confirmation-20261129-v1.md) · [3D Atlas](https://juhanimerilehto.github.io/neuron-atlas/atlas-3d.html).

The [retrospective statistical supplement](docs/confirmation-statistics-20261130-v1.md) treats the 32 reused prompts as the statistical units and reports all 100 paired hypotheses together, with conservative intervals and prompt-category sensitivity checks. Workshop carryover and early shutoff have the strongest prompt-level evidence; Qwen's adjusted evidence is weaker. Task-preserving LFM control is not supported under both-reviewer agreement, and repetition labels have limited positive agreement. The paper is now version 0.3; human validation and independent reproduction remain pending. Aggregate tables, checked analysis code and scientific figures accompany the report. All 568 catalogue observations and the approved 304-case public example subset are preserved.

## Run the reference worker

The reference campaign uses Windows and Python 3.10, with a compatible CPU or CUDA PyTorch build. Install PyTorch for your hardware, then run the commands below in that environment. The first test exercises intervention and journal semantics using a tiny randomly initialized model. The measured campaign downloads SmolLM2-135M-Instruct, runs a bounded bracket-onset experiment, and writes evidence under `campaigns/` and `dist/`.

```powershell

python -m pip install -r requirements-worker.txt psutil

python worker/test_reference.py

python worker/prepare_model.py

python worker/campaign.py

python scripts/audit_campaign.py

```

[Worker setup and measurement scope](docs/worker.md) · [Codex evidence contract](docs/llm-analysis.md) · [Qwen sweep protocol](docs/exhaust-qwen.md)

`worker/` and `engine/` contain the reference worker, batched inference and Codex analysis adapter. `extreme/`, `wide/`, `deep/`, `exhaust/` and `rereview/` include research implementations from the larger runs. Reproducing those runs requires their full campaign inputs and a separate CUDA and Codex setup. The public snapshot includes selected measurements and audit metadata.

## Catalogue updates

Run experiments off-site. Review each proposed snapshot, keep the exact model revision, intervention, stage, prompt, paired texts and controls, and retain the original case IDs. Keep evidence and its index in the same commit. The Pages workflow validates the snapshot and deploys the static explorer on updates to `main`.

The MIT license covers the project code and documentation. Model checkpoints are obtained separately under their upstream terms. The checked-in examples are experimental model outputs, including some violent language, factual errors and repetition.

