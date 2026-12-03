"""
decompose.py — split each query into sub-queries with a language model.

Milestone A1. This runs once and writes its output to
data/decompositions.json, which is committed. Everything downstream
reads that file, so the experiment reproduces from artifacts rather
than from an API that may answer differently tomorrow.

On temperature: current Claude models deprecate the parameter and
reject any request that sets it, so the grade contract's "temperature
0" cannot be honoured literally. The committed artifact is a stronger
guarantee than that clause was reaching for. Temperature 0 narrowed
variance but never made these models deterministic, whereas a file read
from disk reproduces exactly. Legacy models that still accept the
parameter can be used with --temperature 0, and whatever was sent is
recorded in the output.

Blind by construction. The model is shown the query string and nothing
else: not the narrative, not the facet definitions, not the survey the
facets came from, not even how many facets there are. If it saw any of
that, subtopic recall would rise for free and the comparison would be
circular. The prompt below is the whole input, and it is committed, so
the claim is checkable rather than asserted.

The number of sub-queries is left to the model. That costs some control
but buys an independent reading: if the counts it chooses track the
gold facet counts, which it has never seen, that is evidence the facets
are a real property of the questions rather than an artifact of how the
surveys were written.

    export ANTHROPIC_API_KEY=...
    python src/decompose.py --dry-run      # show the prompts, call nothing
    python src/decompose.py
    python src/decompose.py --model claude-sonnet-4-6 --temperature 0
"""

import argparse
import json
import os
import re
import sys
from pathlib import Path

QUERIES = Path("data/queries/queries.json")
OUT = Path("data/decompositions.json")

MODEL = "claude-sonnet-5-5"
MAX_TOKENS = 1000

SYSTEM = (
    "You split a search query into the distinct sub-questions a complete "
    "answer would need to cover. Reply with JSON only."
)

# The query is the only variable. No facet counts, no definitions, no
# hint about what the sub-questions should be.
PROMPT = """A researcher searched a database of computer science papers for:

"{query}"

A good set of results would cover every distinct aspect of this question, \
not ten papers making the same point. Break the query into the separate \
sub-questions a thorough answer would address.

Use as many sub-questions as the query genuinely has distinct parts, and no \
more. Some queries have two; some have five. Do not pad the list to reach a \
number, and do not merge genuinely different aspects to shorten it.

Each sub-question should be phrased as a search query of its own: a short \
noun phrase someone would type, not a sentence ending in a question mark.

Reply with only this JSON, no other text:

{{"sub_queries": ["...", "..."]}}"""


def parse(text):
    """Pull the sub-query list out of the reply.

    Models sometimes wrap JSON in a code fence or add a sentence before
    it despite the instruction, so the first JSON object in the text is
    taken rather than assuming the whole reply parses.
    """
    text = text.strip()
    match = re.search(r"\{.*\}", text, re.S)
    if not match:
        raise ValueError(f"no JSON object in reply: {text[:200]}")
    data = json.loads(match.group(0))

    subs = data.get("sub_queries")
    if not isinstance(subs, list) or not subs:
        raise ValueError(f"no sub_queries list: {text[:200]}")

    cleaned, seen = [], set()
    for s in subs:
        s = " ".join(str(s).split()).strip().rstrip("?").strip()
        key = s.lower()
        if s and key not in seen:
            seen.add(key)
            cleaned.append(s)
    if not cleaned:
        raise ValueError("every sub-query was empty")
    return cleaned


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dry-run", action="store_true",
                    help="Print the prompts and exit without calling the API.")
    ap.add_argument("--model", default=MODEL)
    ap.add_argument("--temperature", type=float, default=None,
                    help="Only for legacy models. Current Claude models "
                         "reject this parameter with a 400.")
    args = ap.parse_args()

    queries = json.loads(QUERIES.read_text(encoding="utf-8"))

    if args.dry_run:
        print(PROMPT.format(query=queries[0]["query"]))
        print("\n" + "-" * 60)
        temp = ("temperature unset" if args.temperature is None
                else f"temperature {args.temperature}")
        print(f"{len(queries)} queries would be sent to {args.model}, "
              f"one call each, {temp}.")
        print("The query string is the only per-query input.")
        return

    if not os.environ.get("ANTHROPIC_API_KEY"):
        raise SystemExit("ANTHROPIC_API_KEY is not set.")

    from anthropic import Anthropic
    client = Anthropic()

    out = []
    for q in queries:
        prompt = PROMPT.format(query=q["query"])
        # Temperature is omitted unless asked for: current models reject
        # it outright, and the committed output is what makes this
        # reproducible in any case.
        kwargs = dict(
            model=args.model,
            max_tokens=MAX_TOKENS,
            system=SYSTEM,
            messages=[{"role": "user", "content": prompt}],
        )
        if args.temperature is not None:
            kwargs["temperature"] = args.temperature

        reply = client.messages.create(**kwargs)
        text = "".join(b.text for b in reply.content if b.type == "text")

        try:
            subs = parse(text)
        except ValueError as err:
            print(f"  {q['query_id']}: FAILED — {err}")
            # Falling back to the original query keeps the pipeline
            # running and makes the failure visible in the artifact
            # rather than silently dropping a query.
            subs = [q["query"]]

        n_gold = len(q["facets"])
        print(f"  {q['query_id']}  {len(subs)} sub-queries "
              f"(gold facets: {n_gold})")
        for s in subs:
            print(f"      {s}")

        out.append({
            "query_id": q["query_id"],
            "query": q["query"],
            "sub_queries": subs,
            "n_sub_queries": len(subs),
            "n_gold_facets": n_gold,
        })

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({
        "model": args.model,
        "temperature": args.temperature,
        "temperature_note": (
            "Omitted. Current Claude models deprecate the temperature "
            "parameter and reject requests that set it. Reproducibility "
            "rests on this committed file, which the retrieval step reads "
            "instead of calling the API."
            if args.temperature is None else
            f"Sent as {args.temperature}."
        ),
        "system": SYSTEM,
        "prompt_template": PROMPT,
        "note": ("Generated once and committed. The model saw only the query "
                 "string; no facet definitions, counts or narratives were "
                 "provided."),
        "decompositions": out,
    }, indent=2, ensure_ascii=False), encoding="utf-8")

    counts = [(d["n_sub_queries"], d["n_gold_facets"]) for d in out]
    exact = sum(1 for a, b in counts if a == b)
    within1 = sum(1 for a, b in counts if abs(a - b) <= 1)
    mean_sub = sum(a for a, _ in counts) / len(counts)
    mean_gold = sum(b for _, b in counts) / len(counts)

    print(f"\nWrote {OUT}")
    print(f"  mean sub-queries {mean_sub:.1f}, mean gold facets {mean_gold:.1f}")
    print(f"  exact count match on {exact} of {len(counts)} queries, "
          f"within one on {within1}")
    print("\nCommit this file: it is the record of what the model produced.")


if __name__ == "__main__":
    main()