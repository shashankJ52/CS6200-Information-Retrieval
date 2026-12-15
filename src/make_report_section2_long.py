"""
make_report_section2.py — build Section 2 of the final report from the data.

Section 2 is queries, narratives and relevance judgments. Writing it by
hand would mean copying 17 narratives and a few dozen document titles
out of the data files, where a typo becomes a discrepancy between the
report and the repository. This generates it instead, so the report and
the frozen qrels cannot drift apart.

Every query gets its facet source, facet definitions, narrative,
disambiguation rules, judgment counts and a sample of judged documents.
Queries named in --worked get a larger sample.

    python src/make_report_section2.py
    python src/make_report_section2.py --out report/section2.md
    python src/make_report_section2.py --worked q01 q05 q10 --n-sample 2
"""

import argparse
import json
from collections import Counter
from pathlib import Path

QUERIES = Path("data/queries/queries.json")
QRELS = Path("data/qrels/qrels.json")
POOLS = Path("data/pools")
REPO = "https://github.com/shashankJ52/CS6200-Information-Retrieval"


def vec(facets):
    return "".join(str(x) for x in facets) if facets else "-"


def pick(rows, grade, n, titles, qid):
    """N judged documents at a given grade, longest titles first.

    Longest first is a proxy for informative: a one-word title tells a
    reader nothing about why it was judged the way it was.
    """
    at = [r for r in rows if r["grade"] == grade]
    at.sort(key=lambda r: -len(titles.get((qid, r["doc_id"]), "")))
    return at[:n]


def doc_table(rows, titles, qid, show_facets=True):
    out = ["", "| arXiv ID | Title | Grade | Facets |",
           "|---|---|---|---|"] if show_facets else [
           "", "| arXiv ID | Title | Grade |", "|---|---|---|"]
    for r in rows:
        t = titles.get((qid, r["doc_id"]), "(title unavailable)")
        t = t.replace("|", "/")
        if show_facets:
            out.append(f"| {r['doc_id']} | {t} | {r['grade']} | `{vec(r['facets'])}` |")
        else:
            out.append(f"| {r['doc_id']} | {t} | {r['grade']} |")
    out.append("")
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", default="report/section2.md")
    ap.add_argument("--worked", nargs="*", default=["q01", "q05", "q10"],
                    help="Queries to present in full detail.")
    ap.add_argument("--n-sample", type=int, default=2,
                    help="Relevant and non-relevant documents per query.")
    ap.add_argument("--n-worked", type=int, default=4,
                    help="Documents per grade for the worked queries.")
    args = ap.parse_args()

    queries = json.loads(QUERIES.read_text(encoding="utf-8"))
    qrels = json.loads(QRELS.read_text(encoding="utf-8"))
    by_query = {}
    for j in qrels["judgments"]:
        by_query.setdefault(j["query_id"], []).append(j)

    titles = {}
    for q in queries:
        qid = q["query_id"]
        pool = json.loads((POOLS / f"{qid}.json").read_text(encoding="utf-8"))
        for c in pool["candidates"]:
            titles[(qid, c["doc_id"])] = c["title"]

    L = []
    w = L.append

    w("## Section 2: Queries, narratives and relevance judgments")
    w("")
    w(f"All {len(queries)} queries are listed below with the survey their facets "
      f"came from, the narrative written before judging, the disambiguation "
      f"rules added during it, and a sample of judged documents.")
    w("")
    w(f"The complete answer key, all {qrels['n_judgments']} judgments across "
      f"{qrels['n_queries']} queries, is in the repository at "
      f"`data/qrels/qrels.json` and in TREC format at `data/qrels/qrels.trec`: "
      f"{REPO}")
    w("")
    w("**How to read a judgment.** Each document carries a relevance grade "
      "(0 not relevant, 1 narrow, 2 substantive) and a facet vector, one bit "
      "per gold facet, marking which sub-topics it actually covers. A grade 0 "
      "document carries no facets. So `2` with `101` means a substantive paper "
      "covering the first and third facets.")
    w("")
    w("Narratives were written before annotation began. Disambiguation rules "
      "were added during it, each in response to a specific call that could "
      "not be made cleanly from the narrative as written, and once added were "
      "applied to every document judged thereafter.")
    w("")

    for q in queries:
        qid = q["query_id"]
        rows = by_query.get(qid, [])
        g = Counter(r["grade"] for r in rows)
        n_rel = g[1] + g[2]
        worked = qid in args.worked
        n = args.n_worked if worked else args.n_sample

        w("---")
        w("")
        w(f"### {qid.upper()}: {q['query']}")
        w("")

        src = q["facet_source"]
        w(f"**Facet source.** arXiv:{src['arxiv_id']}, *{src['title']}*, "
          f"sections {src['sections']}.")
        w("")
        if worked and src.get("note"):
            w(f"> {src['note']}")
            w("")

        w("**Gold facets**")
        w("")
        w("| | Facet | Survey section | Definition |")
        w("|---|---|---|---|")
        for f in q["facets"]:
            w(f"| {f['id']} | {f['label']} | {f['section']} | "
              f"{f['definition'].replace('|', '/')} |")
        w("")

        nar = q["narrative"]
        w(f"**The user.** {nar['user']}")
        w("")
        w(f"**Relevant.** {nar['relevant']}")
        w("")
        w(f"**Not relevant.** {nar['non_relevant']}")
        w("")

        if worked and q.get("rules"):
            w("**Disambiguation rules**")
            w("")
            for r in q["rules"]:
                w(f"- {r}")
            w("")

        cov = [sum(1 for r in rows if r["facets"] and r["facets"][i])
               for i in range(len(q["facets"]))]
        spread = " / ".join(f"{f['id']} {c}" for f, c in zip(q["facets"], cov))
        w(f"**Judgments.** {len(rows)} documents judged, {n_rel} relevant "
          f"({g[2]} substantive, {g[1]} narrow), {g[0]} not relevant. "
          f"Facet coverage: {spread}.")
        if worked and q.get("support_notes"):
            w("")
            w(f"*Support check:* {q['support_notes']}")
        w("")

        w(f"**Relevant results** ({min(n, g[1] + g[2])} of {n_rel})")
        w("\n".join(doc_table(pick(rows, 2, n, titles, qid)
                              + pick(rows, 1, max(0, n - g[2]), titles, qid),
                              titles, qid)))
        w(f"**Non-relevant results** ({min(n, g[0])} of {g[0]})")
        w("\n".join(doc_table(pick(rows, 0, n, titles, qid), titles, qid,
                              show_facets=False)))

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(L), encoding="utf-8")
    print(f"wrote {out}  ({len(L)} lines, "
          f"{len(' '.join(L).split())} words)")


if __name__ == "__main__":
    main()
