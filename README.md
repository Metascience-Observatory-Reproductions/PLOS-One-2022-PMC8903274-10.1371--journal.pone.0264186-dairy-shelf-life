# Reproducing data in "An integrated optimization model and metaheuristics for assortment planning, shelf space allocation, and inventory management of perishable products: A real application" with a random number generator

**Summary**

- All **423 values** of column `G(i)` in the paper's S1 Data (sheet `i`, one row per item) are reproduced exactly by `floor(31 + 5 * rand)`, using MATLAB's default random stream (Mersenne Twister, seed 5489) from its first draw, one draw per row in row order.
- `G(i)` is defined in the paper as the "Maximum lifetime of product i". The case study is presented as real: "we use the data of a real case in Iran", "the data for dairy products consisting of 423 items".
- The paper does not say that `G(i)` was simulated or drawn at random.
- The values do not track the product: 28 of the 31 groups of rows that are identical in every other column except `beta(i)` have different `G(i)` values, and `G(i)` is uncorrelated with every other column (`checks.py`, checks 5 and 6).
- No other column of the sheet is reproduced by this stream (`checks.py`, check 8).

## Paper

Seyed Jafar Sajadi and Ali Ahmadi. "An integrated optimization model and metaheuristics for assortment planning, shelf space allocation, and inventory management of perishable products: A real application." *PLOS ONE* 2022; 17(3): e0264186.
[doi:10.1371/journal.pone.0264186](https://doi.org/10.1371/journal.pone.0264186) ·
[Europe PMC](https://europepmc.org/article/PMC/PMC8903274).

## Dataset

The article's only supplementary data file is S1 Data (`pone.0264186.s001.xlsx`). Its sheet `i` has one row for each of 423 items and 13 columns: `j` (supplier), `i`, `k`, `c(i)`, `p(i)`, `h(i)`, `delta(i)`, `br(i)`, `G(i)`, `beta(i)`, `s(i)`, `lc(i)`, `alpha (i)`. `S1_sheet_i.csv` is that sheet, transcribed with the workbook's own headers and all 423 rows. The other sheets (`a(i,j)`, `dnorm(i,t)`, `j`, `s,T`, `w(i,k)`) hold the supplier-item incidence, daily demand, supplier costs, the shelf space and horizon, and the substitution matrix.

What the paper says about these values:

- The parameter table defines "G_i" as "Maximum lifetime of product i" (Section 3.2, Parameters), and the model sums over lifetimes g in G_i.
- Section 5.4, "A real case study": "To implement and analyze the developed model, we use the data of a real case in Iran." and "We considered for our problem the data for dairy products consisting of 423 items, supplied by 37 suppliers, in a 30-day interval."
- Data Availability: "All relevant data are within the paper and its Supporting information files."
- The only random-number text concerns the algorithms (Section 4.2, Initial solution generation): "the cells of matrixes and vectors P1, P2, …, P7 are filled randomly in their authorized ranges." Nothing says that item parameters were simulated, randomised or anonymised.
- Software (Section 5): "GAMS 24.1.2 (BARON Solver) and Matlab 2019(b)".

## Finding

```matlab
rng('default')                 % Mersenne Twister, seed 5489
u = rand(423, 1);              % one draw per item, in row order, from the first draw
G = floor(31 + 5 * u);         % integers 31..35
```

- **Range and distribution.** `G(i)` takes the five integers 31 to 35, each in about a fifth of the rows (93, 77, 90, 79 and 84 items), which is what `floor(31 + 5u)` gives for uniform `u`.
- **Stream positions.** Draws 0 to 422, one for each row, with no gaps. This is the first use of the stream.
- **Rows 1 to 3.** The screen's block began at the fourth item (draws 3-422, 420 values). The first three items also equal draws 0-2, so all 423 cells match.
- **No derived columns.** `G(i)` is not computed from other columns here; the other columns are checked separately below.
- **The paper does not say** the values were simulated. It presents them as the lifetimes of real dairy products.

Run `python replay.py` (NumPy only) or `octave --no-gui --quiet replay.m`. Either regenerates every cell and exits non-zero on a mismatch. `replay.py` prints:

    G(i): 423 of 423 cells reproduced (printed = floor(31 + 5u), seed 5489, draws 0-422)

    423 of 423 cells reproduced.

and `replay.m` ends with `423 of 423 cells reproduced in MATLAB/Octave.`

## Published vs generated values

`generated` is `31 + 5u` before flooring; the printed value is its `floor()`. The table is built from `compare.csv`, which has all 423 rows.

| i | sheet row | `G(i)` published | generated, exact (31 + 5u) | floor of generated |
|---|---|---|---|---|
| 1 | 2 | 35 | 35.0736 | 35 |
| 2 | 3 | 35 | 35.5290 | 35 |
| 3 | 4 | 31 | 31.6349 | 31 |
| 4 | 5 | 35 | 35.5669 | 35 |
| 5 | 6 | 34 | 34.1618 | 34 |
| 6 | 7 | 31 | 31.4877 | 31 |
| … | | | | |
| 421 | 422 | 34 | 34.8940 | 34 |
| 422 | 423 | 33 | 33.1173 | 33 |
| 423 | 424 | 31 | 31.4541 | 31 |

## Supporting observations (`python checks.py`)

Output is saved in `checks_output.txt`.

1. **Count and suppliers.** The sheet has 423 items and 37 distinct suppliers, the numbers quoted in Section 5.4.
2. **Values and horizon.** `G(i)` counts are 93, 77, 90, 79 and 84 for 31 to 35 (chi-square against equal frequencies p = 0.69). The sheet `s,T` gives `T` = 30 days, so every item's `G(i)` exceeds the 30-day horizon.
3. **Evidence in the match.** 423 values with five levels each is 423 × log2(5) = 982 bits. The values are one uninterrupted block of one stream, not a small-integer column that matches by chance.
4. **First three rows.** Items 1 to 3 have `G(i)` = 35, 35, 31, equal to draws 0-2; all 423 cells match.
5. **`G(i)` does not follow the product.** 31 groups of two or more rows (66 rows) share every column except `i`, `k`, `G(i)` and `beta(i)`: the same supplier, cost, price, holding cost, display, width, shortage, penalty and destruction cost. Within 28 of those groups `G(i)` differs. The largest group is items 210, 211, 218 and 219: `G(i)` = 33, 32, 31, 32.
6. **`G(i)` is independent of the rest of the sheet.** Spearman correlations with `c(i)`, `p(i)`, `h(i)`, `delta(i)`, `br(i)`, `s(i)`, `lc(i)`, `beta(i)` and `i` all lie between −0.04 and +0.06 (p ≥ 0.19). A Kruskal-Wallis test across the 37 suppliers gives p = 0.70.
7. **Exact relation.** `alpha (i)` is 1.1 × `c(i)` in every row (to 12 decimals). That is a formula, not generator output.
8. **Other columns, same stream.** A sliding correlation of each column against draws 0 to 200,000 of the same stream gives |r| between 0.21 and 0.25 for every column except `G(i)`, the size of the chance maximum, against r = 0.98 for `G(i)` at offset 0.

## Not explained

- **How `G(i)` got into the sheet.** The paper gives no source for it. The numerical match does not say whether the values were drawn when the sheet was prepared, or later.
- **`beta(i)`** (spatial elasticity) takes 36 values from 0.00 to 0.35 on a 0.01 grid, 15 of them zeros, spread roughly evenly. The detector's screen of it found no match (`screen/beta.csv.*.json`), and neither does the stream scan (check 8), but see the next point on how weak that is. Whether it was generated is open.
- **Other columns.** `delta(i)`, `br(i)`, `h(i)`, `beta(i)` and the `dnorm(i,t)` matrix (read row-wise and column-wise) were screened without a match (`screen/`); all ten columns of sheet `i` were scanned against this one stream (check 8). `dnorm(i,t)` has a heavy-tailed count distribution that looks like sales data. Not matching one generator does not show they are measured.
- **The saved single-column screens are weak negatives.** The detector's CSV screen of `G(i)` alone, the column known to match, also came out clean (`screen/col_G.csv.*.json`), so a clean screen of a small-integer column is not conclusive. The stream scan in check 8 is the stronger test, but covers only this stream.
- **Table 1 and the paper's statistics.** Table 1 ("The parameters of sample problem") has a different G_i (2, 5, 3, 5) and is a four-item example. The paper reports no summary statistic of `G(i)`, so none could be recomputed.

## Open checks

- Whether the authors' own earlier work (a thesis or conference paper by the same authors) contains the same item table. No earlier version was found or searched beyond the article and its supplement.
- Whether the retailer's data, or the authors' working files, record shelf lives for the 423 items.
- The rest of the sheet's columns have only been tested against the detector's main index and the one stream above.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-14).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match. It does not establish how or why the values entered the paper.

## Technical notes

- `np.random.RandomState(5489).random_sample(n)` produces the same doubles as MATLAB's `rand` after `rng('default')`, one 53-bit double per call. Octave reproduces this only after loading the saved state (`mt19937_seed5489_state.txt`: the 624 words of `RandomState(5489)` and a final `1`).
- Generator name in the detector's index: `numpy_legacy:uniform`, seed 5489; map `31 + 5u`; printed value is `floor()`.
- `compare.csv` `diff` is published − exact generated value, so it is negative by the fractional part that `floor()` removed. The pass criterion is `floor(generated) == published`.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | pone.0264186.s001.xlsx [i], column 'G(i)' | `np.random.seed(5489)`, then `31 + 5 * np.random.random_sample(423)` | `rng('default')`, then `31 + 5 * rand(423, 1)` | 3–422 | 420 of 420 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **MATLAB.** `rng(seed); rand` gives the same stream as NumPy's `RandomState(seed).random_sample`;
  `rng('default')` is seed 5489. `replay.m` runs in MATLAB and in GNU Octave (Octave loads the
  MT19937 state file).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `S1_sheet_i.csv` | sheet `i` of S1 Data, transcribed with the workbook's headers |
| `replay.py` | regenerates `G(i)` with NumPy, writes `compare.csv`, exits non-zero on a mismatch |
| `replay.m`, `mt19937_seed5489_state.txt` | the same in MATLAB / GNU Octave |
| `checks.py`, `checks_output.txt` | consistency checks and their saved output |
| `compare.csv` | published, exact generated value and difference for all 423 cells |
| `screen/` | saved `rngdetect screen` output for the other columns |
| `requirements.txt`, `.gitignore` | dependencies; `sources/` is not committed |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
octave --no-gui --quiet replay.m
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

**Funding stated** (Funding). "Unfunded studies Enter: The author(s) received no specific funding for this work."

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.
