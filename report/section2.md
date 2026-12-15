## Section 2: Queries, narratives and relevance judgments

All 17 queries are listed below with the survey their facets came from, the narrative written before judging, the disambiguation rules added during it, and a sample of judged documents.

The complete answer key, all 634 judgments across 17 queries, is in the repository at `data/qrels/qrels.json` and in TREC format at `data/qrels/qrels.trec`: https://github.com/shashankJ52/CS6200-Information-Retrieval

**How to read a judgment.** Each document carries a relevance grade (0 not relevant, 1 narrow, 2 substantive) and a facet vector, one bit per gold facet, marking which sub-topics it actually covers. A grade 0 document carries no facets. So `2` with `101` means a substantive paper covering the first and third facets.

Narratives were written before annotation began. Disambiguation rules were added during it, each in response to a specific call that could not be made cleanly from the narrative as written, and once added were applied to every document judged thereafter.

---

### Q01: memory mechanisms for large language model agents

**Facet source.** arXiv:2610.35089, *Learning to Remember: Advances in Memory Mechanisms for Large Language Models*, sections §4-6.

> §2 offers a life-cycle axis (life cycle, storage substrate, system role) that does not partition; facets are the three mechanism families plus the separately treated Benchmarks section. F4 was dropped after an October pilot found one positive in twelve documents, then restored on the instructor's advice that correlation and sparsity observed at that sample size are artifacts of the sample rather than properties of the facet.

**Gold facets**

- **F1 Nonparametric memory** (4 Nonparametric Memory). Information is stored as explicit records outside the model (text, graph, multimodal). The contribution is how those records are built, retrieved, updated, or hosted.
- **F2 Parametric memory** (5 Parametric Memory). Memory is held inside the model's own state: activations and KV cache, or weights and added modules.
- **F3 Memory for agent evolution** (6 Memory for Agent Evolution). Memory is used so an agent's behaviour improves across tasks or episodes, through training, stored procedures, or managed context.
- **F4 Memory evaluation** (7 Benchmarks). The contribution is a benchmark, protocol or measured comparison for assessing memory-augmented systems, rather than a memory mechanism.

**The user.** Someone designing a persistent memory layer for an LLM agent. They have not committed to a mechanism and need the range of options plus a sense of how such systems are evaluated.

**Relevant.** A paper that proposes, analyses or benchmarks a mechanism by which an LLM retains or reuses information across turns, sessions or tasks. Benchmarks and evaluations of agent memory are in scope, including those that use standard retrieval as a baseline against dedicated memory architectures, and comparisons of full-context stuffing against memory systems.

**Not relevant.** Papers that use retrieval or memory as a component without studying the mechanism. Long-context architecture work where extending the window is the contribution and no information crosses a session boundary. KV-cache compression and eviction framed as reducing single-session memory footprint or latency, which belongs to the KV cache query; a cache paper is in scope only where the cache is framed as memory the model recalls from. Parametric knowledge editing such as ROME and MEMIT, which rewrites static world facts rather than retaining experience. Static persona or system-prompt conditioning, which injects a fixed profile with no memory formation, update or consolidation. Dialogue state tracking, which maintains slot values within a single task rather than across sessions. Hardware and serving papers where memory means RAM. Robotics and vision applications where memory is incidental.

**Disambiguation rules**

- F1 vs F2: is what is stored readable as text, graph or media records (F1), or a model-internal representation such as KV entries, activations or weights (F2)? KV cache offloaded to an external store is still F2.
- F1 vs F3: is the contribution the store itself, meaning how records are written and retrieved (F1), or the agent getting better at tasks because of what it stored (F3)? Assign F3 only if improvement over episodes is evaluated.
- F2 vs F3: does the paper write knowledge into weights so it can be recalled later (F2), or train the agent to improve its policy over time (F3)?
- Cross-query: a KV-cache paper belongs here as F2 only if it frames the cache as memory the model recalls from. If it frames the cache as a resource to shrink, it belongs to q12 (KV cache) instead.
- F4 applies only when evaluation methodology is a claimed contribution. Reporting results on existing benchmarks to validate one's own mechanism is not F4.

**Judgments.** 36 documents judged, 29 relevant (28 substantive, 1 narrow), 7 not relevant. Facet coverage: F1 22 / F2 5 / F3 5 / F4 8.

*Support check:* F2 measured 20/20. F1 abundant, F3 adequate. F4 had one positive in a twelve-document pilot; retained to see whether a 25-document pool supports it.

**Sample judgments** (3 relevant of 29, 3 non-relevant of 7)

| arXiv ID | Title | Grade | Facets |
|---|---|---|---|
| 2601.01885 | Agentic Memory: Learning Unified Long-Term and Short-Term Memory Management for Large Language Model Agents | 2 | `1000` |
| 2601.07978 | Cost and Accuracy of Long-Term Memory in Distributed Multi-Agent Systems Based on Large Language Models | 2 | `0001` |
| 2508.13250 | Explicit v.s. Implicit Memory: Exploring Multi-hop Complex Reasoning Over Personalized Information | 2 | `1101` |
| 2412.01857 | Planning from Imagination: Episodic Simulation and Episodic Memory for Vision-and-Language Navigation | 0 | `0000` |
| 2604.12250 | How memory can affect collective and cooperative behaviors in an LLM-Based Social Particle Swarm | 0 | `0000` |
| 2609.06543 | A Unified Policy Architecture (UPA): The Governance Kernel for Enterprise AI Operating Systems | 0 | `0000` |

---

### Q02: efficient multimodal large language model inference

**Facet source.** arXiv:2609.19445, *From Models to Systems: A Comprehensive Survey of Efficient Multimodal Learning*, sections §2-4.

**Gold facets.** **F1** Model  ·  **F2** Algorithm  ·  **F3** System

**The user.** Someone deploying a multimodal model that is too slow or too large. They need to know whether to change the architecture, compress what an existing model computes, or change how it is served.

**Relevant.** A paper whose contribution reduces the computational, memory or latency cost of multimodal inference, at the level of the architecture, the algorithm applied to a trained model, or the serving system. Empirical profiling that attributes cost across the vision encoder, prefill and decode is in scope, since it informs which lever to pull. [...]

**Not relevant.** Papers that improve multimodal accuracy with no efficiency contribution. Training efficiency, where the saving is in pretraining or fine-tuning rather than inference, including work that reduces the number of image-text pairs needed. [...]

**Judgments.** 36 documents judged, 17 relevant (15 substantive, 2 narrow), 19 not relevant. Facet coverage: F1 9 / F2 9 / F3 0.

**Sample judgments** (2 relevant of 17, 2 non-relevant of 19)

| arXiv ID | Title | Grade | Facets |
|---|---|---|---|
| 2505.19201 | DREAM: Drafting with Refined Target Features and Entropy-Adaptive Cross-Attention Fusion for Multimodal Speculative Decoding | 2 | `110` |
| 2505.10526 | MASSV: Multimodal Adaptation and Self-Data Distillation for Speculative Decoding of Vision-Language Models | 2 | `100` |
| 2404.10838 | Dynamic Self-adaptive Multiscale Distillation from Pre-trained Multimodal Large Model for Efficient Cross-modal Representation Learning | 0 | `000` |
| 2502.09854 | Scaling Multimodal Search and Recommendation with Small Language Models via Upside-Down Reinforcement Learning | 0 | `000` |

---

### Q03: question answering over long visual documents

**Facet source.** arXiv:2610.31385, *A Task-Centric Survey of Long-Document Visual Question Answering: Taxonomy, Evolution, and Future Directions*, sections §3.1-3.3.

**Gold facets.** **F1** Document parsing  ·  **F2** Evidence organization and retrieval  ·  **F3** Generation and learning

**The user.** Someone building a system that answers questions about long documents with layout, figures and tables. They need to know where the difficulty sits: converting pages into something a model can read, finding the relevant parts, or generating the answer.

**Relevant.** A paper that contributes to answering questions over documents too long for a single pass, by parsing pages into a usable representation, selecting the relevant evidence, or producing the answer from it. Page retrieval across a collection of documents is in scope where the task is still question answering over document pages, as in visual RAG and multi-document DocVQA. [...]

**Not relevant.** OCR and layout parsing evaluated only as document conversion, with no question answering downstream. Short-document and single-image VQA, where the whole input fits in one pass. [...]

**Judgments.** 35 documents judged, 21 relevant (20 substantive, 1 narrow), 14 not relevant. Facet coverage: F1 2 / F2 18 / F3 14.

**Sample judgments** (2 relevant of 21, 2 non-relevant of 14)

| arXiv ID | Title | Grade | Facets |
|---|---|---|---|
| 2508.00579 | MHier-RAG: Multi-Modal RAG for Visual-Rich Document Question-Answering via Hierarchical and Multi-Granularity Reasoning | 2 | `010` |
| 2604.13579 | MM-Doc-R1: Training Agents for Long Document Visual Question Answering through Multi-turn Reinforcement Learning | 2 | `001` |
| 2404.10652 | ViTextVQA: A Large-Scale Visual Question Answering Dataset and a Novel Multimodal Feature Fusion Method for Vietnamese Text Comprehension in Images | 0 | `000` |
| 2410.19144 | Visual Text Matters: Improving Text-KVQA with Visual Text Entity Knowledge-aware Large Multimodal Assistant | 0 | `000` |

---

### Q04: generating code that renders charts diagrams and interfaces

**Facet source.** arXiv:2606.15932, *Beyond NL2Code: A Structured Survey of Multimodal Code Intelligence*, sections §3-5.

**Gold facets.** **F1** Graphical user interface  ·  **F2** Scientific visualization  ·  **F3** Structured graphics

**The user.** Someone building a system that produces the code behind a visual artifact, from a reference image or from a description. They need to see which output types have been attempted and how each is evaluated.

**Relevant.** A paper that generates code rendering a visual artifact: an interactive interface, a chart or structured document, or a vector graphic or diagram. The input may be an image to reproduce or a textual description; what matters is that the output is code whose result is visual.

**Not relevant.** Text-to-code generation whose output is not a rendered visual, such as general program synthesis or algorithm implementation. GUI agent and automation script generation, where a screenshot produces code that operates an interface rather than code that renders one. [...]

**Judgments.** 38 documents judged, 20 relevant (18 substantive, 2 narrow), 18 not relevant. Facet coverage: F1 6 / F2 12 / F3 8.

**Sample judgments** (2 relevant of 20, 2 non-relevant of 18)

| arXiv ID | Title | Grade | Facets |
|---|---|---|---|
| 2409.19242 | SciDoc2Diagrammer-MAF: Towards Generation of Scientific Diagrams from Documents guided by Multi-Aspect Feedback Refinement | 2 | `001` |
| 2609.26208 | Beyond Static Charts: Can Language and Vision Language Models Generate Interactive Data Visualization Interfaces? | 2 | `110` |
| 2405.03998 | Sketch Then Generate: Providing Incremental User Feedback and Guiding LLM Code Generation through Language-Oriented Code Sketches | 0 | `000` |
| 2511.17869 | The Horcrux: Mechanistically Interpretable Task Decomposition for Detecting and Mitigating Reward Hacking in Embodied AI Systems | 0 | `000` |

---

### Q05: evaluating llms with fewer benchmark questions

**Facet source.** arXiv:2610.18248, *Are We Testing Too Much? A Survey of Benchmark Compression for Efficient Evaluation of Large Language Models*, sections §3-5.

**Gold facets.** **F1** Static benchmark compression  ·  **F2** Adaptive evaluation  ·  **F3** Benchmark analysis and foundations

**The user.** A researcher who wants to know how much benchmark evaluation can be cut without losing the ranking it produces. They are deciding between selecting a fixed subset once and choosing items adaptively per model, and they care whether the reduced evaluation still orders models the way the full suite does.

**Relevant.** A paper that reduces the cost of evaluating language models by selecting which benchmark items to use, deciding when to stop testing, or analysing the measurement properties that make such reduction possible. This includes compressed or distilled versions of existing benchmark suites where the subsetting methodology is the contribution, and foundational analyses of item discrimination, redundancy or low-rank structure in model-by-item matrices.

**Not relevant.** Papers selecting data to train on: coreset selection, data pruning and data mixing share the vocabulary but pick what a model learns from, not what it is tested on. Papers that cut evaluation wall-clock time through quantization, speculative decoding, KV-cache compression or batching rather than by reducing the number of items evaluated. [...]

**Judgments.** 39 documents judged, 4 relevant (2 substantive, 2 narrow), 35 not relevant. Facet coverage: F1 1 / F2 3 / F3 0.

**Sample judgments** (2 relevant of 4, 2 non-relevant of 35)

| arXiv ID | Title | Grade | Facets |
|---|---|---|---|
| 2503.13335 | Reliable and Efficient Amortized Model-based Evaluation | 2 | `010` |
| 2402.14992 | tinyBenchmarks: evaluating LLMs with fewer examples | 2 | `100` |
| 2502.14127 | Which of These Best Describes Multiple Choice Evaluation with LLMs? A) Forced B) Flawed C) Fixable D) All of the Above | 0 | `000` |
| 2503.14996 | Right Answer, Wrong Score: Uncovering the Inconsistencies of LLM Evaluation in Multiple-Choice Question Answering | 0 | `000` |

---

### Q06: training data selection and augmentation for language models

**Facet source.** arXiv:2610.33405, *Data Optimization for LLMs: A Survey*, sections §5.2-5.4.

**Gold facets.** **F1** Data selection  ·  **F2** Data augmentation  ·  **F3** Data reweighting

**The user.** A practitioner assembling a training set for a language model who has more candidate data than compute. They need to know whether to filter it, generate more of it, or reweight what they already have, and which of those gives the most capability per unit of budget.

**Relevant.** A paper whose contribution is an operation on the training data itself: deciding which examples to keep, creating new ones, or changing how much each example or domain contributes during training. This includes released corpora and their construction pipelines where the corpus was built to improve language model training, and online or adaptive methods that select or weight examples during training rather than before it.

**Not relevant.** Papers generating data as a benchmark or an evaluation resource rather than as training material. Papers selecting evaluation items rather than training items. [...]

**Judgments.** 40 documents judged, 25 relevant (20 substantive, 5 narrow), 15 not relevant. Facet coverage: F1 13 / F2 13 / F3 3.

**Sample judgments** (2 relevant of 25, 2 non-relevant of 15)

| arXiv ID | Title | Grade | Facets |
|---|---|---|---|
| 2510.18143 | Learning from Generalization Patterns: An Evaluation-Driven Approach to Enhanced Data Augmentation for Fine-Tuning Small Language Models | 2 | `010` |
| 2412.14809 | ResoFilter: Fine-grained Synthetic Data Filtering for Large Language Models through Data-Parameter Resonance Analysis | 2 | `100` |
| 2410.10756 | Use Random Selection for Now: Investigation of Few-Shot Selection Strategies in LLM-based Text Augmentation for Classification | 0 | `000` |
| 2401.06643 | Effects of diversity incentives on sample diversity and downstream model performance in LLM-based text augmentation | 0 | `000` |

---

### Q07: aggregation strategies in federated learning

**Facet source.** arXiv:2511.22616, *Federated Learning Survey: A Multi-Level Taxonomy of Aggregation Techniques, Experimental Insights, and Future Frontiers*, sections §4.1-4.3.

**Gold facets.** **F1** Heterogeneity and personalization  ·  **F2** Communication efficiency  ·  **F3** Security and privacy

**The user.** Someone building a federated system whose clients differ in data, hardware and trustworthiness. They need to know which aggregation strategies address which problem.

**Relevant.** A paper whose contribution is how client updates are combined, or how clients are selected or their updates prepared, in order to handle heterogeneity, reduce communication, or resist attack and leakage. Peer-to-peer and gossip aggregation is in scope, since the problem of combining updates is the same without a central server. [...]

**Not relevant.** Federated applications in a domain where a standard aggregation rule is used off the shelf. Attack papers that demonstrate poisoning, backdoors or gradient inversion against a standard rule without proposing a defensive aggregation strategy. [...]

**Judgments.** 37 documents judged, 34 relevant (27 substantive, 7 narrow), 3 not relevant. Facet coverage: F1 29 / F2 20 / F3 12.

**Sample judgments** (2 relevant of 34, 2 non-relevant of 3)

| arXiv ID | Title | Grade | Facets |
|---|---|---|---|
| 2605.11010 | A Comparative Study of Federated Learning Aggregation Strategies under Homogeneous and Heterogeneous Data Distributions | 2 | `110` |
| 2403.15263 | Federated Bayesian Deep Learning: The Application of Statistical Aggregation Methods to Bayesian Models | 2 | `110` |
| 2505.10125 | Enhancing the Performance of Global Model by Improving the Adaptability of Local Models in Federated Learning | 0 | `000` |
| 2405.02360 | Holistic Evaluation Metrics: Use Case Sensitive Evaluation Metrics for Federated Learning | 0 | `000` |

---

### Q08: hallucination in large language models causes detection mitigation

**Facet source.** arXiv:2608.26168, *Hallucinations in LLMs: A Lifecycle-Based Survey of Causes, Detection, Mitigation, and Prevention*, sections §3-6.

**Gold facets.** **F1** Causes of hallucination  ·  **F2** Detection of hallucination  ·  **F3** Mitigation of hallucination  ·  **F4** Prevention

**The user.** A researcher deciding how to make a deployed LLM more factual. They need to know why hallucinations occur, how to tell when one has happened, and which interventions act before, during or after generation.

**Relevant.** A paper that explains the mechanisms producing hallucination, detects it after it occurs, corrects a generated output, or changes data or training so it is less likely to occur. Retrieval systems designed specifically to prevent or correct fabrication, such as adaptive or self-triggered retrieval, are in scope. [...]

**Not relevant.** Papers that report a hallucination rate as one metric among many without studying the phenomenon. Multimodal and vision-language object hallucination, which shares the vocabulary but concerns visual grounding. [...]

**Judgments.** 38 documents judged, 30 relevant (30 substantive, 0 narrow), 8 not relevant. Facet coverage: F1 8 / F2 24 / F3 10 / F4 4.

**Sample judgments** (2 relevant of 30, 2 non-relevant of 8)

| arXiv ID | Title | Grade | Facets |
|---|---|---|---|
| 2502.13490 | What are Models Thinking about? Understanding Large Language Model Hallucinations "Psychology" through Model Inner State Analysis | 2 | `1100` |
| 2409.17173 | A Multiple-Fill-in-the-Blank Exam Approach for Enhancing Zero-Resource Hallucination Detection in Large Language Models | 2 | `0100` |
| 2508.00881 | Hallucination Detection and Mitigation with Diffusion in Multi-Variate Time-Series Foundation Models | 0 | `0000` |
| 2604.06165 | HaloProbe: Bayesian Detection and Mitigation of Object Hallucinations in Vision-Language Models | 0 | `0000` |

---

### Q09: attention sinks in transformers

**Facet source.** arXiv:2604.10098, *Attention Sink in Transformers: A Survey on Utilization, Interpretation, and Mitigation*, sections §3-5.

**Gold facets.** **F1** Fundamental utilization  ·  **F2** Mechanistic interpretation  ·  **F3** Strategic mitigation

**The user.** Someone who has noticed that transformer attention concentrates heavily on a few early tokens and wants to know whether to exploit it, explain it, or remove it.

**Relevant.** A paper that studies attention sinks directly: using them for some benefit, explaining why they form, or changing the model so they do not. Streaming and cache methods that retain sink tokens as their mechanism are in scope. [...]

**Not relevant.** Attention sparsity and efficiency work that preserves sink tokens as an implementation detail without studying them. Positional bias work such as lost-in-the-middle and primacy-recency effects, which concerns where in the context a model retrieves from rather than the sink mechanism. [...]

**Judgments.** 38 documents judged, 24 relevant (24 substantive, 0 narrow), 14 not relevant. Facet coverage: F1 6 / F2 24 / F3 6.

**Sample judgments** (2 relevant of 24, 2 non-relevant of 14)

| arXiv ID | Title | Grade | Facets |
|---|---|---|---|
| 2406.15765 | Unveiling and Harnessing Hidden Attention Sinks: Enhancing Large Language Models without Training through Attention Calibration | 2 | `110` |
| 2508.04257 | KVSink: Understanding and Enhancing the Preservation of Attention Sinks in KV Cache Quantization for LLMs | 2 | `110` |
| 2609.02986 | Modern Transformers Are Implicit Hybrids: From Functional Differentiation to Principled Hybrid Architecture Design | 0 | `000` |
| 2605.27458 | Generic Interpretation Approach for Transformer Models Incorporating Heterogenous Attention Structures | 0 | `000` |

---

### Q10: parameter efficient adaptation of language models to new tasks

**Facet source.** arXiv:2610.00928, *Efficient Task Adaptation in Large Language Models: A Survey of Weight-Based, Prompt-Based, and Embedding-Based Adaptations*, sections §3-5.

**Gold facets.** **F1** Weight-based adaptation  ·  **F2** Prompt-based adaptation  ·  **F3** Embedding-based adaptation

**The user.** Someone adapting a frozen or expensive model to a new task without full fine-tuning. They need to know whether to add parameters, optimize the prompt text, or inject a task vector into activations.

**Relevant.** A paper whose contribution adapts a model to a task efficiently, by training or adding a small number of weights, by optimizing the instructions or demonstrations given as input, or by constructing a task representation injected into activations. Quantized adaptation such as QLoRA is in scope where quantization is co-designed to make adaptation feasible. [...]

**Not relevant.** Full fine-tuning, including full-model instruction tuning on instruction datasets. Papers using an off-the-shelf method such as LoRA to adapt a model for some application, without studying the adaptation. [...]

**Judgments.** 38 documents judged, 34 relevant (26 substantive, 8 narrow), 4 not relevant. Facet coverage: F1 33 / F2 1 / F3 2.

**Sample judgments** (2 relevant of 34, 2 non-relevant of 4)

| arXiv ID | Title | Grade | Facets |
|---|---|---|---|
| 2403.08822 | LoRA-SP: Streamlined Partial Parameter Adaptation for Resource-Efficient Fine-Tuning of Large Language Models | 2 | `100` |
| 2501.14859 | Dynamic Adaptation of LoRA Fine-Tuning for Efficient and Task-Specific Optimization of Large Language Models | 2 | `100` |
| 2408.06663 | Amuro and Char: Analyzing the Relationship between Pre-Training and Fine-Tuning of Large Language Models | 0 | `000` |
| 2403.02756 | Role Prompting Guided Domain Adaptation with General Capability Preserve for Large Language Models | 0 | `000` |

---

### Q11: test time scaling for reasoning

**Facet source.** arXiv:2606.08231, *Test-Time Scaling in Multimodal Foundation Models: A Comprehensive Survey of Generation and Reasoning*, sections §3.1-3.3.

**Gold facets.** **F1** Sampling-based methods  ·  **F2** Feedback-based methods  ·  **F3** Search-based methods

**The user.** Someone who has a fixed model and is willing to spend more compute at inference to get better answers. They need to know whether to sample more outputs, score and revise them, or search over partial ones.

**Relevant.** A paper whose contribution is how additional inference-time compute is spent to improve output quality: sampling and selecting among complete outputs, judging or revising outputs, or expanding and pruning partial outputs during generation. Separate verifiers or process reward models scoring one generator's samples are in scope. [...]

**Not relevant.** Inference efficiency, which reduces compute rather than spending more of it. Training that improves capability generally, where the gain is realised in a single pass rather than through inference-time allocation. [...]

**Judgments.** 36 documents judged, 30 relevant (29 substantive, 1 narrow), 6 not relevant. Facet coverage: F1 10 / F2 24 / F3 6.

**Sample judgments** (2 relevant of 30, 2 non-relevant of 6)

| arXiv ID | Title | Grade | Facets |
|---|---|---|---|
| 2502.07803 | Reasoning-as-Logic-Units: Scaling Test-Time Reasoning in Large Language Models Through Logic Unit Alignment | 2 | `010` |
| 2610.31667 | Direct Pass@$k$ Optimization for Thought Pruning: Balancing Quality and Diversity in Test-Time Reasoning | 2 | `001` |
| 2509.04474 | Scaling Up, Speeding Up: A Benchmark of Speculative Decoding for Efficient LLM Test-Time Scaling | 0 | `000` |
| 2608.07968 | Thinking Hard, Not Smart: Reasoning Models Fail to Ration Test-Time Compute Across Questions | 0 | `000` |

---

### Q12: reducing kv cache memory in llm inference

**Facet source.** arXiv:2412.19442, *A Survey on Large Language Model Acceleration based on KV Cache Management*, sections §IV-VI.

**Gold facets.** **F1** Token-level optimization  ·  **F2** Model-level optimization  ·  **F3** System-level optimization

**The user.** An engineer serving a long-context model who is running out of GPU memory. They need to know whether to evict or compress cache entries, change the attention architecture, or manage memory differently at the system level.

**Relevant.** A paper whose contribution reduces the memory cost of the key-value cache, by shrinking what an unchanged model stores, changing the architecture so less is produced, or altering how the cache is stored, scheduled and placed. Streaming and sliding-window methods whose mechanism is capping cache size are in scope, as are context-compression methods such as gist tokens and autoencoding compressors that compress input into a smaller cache representation.

**Not relevant.** Papers using an off-the-shelf cache method to serve some application. Prompt compression that shortens the text before encoding, as opposed to compressing the cache derived from it. [...]

**Judgments.** 39 documents judged, 34 relevant (34 substantive, 0 narrow), 5 not relevant. Facet coverage: F1 28 / F2 2 / F3 17.

**Sample judgments** (2 relevant of 34, 2 non-relevant of 5)

| arXiv ID | Title | Grade | Facets |
|---|---|---|---|
| 2502.04420 | KVTuner: Sensitivity-Aware Layer-Wise Mixed-Precision KV Cache Quantization for Efficient and Nearly Lossless LLM Inference | 2 | `100` |
| 2606.24506 | CrossPool: Efficient Multi-LLM Serving for Cold MoE Models through KV-Cache and Weight Disaggregation | 2 | `001` |
| 2501.08219 | Characterizing LLM Inference Energy-Performance Tradeoffs across Workloads and GPU Scaling | 0 | `000` |
| 2410.03960 | SwiftKV: Fast Prefill-Optimized Inference with Knowledge-Preserving Model Transformation | 0 | `000` |

---

### Q13: treating neural network weights as data for learning

**Facet source.** arXiv:2603.10090, *A Survey of Weight Space Learning: Understanding, Representation, and Generation*, sections §2-4.

**Gold facets.** **F1** Weight space understanding  ·  **F2** Weight space representation  ·  **F3** Weight space generation

**The user.** A researcher who has a large collection of trained models and wants to operate on their weights directly: compare them, predict their behaviour, or generate new ones without training from scratch.

**Relevant.** A paper that treats network weights as the object of study: characterising the structure and symmetries of weight space, learning a representation over weights, or training a model that outputs weights. Permutation-alignment work that merges or compares models by exploiting functional invariance is in scope, as are hypernetworks and generative models that produce task-specific weights or adapter deltas.

**Not relevant.** Model merging and knowledge editing that do not operate through weight-space structure: averaging, task arithmetic on its own, or locating and rewriting individual facts. Activation-space similarity methods such as CKA, SVCCA and model stitching, which compare models through hidden activations on probe data rather than through weight tensors. [...]

**Judgments.** 40 documents judged, 11 relevant (11 substantive, 0 narrow), 29 not relevant. Facet coverage: F1 2 / F2 5 / F3 10.

**Sample judgments** (2 relevant of 11, 2 non-relevant of 29)

| arXiv ID | Title | Grade | Facets |
|---|---|---|---|
| 2601.23181 | Ensuring Semantics in Weights of Implicit Neural Representations through the Implicit Function Theorem | 2 | `001` |
| 2407.00356 | Enhancing Accuracy and Parameter-Efficiency of Neural Representations for Network Parameterization | 2 | `001` |
| 2505.23876 | A comparative analysis of a neural network with calculated weights and a neural network with random generation of weights based on the training dataset size | 0 | `000` |
| 2409.03760 | Rethinking Deep Learning: Propagating Information in Neural Networks without Backpropagation and Statistical Optimization | 0 | `000` |

---

### Q14: using llms to solve optimization problems

**Facet source.** arXiv:2606.15577, *Large Language Models as Optimizers: A Survey of Direct vs. Tool-Augmented Approaches and Their Performance Frontiers*, sections §II-IV.

**Gold facets.** **F1** Direct optimization  ·  **F2** Tool-augmented optimization  ·  **F3** Tool-creating approaches

**The user.** Someone with a hard combinatorial or numerical optimization problem, wondering whether a language model helps. They need to know whether the model should propose solutions itself, drive an existing solver, or write a new algorithm.

**Relevant.** A paper where a language model is applied to an optimization problem, whether by producing candidate solutions directly, by formulating the problem for an external solver, or by generating an algorithm or heuristic that is then evaluated. Natural-language-to-solver formulation is in scope, including work evaluated on formulation or execution accuracy against a known optimum. [...]

**Not relevant.** Optimizing a language model, including training objectives, hyperparameter search and inference efficiency. Prompt optimization as the sole target, which adapts a model rather than solving an optimization problem. [...]

**Judgments.** 39 documents judged, 15 relevant (14 substantive, 1 narrow), 24 not relevant. Facet coverage: F1 6 / F2 8 / F3 2.

**Sample judgments** (2 relevant of 15, 2 non-relevant of 24)

| arXiv ID | Title | Grade | Facets |
|---|---|---|---|
| 2410.04234 | Functional Homotopy: Smoothing Discrete Optimization via Continuous Parameters for LLM Jailbreak Attacks | 2 | `100` |
| 2503.10968 | Combinatorial Optimization for All: Using LLMs to Aid Non-Experts in Improving Optimization Algorithms | 2 | `001` |
| 2508.14995 | Neural Operators Which Certifiably Simultaneously Solve Infinitely Many Convex Programs using Logarithmic Rank and Linear Complexity | 0 | `000` |
| 2503.01129 | Apollo-MILP: An Alternating Prediction-Correction Neural Solving Framework for Mixed-Integer Linear Programming | 0 | `000` |

---

### Q15: negative sampling for training dense retrievers

**Facet source.** arXiv:2603.18005, *Negative Sampling Techniques in Information Retrieval: A Survey*, sections §4.1-4.3.

**Gold facets.** **F1** Sampling techniques  ·  **F2** False negative mitigation  ·  **F3** Data-centric methods

**The user.** Someone training a dense retriever who knows negative choice drives performance. They need to know which sampling regimes exist, what to do about negatives that turn out to be relevant, and when to generate data rather than sample it.

**Relevant.** A paper whose contribution concerns the negative examples used to train a retrieval model: how they are drawn, how false negatives are detected or tolerated, or how training data is created to supply them. Loss modifications are in scope where the objective is the mechanism for tolerating false negatives, such as debiased or weighted contrastive losses. [...]

**Not relevant.** Papers using a standard negative recipe without studying it. Negative sampling in recommender systems and collaborative filtering, which shares the vocabulary but operates on user-item interactions rather than query-document retrieval. [...]

**Judgments.** 36 documents judged, 7 relevant (7 substantive, 0 narrow), 29 not relevant. Facet coverage: F1 6 / F2 2 / F3 3.

**Sample judgments** (2 relevant of 7, 2 non-relevant of 29)

| arXiv ID | Title | Grade | Facets |
|---|---|---|---|
| 2610.35045 | CA-HNM: Constraint-Aware Hard Negative Mining for Dense Retrieval with Structured Domain Models | 2 | `110` |
| 2504.21015 | Don't Retrieve, Generate: Prompting LLMs for Synthetic Training Data in Dense Retrieval | 2 | `001` |
| 2506.01877 | When Should Dense Retrievers Be Updated in Evolving Corpora? Detecting Out-of-Distribution Corpora Using GradNormIR | 0 | `000` |
| 2609.22770 | Parameterized Dense-Sparse Fusion for Hybrid Retrieval: Tuning a Rank-Score Mix on BEIR SciFact with Qdrant | 0 | `000` |

---

### Q16: emotion and mood aware recommender systems

**Facet source.** arXiv:2508.20289, *A Survey of Affective Recommender Systems: Modeling Attitudes, Emotions, and Moods for Personalization*, sections §4-6.

**Gold facets.** **F1** Attitude-aware  ·  **F2** Emotion-aware  ·  **F3** Mood-aware

**The user.** Someone building a recommender that responds to how a user feels rather than only what they clicked. They need to see which affective signals have been used, how each is obtained, and how it is integrated into ranking or retrieval.

**Relevant.** A paper that models a user's affective state — a stable attitude, a transient emotion or a longer-lasting mood — and uses it to produce or rank recommendations. Systems that infer a user's mood and match it against item-level affective properties, such as mood-congruent or iso-principle music retrieval, are in scope because the user's state is modelled.

**Not relevant.** Clinical and diagnostic affect research: depression detection, speech emotion recognition and mood inference from sensors match the vocabulary but recommend nothing. Empathetic dialogue agents that detect emotion to generate comforting responses rather than to rank or retrieve items. [...]

**Judgments.** 33 documents judged, 12 relevant (12 substantive, 0 narrow), 21 not relevant. Facet coverage: F1 5 / F2 11 / F3 9.

**Sample judgments** (2 relevant of 12, 2 non-relevant of 21)

| arXiv ID | Title | Grade | Facets |
|---|---|---|---|
| 2512.10963 | Emotion-Driven Personalized Recommendation for AI-Generated Content Using Multi-Modal Sentiment and Intent Analysis | 2 | `110` |
| 2507.23756 | Improving annotator selection in Active Learning using a mood and fatigue-aware Recommender System | 2 | `001` |
| 2510.05952 | How public datasets constrain the development of diversity-aware news recommender systems, and what law could do about it | 0 | `000` |
| 2508.18092 | Speech-Based Depressive Mood Detection in the Presence of Multiple Sclerosis: A Cross-Corpus and Cross-Lingual Study | 0 | `000` |

---

### Q17: generative recommendation

**Facet source.** arXiv:2510.27157, *A Survey on Generative Recommendation: Data, Model, and Tasks*, sections §3-5.

**Gold facets.** **F1** Data-level  ·  **F2** Model-level  ·  **F3** Task-level

**The user.** A recommender systems researcher weighing whether generative models change how recommendation is done. They need to see where the leverage sits: in the data, in the model, or in the task being reformulated.

**Relevant.** A paper that applies generative modelling to recommendation, whether the contribution is the data, the recommender itself, or the task setting it operates in. Generative here includes LLM-based, diffusion-based and other generative architectures, following the survey's own scope. [...]

**Not relevant.** Discriminative recommenders with no generative component: matrix factorization, two-tower retrieval, standard sequential models. Generative retrieval for ad-hoc document search such as DSI and NCI, which shares the autoregressive and semantic-ID machinery but targets web search rather than user-item recommendation. [...]

**Judgments.** 36 documents judged, 35 relevant (35 substantive, 0 narrow), 1 not relevant. Facet coverage: F1 9 / F2 35 / F3 35.

**Sample judgments** (2 relevant of 35, 1 non-relevant of 1)

| arXiv ID | Title | Grade | Facets |
|---|---|---|---|
| 2504.16454 | Killing Two Birds with One Stone: Unifying Retrieval and Ranking with a Single Generative Recommendation Model | 2 | `011` |
| 2508.14910 | Closing the Performance Gap in Generative Recommenders with Collaborative Tokenization and Efficient Modeling | 2 | `011` |
| 2410.11870 | Post-Userist Recommender Systems : A Manifesto | 0 | `000` |
