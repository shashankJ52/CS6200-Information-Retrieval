"""
systems/dpp_run.py — determinantal point process re-ranking.

Where MMR penalises a candidate by its single nearest neighbour already
ranked, a DPP scores the whole selected set at once. The kernel

    L = Diag(q) S Diag(q),    q_i = exp(alpha * rel_i)

gives any subset Y a probability proportional to det(L_Y), which is the
squared volume of the parallelepiped its vectors span. Volume grows
with quality and collapses when vectors align, so a set of ten
near-duplicates is improbable however relevant each one is. That is a
genuinely different notion of diversity from MMR's pairwise maximum: it
can see that three documents are mutually redundant even when no two of
them are especially close.

Finding the highest-probability set is NP-hard, so this uses the
standard greedy approximation, adding whichever document most increases
the log determinant.

Two numerical points, both of which matter in practice:

  The objective decomposes. Because the kernel is a diagonal rescaling
  of S, the gain from adding document i is

      2 * alpha * rel_i  +  log(d_i^2)

  where d_i^2 is i's residual variance after projecting out the
  documents already chosen. Working with that form avoids ever forming
  exp(alpha * rel) explicitly, which overflows for alpha above about 350
  and loses precision well before that.

  Similarities must stay positive semi-definite. The cosine Gram matrix
  of unit vectors is PSD by construction; the per-query stretching used
  in the MMR experiment is an affine shift that can destroy that, so it
  is deliberately not offered here. A tiny ridge is added instead to
  keep the Cholesky stable when two abstracts are near-identical.

Theta trades relevance against volume on the same 0 to 1 scale as MMR's
lambda, via alpha = theta / (2 * (1 - theta)). Theta cannot reach
exactly 1, since alpha would be infinite, so 0.99 stands in as the
control. It is a weaker control than MMR's lambda = 1.0, which is exact:
here the relevance term only swamps the volume term once 2 * alpha times
the spread of relevance exceeds the spread of log(d^2), which is a few
units. With BM25 scores spread across a pool that happens at alpha near
50, so theta = 0.99 reproduces the relevance ordering. Where relevance
is nearly flat across a pool, no theta recovers it, because there is no
relevance signal to recover; the script reports the match rate per theta
so this is visible rather than assumed.

    python src/systems/dpp_run.py
    python src/systems/dpp_run.py --selftest
"""

import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from common import load_candidates, write_run

THETAS = [0.99, 0.9, 0.8, 0.5, 0.2]
RIDGE = 1e-6


def normalise(x):
    """Min-max to [0, 1]; a flat vector maps to all ones."""
    lo, hi = float(x.min()), float(x.max())
    return np.ones_like(x) if hi - lo < 1e-12 else (x - lo) / (hi - lo)


def greedy_map(S, rel, alpha, k):
    """Greedy MAP for L = Diag(exp(alpha*rel)) S Diag(exp(alpha*rel)).

    Chen, Zhang and Zhou (2018). Maintains, for every unselected i, the
    component of i orthogonal to everything selected so far; its squared
    length d2[i] is the determinant ratio contributed by S. Each step
    costs O(n) rather than the O(n * k^3) a naive determinant would.
    """
    n = len(rel)
    k = min(k, n)
    quality = 2.0 * alpha * rel          # log of q_i^2, kept in log space

    d2 = np.diag(S).astype(np.float64).copy()
    c = np.zeros((k, n))                 # Cholesky rows built up as we go
    selected = []

    for step in range(k):
        with np.errstate(divide="ignore", invalid="ignore"):
            score = quality + np.log(np.maximum(d2, 1e-300))
        score[selected] = -np.inf

        # Documents whose residual variance has collapsed are exact
        # duplicates of something already chosen. They carry no volume,
        # so they are ordered by relevance alone after the rest.
        usable = d2 > 1e-10
        usable[selected] = False
        if not usable.any():
            rest = [i for i in np.argsort(-rel, kind="stable")
                    if i not in selected]
            selected.extend(rest[:k - len(selected)])
            break

        masked = np.where(usable, score, -np.inf)
        j = int(np.argmax(masked))
        selected.append(j)
        if len(selected) == k:
            break

        # Project the chosen column out of every remaining one.
        prev = c[:step, j] if step else np.zeros(0)
        e = (S[j] - (c[:step].T @ prev if step else 0.0)) / np.sqrt(d2[j])
        c[step] = e
        d2 = d2 - e ** 2

    return selected


def rank(cands, theta, k=None):
    rel = normalise(cands.bm25).astype(np.float64)
    S = cands.similarity().astype(np.float64)
    S = S + RIDGE * np.eye(len(S))

    alpha = theta / (2.0 * (1.0 - theta))
    order = greedy_map(S, rel, alpha, k or len(cands))
    return [cands.doc_ids[i] for i in order]


# ------------------------------------------------------------ self-test

def _brute_greedy(S, rel, alpha, k):
    """Same selection by explicit log-determinants. Slow, obviously correct."""
    n = len(rel)
    logq = alpha * rel
    sel = []
    for _ in range(min(k, n)):
        best, best_v = None, -np.inf
        for i in range(n):
            if i in sel:
                continue
            idx = sel + [i]
            sub = S[np.ix_(idx, idx)]
            sign, logdet = np.linalg.slogdet(sub)
            if sign <= 0:
                continue
            v = 2 * logq[idx].sum() + logdet
            if v > best_v:
                best, best_v = i, v
        if best is None:
            break
        sel.append(best)
    return sel


def _selftest():
    ok = True
    rng = np.random.default_rng(7)

    def check(label, cond):
        nonlocal ok
        ok &= cond
        print(f"  {'PASS' if cond else 'FAIL'}  {label}")

    print("\ngreedy MAP against explicit log-determinants")
    for trial in range(5):
        n, dim = 14, 6
        V = rng.normal(size=(n, dim))
        V /= np.linalg.norm(V, axis=1, keepdims=True)
        S = V @ V.T + 1e-6 * np.eye(n)
        rel = rng.random(n)
        for alpha in (0.0, 1.0, 5.0):
            fast = greedy_map(S, rel, alpha, 6)
            slow = _brute_greedy(S, rel, alpha, 6)
            check(f"trial {trial} alpha={alpha}: {fast} == {slow}", fast == slow)

    print("\nbehaviour on a constructed pool")
    # A and B identical in direction, C orthogonal. A is most relevant.
    V = np.array([[1, 0], [1, 0], [0, 1]], dtype=float)
    S = V @ V.T + 1e-6 * np.eye(3)
    rel = np.array([1.0, 0.95, 0.4])

    # High alpha: relevance dominates, so the near-duplicate is tolerated.
    hi = greedy_map(S, rel, 50.0, 3)
    check(f"alpha=50 takes the duplicate second: {hi}", hi[1] == 1)

    # Low alpha: volume dominates, so the orthogonal document comes second.
    lo = greedy_map(S, rel, 0.5, 3)
    check(f"alpha=0.5 takes the orthogonal doc second: {lo}", lo[1] == 2)

    print("\nthe theta control converges when relevance has a spread")
    n, dim = 30, 12
    V = rng.normal(size=(n, dim))
    V /= np.linalg.norm(V, axis=1, keepdims=True)
    S = V @ V.T + 1e-6 * np.eye(n)
    rel = rng.random(n)
    want = list(np.argsort(-rel, kind="stable"))[:10]
    for theta in (0.9, 0.99):
        alpha = theta / (2 * (1 - theta))
        got = greedy_map(S, rel, alpha, 10)
        hits = sum(1 for a, b in zip(got, want) if a == b)
        print(f"        theta={theta}: {hits}/10 match pure relevance")
    check("theta=0.99 reproduces the relevance ordering",
          greedy_map(S, rel, 49.5, 10) == want)

    print("\nproperties")
    n = 20
    V = rng.normal(size=(n, 5))
    V /= np.linalg.norm(V, axis=1, keepdims=True)
    S = V @ V.T + 1e-6 * np.eye(n)
    rel = rng.random(n)
    full = greedy_map(S, rel, 2.0, n)
    check("returns every document exactly once", sorted(full) == list(range(n)))
    check("deterministic", greedy_map(S, rel, 2.0, n) == full)
    check("first pick is the most relevant at high alpha",
          greedy_map(S, rel, 200.0, 3)[0] == int(np.argmax(rel)))

    # Exact duplicates must not break the Cholesky.
    V2 = np.vstack([V, V[0]])
    S2 = V2 @ V2.T + 1e-6 * np.eye(n + 1)
    rel2 = np.append(rel, rel[0])
    dup = greedy_map(S2, rel2, 2.0, n + 1)
    check("survives exact duplicates", sorted(dup) == list(range(n + 1)))

    print("\n" + ("All self-tests passed." if ok else "FAILURES ABOVE."))
    return ok


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--thetas", type=float, nargs="+", default=THETAS)
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()

    if args.selftest:
        raise SystemExit(0 if _selftest() else 1)

    candidates = load_candidates(with_vectors=True)

    bm25_order = {}
    run_file = Path("data/runs/bm25.run")
    if run_file.exists():
        for line in run_file.read_text(encoding="utf-8").splitlines():
            p = line.split()
            bm25_order.setdefault(p[0], []).append((int(p[3]), p[2]))
        bm25_order = {q: [d for _, d in sorted(v)] for q, v in bm25_order.items()}

    for theta in args.thetas:
        alpha = theta / (2.0 * (1.0 - theta))
        rankings = {c.query_id: rank(c, theta) for c in candidates}
        write_run(f"dpp_t{theta:g}".replace(".", ""), rankings)

        if bm25_order:
            agree = sum(
                1 for q in rankings
                for a, b in zip(rankings[q][:10], bm25_order[q][:10]) if a == b)
            total = 10 * len(rankings)
            print(f"  theta={theta:g} (alpha={alpha:.1f}): "
                  f"{agree}/{total} top-10 slots match BM25")


if __name__ == "__main__":
    main()