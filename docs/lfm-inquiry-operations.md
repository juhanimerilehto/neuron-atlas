# LFM inquiry: durable operations

Run commands from the repository root using the existing `.venv-qwen/Scripts/python.exe`. The programme is `campaigns/lfm-inquiry-20261128-v1`; it is separate from the completed depth programme. Do not reset historical journals, verdicts, manifests or reviewer attempts.

`scripts/run_lfm_inquiry.py` enters the pinned native runtime. `scripts/launch_lfm_inquiry.py programme_v1` launches the finite programme detached, with a log and PID in `.cache/lfm-inquiry-service.json`. The programme runs only its declared studies, resumes content-addressed completed jobs and accepted reviews, and retries an unfinished stage at most three times. The launcher rejects a live recorded process; verify a purported process failure outside the restricted sandbox, which can hide detached processes.

Before GPU measurements, run the independent native preflight, freeze stage plans using `scripts/run_lfm_inquiry.py programme_v1 freeze`, publish their manifests and sources, verify Pages, and write their exact preregistration receipts. Stage02/03 workers refuse to create journals without those receipts. Source/input changes require a separately versioned, auditable recovery, never editing the frozen identity in place.

Read each stage's `status.json` and append-only `events.jsonl`, then real SQLite counts using `mode=ro`. Status can lag a physical batch. The recorded parent log names every child log and PID. Calibration has two bounded rounds, whose source versions and outcomes remain separate. Both rounds use the same global reviewer request ceilings. The first round's failed reliability outcome remains visible.

Raw Codex request metadata, response JSON, execution events, stderr, schema, wire evidence and compact reference maps remain under programme `codex` and `codex-confirm` directories. Do not publish raw CLI metadata or credentials. Invalid references/quotes and tool use must be rejected; preserve failed attempts and unavailable groups. Do not invent missing annotations or treat them as negative findings.

After each measured stage, independently check frozen sources/inputs, exact job IDs and output/baseline tokens, expected counts, review replay, eligibility, exposure clocks and global ceilings. Publish only reconciled findings and explicitly descriptive progress. Use `scripts/prepare_public_update.py`, `.cache/publication-state.json`, current remote head and expected-SHA updates, then `scripts/verify_public_deployment.py` against actual Pages bytes. A local export is not a deployment.

The finite worker exits when all measurements and local audits finish. Catalogue publication and final public verification are separate required completion steps. Final completion must record the raw audit, unchanged model-weight hashes, verified public snapshot and host process exit. No recurring monitoring schedule is created for this programme.
