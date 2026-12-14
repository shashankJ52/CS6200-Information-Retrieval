
## q05 — why pooling from two retrievers mattered

Query: "evaluating llms with fewer benchmark questions"

BM25's top 5 are all benchmarks FOR evaluating LLMs (Persian, Islamic
knowledge, compound questions). Perfect lexical overlap, wrong intent.
The discriminating word is "fewer", which BM25 weights as near-worthless.

Both grade-2 papers came from SPECTER2 only, with no bm25_rank:
  tinyBenchmarks (dense rank 18) — differs from the query by one word,
    "examples" vs "questions"
  Amortized Model-based Evaluation (dense rank 5) — shares almost no
    vocabulary with the query

A BM25-only pool at depth 20 would have contained zero relevant
documents and the query would have been dropped.

## Why diversification fails — the measurement

Pairs of relevant documents within a pool, by whether they share a facet.
Re-run against the frozen qrels (2026-12-14); supersedes an earlier run
that predated the q16 facet-arity correction.

  share a facet / share none, pooled over 15 measurable queries
  (q09 and q17 have no different-facet pairs at all)

  n = 4048   same 0.9464   diff 0.9379   gap +0.0085   d +0.41

Within-pool cosine ranges 0.781 to 0.989, median 0.938 (range 0.208). The
facet signal is 0.0085 against that spread — 4.1% of the available range.
Same-facet pairs are MORE similar, so a novelty penalty is weakly correct
in direction and swamped in magnitude. Positive in 14 of 15 queries.

Per query, the gap runs from -0.0016 (q11) to +0.0528 (q10, d=3.08). q10
is the sole outlier and the sole query where MMR helps at all.

Predicts: MMR fails, fails monotonically, fails worse when similarities
are stretched (amplifying noise), and DPP will fail the same way since
it reads the same matrix.

Confirmed for MMR at both raw and stretched similarity, and for DPP at
every theta.

## q10 — the one query where MMR helps, and why it stops there

Facet separation: d = 3.08, seven times any other query. Weights /
prompts / embeddings are three physically different mechanisms and
SPECTER2 encodes that distinction clearly.

MMR raises alpha-NDCG 0.593 -> 0.612, identically at every lambda,
raw and stretched. The diff shows exactly one meaningful move:
Ego-VPA (the only [0,0,1] paper in the top 10) from rank 3 to rank 2.
The other six changed slots swap [1,0,0] papers for each other and
contribute nothing.

Lambda-invariance is explained by the pool, not the algorithm:
  34 relevant documents    F1: 33    F2: 1    F3: 2

There is one F2 paper and two F3 papers in the entire 38-document pool.
S-recall is pinned at 0.667 for every system because the single F2
paper never reaches the top 10. A perfect diversifier could not do
much better.

Three ceilings, separately measured:
  algorithm       sound — found the only available move
  representation  adequate here (d=3.08), weak elsewhere (median 0.31)
  candidate pool  monolithic — 97% of relevant docs cover one facet

## DPP vs MMR — matched-cost comparison (milestone AM1)

Ranked by NDCG given up relative to the BM25 baseline:

  NDCG lost   system      alpha-NDCG
     0.0062   dpp_t099      0.6089
     0.0122   mmr_l08       0.6066
     0.0413   mmr_l05       0.5886
     0.0480   dpp_t09       0.5788
     0.0640   mmr_l02       0.5647
     0.0698   dpp_t08       0.5692
     0.0767   mmr_l01       0.5538
     0.0847   dpp_t05       0.5682

DPP sits above MMR at comparable relevance cost: dpp_t05 gives up 0.085
NDCG for 0.568 alpha-NDCG where mmr_l01 gives up 0.077 for 0.554.
Set-level volume is a marginally better objective than pairwise maximum
distance, consistent with DPP seeing mutual redundancy among three
documents that no single pair shows.

Both still lose to the baseline at every setting.

q10: mmr_l05, dpp_t09, dpp_t08, dpp_t05 all reach exactly 0.612 from a
baseline of 0.593. Two algorithms, five settings, identical result —
the pool allows exactly one beneficial move. DPP pays more NDCG for it
(0.855 vs 0.905), so MMR is the better choice on this query despite the
better average curve.

## Bootstrap results (milestone A3)

10,000 resamples over queries, paired, seed 20261203.

Clears zero:
  decomp vs bm25      +0.1937  [+0.0847, +0.3196]   13/17 queries
  concat vs bm25      +0.1660  [+0.0620, +0.2907]   13/17
  mmr_l05 vs bm25     -0.0260  [-0.0524, -0.0061]    5/17
  dpp_t09 vs bm25     -0.0359  [-0.0630, -0.0102]    5/17

Includes zero:
  decomp vs concat    +0.0277  [-0.0132, +0.0712]   10/17
  dpp_t09 vs mmr_l05  -0.0098  [-0.0316, +0.0117]    6/17

Two conclusions that change the write-up:

1. Decomposition's structural component is not distinguishable from
   noise. The ablation shows the gain is vocabulary. Report +0.194 for
   decomposition over the baseline, but do not claim the structure
   itself is responsible.

2. DPP and MMR are indistinguishable. Milestone AM1's answer is that
   two structurally different diversification objectives perform the
   same here, and both are significantly WORSE than no diversification.
   The degradation clears zero, so it is a real effect, not noise.

## Facet recovery (milestone A3)

Sub-queries were generated blind: the model saw the query string only.
A sub-query "reaches" a facet when its own top-5 of the pool contains a
relevant document carrying that facet.

  original query alone      73.5% of facets
  union of sub-queries      94.1%
  orphans                   3 of 53

All three orphans are pool ceilings, not model failures:
  q02 F3 System                  0 of 17 relevant docs in pool
  q05 F3 Benchmark analysis      0 of 4
  q10 F2 Prompt-based            1 of 34

So effective recovery is 50 of 50 reachable facets. An independent
decomposition reached every sub-topic the pool contained.

Spearman between recovery gain and alpha-NDCG gain: +0.442.
The three largest gains are the three queries with the most recovery
headroom (q05 +0.67 gain -> +0.913 alpha-NDCG; q06 +0.67 -> +0.457;
q01 +0.50 -> +0.217). Seven queries already at full base recovery
gained a mean of about +0.09, and four of them lost ground.

Reconciles with the bootstrap rather than contradicting it. The
bootstrap compared decomp against concat, which share vocabulary and
differ only in fusion structure; that difference is not significant.
This correlation relates recovery to improvement over BM25, which
includes the vocabulary. Conclusion: decomposition helps by generating
vocabulary that reaches missed sub-topics. How the sub-queries are
combined afterwards matters much less.

Limitation this exposes: a 20+20 pool from two retrievers contains zero
documents for some facets the gold standard names. Deeper or wider
pooling is the fix.
