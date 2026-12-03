"""
bootstrap.py — confidence intervals for the system comparisons.

Milestone A3. Seventeen queries is a small sample, and a mean difference
of 0.027 across seventeen numbers is not obviously different from zero.
This resamples the queries with replacement to find out which gaps
survive doubt.

Why resample queries rather than documents. The quantity reported is a
mean over queries, so the queries are the sampling unit: the question
being asked is what would happen with a different seventeen queries
drawn from the same kind of literature, not with different documents
for these seventeen. Resampling documents would answer a question
nobody asked and would give intervals that are far too narrow.

The paired bootstrap matters more than the interval on either system
alone. Both systems are scored on the same queries, so their errors are
correlated: a query that is hard for one is usually hard for the other.
Taking the difference per query before resampling removes that shared
variation, which is why a difference can be significant even when the
two systems' own intervals overlap heavily. Overlapping intervals are
not evidence of no difference, and that is worth stating in the
write-up, because reading two separate intervals is the usual mistake.

    python src/bootstrap.py
    python src/bootstrap.py --metric ndcg --iterations 20000
    python src/bootstrap.py --selftest
"""

import argparse
import json
from pathlib import Path

import numpy as np

RESULTS = Path("data/results.json")
ITERATIONS = 10000
SEED = 20261203

# The comparisons worth making, in the order the argument runs.
PAIRS = [
    ("decomp", "bm25"),
    ("concat", "bm25"),
    ("decomp", "concat"),
    ("mmr_l05", "bm25"),
    ("dpp_t09", "bm25"),
    ("dpp_t09", "mmr_l05"),
]


def percentile_ci(samples, level=0.95):
    lo = (1 - level) / 2 * 100
    return float(np.percentile(samples, lo)), float(np.percentile(samples, 100 - lo))


def bootstrap_mean(values, n, rng):
    """Resampled means of one system's per-query scores."""
    idx = rng.integers(0, len(values), size=(n, len(values)))
    return values[idx].mean(axis=1)


def bootstrap_diff(a, b, n, rng):
    """Resampled means of the per-query difference a - b.

    The same resampled query indices are applied to both systems, which
    is what makes this paired: each bootstrap sample asks what the
    difference would be on a different draw of queries, holding the
    pairing intact.
    """
    d = a - b
    idx = rng.integers(0, len(d), size=(n, len(d)))
    return d[idx].mean(axis=1)


def _selftest():
    ok = True
    rng = np.random.default_rng(1)

    def check(label, cond):
        nonlocal ok
        ok &= cond
        print(f"  {'PASS' if cond else 'FAIL'}  {label}")

    print("\ncoverage of the interval")
    # With a known mean, roughly 95% of intervals should contain it.
    hits = 0
    trials = 300
    for _ in range(trials):
        sample = rng.normal(0.5, 0.1, size=17)
        lo, hi = percentile_ci(bootstrap_mean(sample, 2000, rng))
        hits += lo <= sample.mean() <= hi
    check(f"interval contains the sample mean in {hits}/{trials}",
          hits == trials)

    print("\npairing")
    # Two systems differing by a constant: the difference has no
    # variance, so the interval must collapse onto that constant.
    base = rng.normal(0.5, 0.2, size=17)
    shifted = base + 0.03
    lo, hi = percentile_ci(bootstrap_diff(shifted, base, 5000, rng))
    check(f"constant shift gives a point interval: [{lo:.4f}, {hi:.4f}]",
          abs(lo - 0.03) < 1e-9 and abs(hi - 0.03) < 1e-9)

    # And the unpaired view of the same data is far wider, which is the
    # whole reason for pairing.
    wa = percentile_ci(bootstrap_mean(shifted, 5000, rng))
    wb = percentile_ci(bootstrap_mean(base, 5000, rng))
    overlap = wa[0] < wb[1] and wb[0] < wa[1]
    check("separate intervals overlap despite a real difference", overlap)

    print("\nno difference")
    same = rng.normal(0.5, 0.2, size=17)
    lo, hi = percentile_ci(bootstrap_diff(same, same.copy(), 5000, rng))
    check("identical systems give a zero interval", lo == 0.0 and hi == 0.0)

    print("\ndeterminism")
    r1 = np.random.default_rng(SEED)
    r2 = np.random.default_rng(SEED)
    v = rng.normal(0.5, 0.2, size=17)
    check("same seed gives the same samples",
          np.array_equal(bootstrap_mean(v, 100, r1), bootstrap_mean(v, 100, r2)))

    print("\n" + ("All self-tests passed." if ok else "FAILURES ABOVE."))
    return ok


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--metric", default="alpha_ndcg",
                    choices=["alpha_ndcg", "ndcg", "s_recall"])
    ap.add_argument("--iterations", type=int, default=ITERATIONS)
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()

    if args.selftest:
        raise SystemExit(0 if _selftest() else 1)

    if not RESULTS.exists():
        raise SystemExit(f"No {RESULTS}. Run evaluate.py first.")
    data = json.loads(RESULTS.read_text(encoding="utf-8"))
    systems = data["systems"]

    qids = sorted(next(iter(systems.values())))
    scores = {name: np.array([per_q[q][args.metric] for q in qids])
              for name, per_q in systems.items()}

    rng = np.random.default_rng(SEED)
    n = args.iterations

    print(f"\n{args.metric} over {len(qids)} queries, "
          f"{n:,} bootstrap samples, seed {SEED}\n")

    print(f"  {'system':<14} {'mean':>7}  {'95% interval':>18}")
    print("  " + "-" * 44)
    for name in sorted(scores):
        v = scores[name]
        lo, hi = percentile_ci(bootstrap_mean(v, n, rng))
        print(f"  {name:<14} {v.mean():>7.4f}  [{lo:>7.4f}, {hi:>7.4f}]")

    print(f"\n  paired differences\n")
    print(f"  {'comparison':<24} {'diff':>8}  {'95% interval':>19}  verdict")
    print("  " + "-" * 70)

    for a, b in PAIRS:
        if a not in scores or b not in scores:
            print(f"  {a} vs {b}: not in results, skipped")
            continue
        d = scores[a] - scores[b]
        lo, hi = percentile_ci(bootstrap_diff(scores[a], scores[b], n, rng))
        # An interval excluding zero is the usual significance criterion
        # here. It is a statement about this sample of queries, not a
        # claim that the effect generalises to other literatures.
        clears = lo > 0 or hi < 0
        wins = int((d > 0).sum())
        verdict = ("excludes zero" if clears else "includes zero")
        print(f"  {a + ' vs ' + b:<24} {d.mean():>+8.4f}  "
              f"[{lo:>+7.4f}, {hi:>+7.4f}]  {verdict}"
              f"   ({wins}/{len(d)} queries)")

    print("\n  Two systems' own intervals can overlap while the paired")
    print("  difference excludes zero. The paired column is the one that")
    print("  answers whether one system beat the other on these queries.")


if __name__ == "__main__":
    main()