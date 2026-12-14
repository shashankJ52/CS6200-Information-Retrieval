# Survey-Grounded Multi-Facet Literature Retrieval

CS 6200 (Information Retrieval), Fall 2026 — individual semester project.
Shashank Jajimoggala · NUID 002570569

Standard retrieval optimises relevance. A top-10 can be perfectly relevant and
still answer only one corner of the question: search *why do language models
hallucinate* and every result may be about detection, with nothing on causes or
mitigation. No relevance metric can tell that ranking apart from a complete one.

Measuring the difference needs a test collection that records **which sub-topics
each document covers**, not just whether it is relevant. No such collection
exists for scientific literature. This repository builds one, and uses it to
test whether standard diversification closes the gap.

The facets are not invented. They are lifted from the section taxonomies of
published surveys, so every sub-topic is attributable to a peer-reviewed
division of its own field rather than to the author of the experiment.

## Results

| System | NDCG@10 | α-NDCG@10 | S-recall@10 |
|---|---|---|---|
| BM25 (baseline) | — | 0.615 | — |
| MMR (best, λ=0.8) | −0.012 vs base | 0.607 | — |
| DPP (best, θ=0.99) | −0.006 vs base | 0.609 | — |
| Concatenated sub-queries | — | 0.781 | — |
| Query decomposition + RRF | — | 0.809 | — |

Paired bootstrap over 17 queries, 10,000 resamples, seed 20261203:

- `decomp` vs `bm25` — **+0.1937** [+0.0847, +0.3196], better on 13/17
- `concat` vs `bm25` — **+0.1660** [+0.0620, +0.2907], better on 13/17
- `decomp` vs `concat` — +0.0277 [−0.0132, +0.0712] — **includes zero**
- `mmr_l05` vs `bm25` — −0.0260 [−0.0524, −0.0061] — degradation is real
- `dpp_t09` vs `mmr_l05` — −0.0098 [−0.0316, +0.0117] — indistinguishable

Two findings:

1. **Diversification fails, and the reason is measurable.** Every diversifier
   assumes same-facet documents sit closer in embedding space. Across 4,048
   pairs of relevant documents in 15 queries, same-facet mean cosine is 0.9464
   and different-facet 0.9379 — a separation of **+0.0085** against a within-pool
   spread of 0.208, about **4.1%** of the available range. The direction is right
   (positive in 14 of 15 queries, d = +0.41) but far too small to survive being
   added to a relevance score. SPECTER2 separates papers by field, and a
   candidate pool is one field by construction. The diagnostic predicted DPP's
   failure before DPP was run; it failed at every θ.

2. **Changing the query works; the clever part is not what does the work.**
   Decomposition raises coverage from 0.615 to 0.809. The concatenation ablation
   — the same sub-queries glued into one long query, no fusion — recovers most of
   it, and the difference between them does not clear zero. The gain is
   vocabulary the original query lacked, not the fusion structure.

Sub-queries were generated blind (the model saw the query string only) and
reached **50 of the 50 reachable facets**; 94.1% of all 53, with the three
orphans each limited by the pool (0, 0 and 1 relevant document available).

## Collection

| | |
|---|---|
| Source | arXiv metadata dump |
| Categories | cs.CL, cs.IR, cs.LG |
| Date window | 2024-01-01 to 2026-11-13 (first-version date) |
| Surveys | excluded from the corpus — one would cover every facet by itself |
| Corpus size | 190,758 abstracts |
| Queries | 17, each with 3–4 gold facets (53 total) |
| Surveys screened | 53, of which 29 rejected |
| Judgments | 634 (relevance grade 0/1/2 + facet vector) |
| Second annotator | 128 documents, quadratic-weighted Cohen's κ = 0.86 |

Facet screening test: a survey's sections qualify only if they *sort* papers
rather than *describe* them. Sections naming properties every paper in the field
has (life cycle, storage substrate, system role) separate nothing and were
rejected. On five surveys the taxonomy visible in the abstract was not the one
the paper organises by, which is why screening runs in two stages.

**The qrels are frozen.** `data/qrels/` was finalised and tagged before any
system was run, and no label has been changed since, whatever any result showed.

## Layout

```
data/
  corpus/       build_stats.json, manifest.txt   (corpus provenance)
  queries/      queries.json, screening_log.csv  (17 queries, 53 facets, 53 screening decisions)
  qrels/        qrels.json, qrels.trec           (frozen answer key)
  runs/         *.run                            (TREC run files, one per system/setting)
  results.json                                   (scored output of evaluate.py)
  decompositions.json                            (committed LLM output — reproducible without API calls)
annotation/     ir-self-*.json, ir-peer-*.json   (raw judgment exports)
src/
  build_corpus.py      corpus filters and sampling
  bm25_index.py        BM25 over the frozen corpus
  embed.py             SPECTER2 document and query vectors
  support_check.py     interactive facet support check
  pool.py              BM25 ∪ SPECTER2 candidate pool, shuffled per query
  make_annotator.py    generates the offline annotation UI
  build_qrels.py       validates facet arity, writes qrels
  agreement.py         weighted Cohen's κ
  metrics.py           NDCG, α-NDCG, S-recall  (--selftest: 15 hand-derived cases)
  evaluate.py          scores run files
  decompose.py         one API call per query, writes decompositions.json
  systems/             bm25_run, mmr_run, dpp_run, decomp_run (+ concat ablation)
  facet_separation.py  the Finding 1 diagnostic
  bootstrap.py         paired bootstrap over queries
  facet_recovery.py    which facets the blind sub-queries reach
  failure_analysis.py  per-query win/loss attribution
notes.md          running lab notes, per milestone
```

Not in the repo because it is regenerable: `data/raw/`, `data/corpus/corpus.jsonl`,
`data/embeddings/`, `data/pools/`. `data/corpus/manifest.txt` and
`build_stats.json` pin exactly what was built. The generated annotation pages are
ignored; the judgment exports they produced are tracked, since those are
irreplaceable.

## Reproducing

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

python src/build_corpus.py --raw data/raw/arxiv-metadata.json   # ~190k abstracts
python src/embed.py                                             # SPECTER2 vectors
python src/pool.py                                              # candidate pools

python src/metrics.py --selftest                                # 15 cases, must pass
python src/build_qrels.py --check                               # facet arity + grade-0 coherence
python src/agreement.py

python src/systems/bm25_run.py
python src/systems/mmr_run.py            # λ sweep;  --stretch for rescaled similarity
python src/systems/dpp_run.py            # θ sweep
python src/systems/decomp_run.py         # RRF fusion + concatenation ablation
python src/evaluate.py                   # writes data/results.json

python src/facet_separation.py
python src/bootstrap.py
python src/facet_recovery.py
python src/failure_analysis.py
```

`decompose.py` is the only step that calls an API (`claude-sonnet-5-5`, one call
per query). It does not need to be re-run: `data/decompositions.json` is
committed, and `decomp_run.py` reads it. To regenerate, export
`ANTHROPIC_API_KEY` first.

Environment: macOS 14, Apple M3 Pro, Python 3.12. `torch==2.4.1` and
`transformers==4.44.2` are pinned deliberately — torch 2.15 reports MPS as
available and then crashes on this hardware.

## Design decisions worth knowing

- **All systems re-rank the same candidate pool.** This keeps the comparison
  fair, since nothing a system retrieves goes unjudged. It also caps what query
  decomposition can show, because an unjudged document would score as
  non-relevant and penalise exactly the system that finds new material. A second
  round of pooling is the right fix and is not done here.
- **The pool is shuffled per query** (seed 20261119) so rank position carries no
  relevance signal into annotation.
- **No stemming in the BM25 tokenizer** — it would conflate "generative" and
  "generation", which matters in this corpus. Hyphenated compounds are indexed
  both whole and split.
- **`temperature` is not sent** to the model; current Claude models deprecate it.
  Reproducibility rests on the committed decompositions, not on a seed.
- **13 of 17 queries concern language models.** Partly the corpus, partly
  attrition: every graph-learning and quantization survey failed the screening
  test. The separation result is positive across topics, not only the LLM ones.
