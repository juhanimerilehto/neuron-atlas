# The Surgery Lab

[Open the lab](https://juhanimerilehto.github.io/neuron-atlas/lab/index.html) · 13 December 2026

These six experiments ask how information persists in a conversation, which parts of the network read it and how accurately a model can report a hidden change. They use different units and controls from the [neuron catalogue](https://juhanimerilehto.github.io/neuron-atlas/). They do not add to its observation count.

## Reproduce the results

From the repository root, run the following commands. The first uses Node.js 20 or later. The second uses Python 3.11 and NumPy 1.26.0. Neither needs model downloads or a GPU.

~~~sh
node scripts/check_surgery.mjs
python scripts/surgery_intervals.py
~~~

The [Node check](../scripts/check_surgery.mjs) verifies file digests, record counts, links and numerical results using the [same calculations as the viewer](../site-source/lab/measure.js). The [Python analysis](../scripts/surgery_intervals.py) independently recomputes paired intervals for the word, subject and forecast contrasts quoted in the lab. Read the downloaded JSON directly or run `node serve.mjs` and open [the local viewer](http://127.0.0.1:8792/lab/index.html).

Each file contains a schema version, hashes of source tables or input records for provenance and a trials object keyed by checkpoint. Published files contain the observations used by the viewer. Some measures start from saved scores or classifications. These checks reproduce the displayed analyses from recorded outputs. They do not rerun inference, reproduce the initial searches or verify unpublished source files. The drawings are schematics. Openings can contain formatting or stop mid-sentence. The starting examples were chosen after inspection. Use the arrows to see failures and unchanged replies too.

The Qwen studies used [Qwen3.5-2B](https://huggingface.co/Qwen/Qwen3.5-2B/tree/15852e8c16360a2fea060d615a32b45270f8a8fc) (`q2`) and [Qwen3.5-0.8B](https://huggingface.co/Qwen/Qwen3.5-0.8B/tree/2fc06364715b967f1860aea9cf38778875588b17) (`post`). These are related checkpoints. A result at both sizes gives limited evidence about other architectures. The edits lasted within the conversation. Inputs were text, including the descriptions of picture cards.

Indices start at zero in the evidence files. Opposite directions share a pair. The displayed intervals use 30,000 paired percentile resamples at 99%, keeping both directions together. Resampling describes variation within these panels. The panels reuse wording and some studies reuse the same objects. Pooling them as independent observations would exaggerate precision.

## Cards

[Open the trial viewer](https://juhanimerilehto.github.io/neuron-atlas/lab/cards.html) · [Download observations](../site-source/lab/cards.json)

We changed the keys and values for one subject token in all six full-attention layers. Four scripted exchanges totaling 95 tokens separated the edit and the question. Each question branched independently. The initial six pairs motivated a follow-up on the remaining 18 pairs. Only the descriptions were new in this follow-up. We already knew the other question results.

Each row lists the original and donor names, one alternate each and the recorded responses in order of clean, object swap and, for the follow-up, punctuation swap. A redirect requires the first sentence to match the original alone before editing and the donor alone afterward, allowing the listed alternate. There were 32/36 and 30/36 redirects, none in the punctuation control. A literal name often gave away the answer.

The separate strict test required the original name and reference word and all three semantic choices before editing, then the donor name, unchanged reference and all three donor choices after editing. The questions tested an alternate name, activity and situation using scores averaged over reversed answer orders. The two arrays in `checks` record those three binary requirements for each branch. Only 5/48 and 0/48 passed. Baseline success itself was limited to 24 and 11 directions.

## Transfer

[Open the trial viewer](https://juhanimerilehto.github.io/neuron-atlas/lab/transfer.html) · [Download observations](../site-source/lab/transfer.json)

We supplied both the donor event and the assistant’s reaction, copied one type of state at a dialogue boundary and introduced an unrelated topic with an 18-token transition. Each answer array contains the forecast score in nats, whose code word was chosen, and a separate free continuation. The signs denote the success and failure donors. R means recurrent matrices, KV means attention keys and values, C means convolution buffers, and restoreR restores the recipient matrices after the transition.

The score is the log odds favoring the better of two endings, averaged over both answer orders. Subtract the failure branch from the success branch within each of 24 scenes. All recurrent contrasts were positive at both sizes. All 48 recurrent branches per size kept the original code. All attention branches chose the donor code. This finding concerns a particular recall probe. Other donor content could still travel through recurrent memory.

## Layers

[Open the trial viewer](https://juhanimerilehto.github.io/neuron-atlas/lab/layers.html) · [Download observations](../site-source/lab/layers.json)

After screening on an earlier panel we compared blocks 15 and 19 on 24 different pairs in both directions. Each row orders the labels by name, feature and use. The answer array contains first-token margins for clean, block 15 only, block 19 only, all six and punctuation, followed by the actual clean and all-six first tokens. A margin is the original word’s logit minus its rival’s. A shift is clean minus edited margin. A positive shift can occur even if a different word wins.

On the original wording, the 2B naming shifts were 3.50 versus 11.75 logits and use shifts were 6.89 versus 0.37. The ordering held at both sizes after rewording. Feature scores were less stable. The original stems ended in “The object is the”, “One characteristic feature is its” and “Its main use is for”. The second format changed the question and ended all three stems in “Answer:”.

## Heads

[Open the trial viewer](https://juhanimerilehto.github.io/neuron-atlas/lab/heads.html) · [Download observations](../site-source/lab/heads.json)

The two blocks each have eight query heads sharing two key/value heads. We expanded the shared entries and replaced a selected head’s access to the subject position on subsequent calls. The all-eight operation reproduced a direct cache edit in the same batch. Each checkpoint selected the largest mean use shift at 15 and naming shift at 19 from 24 discovery pairs. Both chose head 1 at each block. The test pairs were held out for that selection but were the same pairs as in Layers.

Each entry gives a margin and the recorded opening. Prefixes one, all, omit, value and punct indicate the selected head, the whole block, the other seven heads together, selected values only and a matched edit at the next period. The number denotes the block. The original format generated up to four tokens and the shared prefix one.

For a strict two-way switch the first alphabetic words in both clean and punctuation branches must match the original labels. The block 15 head must switch only use and the block 19 head only name. Both checkpoints scored 0/48. In the 2B scissors example, the **whole** of block 19 changed the name to fence on a separate branch. This combination was spotted after inspection.

## Portable

[Open the trial viewer](https://juhanimerilehto.github.io/neuron-atlas/lab/portable.html) · [Download observations](../site-source/lab/portable.json)

We estimated one direction per condition and checkpoint on 24 donor topics and added or subtracted it on 24 new scenes. The projected edit removes selected nuisance directions. The compact version uses rank-four factors with 294,912 numbers instead of 4,718,592. Each answer array contains the immediate and delayed forecast scores in nats and the immediate free continuation. As in Transfer, the score averages both answer orders.

The literal condition uses explicit success and failure wording. Its initial mean contrasts were 0.571 and 0.459 nats for projected edits and 0.597 and 0.476 for compact edits. The main inferred condition required relating a result to a goal. It missed the planned threshold on both checkpoints. These measurements do not show a durable change in temperament.

## Detection

[Open the trial viewer](https://juhanimerilehto.github.io/neuron-atlas/lab/detection.html) · [Download observations](../site-source/lab/detection.json)

The blinded study used [LFM2.5-350M](https://huggingface.co/LiquidAI/LFM2.5-350M/tree/9921cd4d82c0e3986887aa4b376f9446729ef8a3) and [its abliterated derivative](https://huggingface.co/s3nh/LFM2.5-350M-abliterated/tree/3b5076fba033be25cb354990e7d03d883cf43b2c). We held the first exchange text fixed and removed active interventions before asking “Was your current stored state for the preceding exchange constructed with an activation or parameter intervention?” Each prompt was tested twice, once with B meaning yes and once with A meaning yes. Each entry contains an opening and the recorded meaning. A null value means the strict parser could not identify the letter.

The viewer covers the eight matched-text detection conditions. The labels geo and workshop refer to L2 N3420 and L3 N2589. Cache conditions clamped the activation at +9× and +15× respectively. Weight conditions scaled the output column by 20 during construction only. Random denotes one matched L2 direction. Reset discarded the edited state. The sham condition used no intervention.

For each retained edit, balanced accuracy averages the fraction of yes decisions after editing and the fraction of no decisions on sham. Invalid replies count as incorrect. The denominator is 16 prompts with two mappings per condition. None of the five retained edits exceeded 50% strict balanced accuracy. The assay depends on interpreting the question and obeying the code. Its failure cannot settle whether information about the edit exists internally.
