"""Regenerate the 'G(i)' column of S1 Data, sheet "i" (pone.0264186.s001.xlsx) with NumPy only.

Recipe: np.random.RandomState(5489).random_sample(423) is MATLAB's default stream (rng('default'),
rand); G(i) = floor(31 + 5 * u) for the 423 items, in row order, from draw 0.

Writes compare.csv (published, generated = exact 31 + 5u before flooring, diff = published - generated)
and exits non-zero unless every printed G(i) equals floor() of the generated value.
"""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "S1_sheet_i.csv", encoding="utf-8")))
n = len(rows)                                   # 423 items

u = np.random.RandomState(5489).random_sample(n)  # draws 0 .. 422
gen = 31 + 5 * u                                # uniform on [31, 36)

out, ok = [], 0
for r, g in zip(rows, gen):
    pub = float(r["G(i)"])
    good = np.floor(g) == pub                   # printed value is floor() of the generated one
    ok += bool(good)
    d = pub - g
    out.append({"j": r["j"], "i": r["i"], "sheet_row": int(r["i"]) + 1,
                "G(i)_published": r["G(i)"], "G(i)_generated": repr(float(g)),
                "G(i)_diff": "0" if d == 0 else f"{d:.2e}", "G(i)_floor_of_generated": int(np.floor(g))})
with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

print(f"G(i): {ok} of {n} cells reproduced (printed = floor(31 + 5u), seed 5489, draws 0-{n - 1})")
print(f"\n{ok} of {n} cells reproduced.")
sys.exit(0 if ok == n else 1)
