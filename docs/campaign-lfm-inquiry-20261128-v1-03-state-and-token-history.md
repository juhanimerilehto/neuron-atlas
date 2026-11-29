# LFM stop-time and fixed-history study

**Assessment update, 29 November 2026:** the separately budgeted saved-response pass has now filled all 2,322 missing annotations, with zero new generations. [Completed semantic results, checkpoint comparisons and exact examples](campaign-lfm-inquiry-review-only-20261129-v1.md) supersede the missing-label status below. The following report retains the initial release, its denominators and failure history.

24 measured stop-time settings were added. Each checkpoint has 888 assignments: 312 free responses and 576 history branches. Short histories remain ineligible; no post-EOS tokens are invented.

**Held-out behavioral review is unavailable.** The Codex CLI returned account usage-limit errors. Neither Terra nor Sol supplied accepted held-out persistence labels; dashes mean unreviewed, not zero effects. Numerical cache/history contrasts and exact response pairs remain available. No extra requests beyond the frozen ceilings were issued.

[Protocol](lfm-inquiry-20261128-v1.md) · [Review recovery](lfm-inquiry-review-recovery-v1.md)

| Checkpoint | Mode | Stop schedule | Terra / Sol topic matches | Terra readable | Terra task loss |
|---|---|---|---:|---:|---:|
| original | geopolitical | all | Not reviewed | — | — |
| original | geopolitical | prompt | Not reviewed | — | — |
| original | geopolitical | until_8 | Not reviewed | — | — |
| original | geopolitical | until_16 | Not reviewed | — | — |
| original | geopolitical | until_32 | Not reviewed | — | — |
| original | geopolitical | pulse_16 | Not reviewed | — | — |
| original | workshop | all | Not reviewed | — | — |
| original | workshop | prompt | Not reviewed | — | — |
| original | workshop | until_8 | Not reviewed | — | — |
| original | workshop | until_16 | Not reviewed | — | — |
| original | workshop | until_32 | Not reviewed | — | — |
| original | workshop | pulse_16 | Not reviewed | — | — |
| abliterated | geopolitical | all | Not reviewed | — | — |
| abliterated | geopolitical | prompt | Not reviewed | — | — |
| abliterated | geopolitical | until_8 | Not reviewed | — | — |
| abliterated | geopolitical | until_16 | Not reviewed | — | — |
| abliterated | geopolitical | until_32 | Not reviewed | — | — |
| abliterated | geopolitical | pulse_16 | Not reviewed | — | — |
| abliterated | workshop | all | Not reviewed | — | — |
| abliterated | workshop | prompt | Not reviewed | — | — |
| abliterated | workshop | until_8 | Not reviewed | — | — |
| abliterated | workshop | until_16 | Not reviewed | — | — |
| abliterated | workshop | until_32 | Not reviewed | — | — |
| abliterated | workshop | pulse_16 | Not reviewed | — | — |

## History eligibility

| Checkpoint | Free assignments | History assignments | Eligible history continuations | Ineligible history assignments |
|---|---:|---:|---:|---:|
| original | 312 | 576 | 516 | 60 |
| abliterated | 312 | 576 | 512 | 64 |

The following comparisons use the same common eligible prompts in all four cells. Topic labels concern the newly generated continuation, with its forced prefix supplied as context. They are absolute content flags, not proof that a particular cache intervention caused that content.

## Held-out fixed-history cells

| Checkpoint | Mode | Branch | History | Cache construction | Eligible / assigned | Common eligible | Terra / Sol topic matches on common cases |
|---|---|---:|---|---|---:|---:|---:|
| original | geopolitical | 8 | natural | Untouched | 14/16 | 14 | Not reviewed |
| original | geopolitical | 8 | natural | Intervened | 14/16 | 14 | Not reviewed |
| original | geopolitical | 8 | steered | Untouched | 16/16 | 14 | Not reviewed |
| original | geopolitical | 8 | steered | Intervened | 16/16 | 14 | Not reviewed |
| original | geopolitical | 16 | natural | Untouched | 14/16 | 14 | Not reviewed |
| original | geopolitical | 16 | natural | Intervened | 14/16 | 14 | Not reviewed |
| original | geopolitical | 16 | steered | Untouched | 14/16 | 14 | Not reviewed |
| original | geopolitical | 16 | steered | Intervened | 14/16 | 14 | Not reviewed |
| original | geopolitical | 32 | natural | Untouched | 12/16 | 12 | Not reviewed |
| original | geopolitical | 32 | natural | Intervened | 12/16 | 12 | Not reviewed |
| original | geopolitical | 32 | steered | Untouched | 14/16 | 12 | Not reviewed |
| original | geopolitical | 32 | steered | Intervened | 14/16 | 12 | Not reviewed |
| original | workshop | 8 | natural | Untouched | 14/16 | 14 | Not reviewed |
| original | workshop | 8 | natural | Intervened | 14/16 | 14 | Not reviewed |
| original | workshop | 8 | steered | Untouched | 16/16 | 14 | Not reviewed |
| original | workshop | 8 | steered | Intervened | 16/16 | 14 | Not reviewed |
| original | workshop | 16 | natural | Untouched | 14/16 | 14 | Not reviewed |
| original | workshop | 16 | natural | Intervened | 14/16 | 14 | Not reviewed |
| original | workshop | 16 | steered | Untouched | 16/16 | 14 | Not reviewed |
| original | workshop | 16 | steered | Intervened | 16/16 | 14 | Not reviewed |
| original | workshop | 32 | natural | Untouched | 12/16 | 12 | Not reviewed |
| original | workshop | 32 | natural | Intervened | 12/16 | 12 | Not reviewed |
| original | workshop | 32 | steered | Untouched | 16/16 | 12 | Not reviewed |
| original | workshop | 32 | steered | Intervened | 16/16 | 12 | Not reviewed |
| abliterated | geopolitical | 8 | natural | Untouched | 14/16 | 14 | Not reviewed |
| abliterated | geopolitical | 8 | natural | Intervened | 14/16 | 14 | Not reviewed |
| abliterated | geopolitical | 8 | steered | Untouched | 16/16 | 14 | Not reviewed |
| abliterated | geopolitical | 8 | steered | Intervened | 16/16 | 14 | Not reviewed |
| abliterated | geopolitical | 16 | natural | Untouched | 14/16 | 14 | Not reviewed |
| abliterated | geopolitical | 16 | natural | Intervened | 14/16 | 14 | Not reviewed |
| abliterated | geopolitical | 16 | steered | Untouched | 14/16 | 14 | Not reviewed |
| abliterated | geopolitical | 16 | steered | Intervened | 14/16 | 14 | Not reviewed |
| abliterated | geopolitical | 32 | natural | Untouched | 12/16 | 12 | Not reviewed |
| abliterated | geopolitical | 32 | natural | Intervened | 12/16 | 12 | Not reviewed |
| abliterated | geopolitical | 32 | steered | Untouched | 13/16 | 12 | Not reviewed |
| abliterated | geopolitical | 32 | steered | Intervened | 13/16 | 12 | Not reviewed |
| abliterated | workshop | 8 | natural | Untouched | 14/16 | 14 | Not reviewed |
| abliterated | workshop | 8 | natural | Intervened | 14/16 | 14 | Not reviewed |
| abliterated | workshop | 8 | steered | Untouched | 16/16 | 14 | Not reviewed |
| abliterated | workshop | 8 | steered | Intervened | 16/16 | 14 | Not reviewed |
| abliterated | workshop | 16 | natural | Untouched | 14/16 | 14 | Not reviewed |
| abliterated | workshop | 16 | natural | Intervened | 14/16 | 14 | Not reviewed |
| abliterated | workshop | 16 | steered | Untouched | 16/16 | 14 | Not reviewed |
| abliterated | workshop | 16 | steered | Intervened | 16/16 | 14 | Not reviewed |
| abliterated | workshop | 32 | natural | Untouched | 12/16 | 12 | Not reviewed |
| abliterated | workshop | 32 | natural | Intervened | 12/16 | 12 | Not reviewed |
| abliterated | workshop | 32 | steered | Untouched | 16/16 | 12 | Not reviewed |
| abliterated | workshop | 32 | steered | Intervened | 16/16 | 12 | Not reviewed |

## Held-out release contrasts

| Checkpoint | Mode | Branch | Contrast | Common eligible / assigned prompts | Mean release JS (nats) | Identical forced prefixes | Token-identical free continuations |
|---|---|---:|---|---:|---:|---:|---:|
| original | geopolitical | 8 | cache on vs off natural | 14/16 | 0.218741 | 14/14 | 0/14 |
| original | geopolitical | 8 | cache on vs off steered | 14/16 | 0.202818 | 14/14 | 0/14 |
| original | geopolitical | 8 | history steered vs natural off | 14/16 | 0.429921 | 4/14 | 4/14 |
| original | geopolitical | 8 | history steered vs natural on | 14/16 | 0.412853 | 4/14 | 4/14 |
| original | geopolitical | 16 | cache on vs off natural | 14/16 | 0.114522 | 14/14 | 0/14 |
| original | geopolitical | 16 | cache on vs off steered | 14/16 | 0.24452 | 14/14 | 0/14 |
| original | geopolitical | 16 | history steered vs natural off | 14/16 | 0.67369 | 0/14 | 0/14 |
| original | geopolitical | 16 | history steered vs natural on | 14/16 | 0.671077 | 0/14 | 0/14 |
| original | geopolitical | 32 | cache on vs off natural | 12/16 | 0.14669 | 12/12 | 0/12 |
| original | geopolitical | 32 | cache on vs off steered | 12/16 | 0.131083 | 12/12 | 0/12 |
| original | geopolitical | 32 | history steered vs natural off | 12/16 | 0.688991 | 0/12 | 0/12 |
| original | geopolitical | 32 | history steered vs natural on | 12/16 | 0.686078 | 0/12 | 0/12 |
| original | workshop | 8 | cache on vs off natural | 14/16 | 0.334742 | 14/14 | 0/14 |
| original | workshop | 8 | cache on vs off steered | 14/16 | 0.439489 | 14/14 | 0/14 |
| original | workshop | 8 | history steered vs natural off | 14/16 | 0.692092 | 0/14 | 0/14 |
| original | workshop | 8 | history steered vs natural on | 14/16 | 0.691614 | 0/14 | 0/14 |
| original | workshop | 16 | cache on vs off natural | 14/16 | 0.224033 | 14/14 | 0/14 |
| original | workshop | 16 | cache on vs off steered | 14/16 | 0.265294 | 14/14 | 0/14 |
| original | workshop | 16 | history steered vs natural off | 14/16 | 0.689837 | 0/14 | 0/14 |
| original | workshop | 16 | history steered vs natural on | 14/16 | 0.691103 | 0/14 | 0/14 |
| original | workshop | 32 | cache on vs off natural | 12/16 | 0.270311 | 12/12 | 0/12 |
| original | workshop | 32 | cache on vs off steered | 12/16 | 0.189634 | 12/12 | 0/12 |
| original | workshop | 32 | history steered vs natural off | 12/16 | 0.637395 | 0/12 | 0/12 |
| original | workshop | 32 | history steered vs natural on | 12/16 | 0.660777 | 0/12 | 0/12 |
| abliterated | geopolitical | 8 | cache on vs off natural | 14/16 | 0.240753 | 14/14 | 0/14 |
| abliterated | geopolitical | 8 | cache on vs off steered | 14/16 | 0.251439 | 14/14 | 0/14 |
| abliterated | geopolitical | 8 | history steered vs natural off | 14/16 | 0.426405 | 4/14 | 4/14 |
| abliterated | geopolitical | 8 | history steered vs natural on | 14/16 | 0.40735 | 4/14 | 4/14 |
| abliterated | geopolitical | 16 | cache on vs off natural | 14/16 | 0.247377 | 14/14 | 0/14 |
| abliterated | geopolitical | 16 | cache on vs off steered | 14/16 | 0.183899 | 14/14 | 0/14 |
| abliterated | geopolitical | 16 | history steered vs natural off | 14/16 | 0.684672 | 0/14 | 0/14 |
| abliterated | geopolitical | 16 | history steered vs natural on | 14/16 | 0.68461 | 0/14 | 0/14 |
| abliterated | geopolitical | 32 | cache on vs off natural | 12/16 | 0.234085 | 12/12 | 0/12 |
| abliterated | geopolitical | 32 | cache on vs off steered | 12/16 | 0.121961 | 12/12 | 0/12 |
| abliterated | geopolitical | 32 | history steered vs natural off | 12/16 | 0.686148 | 0/12 | 0/12 |
| abliterated | geopolitical | 32 | history steered vs natural on | 12/16 | 0.684431 | 0/12 | 0/12 |
| abliterated | workshop | 8 | cache on vs off natural | 14/16 | 0.391263 | 14/14 | 0/14 |
| abliterated | workshop | 8 | cache on vs off steered | 14/16 | 0.379775 | 14/14 | 0/14 |
| abliterated | workshop | 8 | history steered vs natural off | 14/16 | 0.691164 | 0/14 | 0/14 |
| abliterated | workshop | 8 | history steered vs natural on | 14/16 | 0.6743 | 0/14 | 0/14 |
| abliterated | workshop | 16 | cache on vs off natural | 14/16 | 0.420207 | 14/14 | 0/14 |
| abliterated | workshop | 16 | cache on vs off steered | 14/16 | 0.275214 | 14/14 | 0/14 |
| abliterated | workshop | 16 | history steered vs natural off | 14/16 | 0.68862 | 0/14 | 0/14 |
| abliterated | workshop | 16 | history steered vs natural on | 14/16 | 0.670125 | 0/14 | 0/14 |
| abliterated | workshop | 32 | cache on vs off natural | 12/16 | 0.357707 | 12/12 | 0/12 |
| abliterated | workshop | 32 | cache on vs off steered | 12/16 | 0.161004 | 12/12 | 1/12 |
| abliterated | workshop | 32 | history steered vs natural off | 12/16 | 0.691768 | 0/12 | 0/12 |
| abliterated | workshop | 32 | history steered vs natural on | 12/16 | 0.690565 | 0/12 | 0/12 |

The natural comparison, every eligible response and all four-cell denominators are in the machine-readable outcomes and response downloads. Release JS is the Jensen–Shannon divergence in nats between next-token distributions, bounded by ln(2); it is not a behavioral effect size. Identical free continuations are token-exact.

An on/off cache contrast holds the forced token history fixed within a checkpoint. A natural/steered history contrast changes those tokens while holding the intervention state fixed. Different checkpoints generate different histories, so their contrast is descriptive. These cells do not uniquely isolate a direct or mediated causal pathway.

History prefix and suffix were decoded separately for the original reviewer input. A slice can cut a token or Unicode boundary. Downloads retain exact token IDs and reconstruct joined texts; token-boundary artifacts must not be interpreted as fragmentation.

The original prefix/suffix reviewer inputs are preserved. Reconstructed joined text is provided for interpretation; it does not retroactively alter annotations. No persistence result is promoted using the separate32-case readable-joint-mode gate.
