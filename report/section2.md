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

| | Facet | Survey section | Definition |
|---|---|---|---|
| F1 | Nonparametric memory | 4 Nonparametric Memory | Information is stored as explicit records outside the model (text, graph, multimodal). The contribution is how those records are built, retrieved, updated, or hosted. |
| F2 | Parametric memory | 5 Parametric Memory | Memory is held inside the model's own state: activations and KV cache, or weights and added modules. |
| F3 | Memory for agent evolution | 6 Memory for Agent Evolution | Memory is used so an agent's behaviour improves across tasks or episodes, through training, stored procedures, or managed context. |
| F4 | Memory evaluation | 7 Benchmarks | The contribution is a benchmark, protocol or measured comparison for assessing memory-augmented systems, rather than a memory mechanism. |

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

**Relevant results** (4 of 29)

| arXiv ID | Title | Grade | Facets |
|---|---|---|---|
| 2601.01885 | Agentic Memory: Learning Unified Long-Term and Short-Term Memory Management for Large Language Model Agents | 2 | `1000` |
| 2601.07978 | Cost and Accuracy of Long-Term Memory in Distributed Multi-Agent Systems Based on Large Language Models | 2 | `0001` |
| 2508.13250 | Explicit v.s. Implicit Memory: Exploring Multi-hop Complex Reasoning Over Personalized Information | 2 | `1101` |
| 2602.13258 | MAPLE: A Sub-Agent Architecture for Memory, Learning, and Personalization in Agentic AI Systems | 2 | `1010` |

**Non-relevant results** (4 of 7)

| arXiv ID | Title | Grade |
|---|---|---|
| 2412.01857 | Planning from Imagination: Episodic Simulation and Episodic Memory for Vision-and-Language Navigation | 0 |
| 2604.12250 | How memory can affect collective and cooperative behaviors in an LLM-Based Social Particle Swarm | 0 |
| 2609.06543 | A Unified Policy Architecture (UPA): The Governance Kernel for Enterprise AI Operating Systems | 0 |
| 2602.22523 | Cognitive Models and AI Algorithms Provide Templates for Designing Language Agents | 0 |

---

### Q02: efficient multimodal large language model inference

**Facet source.** arXiv:2609.19445, *From Models to Systems: A Comprehensive Survey of Efficient Multimodal Learning*, sections §2-4.

**Gold facets**

| | Facet | Survey section | Definition |
|---|---|---|---|
| F1 | Model | 2 Model | Efficiency is built into the architecture itself: encoder design, built-in sparse or decoding structure, or added adaptation modules. |
| F2 | Algorithm | 3 Algorithm | An existing model's compute is reduced by compressing tokens, weights, or computation. The architecture is not redesigned and the serving infrastructure is not changed. |
| F3 | System | 4 System | How the model is executed and served changes: memory management, device placement, scheduling, or hardware. The model's computation is left unchanged. |

**The user.** Someone deploying a multimodal model that is too slow or too large. They need to know whether to change the architecture, compress what an existing model computes, or change how it is served.

**Relevant.** A paper whose contribution reduces the computational, memory or latency cost of multimodal inference, at the level of the architecture, the algorithm applied to a trained model, or the serving system. Empirical profiling that attributes cost across the vision encoder, prefill and decode is in scope, since it informs which lever to pull. Visual token pruning and merging are in scope whether pitched as efficiency, as accuracy improvement, or as both.

**Not relevant.** Papers that improve multimodal accuracy with no efficiency contribution. Training efficiency, where the saving is in pretraining or fine-tuning rather than inference, including work that reduces the number of image-text pairs needed. Text-only efficiency work with no multimodal component. Diffusion and text-to-image or video generation acceleration, which speeds visual generation rather than multimodal language model inference. Dual-encoder and CLIP retrieval optimization, which speeds cross-modal embedding matching rather than autoregressive generation. Speech, ASR and TTS inference optimization with no multimodal language model. Efficient architectures for vision alone, with no language model. Benchmarks that measure multimodal efficiency without analysing where the cost sits or proposing a method.

**Judgments.** 36 documents judged, 17 relevant (15 substantive, 2 narrow), 19 not relevant. Facet coverage: F1 9 / F2 9 / F3 0.

**Relevant results** (2 of 17)

| arXiv ID | Title | Grade | Facets |
|---|---|---|---|
| 2505.19201 | DREAM: Drafting with Refined Target Features and Entropy-Adaptive Cross-Attention Fusion for Multimodal Speculative Decoding | 2 | `110` |
| 2505.10526 | MASSV: Multimodal Adaptation and Self-Data Distillation for Speculative Decoding of Vision-Language Models | 2 | `100` |

**Non-relevant results** (2 of 19)

| arXiv ID | Title | Grade |
|---|---|---|
| 2404.10838 | Dynamic Self-adaptive Multiscale Distillation from Pre-trained Multimodal Large Model for Efficient Cross-modal Representation Learning | 0 |
| 2502.09854 | Scaling Multimodal Search and Recommendation with Small Language Models via Upside-Down Reinforcement Learning | 0 |

---

### Q03: question answering over long visual documents

**Facet source.** arXiv:2610.31385, *A Task-Centric Survey of Long-Document Visual Question Answering: Taxonomy, Evolution, and Future Directions*, sections §3.1-3.3.

**Gold facets**

| | Facet | Survey section | Definition |
|---|---|---|---|
| F1 | Document parsing | 3.1 Document Parsing | Document pages are converted into a representation a model can consume, such as layout, text, or extracted elements, before any question-specific evidence selection. |
| F2 | Evidence organization and retrieval | 3.2 Evidence Organization and Retrieval | The parts of a long document relevant to a question are selected or structured. How the answer is produced does not change. |
| F3 | Generation and learning | 3.3 Generation and Learning | How the answer is produced from the evidence changes, or how the answering model is trained. |

**The user.** Someone building a system that answers questions about long documents with layout, figures and tables. They need to know where the difficulty sits: converting pages into something a model can read, finding the relevant parts, or generating the answer.

**Relevant.** A paper that contributes to answering questions over documents too long for a single pass, by parsing pages into a usable representation, selecting the relevant evidence, or producing the answer from it. Page retrieval across a collection of documents is in scope where the task is still question answering over document pages, as in visual RAG and multi-document DocVQA. Parsing work is in scope where it is built for and evaluated on downstream document question answering.

**Not relevant.** OCR and layout parsing evaluated only as document conversion, with no question answering downstream. Short-document and single-image VQA, where the whole input fits in one pass. Long-video question answering and frame selection, which shares the long-visual and evidence-selection vocabulary without involving documents. Long-document QA over pre-extracted LaTeX, XML or plain text, such as Qasper, where the input is markup rather than page images. Document summarization and key information extraction, which process long visual documents without answering questions. Multi-page document classification or clustering, which has no QA task. Table and chart understanding on isolated elements rather than within a document. Text-only long-document QA with no visual component.

**Judgments.** 35 documents judged, 21 relevant (20 substantive, 1 narrow), 14 not relevant. Facet coverage: F1 2 / F2 18 / F3 14.

**Relevant results** (2 of 21)

| arXiv ID | Title | Grade | Facets |
|---|---|---|---|
| 2508.00579 | MHier-RAG: Multi-Modal RAG for Visual-Rich Document Question-Answering via Hierarchical and Multi-Granularity Reasoning | 2 | `010` |
| 2604.13579 | MM-Doc-R1: Training Agents for Long Document Visual Question Answering through Multi-turn Reinforcement Learning | 2 | `001` |

**Non-relevant results** (2 of 14)

| arXiv ID | Title | Grade |
|---|---|---|
| 2404.10652 | ViTextVQA: A Large-Scale Visual Question Answering Dataset and a Novel Multimodal Feature Fusion Method for Vietnamese Text Comprehension in Images | 0 |
| 2410.19144 | Visual Text Matters: Improving Text-KVQA with Visual Text Entity Knowledge-aware Large Multimodal Assistant | 0 |

---

### Q04: generating code that renders charts diagrams and interfaces

**Facet source.** arXiv:2606.15932, *Beyond NL2Code: A Structured Survey of Multimodal Code Intelligence*, sections §3-5.

**Gold facets**

| | Facet | Survey section | Definition |
|---|---|---|---|
| F1 | Graphical user interface | 3 Graphical User Interface | Code is generated that renders an interactive application interface (website, mobile application). |
| F2 | Scientific visualization | 4 Scientific Visualization | Code is generated that renders a data or scholarly communication artifact: statistical charts, structured documents, academic presentations, scientific demonstrations. |
| F3 | Structured graphics | 5 Structured Graphics | Code is generated that specifies vector graphics, diagrams, or geometry (SVG, diagrams, CAD). |

**The user.** Someone building a system that produces the code behind a visual artifact, from a reference image or from a description. They need to see which output types have been attempted and how each is evaluated.

**Relevant.** A paper that generates code rendering a visual artifact: an interactive interface, a chart or structured document, or a vector graphic or diagram. The input may be an image to reproduce or a textual description; what matters is that the output is code whose result is visual.

**Not relevant.** Text-to-code generation whose output is not a rendered visual, such as general program synthesis or algorithm implementation. GUI agent and automation script generation, where a screenshot produces code that operates an interface rather than code that renders one. Image-to-3D and inverse CAD, including procedural shaders, which fall outside interfaces, charts, documents and 2D vector graphics. Mathematical expression recognition that converts formula images to LaTeX, which is character recognition rather than artifact generation. Image captioning and visual question answering, which describe rather than reconstruct. Design tools with no code generation. UI understanding and element detection without producing code.

**Judgments.** 38 documents judged, 20 relevant (18 substantive, 2 narrow), 18 not relevant. Facet coverage: F1 6 / F2 12 / F3 8.

**Relevant results** (2 of 20)

| arXiv ID | Title | Grade | Facets |
|---|---|---|---|
| 2409.19242 | SciDoc2Diagrammer-MAF: Towards Generation of Scientific Diagrams from Documents guided by Multi-Aspect Feedback Refinement | 2 | `001` |
| 2609.26208 | Beyond Static Charts: Can Language and Vision Language Models Generate Interactive Data Visualization Interfaces? | 2 | `110` |

**Non-relevant results** (2 of 18)

| arXiv ID | Title | Grade |
|---|---|---|
| 2405.03998 | Sketch Then Generate: Providing Incremental User Feedback and Guiding LLM Code Generation through Language-Oriented Code Sketches | 0 |
| 2511.17869 | The Horcrux: Mechanistically Interpretable Task Decomposition for Detecting and Mitigating Reward Hacking in Embodied AI Systems | 0 |

---

### Q05: evaluating llms with fewer benchmark questions

**Facet source.** arXiv:2610.18248, *Are We Testing Too Much? A Survey of Benchmark Compression for Efficient Evaluation of Large Language Models*, sections §3-5.

> §2.2 Taxonomy Overview confirms all three as taxonomy branches and states each paper receives one primary label. Appendix C.5 covers hybrid and boundary cases and should be consulted when writing the narrative.

**Gold facets**

| | Facet | Survey section | Definition |
|---|---|---|---|
| F1 | Static benchmark compression | 3 Static Benchmark Compression | A reduced set of items is selected once and given to every model evaluated. The set may come from one benchmark or several, and items may be selected by content, by past responses, or by target. |
| F2 | Adaptive evaluation | 4 Adaptive Evaluation | Which items to give, or when to stop, is chosen while a particular model is being evaluated, based on that model's own responses so far. |
| F3 | Benchmark analysis and foundations | 5 Benchmark Analysis and Foundations | The primary contribution is foundational analysis of benchmark evaluation and compression rather than an operational cost-reduction method. No reduced subset and no adaptive procedure is proposed. |

**The user.** A researcher who wants to know how much benchmark evaluation can be cut without losing the ranking it produces. They are deciding between selecting a fixed subset once and choosing items adaptively per model, and they care whether the reduced evaluation still orders models the way the full suite does.

**Relevant.** A paper that reduces the cost of evaluating language models by selecting which benchmark items to use, deciding when to stop testing, or analysing the measurement properties that make such reduction possible. This includes compressed or distilled versions of existing benchmark suites where the subsetting methodology is the contribution, and foundational analyses of item discrimination, redundancy or low-rank structure in model-by-item matrices.

**Not relevant.** Papers selecting data to train on: coreset selection, data pruning and data mixing share the vocabulary but pick what a model learns from, not what it is tested on. Papers that cut evaluation wall-clock time through quantization, speculative decoding, KV-cache compression or batching rather than by reducing the number of items evaluated. Papers replacing human annotation with LLM judges or synthetic test sets, where the saving is in labelling rather than in item count. Prompt compression and few-shot-to-zero-shot reduction, which shorten each item without reducing how many are run. Item response theory or psychometric methodology evaluated solely on human examinees or synthetic response matrices, with no language model under test. Papers proposing a new benchmark that do not address evaluation cost, unless the benchmark is explicitly constructed as a cost-reduced subset of an existing suite. Papers reporting evaluation results without studying the evaluation itself.

**Disambiguation rules**

- F1 vs F2: is the subset fixed before the model is run and then given in full (F1), or updated item by item from that model's responses (F2)? This is the survey's own first-order distinction.
- F1 vs F3: does the paper output a reduced subset (F1), or only analyse past response data (F3)?
- F2 vs F3: for item-response-theory work, does the paper define a procedure that gives items to a model under test (F2), or study measurement properties only (F3)?
- Training data selection is not relevant. Only selection of evaluation items counts. Coreset, data pruning and data mixing papers are non-relevant.
- Classical computerised adaptive testing in education, with no language model under test, is non-relevant.

**Judgments.** 39 documents judged, 4 relevant (2 substantive, 2 narrow), 35 not relevant. Facet coverage: F1 1 / F2 3 / F3 0.

*Support check:* F2 measured 11/20, F1 12/20. F2's noise is classical psychometrics; F1's noise is training data selection. Both need explicit non-relevance criteria.

**Relevant results** (4 of 4)

| arXiv ID | Title | Grade | Facets |
|---|---|---|---|
| 2503.13335 | Reliable and Efficient Amortized Model-based Evaluation | 2 | `010` |
| 2402.14992 | tinyBenchmarks: evaluating LLMs with fewer examples | 2 | `100` |
| 2402.13125 | TreeEval: Benchmark-Free Evaluation of Large Language Models through Tree Planning | 1 | `010` |
| 2604.17842 | QuickScope: Certifying Hard Questions in Dynamic LLM Benchmarks | 1 | `010` |

**Non-relevant results** (4 of 35)

| arXiv ID | Title | Grade |
|---|---|---|
| 2502.14127 | Which of These Best Describes Multiple Choice Evaluation with LLMs? A) Forced B) Flawed C) Fixable D) All of the Above | 0 |
| 2503.14996 | Right Answer, Wrong Score: Uncovering the Inconsistencies of LLM Evaluation in Multiple-Choice Question Answering | 0 |
| 2511.21860 | Improving Score Reliability of Multiple Choice Benchmarks with Consistency Evaluation and Altered Answer Choices | 0 |
| 2511.14295 | AraLingBench A Human-Annotated Benchmark for Evaluating Arabic Linguistic Capabilities of Large Language Models | 0 |

---

### Q06: training data selection and augmentation for language models

**Facet source.** arXiv:2610.33405, *Data Optimization for LLMs: A Survey*, sections §5.2-5.4.

**Gold facets**

| | Facet | Survey section | Definition |
|---|---|---|---|
| F1 | Data selection | 5.2 Data Selection | Which existing examples to keep or drop is decided. No new examples are created and no graded weights are assigned. |
| F2 | Data augmentation | 5.3 Data Augmentation | New or modified training examples are added, whether generated, perturbed, retrieved, or co-annotated. |
| F3 | Data reweighting | 5.4 Data Reweighting | The data is kept but how much each example or domain contributes to training changes. |

**The user.** A practitioner assembling a training set for a language model who has more candidate data than compute. They need to know whether to filter it, generate more of it, or reweight what they already have, and which of those gives the most capability per unit of budget.

**Relevant.** A paper whose contribution is an operation on the training data itself: deciding which examples to keep, creating new ones, or changing how much each example or domain contributes during training. This includes released corpora and their construction pipelines where the corpus was built to improve language model training, and online or adaptive methods that select or weight examples during training rather than before it.

**Not relevant.** Papers generating data as a benchmark or an evaluation resource rather than as training material. Papers selecting evaluation items rather than training items. Deduplication and decontamination work, unless the paper frames the operation as improving training data quality rather than as hygiene or leakage prevention. Privacy, unlearning and PII scrubbing, which filter training data for compliance rather than for downstream capability. Retrieval corpus curation for inference-time context, which selects documents to put in a context window rather than data to train on. Tokenization and vocabulary construction, which change how text is segmented rather than which examples are used. Architecture or optimizer papers that use a standard data recipe without studying it.

**Judgments.** 40 documents judged, 25 relevant (20 substantive, 5 narrow), 15 not relevant. Facet coverage: F1 13 / F2 13 / F3 3.

**Relevant results** (2 of 25)

| arXiv ID | Title | Grade | Facets |
|---|---|---|---|
| 2510.18143 | Learning from Generalization Patterns: An Evaluation-Driven Approach to Enhanced Data Augmentation for Fine-Tuning Small Language Models | 2 | `010` |
| 2412.14809 | ResoFilter: Fine-grained Synthetic Data Filtering for Large Language Models through Data-Parameter Resonance Analysis | 2 | `100` |

**Non-relevant results** (2 of 15)

| arXiv ID | Title | Grade |
|---|---|---|
| 2410.10756 | Use Random Selection for Now: Investigation of Few-Shot Selection Strategies in LLM-based Text Augmentation for Classification | 0 |
| 2401.06643 | Effects of diversity incentives on sample diversity and downstream model performance in LLM-based text augmentation | 0 |

---

### Q07: aggregation strategies in federated learning

**Facet source.** arXiv:2511.22616, *Federated Learning Survey: A Multi-Level Taxonomy of Aggregation Techniques, Experimental Insights, and Future Frontiers*, sections §4.1-4.3.

**Gold facets**

| | Facet | Survey section | Definition |
|---|---|---|---|
| F1 | Heterogeneity and personalization | 4.1 Strategies for Heterogeneity and Personalization Concerns | The method copes with clients that differ in data, system, or model, or tailors the model to individual clients. |
| F2 | Communication efficiency | 4.2 Strategies for Communication Efficiency and Optimization | How much is transmitted, how often, or by how many clients is reduced. |
| F3 | Security and privacy | 4.3 Strategies for Security and Privacy Concerns | The federation is defended against attacks or information leakage, at the clients or during aggregation. |

**The user.** Someone building a federated system whose clients differ in data, hardware and trustworthiness. They need to know which aggregation strategies address which problem.

**Relevant.** A paper whose contribution is how client updates are combined, or how clients are selected or their updates prepared, in order to handle heterogeneity, reduce communication, or resist attack and leakage. Peer-to-peer and gossip aggregation is in scope, since the problem of combining updates is the same without a central server. Systematic empirical comparisons of existing aggregation rules across heterogeneity or attack regimes are in scope.

**Not relevant.** Federated applications in a domain where a standard aggregation rule is used off the shelf. Attack papers that demonstrate poisoning, backdoors or gradient inversion against a standard rule without proposing a defensive aggregation strategy. Federated unlearning, which removes a client's contribution after training rather than combining updates during it. Incentive mechanisms and game-theoretic client participation, which optimize rewards or auctions rather than aggregation. Purely local personalization such as client-side fine-tuning or adapter freezing, which addresses heterogeneity locally and leaves aggregation standard. Distributed training without the federated constraint that data stays local. Differential privacy or secure computation with no federated aggregation component. Benchmark suites and simulation frameworks that provide tooling without an aggregation method or a comparison of existing ones.

**Judgments.** 37 documents judged, 34 relevant (27 substantive, 7 narrow), 3 not relevant. Facet coverage: F1 29 / F2 20 / F3 12.

**Relevant results** (2 of 34)

| arXiv ID | Title | Grade | Facets |
|---|---|---|---|
| 2605.11010 | A Comparative Study of Federated Learning Aggregation Strategies under Homogeneous and Heterogeneous Data Distributions | 2 | `110` |
| 2403.15263 | Federated Bayesian Deep Learning: The Application of Statistical Aggregation Methods to Bayesian Models | 2 | `110` |

**Non-relevant results** (2 of 3)

| arXiv ID | Title | Grade |
|---|---|---|
| 2505.10125 | Enhancing the Performance of Global Model by Improving the Adaptability of Local Models in Federated Learning | 0 |
| 2405.02360 | Holistic Evaluation Metrics: Use Case Sensitive Evaluation Metrics for Federated Learning | 0 |

---

### Q08: hallucination in large language models causes detection mitigation

**Facet source.** arXiv:2608.26168, *Hallucinations in LLMs: A Lifecycle-Based Survey of Causes, Detection, Mitigation, and Prevention*, sections §3-6.

**Gold facets**

| | Facet | Survey section | Definition |
|---|---|---|---|
| F1 | Causes of hallucination | 3 Causes of Hallucination | The paper explains the mechanisms or conditions that produce hallucination (§2.5). |
| F2 | Detection of hallucination | 4 Detection of Hallucination | The paper detects hallucination after it occurs (§2.5). |
| F3 | Mitigation of hallucination | 5 Mitigation of Hallucination | The paper improves or trims a post-generated hallucinated output (§2.5). |
| F4 | Prevention | 6 Prevention of Hallucination | The paper changes upstream data and/or training processes to decrease hallucinations (§2.5). |

**The user.** A researcher deciding how to make a deployed LLM more factual. They need to know why hallucinations occur, how to tell when one has happened, and which interventions act before, during or after generation.

**Relevant.** A paper that explains the mechanisms producing hallucination, detects it after it occurs, corrects a generated output, or changes data or training so it is less likely to occur. Retrieval systems designed specifically to prevent or correct fabrication, such as adaptive or self-triggered retrieval, are in scope. Faithfulness work is in scope where the model asserts something its own reasoning or context does not support, including unfaithful chain-of-thought and context-conflicting rationales.

**Not relevant.** Papers that report a hallucination rate as one metric among many without studying the phenomenon. Multimodal and vision-language object hallucination, which shares the vocabulary but concerns visual grounding. Fact-checking and misinformation verification, where the claim being checked is human-written rather than model-generated. Uncertainty quantification and calibration that measures token confidence or expected calibration error without targeting hallucination; such work is in scope only where the confidence signal is used to detect fabrication. Knowledge editing such as ROME and MEMIT, which updates outdated world facts rather than addressing ungrounded fabrication. General robustness, safety or jailbreak work where hallucination appears in a list of risks. Retrieval pipelines where the contribution is the architecture and reduced hallucination is reported as a benefit. Reasoning and arithmetic errors, where the model computes wrongly rather than asserting something unsupported.

**Judgments.** 38 documents judged, 30 relevant (30 substantive, 0 narrow), 8 not relevant. Facet coverage: F1 8 / F2 24 / F3 10 / F4 4.

**Relevant results** (2 of 30)

| arXiv ID | Title | Grade | Facets |
|---|---|---|---|
| 2502.13490 | What are Models Thinking about? Understanding Large Language Model Hallucinations "Psychology" through Model Inner State Analysis | 2 | `1100` |
| 2409.17173 | A Multiple-Fill-in-the-Blank Exam Approach for Enhancing Zero-Resource Hallucination Detection in Large Language Models | 2 | `0100` |

**Non-relevant results** (2 of 8)

| arXiv ID | Title | Grade |
|---|---|---|
| 2508.00881 | Hallucination Detection and Mitigation with Diffusion in Multi-Variate Time-Series Foundation Models | 0 |
| 2604.06165 | HaloProbe: Bayesian Detection and Mitigation of Object Hallucinations in Vision-Language Models | 0 |

---

### Q09: attention sinks in transformers

**Facet source.** arXiv:2604.10098, *Attention Sink in Transformers: A Survey on Utilization, Interpretation, and Mitigation*, sections §3-5.

**Gold facets**

| | Facet | Survey section | Definition |
|---|---|---|---|
| F1 | Fundamental utilization | 3 Fundamental Utilization of Attention Sink | The sink is exploited as it is and left in place, and something is gained from doing so: sink token preservation, attention redistribution, learnable prefix tokens, sink token repurposing. |
| F2 | Mechanistic interpretation | 4 Mechanistic Interpretation of Attention Sink | Why sinks form is explained, without changing the model: softmax limitations, outlier circuits, implicit attention bias, geometric anchoring. |
| F3 | Strategic mitigation | 5 Strategic Mitigation of Attention Sink | The architecture or pre-training is changed so that the sink is reduced or does not form: gated attention, modified softmax, learnable attention bias, pre-training interventions. |

**The user.** Someone who has noticed that transformer attention concentrates heavily on a few early tokens and wants to know whether to exploit it, explain it, or remove it.

**Relevant.** A paper that studies attention sinks directly: using them for some benefit, explaining why they form, or changing the model so they do not. Streaming and cache methods that retain sink tokens as their mechanism are in scope. Massive-activation and outlier-feature work is in scope where it connects those outliers to attention behaviour, even when the motivation is quantization.

**Not relevant.** Attention sparsity and efficiency work that preserves sink tokens as an implementation detail without studying them. Positional bias work such as lost-in-the-middle and primacy-recency effects, which concerns where in the context a model retrieves from rather than the sink mechanism. Token pruning and prompt compression that drops low-attention tokens by score without examining sink behaviour. Attention-head interpretability on functional heads such as induction or retrieval heads, which analyses concentration on content tokens rather than sinks. Outlier and massive-activation work for quantization that never connects the outliers to attention. Positional encoding papers with no sink component.

**Judgments.** 38 documents judged, 24 relevant (24 substantive, 0 narrow), 14 not relevant. Facet coverage: F1 6 / F2 24 / F3 6.

**Relevant results** (2 of 24)

| arXiv ID | Title | Grade | Facets |
|---|---|---|---|
| 2406.15765 | Unveiling and Harnessing Hidden Attention Sinks: Enhancing Large Language Models without Training through Attention Calibration | 2 | `110` |
| 2508.04257 | KVSink: Understanding and Enhancing the Preservation of Attention Sinks in KV Cache Quantization for LLMs | 2 | `110` |

**Non-relevant results** (2 of 14)

| arXiv ID | Title | Grade |
|---|---|---|
| 2609.02986 | Modern Transformers Are Implicit Hybrids: From Functional Differentiation to Principled Hybrid Architecture Design | 0 |
| 2605.27458 | Generic Interpretation Approach for Transformer Models Incorporating Heterogenous Attention Structures | 0 |

---

### Q10: parameter efficient adaptation of language models to new tasks

**Facet source.** arXiv:2610.00928, *Efficient Task Adaptation in Large Language Models: A Survey of Weight-Based, Prompt-Based, and Embedding-Based Adaptations*, sections §3-5.

> Matches the three paradigms in the title. §2 and Table 1 categorise by where task information is encoded: model weights, input prompts, or embeddings injected into activations. §2 places soft prompting and prefix tuning under learned embedding approaches, citing Lester et al. 2021 and Li & Liang 2021.

**Gold facets**

| | Facet | Survey section | Definition |
|---|---|---|---|
| F1 | Weight-based adaptation | 3 Weight-Based Adaptation | The model is adapted to a task by changing or adding parameters, for one task or several. |
| F2 | Prompt-based adaptation | 4 Prompt-Based Adaptation | The model's weights are frozen. Adaptation is by optimizing the text input, either the instructions or the demonstrations. |
| F3 | Embedding-based adaptation | 5 Embedding-Based Adaptation | The model's weights are frozen and no prompt text is optimized. The task is represented as a vector, either derived from in-context examples or learned. |

**The user.** Someone adapting a frozen or expensive model to a new task without full fine-tuning. They need to know whether to add parameters, optimize the prompt text, or inject a task vector into activations.

**Relevant.** A paper whose contribution adapts a model to a task efficiently, by training or adding a small number of weights, by optimizing the instructions or demonstrations given as input, or by constructing a task representation injected into activations. Quantized adaptation such as QLoRA is in scope where quantization is co-designed to make adaptation feasible. Adapter composition and routing is in scope where the aim is adapting efficiently to new tasks.

**Not relevant.** Full fine-tuning, including full-model instruction tuning on instruction datasets. Papers using an off-the-shelf method such as LoRA to adapt a model for some application, without studying the adaptation. Weight-space task arithmetic and model merging such as TIES and DARE, which combine full fine-tuned weight deltas rather than injecting a representation into activations. Safety and alignment steering, including refusal vectors and preference optimization, which shifts general behaviour rather than adapting to a specific downstream task. Manual prompt engineering and static few-shot guides, with no optimization or learning method. Continual and multi-task learning where the contribution is forgetting or transfer. Pretraining efficiency. Inference-time quantization or caching that does not adapt the model to a task. Retrieval augmentation, which supplies knowledge rather than task specification.

**Disambiguation rules**

- Soft prompts and prefix tuning are F3, not F2. The survey places them under learned embedding approaches (§2). The criterion is where task information physically lives: a soft prompt is a vector injected into activations, never tokenised as text.
- F2 boundary: prompt-based adaptation interacts with the model only through its standard input-output interface (Table 1). Any method requiring access to parameters or internal activations is not F2.
- F1 vs F3: F1 adds or modifies weights, applied at inference as task-specific weights. F3 adds no weights; it injects vectors into activations. LoRA is F1; function vectors and soft prompts are F3.
- 'Task vector' means two things. A difference between weight vectors used for task arithmetic or merging is F1. A vector in activation or embedding space is F3.
- F2 vs F3: does the paper choose or order demonstrations as text (F2), or compress them into a vector that replaces them (F3)?
- Prompt optimization, where an optimizer LLM refines prompt text from feedback, is F2 in this survey.

**Judgments.** 38 documents judged, 34 relevant (26 substantive, 8 narrow), 4 not relevant. Facet coverage: F1 33 / F2 1 / F3 2.

*Support check:* F3 measured 14/20. F1 and F2 abundant. The survey notes embedding methods use roughly 0.1K-130K parameters against LoRA's 3M+, confirming F1 and F3 are distinct categories rather than a spectrum.

**Relevant results** (4 of 34)

| arXiv ID | Title | Grade | Facets |
|---|---|---|---|
| 2403.08822 | LoRA-SP: Streamlined Partial Parameter Adaptation for Resource-Efficient Fine-Tuning of Large Language Models | 2 | `100` |
| 2501.14859 | Dynamic Adaptation of LoRA Fine-Tuning for Efficient and Task-Specific Optimization of Large Language Models | 2 | `100` |
| 2502.04700 | EigenLoRAx: Recycling Adapters to Find Principal Subspaces for Resource-Efficient Adaptation and Inference | 2 | `100` |
| 2505.20154 | UORA: Uniform Orthogonal Reinitialization Adaptation in Parameter-Efficient Fine-Tuning of Large Models | 2 | `100` |

**Non-relevant results** (4 of 4)

| arXiv ID | Title | Grade |
|---|---|---|
| 2408.06663 | Amuro and Char: Analyzing the Relationship between Pre-Training and Fine-Tuning of Large Language Models | 0 |
| 2403.02756 | Role Prompting Guided Domain Adaptation with General Capability Preserve for Large Language Models | 0 |
| 2410.16006 | Exploring Continual Fine-Tuning for Enhancing Language Ability in Large Language Model | 0 |
| 2403.09162 | Unveiling the Generalization Power of Fine-Tuned Large Language Models | 0 |

---

### Q11: test time scaling for reasoning

**Facet source.** arXiv:2606.08231, *Test-Time Scaling in Multimodal Foundation Models: A Comprehensive Survey of Generation and Reasoning*, sections §3.1-3.3.

**Gold facets**

| | Facet | Survey section | Definition |
|---|---|---|---|
| F1 | Sampling-based methods | 3.1 Sampling-based Methods | Several complete outputs are generated independently and one is selected or aggregated: best-of-N, majority voting. |
| F2 | Feedback-based methods | 3.2 Feedback-based Methods | The contribution is the signal that judges outputs, or the use of that signal to revise them: reward models, iterative refinement. |
| F3 | Search-based methods | 3.3 Search-based Methods | Partial outputs are expanded and pruned during generation: beam search, tree search, heuristic and adaptive search. |

**The user.** Someone who has a fixed model and is willing to spend more compute at inference to get better answers. They need to know whether to sample more outputs, score and revise them, or search over partial ones.

**Relevant.** A paper whose contribution is how additional inference-time compute is spent to improve output quality: sampling and selecting among complete outputs, judging or revising outputs, or expanding and pruning partial outputs during generation. Separate verifiers or process reward models scoring one generator's samples are in scope. Training that specifically teaches a model to allocate more inference compute, such as learned self-correction, backtracking or extended reasoning traces, is in scope even though the mechanism is trained.

**Not relevant.** Inference efficiency, which reduces compute rather than spending more of it. Training that improves capability generally, where the gain is realised in a single pass rather than through inference-time allocation. Test-time training and adaptation, which updates weights on test inputs rather than keeping the model fixed. Standard decoding heuristics such as beam search, top-p and contrastive decoding, which operate over partial outputs without studying compute-scaling trade-offs. Single-pass prompting techniques such as zero-shot chain-of-thought, which elicit longer outputs without a sampling, verification or search strategy. Standalone reward model and verifier benchmarks that evaluate scoring in isolation without applying it to test-time scaling. Agentic pipelines where tool use and planning are the contribution rather than compute allocation. Ensembling outputs from several different models, as opposed to repeated sampling from one.

**Judgments.** 36 documents judged, 30 relevant (29 substantive, 1 narrow), 6 not relevant. Facet coverage: F1 10 / F2 24 / F3 6.

**Relevant results** (2 of 30)

| arXiv ID | Title | Grade | Facets |
|---|---|---|---|
| 2502.07803 | Reasoning-as-Logic-Units: Scaling Test-Time Reasoning in Large Language Models Through Logic Unit Alignment | 2 | `010` |
| 2610.31667 | Direct Pass@$k$ Optimization for Thought Pruning: Balancing Quality and Diversity in Test-Time Reasoning | 2 | `001` |

**Non-relevant results** (2 of 6)

| arXiv ID | Title | Grade |
|---|---|---|
| 2509.04474 | Scaling Up, Speeding Up: A Benchmark of Speculative Decoding for Efficient LLM Test-Time Scaling | 0 |
| 2608.07968 | Thinking Hard, Not Smart: Reasoning Models Fail to Ration Test-Time Compute Across Questions | 0 |

---

### Q12: reducing kv cache memory in llm inference

**Facet source.** arXiv:2412.19442, *A Survey on Large Language Model Acceleration based on KV Cache Management*, sections §IV-VI.

**Gold facets**

| | Facet | Survey section | Definition |
|---|---|---|---|
| F1 | Token-level optimization | IV Token-level Optimization | The KV cache of an unchanged model is shrunk by deciding which entries to keep, how much budget each layer or head gets, or how entries are merged, quantized, or decomposed. |
| F2 | Model-level optimization | V Model-level Optimization | The model's attention or architecture is changed so that it produces less KV cache in the first place: attention grouping and sharing, architecture alteration, non-Transformer architectures. |
| F3 | System-level optimization | VI System-level Optimization | How the cache is stored, scheduled, and placed on hardware changes, while its contents are left unchanged. |

**The user.** An engineer serving a long-context model who is running out of GPU memory. They need to know whether to evict or compress cache entries, change the attention architecture, or manage memory differently at the system level.

**Relevant.** A paper whose contribution reduces the memory cost of the key-value cache, by shrinking what an unchanged model stores, changing the architecture so less is produced, or altering how the cache is stored, scheduled and placed. Streaming and sliding-window methods whose mechanism is capping cache size are in scope, as are context-compression methods such as gist tokens and autoencoding compressors that compress input into a smaller cache representation.

**Not relevant.** Papers using an off-the-shelf cache method to serve some application. Prompt compression that shortens the text before encoding, as opposed to compressing the cache derived from it. IO-aware attention kernels such as FlashAttention, which reduce the intermediate attention matrix and memory bandwidth rather than the stored cache. Speculative decoding and draft-model serving, which target latency and often leave cache size unchanged or larger. Activation quantization such as SmoothQuant, which quantizes transient layer activations rather than stored keys and values. Parameter pruning, layer dropping and distillation, which reduce parameter count and FLOPs. Training-time memory optimization such as gradient checkpointing or activation recomputation. Long-context work that extends the window without addressing cache cost. Agent memory work where the cache is framed as something the model recalls from rather than a resource to shrink, which belongs to the agent memory query.

**Judgments.** 39 documents judged, 34 relevant (34 substantive, 0 narrow), 5 not relevant. Facet coverage: F1 28 / F2 2 / F3 17.

**Relevant results** (2 of 34)

| arXiv ID | Title | Grade | Facets |
|---|---|---|---|
| 2502.04420 | KVTuner: Sensitivity-Aware Layer-Wise Mixed-Precision KV Cache Quantization for Efficient and Nearly Lossless LLM Inference | 2 | `100` |
| 2606.24506 | CrossPool: Efficient Multi-LLM Serving for Cold MoE Models through KV-Cache and Weight Disaggregation | 2 | `001` |

**Non-relevant results** (2 of 5)

| arXiv ID | Title | Grade |
|---|---|---|
| 2501.08219 | Characterizing LLM Inference Energy-Performance Tradeoffs across Workloads and GPU Scaling | 0 |
| 2410.03960 | SwiftKV: Fast Prefill-Optimized Inference with Knowledge-Preserving Model Transformation | 0 |

---

### Q13: treating neural network weights as data for learning

**Facet source.** arXiv:2603.10090, *A Survey of Weight Space Learning: Understanding, Representation, and Generation*, sections §2-4.

**Gold facets**

| | Facet | Survey section | Definition |
|---|---|---|---|
| F1 | Weight space understanding | 2 Weight Space Understanding | Symmetries of weight space are characterized (functional invariance, functional equivariance) and exploited directly on the weights. No encoder or generator over weights is trained. |
| F2 | Weight space representation | 3 Weight Space Representation | Trained networks' weights are encoded into a representation, which is used to predict behavior, retrieve models, or edit them. |
| F3 | Weight space generation | 4 Weight Space Generation | A network is trained that outputs new weights: hypernetworks, generative models. |

**The user.** A researcher who has a large collection of trained models and wants to operate on their weights directly: compare them, predict their behaviour, or generate new ones without training from scratch.

**Relevant.** A paper that treats network weights as the object of study: characterising the structure and symmetries of weight space, learning a representation over weights, or training a model that outputs weights. Permutation-alignment work that merges or compares models by exploiting functional invariance is in scope, as are hypernetworks and generative models that produce task-specific weights or adapter deltas.

**Not relevant.** Model merging and knowledge editing that do not operate through weight-space structure: averaging, task arithmetic on its own, or locating and rewriting individual facts. Activation-space similarity methods such as CKA, SVCCA and model stitching, which compare models through hidden activations on probe data rather than through weight tensors. Mechanistic interpretability and circuit discovery, which reverse-engineer what particular weights compute rather than treating a weight set as a structured object. Loss landscape and optimization trajectory visualisation, which plots surfaces along chosen directions without learning a representation over weights or characterising symmetries. Initialization schemes and weight regularizers, which shape weights during training rather than studying trained ones. Compression, pruning and quantization, which modify weights to reduce cost.

**Judgments.** 40 documents judged, 11 relevant (11 substantive, 0 narrow), 29 not relevant. Facet coverage: F1 2 / F2 5 / F3 10.

**Relevant results** (2 of 11)

| arXiv ID | Title | Grade | Facets |
|---|---|---|---|
| 2601.23181 | Ensuring Semantics in Weights of Implicit Neural Representations through the Implicit Function Theorem | 2 | `001` |
| 2407.00356 | Enhancing Accuracy and Parameter-Efficiency of Neural Representations for Network Parameterization | 2 | `001` |

**Non-relevant results** (2 of 29)

| arXiv ID | Title | Grade |
|---|---|---|
| 2505.23876 | A comparative analysis of a neural network with calculated weights and a neural network with random generation of weights based on the training dataset size | 0 |
| 2409.03760 | Rethinking Deep Learning: Propagating Information in Neural Networks without Backpropagation and Statistical Optimization | 0 |

---

### Q14: using llms to solve optimization problems

**Facet source.** arXiv:2606.15577, *Large Language Models as Optimizers: A Survey of Direct vs. Tool-Augmented Approaches and Their Performance Frontiers*, sections §II-IV.

**Gold facets**

| | Facet | Survey section | Definition |
|---|---|---|---|
| F1 | Direct optimization | II Direct Optimization | The LLM itself outputs candidate solutions to the problem, by prompting, iterative search, or fine-tuning. No external tool computes the answer. |
| F2 | Tool-augmented optimization | III Tool-Augmented Optimization | The LLM hands the problem to an existing external tool, and the tool computes the solution. |
| F3 | Tool-creating approaches | IV Tool-Creating Approaches: LLM-Driven Algorithm Discovery | The LLM produces a new algorithm or heuristic program: evolutionary program search, reflective and agent-based approaches. |

**The user.** Someone with a hard combinatorial or numerical optimization problem, wondering whether a language model helps. They need to know whether the model should propose solutions itself, drive an existing solver, or write a new algorithm.

**Relevant.** A paper where a language model is applied to an optimization problem, whether by producing candidate solutions directly, by formulating the problem for an external solver, or by generating an algorithm or heuristic that is then evaluated. Natural-language-to-solver formulation is in scope, including work evaluated on formulation or execution accuracy against a known optimum. Papers that demonstrate a general LLM-as-optimizer method are in scope where classic optimization problems are among the tasks evaluated, even if prompt optimization is also included.

**Not relevant.** Optimizing a language model, including training objectives, hyperparameter search and inference efficiency. Prompt optimization as the sole target, which adapts a model rather than solving an optimization problem. LLM-driven AutoML, neural architecture search and hyperparameter tuning, which optimize machine learning pipelines rather than classic optimization problems. Symbolic planning, PDDL and itinerary agents, which share routing and scheduling vocabulary without a mathematical objective over a feasible space. Math word problem solving and theorem proving, which solve equations or proofs rather than optimizing an objective. General code generation evaluated on functional correctness with no optimization problem. Papers using an LLM only to explain or describe an optimization problem.

**Judgments.** 39 documents judged, 15 relevant (14 substantive, 1 narrow), 24 not relevant. Facet coverage: F1 6 / F2 8 / F3 2.

**Relevant results** (2 of 15)

| arXiv ID | Title | Grade | Facets |
|---|---|---|---|
| 2410.04234 | Functional Homotopy: Smoothing Discrete Optimization via Continuous Parameters for LLM Jailbreak Attacks | 2 | `100` |
| 2503.10968 | Combinatorial Optimization for All: Using LLMs to Aid Non-Experts in Improving Optimization Algorithms | 2 | `001` |

**Non-relevant results** (2 of 24)

| arXiv ID | Title | Grade |
|---|---|---|
| 2508.14995 | Neural Operators Which Certifiably Simultaneously Solve Infinitely Many Convex Programs using Logarithmic Rank and Linear Complexity | 0 |
| 2503.01129 | Apollo-MILP: An Alternating Prediction-Correction Neural Solving Framework for Mixed-Integer Linear Programming | 0 |

---

### Q15: negative sampling for training dense retrievers

**Facet source.** arXiv:2603.18005, *Negative Sampling Techniques in Information Retrieval: A Survey*, sections §4.1-4.3.

**Gold facets**

| | Facet | Survey section | Definition |
|---|---|---|---|
| F1 | Sampling techniques | 4.1 Sampling Techniques | Which documents to draw as negatives from the existing corpus or batch is decided: random and in-batch, static hard mining, dynamic hard mining, cluster-based, principled sampling. |
| F2 | False negative mitigation | 4.2 False Negative Mitigation | Sampled negatives that are actually relevant are dealt with, by removing or correcting them, or by making training tolerant of them. |
| F3 | Data-centric methods | 4.3 Data-Centric Methods | New training data is created rather than selected from what exists: data augmentation, synthetic data for generalization. |

**The user.** Someone training a dense retriever who knows negative choice drives performance. They need to know which sampling regimes exist, what to do about negatives that turn out to be relevant, and when to generate data rather than sample it.

**Relevant.** A paper whose contribution concerns the negative examples used to train a retrieval model: how they are drawn, how false negatives are detected or tolerated, or how training data is created to supply them. Loss modifications are in scope where the objective is the mechanism for tolerating false negatives, such as debiased or weighted contrastive losses. Cross-encoder distillation is in scope where the teacher scores or filters the bi-encoder's hard negatives.

**Not relevant.** Papers using a standard negative recipe without studying it. Negative sampling in recommender systems and collaborative filtering, which shares the vocabulary but operates on user-item interactions rather than query-document retrieval. Knowledge graph embedding negative sampling, which corrupts entity-relation triples for link prediction. Noise-contrastive estimation for word embeddings, which approximates a softmax over a vocabulary. Symmetric sentence-similarity contrastive learning such as SimCSE and STS work, where both sides of the pair are sentences rather than a query and a document. Contrastive learning in vision, speech or other domains where the task is not retrieval. Reranking and cross-encoder work with no bearing on the retriever's negatives. Synthetic query generation that does not supply or shape negatives. Loss function papers where the objective improves retrieval generally and negatives are incidental. Positive-unlabelled learning outside a retrieval setting.

**Judgments.** 36 documents judged, 7 relevant (7 substantive, 0 narrow), 29 not relevant. Facet coverage: F1 6 / F2 2 / F3 3.

**Relevant results** (2 of 7)

| arXiv ID | Title | Grade | Facets |
|---|---|---|---|
| 2610.35045 | CA-HNM: Constraint-Aware Hard Negative Mining for Dense Retrieval with Structured Domain Models | 2 | `110` |
| 2504.21015 | Don't Retrieve, Generate: Prompting LLMs for Synthetic Training Data in Dense Retrieval | 2 | `001` |

**Non-relevant results** (2 of 29)

| arXiv ID | Title | Grade |
|---|---|---|
| 2506.01877 | When Should Dense Retrievers Be Updated in Evolving Corpora? Detecting Out-of-Distribution Corpora Using GradNormIR | 0 |
| 2609.22770 | Parameterized Dense-Sparse Fusion for Hybrid Retrieval: Tuning a Rank-Score Mix on BEIR SciFact with Qdrant | 0 |

---

### Q16: emotion and mood aware recommender systems

**Facet source.** arXiv:2508.20289, *A Survey of Affective Recommender Systems: Modeling Attitudes, Emotions, and Moods for Personalization*, sections §4-6.

**Gold facets**

| | Facet | Survey section | Definition |
|---|---|---|---|
| F1 | Attitude-aware | 4 Attitude-Aware Recommender Systems | The system extracts and models stable evaluative dispositions from unstructured user-generated content: textual reviews, social media posts and comments, blog writing, forum discussions. Ratings, clicks and purchase histories alone do not qualify. |
| F2 | Emotion-aware | 5 Emotion-Aware Recommender Systems | The system models transient affective responses arising from a specific stimulus, typically using a categorical model (Ekman's six basic emotions) or a dimensional model (Russell's valence-arousal, Plutchik's multidimensional framework). |
| F3 | Mood-aware | 6 Mood-Aware Recommender Systems | The system models longer-lasting affective states with no specific object, such as cheerfulness, melancholy or relaxation, inferred from behavioural signals, contextual information or interaction history, and influencing long-term consumption patterns. |

**The user.** Someone building a recommender that responds to how a user feels rather than only what they clicked. They need to see which affective signals have been used, how each is obtained, and how it is integrated into ranking or retrieval.

**Relevant.** A paper that models a user's affective state — a stable attitude, a transient emotion or a longer-lasting mood — and uses it to produce or rank recommendations. Systems that infer a user's mood and match it against item-level affective properties, such as mood-congruent or iso-principle music retrieval, are in scope because the user's state is modelled.

**Not relevant.** Clinical and diagnostic affect research: depression detection, speech emotion recognition and mood inference from sensors match the vocabulary but recommend nothing. Empathetic dialogue agents that detect emotion to generate comforting responses rather than to rank or retrieve items. Aspect-based sentiment analysis that extracts opinion polarity toward item attributes to build item profiles, rather than modelling the user's evaluative disposition. Context-aware recommenders using time, location or weather with no internal affective state. Satisfaction, churn and engagement prediction where the signal is a reward rather than a represented affective state. Item-level mood tagging with no model of the listener's state. Sentiment analysis with no recommendation component.

**Judgments.** 33 documents judged, 12 relevant (12 substantive, 0 narrow), 21 not relevant. Facet coverage: F1 5 / F2 11 / F3 9.

**Relevant results** (2 of 12)

| arXiv ID | Title | Grade | Facets |
|---|---|---|---|
| 2512.10963 | Emotion-Driven Personalized Recommendation for AI-Generated Content Using Multi-Modal Sentiment and Intent Analysis | 2 | `110` |
| 2507.23756 | Improving annotator selection in Active Learning using a mood and fatigue-aware Recommender System | 2 | `001` |

**Non-relevant results** (2 of 21)

| arXiv ID | Title | Grade |
|---|---|---|
| 2510.05952 | How public datasets constrain the development of diversity-aware news recommender systems, and what law could do about it | 0 |
| 2508.18092 | Speech-Based Depressive Mood Detection in the Presence of Multiple Sclerosis: A Cross-Corpus and Cross-Lingual Study | 0 |

---

### Q17: generative recommendation

**Facet source.** arXiv:2510.27157, *A Survey on Generative Recommendation: Data, Model, and Tasks*, sections §3-5.

**Gold facets**

| | Facet | Survey section | Definition |
|---|---|---|---|
| F1 | Data-level | 3 Data-Level Opportunities | The contribution is the data: generating it (open-world knowledge for augmentation, agent-based behaviour simulation) or unifying it across domains, tasks or modalities. |
| F2 | Model-level | 4 Model-Level Opportunities | The contribution is the generative recommender itself: LLM-based, a large recommendation model, or diffusion-based. |
| F3 | Task-level | 5 Task-Level Opportunities | The paper operates in one of the survey's task settings: top-K recommendation, personalized content generation, conversational, explainable, or recommendation reasoning. |

**The user.** A recommender systems researcher weighing whether generative models change how recommendation is done. They need to see where the leverage sits: in the data, in the model, or in the task being reformulated.

**Relevant.** A paper that applies generative modelling to recommendation, whether the contribution is the data, the recommender itself, or the task setting it operates in. Generative here includes LLM-based, diffusion-based and other generative architectures, following the survey's own scope. Semantic-ID pipelines such as RQ-VAE over text embeddings are in scope where the generative component produces the recommendation. Alignment and instruction-tuning work is in scope where the contribution is adapting a model for recommendation.

**Not relevant.** Discriminative recommenders with no generative component: matrix factorization, two-tower retrieval, standard sequential models. Generative retrieval for ad-hoc document search such as DSI and NCI, which shares the autoregressive and semantic-ID machinery but targets web search rather than user-item recommendation. Papers using an LLM only to produce features or embeddings consumed by a conventional ranker, where no generative component produces the recommendation. Post-hoc explanation generation, where an LLM writes justifications for items a conventional ranker has already chosen. LLM user simulators that generate synthetic feedback to evaluate recommenders rather than to recommend. General LLM work that includes a recommendation benchmark among several evaluations without a recommendation contribution. Content generation with no recommendation or ranking component.

**Judgments.** 36 documents judged, 35 relevant (35 substantive, 0 narrow), 1 not relevant. Facet coverage: F1 9 / F2 35 / F3 35.

**Relevant results** (2 of 35)

| arXiv ID | Title | Grade | Facets |
|---|---|---|---|
| 2504.16454 | Killing Two Birds with One Stone: Unifying Retrieval and Ranking with a Single Generative Recommendation Model | 2 | `011` |
| 2508.14910 | Closing the Performance Gap in Generative Recommenders with Collaborative Tokenization and Efficient Modeling | 2 | `011` |

**Non-relevant results** (1 of 1)

| arXiv ID | Title | Grade |
|---|---|---|
| 2410.11870 | Post-Userist Recommender Systems : A Manifesto | 0 |
