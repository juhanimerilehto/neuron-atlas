# Related work for the LFM control and persistence inquiry

Source check: 28 November 2026. This focused reading list motivates methodological distinctions. It is not an exhaustive priority search or evidence that the present study is novel. The currently frozen experiments are not changed in response to this reading.

## Activation steering and coordinate clamps

Turner and colleagues introduce ActAdd: steering directions formed from contrasting intermediate activations on prompt pairs, then added during inference. It establishes an important precedent for changing topic and sentiment through activation interventions. The LFM inquiry instead fixes selected gated-MLP coordinates to constant targets measured against saved calibration maxima. An induced mode does not establish that a coordinate normally implements that mode. [Steering Language Models With Activation Engineering, arXiv 2308.10248v5](https://arxiv.org/abs/2308.10248v5).

Panickssery and colleagues average differences between positive/negative examples to form residual-stream directions, and evaluate behavior on both multiple-choice and open-ended tasks. Their intervention is a distributed addition. The present two-coordinate map must therefore identify its operator, location and token schedule explicitly rather than call every intervention a steering vector. [Steering Llama 2 via Contrastive Activation Addition, arXiv 2312.06681v4](https://arxiv.org/abs/2312.06681v4).

## Measurement choices and causal interpretation

Zhang and Nanda show that activation-patching results can depend strongly on the evaluation metric and corruption method. The present inquiry consequently keeps language/topic annotations, task loss, factual flags and next-token distribution distances separate. Its native-cache, forced-history contrast is a defined intervention experiment; it is not a general causal decomposition. [Towards Best Practices of Activation Patching in Language Models: Metrics and Methods, arXiv 2309.16042v2](https://arxiv.org/abs/2309.16042v2).

## Automated assessment

Shi and colleagues study position effects in pairwise and list-wise LLM judging and distinguish repetition stability, position consistency and preference fairness. This supports assessing an evaluator's behavior rather than treating repeated labels as ground truth. Our calibration tests the same target texts in different surrounding bundles; it does not reproduce their position-bias benchmark or establish semantic accuracy. Its failed first round, narrower second rubric and residual disagreements remain visible. [Judging the Judges: A Systematic Study of Position Bias in LLM-as-a-Judge, arXiv 2406.07791v9](https://arxiv.org/abs/2406.07791v9).

## What a later paper would still need

The immediate contribution is an auditable dataset and experimental workflow on selected coordinates in two related checkpoints. A publication claim would require a broader related-work search, independent replication, a human audit of representative and disputed labels, and a clear account of what the new data adds. The current experiment cannot establish prevalence across models, a universal effect of abliteration, or unique functional names for neurons. Those are separate questions, not omitted results.
