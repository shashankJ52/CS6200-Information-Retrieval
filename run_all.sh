#!/usr/bin/env bash
#
# run_all.sh — reproduce every number in the report.
#
# Milestone B3. Stages 1 to 3 rebuild the collection and are slow; they
# are skipped unless you pass --rebuild, because the corpus, the
# embeddings and the pools are large and regenerable rather than
# tracked. Everything after that runs from files in this repository and
# takes a few minutes.
#
#   ./run_all.sh              scoring and analysis only (default)
#   ./run_all.sh --rebuild    rebuild corpus, embeddings and pools first
#
# The qrels are frozen. Nothing here writes to data/qrels/.

set -euo pipefail
cd "$(dirname "$0")"

PY=${PYTHON:-python3}
REBUILD=0
[[ "${1:-}" == "--rebuild" ]] && REBUILD=1

step() { printf '\n\033[1m== %s\033[0m\n' "$1"; }

if [[ $REBUILD -eq 1 ]]; then
  step "Rebuilding the collection (slow)"
  "$PY" src/build_corpus.py --raw data/raw/arxiv-metadata.json
  "$PY" src/embed.py
  "$PY" src/pool.py
else
  echo "Skipping corpus rebuild. Pass --rebuild to regenerate it."
fi

step "Correctness checks"
"$PY" src/metrics.py --selftest
"$PY" src/build_qrels.py --check

step "Inter-annotator agreement (AM2)"
"$PY" src/agreement.py

step "Systems"
"$PY" src/systems/bm25_run.py
"$PY" src/systems/mmr_run.py
"$PY" src/systems/mmr_run.py --stretch
"$PY" src/systems/dpp_run.py
"$PY" src/systems/decomp_run.py

step "Scoring"
"$PY" src/evaluate.py

step "Why diversification fails (Finding 1)"
"$PY" src/facet_separation.py

step "Relevance/coverage trade-off (BP2)"
"$PY" src/plot_tradeoff.py

step "Significance (A3)"
"$PY" src/bootstrap.py

step "Blind facet recovery (A3)"
"$PY" src/facet_recovery.py

step "Per-query wins and losses (AM3)"
"$PY" src/failure_analysis.py --system decomp
"$PY" src/failure_analysis.py --system mmr_l05
"$PY" src/failure_analysis.py --system dpp_t09

printf '\n\033[1mDone.\033[0m Scores in data/results.json, figure in figures/.\n'
