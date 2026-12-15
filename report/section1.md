# Survey-Grounded Multi-Facet Literature Retrieval

**Shashank Jajimoggala** · NUID 002570569 · CS 6200 Information Retrieval, Fall 2026
Individual project, Canvas Group 4
Code, data and reproduction script: https://github.com/shashankJ52/CS6200-Information-Retrieval

## Section 1: The retrieval task

### 1. The task and why it matters

Search for *why do language models hallucinate* and you may get ten papers, all ten about how to **detect** hallucinations. Nothing on what causes them. Nothing on how to prevent them.

Every one of those papers is relevant. Any annotator would mark them so, and NDCG scores the ranking as perfect. But the user asked a question with three parts and got one part, ten times over.

That is the task this project takes on: returning a set of papers that **together** cover a question, instead of papers that are each relevant on their own. I call the parts of a question its facets.

The people who need this are doing literature reviews: a student scoping a thesis, a researcher writing related work, an engineer choosing between approaches. They are not looking up a known fact. They are trying to map a space they do not yet know, which means they cannot ask for the parts separately. Someone who already knew that representation drift causes hallucination would just search for that. The user who most needs good coverage is the one who cannot name what is missing.

This makes the failure hard to notice. Nothing looks wrong. There is no error, no empty page, no bad result to scroll past. You read ten papers on detection, conclude that detection is what the field cares about, and move on. The gap shows up weeks later, if at all.

The system cannot notice either. A normal test collection stores one relevance grade per paper, and a single grade cannot say that two relevant papers make the same point. So no metric built on it can reward covering more of a question, and a system that tries gets no credit for it.

So the first problem is not building a better ranker. It is that **the measurement does not exist**, and I had to build it before I could ask whether anything helps.

That meant deciding where the facets come from. If I invent them myself, I am marking my own homework, because I could pick categories that happen to suit whichever method I test. Instead I took them from the chapter headings of published surveys. Someone else already divided the field, and peer review already checked that division.

The result is 17 questions, 53 facets and 634 papers judged by hand. That is enough to ask how much of a question a normal ranking actually answers, and whether the usual fixes help.

### 2. What users' queries look like

The 17 queries run from 2 to 9 words, averaging 6.3. They are short noun phrases, not sentences:

> *memory mechanisms for large language model agents*
> *negative sampling for training dense retrievers*
> *reducing kv cache memory in llm inference*
> *generative recommendation*

This is how people actually search for papers. Nobody types a full question into arXiv or Semantic Scholar. They type the topic and expect the system to work out the rest.

Three things are true of all of them.

**They are topic requests, not lookups.** No paper titles, no author names, no years. The user does not know which paper they want, which is the whole reason they are searching.

**They are broad enough to have parts.** Each query carries 3 or 4 facets, with 15 having three and two having four. *Negative sampling for training dense retrievers* sounds narrow, but the literature splits it into distinct strategies, and a user wants the range rather than four papers on one strategy.

**They do not name their parts.** This is the point and the difficulty. The query says *memory mechanisms for language model agents*, not "nonparametric memory, parametric memory, and memory for agent evolution". A user who could name those three would search for them one at a time and not need this system at all. One query, q08, is an exception: it was written as *hallucination in large language models causes detection mitigation* and does name its facets, so it is the one case where the facet terms are available to the retriever for free.

The gap between what a user types and what the papers say is where the trouble starts. For q05 the query is *evaluating llms with fewer benchmark questions*. The relevant papers say "fewer **examples**". That one word is the difference between finding them and not, and BM25 scored this query at zero. The sub-questions generated later supplied the missing word and took it to 0.91.

Each query was written from the subject of a screened survey, so the question and its facets come from the same published source rather than being assembled separately.

### 3. What counts as relevant, and how many results per query

A paper is relevant if a reader with the query in mind would come away knowing more about **some part** of it. Three grades: **0** not relevant, matching the words but not the question; **1** narrow, on topic but teaching only a small piece; **2** substantive, where the paper's main contribution speaks to the question directly.

Every relevant paper also gets a **facet vector**, a tick for each sub-topic it actually covers. That vector is what a normal test collection lacks and what makes coverage measurable. A grade 0 paper carries no facets, and the annotation tool enforced that.

In practice the scale behaved like a binary one. Of 382 relevant papers, 352 were graded 2 and only 30 graded 1. Papers here tend to be clearly about a topic or clearly not.

**How many relevant results per query?** Between 4 and 35, averaging 22.5, from pools of 33 to 40 judged papers, so roughly 60% of each pool is relevant. That is comfortable: with about 22 relevant papers and 10 slots, no system fills its top 10 by accident.

**But the count is the wrong thing to watch.** What decides whether coverage is achievable is how those papers spread across facets, and the spread is uneven:

| Query | Relevant | Spread across facets |
|---|---|---|
| q17 | 35 | 9 / 35 / 35 |
| q10 | 34 | 33 / 1 / 2 |
| q12 | 34 | 28 / 2 / 17 |
| q02 | 17 | 9 / 9 / 0 |
| q05 | 4 | 1 / 3 / 0 |

q10 is the extreme case: 33 of its 34 relevant papers cover the first facet. No ranking can show variety that is not in the pool. Three facets across the collection have zero or one relevant paper available (q02 F3, q05 F3, q10 F2).

So the answer has two parts. For judging relevance, about 20 papers is plenty. For judging **coverage**, what matters is several papers per facet, and that is the condition this collection sometimes fails. It sets a ceiling no method can pass, and separating that ceiling from genuine algorithmic failure became a significant part of the analysis.

### 4. How the results should be organised

A **ranked list of ten papers**, ordered so the list covers the question rather than repeating its most popular part.

A ranked list matches what the user is already doing: scan from the top, open a few things, stop. Attention drops off fast, which is why every metric here is measured at 10. What changes is the ordering rule. A normal ranker sorts by how relevant each paper is on its own. Here the list is judged as a set, so the second paper is worth less if it repeats the first and more if it opens an untouched part of the question.

I considered two alternatives. **Clustering by facet** would be better if it worked, and it is what I would build with more time, but it needs the facets at query time and the system never sees the survey they come from. Clustering automatically on embedding distance is ruled out by this project's central finding: that signal is 0.0085 against a spread of 0.21, so the groups would be confident and meaningless. The measurement explaining my negative result also rules out the nicer interface. **Summaries** are genuinely useful and probably where this is heading, but they change the task from retrieval to generation and cannot be scored against relevance judgments.

One point is worth making explicit. Because every system re-ranks the same fixed pool, the comparison is purely about ordering. Any difference in coverage comes from which ten papers were chosen and in what order, never from one system having found something another could not.

### 5. Evaluation metrics

Three metrics, each answering a different question, all at rank 10.

**NDCG@10, the control.** Standard graded relevance, using the exponential gain 2^g − 1 and the usual log2(i+1) discount. It has to be reported because a diversity method that wrecks relevance has not solved anything, it has moved the damage.

**α-NDCG@10, the main metric.** Following Clarke et al. (2008). A paper's gain depends on what sits above it: each facet pays full value the first time it appears, then (1−α) for the second paper covering it, (1−α)² for the third. I use **α = 0.5**, so a second paper on a facet is worth half the first. Low enough that repetition still counts for something, high enough that ten papers on one sub-topic cannot score like a balanced list. The ideal ranking is built greedily, since the true optimum is NP-hard and greedy is what the original paper uses.

**Subtopic recall@10.** What fraction of a query's facets appear at all in the top 10. It ignores ordering and repetition, which makes it a useful cross-check: if α-NDCG moves and S-recall does not, the system reordered within the facets it already had rather than reaching a new one.

**Why not just NDCG.** Return ten relevant papers that all cover one facet and NDCG is perfect, because relevance is all it reads. α-NDCG falls, because the repeats are discounted and the uncovered facets contribute nothing. One number calls the ranking flawless, the other says it answered a third of the question.

Reporting all three together is also what makes the diversification result interpretable. MMR and DPP lose NDCG, which is expected since they deliberately demote relevant papers. The surprise is that they lose α-NDCG too: they paid the price and got none of the benefit.

The metric code ships with a 15-case self-test, expectations written as closed-form algebra rather than rounded decimals, covering the redundancy and perfect-coverage edge cases. It must pass before any run is scored.

### 6. Implementation and performance analysis

**The pipeline.** Five stages, each a separate script, each rerunnable alone. Filter the arXiv dump to cs.CL, cs.IR and cs.LG, first-version date from 2024-01-01, surveys excluded, giving 190,758 abstracts. Screen 53 surveys down to the 17 whose chapters sort papers rather than describe them, and take the facets from those chapters. Per query, pool the top candidates from BM25 and SPECTER2, shuffle them so rank carries no hint, and judge every one by hand. Freeze the qrels, then run the systems against that frozen key.

**The systems.** All five re-rank the same pool, so differences come only from ordering.

- **BM25**, the baseline. No stemming, which would merge "generative" and "generation".
- **MMR**, subtracting a similarity penalty, swept over λ ∈ {1.0, 0.8, 0.5, 0.2, 0.1}, plus a variant stretching similarities to their full range.
- **DPP**, picking the set spanning the largest volume, swept over θ ∈ {0.99, 0.9, 0.8, 0.5, 0.2}.
- **Query decomposition**, where an LLM splits the query into sub-questions, each retrieved separately and fused with reciprocal rank fusion. The model saw the query string only, never the facets.
- **Concatenation**, the ablation: the same sub-questions glued into one long query, no fusion.

**Checks before trusting any of it.** MMR at λ=1.0, raw and stretched, reproduces BM25 to four decimal places, which is what tells me its failure is not a bug. The greedy DPP selector was verified against a brute-force determinant computation, and the metrics against 15 hand-derived cases. The RRF self-test initially encoded a property RRF does not have, which I corrected after working through the arithmetic.

#### Result 1: diversification made things worse

| System | NDCG@10 | α-NDCG@10 | S-recall@10 |
|---|---|---|---|
| BM25 baseline | 0.6546 | 0.6146 | 0.8431 |
| MMR λ=1.0 (control) | 0.6546 | 0.6146 | 0.8431 |
| DPP θ=0.99 | 0.6484 | 0.6089 | 0.8431 |
| MMR λ=0.8 | 0.6424 | 0.6066 | 0.8431 |
| MMR λ=0.5 | 0.6133 | 0.5886 | 0.8235 |
| DPP θ=0.5 | 0.5699 | 0.5682 | 0.8235 |
| MMR λ=0.1 | 0.5779 | 0.5538 | 0.7892 |
| MMR stretched λ=0.1 | 0.5431 | 0.5275 | 0.7843 |

**All 14 diversifier settings score below the baseline on α-NDCG.** Not most of them. The loss grows monotonically as the diversity weight rises, and rescaling similarities to bite harder makes it worse, which rules out "the penalty was too weak".

![Figure 1](../figures/tradeoff.png)

**Figure 1.** Each setting plotted by the NDCG it gave up against the α-NDCG it achieved, with the baseline where nothing is spent. Every point on both curves lies below it. The exchange rate is roughly half a point of coverage lost per point of relevance spent, the opposite sign to what a working diversifier would show.

So I tested the assumption both methods rest on: do papers sharing a facet sit closer in embedding space? Over 4,048 pairs of relevant documents across 15 queries, same-facet mean cosine is 0.9464 against different-facet 0.9379. The gap is **+0.0085**, against a within-pool spread of 0.208, so the signal is 4.1% of the range it competes in. It points the right way, positive in 14 of 15 queries, and is far too small to survive being added to a relevance score.

The reason is structural. SPECTER2 separates papers by field, and a candidate pool is one field by construction, since that is what made those papers candidates. The embedding's main axis is spent before re-ranking begins. MMR does not fail by doing nothing: it confidently promotes whichever paper looks unusual, which is a matter of writing style far more often than sub-topic. This diagnosis predicted DPP's failure before DPP was written, since DPP reads the same similarity matrix. It failed at every θ.

#### Result 2: changing the query worked, but not for the reason it looks like

| System | NDCG@10 | α-NDCG@10 | S-recall@10 |
|---|---|---|---|
| BM25 baseline | 0.6546 | 0.6146 | 0.8431 |
| Concatenation | 0.9040 | 0.7807 | 0.8824 |
| Decomposition + RRF | 0.8716 | **0.8083** | 0.9020 |

Coverage rises from 0.615 to 0.808, improving 13 of 17 queries. The largest gain is q05, from 0.000 to 0.913: the query says "fewer benchmark questions", the papers say "fewer examples", and BM25 returned nothing usable until the sub-questions supplied the missing word.

Then the ablation. Concatenation reaches 0.781 with no fusion at all, and the paired bootstrap puts the remaining difference at +0.0277, interval [−0.0132, +0.0712], which includes zero. **The gain is the vocabulary, not the splitting.** Without this control I would have reported +0.19 and credited the wrong mechanism. One detail cuts the other way: concatenation beats decomposition on plain NDCG, 0.904 against 0.872, while losing on coverage. Fusion spends relevance to buy variety, which is the trade the diversifiers made badly.

A separate check supports the facets themselves. The sub-questions were generated blind, yet they reach 50 of the 50 facets that have any relevant paper in the pool, 94.1% of all 53; the three misses have 0, 0 and 1 relevant paper available. Two independent divisions of the same question, one by a survey author and one by a model that never saw it, land in the same place.

#### Significance

Paired bootstrap over the 17 queries, 10,000 resamples, seed 20261203:

| Comparison | Difference | 95% interval | Verdict |
|---|---|---|---|
| decomp vs bm25 | +0.1937 | [+0.0847, +0.3196] | excludes zero, 13/17 queries |
| concat vs bm25 | +0.1660 | [+0.0620, +0.2907] | excludes zero, 13/17 |
| decomp vs concat | +0.0277 | [−0.0132, +0.0712] | **includes zero**, 10/17 |
| mmr λ=0.5 vs bm25 | −0.0260 | [−0.0524, −0.0061] | excludes zero, 5/17 |
| dpp θ=0.9 vs bm25 | −0.0359 | [−0.0630, −0.0102] | excludes zero, 5/17 |
| dpp θ=0.9 vs mmr λ=0.5 | −0.0098 | [−0.0316, +0.0117] | **includes zero**, 6/17 |

Two configurations are not distinguishable at 17 queries: decomposition against its own ablation, and DPP against MMR. Both are reported as such rather than ranked.

#### Where it fails

Four queries lost ground under decomposition, in two kinds.

Three (q09, q12, q16) had nothing to gain: BM25 already covered their facets, q09 scoring 0.903 before decomposition touched it, and reordering an already balanced list can only break it. This is the dominant pattern, with the correlation between a query's gain and its baseline headroom at **+0.659**, well ahead of sub-queries fused (−0.128) or relevant papers available (−0.401).

q03 is the real failure. Its sub-questions divided the topic by technique while the gold facets divide it otherwise, so several sub-questions pointed at one facet, fusion rewarded it, and four of the top five papers covered the same sub-topic. Coverage fell from 0.635 to 0.511 though every paper retrieved was relevant. That is the honest boundary: decomposition supplies vocabulary but has no idea what the gold facets are, and when the axis it invents does not match them, fusion concentrates rather than spreads.

Running the same analysis for diversification exposed something the averages hide. Decomposition's gain correlates with headroom at +0.659; MMR's does not, at −0.159 with headroom and +0.508 with the number of relevant documents available. They are not weaker and stronger versions of one thing. Decomposition helps where the baseline missed a sub-topic; MMR helps only where there were enough relevant papers that rearranging could do little harm.

#### Limitations

**The fixed candidate pool.** Every system re-ranks the same candidates. This keeps the comparison fair and prevents an artifact: with an open pool, documents nobody judged would score as non-relevant and would penalise exactly the system that finds new material. But it caps what decomposition can demonstrate, since retrieving genuinely new papers is plausibly its real strength. The fix is a second round of pooling, at a cost of roughly 150 further judgments.

**Topic concentration.** Thirteen of 17 queries concern language models, partly because the corpus is dominated by that work and partly through attrition: every graph-learning and quantization survey failed the screening test, because those literatures organise by dimensions rather than categories. The separation result is positive across topics rather than only the language-model ones, but a second field would strengthen the collection.

**Scope.** The diversification finding is a statement about this embedding and this pool construction. The mechanism should generalise, since any embedding good enough to retrieve a single-field pool has spent its main axis of variation doing so, but that is an argument rather than a result.

### 7. Grade contract milestones

Every milestone was completed. The notes below cover only those where what I delivered differs from what the contract specified.

| | Milestone | Status |
|---|---|---|
| **B1** | Collection, pooling, frozen qrels | Met, with a sanctioned scope change |
| **B2** | Three metrics, hand-checked, BM25 reported | Met, implemented differently |
| **B3** | Write-up, public repo, reproduction script | Met |
| **BP1** | MMR, five-value λ sweep, λ=1.0 correctness check | Met, different candidate set |
| **BP2** | Plot the relevance/coverage trade-off | Met |
| **AM1** | DPP greedy MAP against MMR on identical inputs | Met |
| **AM2** | Peer annotates 20%, report Cohen's κ | Met |
| **AM3** | Three queries diversification helped, three it hurt | Met, with the shortfall reported |
| **A1** | Decomposition pipeline, blind to facets, pinned model | Met, two deviations |
| **A2** | Concatenation ablation, compared against MMR and DPP | Met |
| **A3** | Facet recovery, bootstrap CIs throughout | Met |

**B1.** The corpus is 190,758 abstracts against a planned 50,000, filtered as specified, with 634 hand annotations against a planned 625 and the qrels frozen before any system ran.

The query count is 17, not 25. This was a deliberate reduction, not a shortfall. Barrier 2 of the contract asked the instructor whether fewer queries with stronger taxonomies would be preferable, and the answer was yes. The screening numbers show why: 53 surveys produced only 24 usable taxonomies, and seven of those failed later checks. Reaching 25 would have meant accepting surveys whose sections describe papers rather than sort them, putting noise directly into the gold standard. The annotation budget went to depth instead, which is why the judgment count was met while the query count was not.

**B2.** All three metrics are implemented and reported. The contract said "via ranx"; I wrote my own instead, because α-NDCG needs a greedy ideal ranking over facet vectors and I wanted that construction visible and testable rather than delegated. `ranx` remains in `requirements.txt` but is not used for scoring. The 15-case self-test with closed-form expectations exceeds the hand-checking the contract asked for.

**BP1.** Five λ values swept (1.0, 0.8, 0.5, 0.2, 0.1), plus a stretched-similarity variant across the same five. The λ=1.0 check passes exactly: MMR at λ=1.0 reproduces BM25 to four decimal places on all three metrics. One deviation: the contract specified MMR over the BM25 top 50, but MMR runs over the same pooled candidate set as every other system, which comes from BM25 and SPECTER2 jointly. Keeping one candidate set across all systems was necessary for the comparison to mean anything.




**AM3.** The analysis script takes a `--system` argument and was run for decomposition, MMR and DPP against the baseline, naming the documents that moved. The milestone asked for three queries where diversification clearly helped; it can be filled, but not in the spirit it was written. MMR at λ=0.5 improved 5 of 17 queries and degraded 11. The three largest gains are q10 (+0.019), q11 (+0.008) and q07 (+0.006), noise beside a mean effect of −0.026 whose interval excludes zero. Only q10 is substantive, and traceably so: of seven changed slots, exactly one mattered, promoting the pool's single third-facet paper from rank 3 to rank 2. The three worst losses are q14 (−0.184), q13 (−0.115) and q08 (−0.046).

**A1.** One API call per query to `claude-sonnet-5-5`, splitting each query into sub-queries retrieved with BM25 and fused with RRF. The model sees the raw query string only, never the gold facets, and both the system prompt and the prompt template are committed with the output. Two deviations. Sub-query counts run 3 to 9 rather than 3 to 5, because variable-length decomposition was chosen over a fixed count; the query that received only 3 is q08, whose own text already names its facets. And temperature is not set: current Claude models deprecate the parameter and reject requests that include it, so the contract's "temperature 0" is unachievable. Reproducibility instead rests on the committed `decompositions.json`, which the pipeline reads rather than regenerating, and this is documented in the script.

### 8. Team contributions

This is an individual project, Canvas Group 4. All work is my own, with one exception that is part of the method rather than a division of labour: a second annotator independently judged 128 of the 634 documents so that inter-annotator agreement could be measured (AM2). They worked from the same written criteria and annotation tool, without seeing my labels. Quadratic-weighted Cohen's κ = 0.86.
