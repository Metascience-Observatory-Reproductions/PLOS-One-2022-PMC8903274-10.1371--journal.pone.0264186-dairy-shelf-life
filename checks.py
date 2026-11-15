"""Consistency checks on S1 Data, sheet "i" that need no generator except check 8
(a scan of the same stream for the other columns). Needs numpy and scipy."""
import csv
import math
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "S1_sheet_i.csv", encoding="utf-8")))
col = {c: np.array([float(r[c]) for r in rows]) for c in rows[0]}
G, beta, j = col["G(i)"], col["beta(i)"], col["j"]
n = len(rows)

print("1. Rows and suppliers")
print(f"   {n} items (rows), {len(set(j))} distinct suppliers j (paper: 423 items, 37 suppliers)")

print("2. G(i) values")
cnt = Counter(int(x) for x in G)
print("   counts:", {k: cnt[k] for k in sorted(cnt)})
chi = stats.chisquare([cnt[v] for v in range(31, 36)])
print(f"   chi-square vs equal frequencies: chi2 = {chi.statistic:.2f}, p = {chi.pvalue:.2f}")
print(f"   min {G.min():.0f}, max {G.max():.0f}; planning horizon in sheet 's,T' is T = 30 days, so every item's G(i) exceeds it")

print("3. How much evidence one stream block is")
print(f"   {n} values with 5 levels each = {n * math.log2(5):.0f} bits; chance of a given 423-value pattern = 5^-{n}")

u = np.random.RandomState(5489).random_sample(n)
g = np.floor(31 + 5 * u)
print("4. First three rows")
print(f"   rows i = 1-3: G(i) = {G[:3].astype(int).tolist()}, floor(31 + 5u) for draws 0-2 = {g[:3].astype(int).tolist()}")
print(f"   all {n}: {int((g == G).sum())} equal; the screen's block covered rows i = 4-423 (draws 3-422)")

print("5. Does G(i) depend on the product? Rows identical in every column except G(i) and beta(i)")
keys = [c for c in col if c not in ("G(i)", "beta(i)", "i", "k")]
groups = defaultdict(list)
for idx in range(n):
    groups[tuple(col[c][idx] for c in keys)].append(idx)
multi = [v for v in groups.values() if len(v) > 1]
varyG = [v for v in multi if len(set(G[v])) > 1]
varyB = [v for v in multi if len(set(beta[v])) > 1]
print(f"   {len(multi)} groups of 2+ rows share j, c, p, h, delta, br, s, lc and alpha ({sum(len(v) for v in multi)} rows)")
print(f"   within {len(varyG)} of them G(i) differs; within {len(varyB)} beta(i) differs")
ex = max(multi, key=len)
print(f"   largest group: rows i = {[int(col['i'][x]) for x in ex]}, G(i) = {G[ex].astype(int).tolist()}, beta(i) = {beta[ex].tolist()}")

print("6. G(i) against the other columns and against supplier")
for c in ("c(i)", "p(i)", "h(i)", "delta(i)", "br(i)", "s(i)", "lc(i)", "beta(i)", "i"):
    r = stats.spearmanr(G, col[c])
    print(f"   Spearman G(i) vs {c:9s}: rho = {r.statistic:+.3f}, p = {r.pvalue:.2f}")
kw = stats.kruskal(*[G[j == s] for s in sorted(set(j))])
print(f"   Kruskal-Wallis of G(i) across the 37 suppliers: H = {kw.statistic:.1f}, p = {kw.pvalue:.2f}")

print("7. Other columns: exact relations (not generator output)")
print(f"   alpha (i) / c(i): min {np.min(col['alpha (i)'] / col['c(i)']):.12f}, max {np.max(col['alpha (i)'] / col['c(i)']):.12f}")
print(f"   beta(i): {len(set(beta))} distinct values, min {beta.min()}, max {beta.max()}, all on a 0.01 grid: "
      f"{bool(np.allclose(beta * 100, np.round(beta * 100)))}; {int((beta == 0).sum())} zeros")

print("8. Same stream, other columns: sliding correlation with RandomState(5489).random_sample, draws 0-200,000")
U = np.random.RandomState(5489).random_sample(200000)
cs, cs2 = np.cumsum(np.r_[0, U]), np.cumsum(np.r_[0, U * U])
m = (cs[n:] - cs[:-n]) / n
v = (cs2[n:] - cs2[:-n]) / n - m * m
for c in ("c(i)", "p(i)", "h(i)", "delta(i)", "br(i)", "G(i)", "beta(i)", "s(i)", "lc(i)", "alpha (i)"):
    x = col[c]
    x = (x - x.mean()) / x.std()
    L = len(U) + n
    r = np.fft.irfft(np.fft.rfft(U, L) * np.fft.rfft(x[::-1], L), L)[n - 1:len(U)] / n / np.sqrt(v)
    k = int(np.argmax(np.abs(r)))
    print(f"   {c:10s}: strongest offset {k:6d}, r = {r[k]:+.3f}")
print("   (|r| near 0.2-0.25 is the chance maximum over 200,000 offsets; a column built as an increasing function of")
print("    the draws at an offset would give r close to 1, as G(i) does at offset 0.)")
