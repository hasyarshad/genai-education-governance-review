"""Breadth-adjusted co-occurrence test for all 385 category pairs.

    python cooccurrence_null_model.py            (100,000 draws, about 3 minutes)
    python cooccurrence_null_model.py 2000       (quick check with fewer draws)

Input   ../08_results/included_documents.csv   (164 documents x 34 categories)
Output  cooccurrence_null_model.csv             (one row per pair, written next to this script)

Method
- The 164 x 34 document-by-category matrix (11 principles, 12 mechanisms and 11 risks
  together) is randomized with the curveball algorithm (Strona et al. 2014). Every
  randomized matrix keeps each document's total number of codes across P, M and R, and
  each category's number of documents.
- Burn-in: 20 x 164 trades. Then 100,000 matrices are drawn, with one sweep of 164 trades
  between draws. Random seed 20261205.
- For each principle-mechanism, principle-risk and mechanism-risk pair (385 pairs), the
  observed number of documents coded for both categories is compared with its null
  distribution:
    null_mean, null_sd   mean and standard deviation over the draws
    ses                  (observed - null_mean) / null_sd
    p                    empirical two-sided p: 2 * (min(#draws >= observed, #draws <= observed) + 1) / (draws + 1)
    q_bh                 Benjamini-Hochberg adjusted p over all 385 pairs (Benjamini and Hochberg 1995)
    verdict              above / below chance if q_bh < 0.05, otherwise not distinguishable from chance
- Testability. A pair can co-occur in at most min(n_a, n_b) documents. For very common and
  very rare categories even that maximum may not be significant:
    max_possible         min(n_a, n_b)
    overlap              observed / max_possible
    p_at_max             empirical two-sided p if the pair co-occurred in max_possible documents
    testable_above       1 if p_at_max is at or below the largest raw p that was significant
                         after the Benjamini-Hochberg correction (so complete overlap would have
                         been found above chance, all other pairs unchanged); 0 otherwise
"""
import csv
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', '08_results', 'included_documents.csv')
OUT = os.path.join(HERE, 'cooccurrence_null_model.csv')
S = int(sys.argv[1]) if len(sys.argv) > 1 else 100_000
SEED = 20261205
rnd = random.Random(SEED)

with open(SRC, encoding='utf-8-sig', newline='') as f:
    inc = list(csv.DictReader(f))
P = [f'P{i}' for i in range(1, 12)]
M = [f'M{i}' for i in range(1, 13)]
R = [f'R{i}' for i in range(1, 12)]
C = P + M + R
ix = {c: k for k, c in enumerate(C)}
pairs = [(a, b) for A, B in [(P, M), (P, R), (M, R)] for a in A for b in B]
rows = [set(k for k, c in enumerate(C) if r[c] == '1') for r in inc]
N = len(rows)
n = {c: sum(r[c] == '1' for r in inc) for c in C}


def counts(rs):
    col = [0] * len(C)
    for d, s in enumerate(rs):
        bit = 1 << d
        for k in s:
            col[k] |= bit
    return {(a, b): (col[ix[a]] & col[ix[b]]).bit_count() for a, b in pairs}


def trade(rs):
    """One curveball trade between two random documents."""
    i, j = rnd.sample(range(N), 2)
    a, b = rs[i] - rs[j], rs[j] - rs[i]
    if not a or not b:
        return
    pool = list(a | b)
    rnd.shuffle(pool)
    shared = rs[i] & rs[j]
    rs[i] = shared | set(pool[:len(a)])
    rs[j] = shared | set(pool[len(a):])


obs = counts(rows)
cur = [set(s) for s in rows]
for _ in range(20 * N):                     # burn-in
    trade(cur)
null = {p: [] for p in pairs}
for s in range(S):
    for _ in range(N):                      # one sweep between draws
        trade(cur)
    c = counts(cur)
    for p in pairs:
        null[p].append(c[p])


def emp_p(v, x):
    ge = sum(y >= x for y in v)
    le = sum(y <= x for y in v)
    return min(1.0, 2 * (min(ge, le) + 1) / (S + 1))


res = []
for p in pairs:
    v = null[p]
    mu = sum(v) / S
    sd = (sum((x - mu) ** 2 for x in v) / (S - 1)) ** 0.5
    mx = min(n[p[0]], n[p[1]])
    res.append(dict(pair=f'{p[0]}-{p[1]}', observed=obs[p], null_mean=round(mu, 1),
                    ses=round((obs[p] - mu) / sd, 2) if sd else 0.0, p=emp_p(v, obs[p]),
                    n_a=n[p[0]], n_b=n[p[1]], max_possible=mx, overlap=round(obs[p] / mx, 3) if mx else 0.0,
                    null_sd=round(sd, 2), p_at_max=emp_p(v, mx)))

m = len(res)
order = sorted(range(m), key=lambda k: res[k]['p'])
prev = 1.0
for rank in range(m, 0, -1):
    k = order[rank - 1]
    prev = min(prev, res[k]['p'] * m / rank)
    res[k]['q_bh'] = prev
for r in res:
    r['verdict'] = ('above chance' if r['ses'] > 0 else 'below chance') if r['q_bh'] < 0.05 else 'not distinguishable from chance'
sig = [r['p'] for r in res if r['q_bh'] < 0.05]
cut = max(sig) if sig else 0.0
for r in res:
    r['testable_above'] = int(r['p_at_max'] <= cut)

cols = ['pair', 'observed', 'null_mean', 'ses', 'p', 'q_bh', 'verdict',
        'n_a', 'n_b', 'max_possible', 'overlap', 'null_sd', 'p_at_max', 'testable_above']
with open(OUT, 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=cols)
    w.writeheader()
    for r in res:
        r2 = dict(r)
        r2['p'] = f"{r['p']:.3g}"
        r2['q_bh'] = f"{r['q_bh']:.3g}"
        r2['p_at_max'] = f"{r['p_at_max']:.3g}"
        w.writerow({k: r2[k] for k in cols})

from collections import Counter
print(f'draws={S}; seed={SEED}; pairs={m}; verdicts:', dict(Counter(r['verdict'] for r in res)))
print(f'largest significant raw p = {cut:.3g}; pairs testable for an above-chance link: '
      f'{sum(r["testable_above"] for r in res)} of {m}')
print('written:', OUT)
