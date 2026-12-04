# Comparing the Mantel-Haenszel method across programs

```{raw} html
<p class="crumb"><a href="index.html">Tips and notes</a> / Comparing the Mantel-Haenszel method across programs</p>
```

R version of this note: [the <code>metafor</code> project tip](https://www.metafor-project.org/doku.php/tips:comp_mh_different_software).

Checked against R <code>metafor</code> 5.3-4: 75 values, largest difference 5.0e-14. [Details](../r-check/notes/comp-mh-different-software.md)

## Description

The Mantel-Haenszel (MH) method pools 2 x 2 tables from several studies without estimating a between-study variance, and it keeps working when some tables contain zero cells. Because the point estimate is a ratio of simple sums over studies, it is easy to reproduce in any program. Differences between programs therefore usually come from three choices rather than from the method itself: which variance formula is used for the standard error, whether and where a continuity correction (the "1/2") is added, and whether studies with no events in either arm are kept.

The data are the 18 trials of the data set `dat.nielweise2007` from the metadat collection (events `ai` and `ci`, group sizes `n1i` and `n2i`).
Six trials have a zero cell and one trial has no events in either arm, so the choices above matter here (the odds ratio moves from 0.299 to between 0.317 and 0.360 when 1/2 is added inside the sums). The data rows are not printed on this page.

## Code

1. Load the data set and compute the non-event counts `bi` and `di`.
2. Fit the MH model for the odds ratio, the risk ratio and the risk difference.
3. Refit the odds ratio model with scalar settings (which move only Q) and with length-two settings that put the 1/2 inside the sums (which move the estimate).
4. Compute the same pooled estimates and standard errors by hand from the sums over studies.

```python
# Mantel-Haenszel pooling: rma_mh against a hand calculation (18 trials, treatment versus control, binary outcome)
import numpy as np
import metafor as mf

dat = mf.load_dataset("dat.nielweise2007")                  # columns: ai, n1i, ci, n2i, ...
ai, n1i, ci, n2i = (np.asarray(dat[k], dtype=float) for k in ("ai", "n1i", "ci", "n2i"))
bi, di = n1i - ai, n2i - ci                              # non-events in the two arms

# Built-in Mantel-Haenszel fits for the three common measures
fit_or = mf.rma_mh(ai=ai, bi=bi, ci=ci, di=di, measure="OR")
fit_rr = mf.rma_mh(ai=ai, bi=bi, ci=ci, di=di, measure="RR")
fit_rd = mf.rma_mh(ai=ai, bi=bi, ci=ci, di=di, measure="RD")
print(fit_or.beta, fit_or.se, fit_or.QE)

# Scalar settings change only the study-level effect sizes and sampling variances, so they move Q but not the pooled estimate
fit_or_all = mf.rma_mh(ai=ai, bi=bi, ci=ci, di=di, measure="OR", to="all")
fit_or_none = mf.rma_mh(ai=ai, bi=bi, ci=ci, di=di, measure="OR", add=0)
fit_or_keep = mf.rma_mh(ai=ai, bi=bi, ci=ci, di=di, measure="OR", drop00=False)

# A list of length two sends the second element to the Mantel-Haenszel sums themselves
# (first element: study-level effects and Q). Vary where the 1/2 goes in the sums and whether double-zero studies are kept there.
sums_grid = [(to2, keep2) for keep2 in (False, True) for to2 in ("none", "only0", "all")]
sums_name = [to2 + ("_keep" if keep2 else "_drop") for to2, keep2 in sums_grid]
fits_sums = {nm: mf.rma_mh(ai=ai, bi=bi, ci=ci, di=di, measure="OR",
                           add=[0.5, 0.5], to=["only0", to2], drop00=[True, not keep2])
             for nm, (to2, keep2) in zip(sums_name, sums_grid)}
for nm, f in fits_sums.items():
    print(nm, np.exp(np.ravel(f.beta)[0]), np.ravel(f.se)[0], f.QE, f.k)

# The same estimates by hand from the sums over studies (Mantel-Haenszel point estimate;
# Robins-Breslow-Greenland variance for OR and RR, Sato's variance for RD)
def mh_hand(a, b, c, d, measure):
    n1, n2 = a + b, c + d
    n = n1 + n2
    if measure == "OR":
        Ri, Si = a * d / n, b * c / n
        R, S = Ri.sum(), Si.sum()
        P, Q = (a + d) / n, (b + c) / n
        v = (P * Ri).sum() / (2 * R**2) + (P * Si + Q * Ri).sum() / (2 * R * S) + (Q * Si).sum() / (2 * S**2)
        est = np.log(R / S)
    elif measure == "RR":
        R, S = (a * n2 / n).sum(), (c * n1 / n).sum()
        v = ((n1 * n2 * (a + c) - a * c * n) / n**2).sum() / (R * S)
        est = np.log(R / S)
    else:
        w = (n1 * n2 / n).sum()
        est = ((a * n2 - c * n1) / n).sum() / w
        P = (n1**2 * c - n2**2 * a + n1 * n2 * (n2 - n1) / 2) / n**2
        Q = (a * (n2 - c) + c * (n1 - a)) / (2 * n)
        v = (est * P.sum() + Q.sum()) / w**2
    return est, np.sqrt(v)

hand_or = mh_hand(ai, bi, ci, di, "OR")
hand_rr = mh_hand(ai, bi, ci, di, "RR")
hand_rd = mh_hand(ai, bi, ci, di, "RD")
print(hand_or, hand_rr, hand_rd)

# Cochran-Mantel-Haenszel test and Tarone's test (odds ratio fit)
print(fit_or.CO, fit_or.COp, fit_or.TA, fit_or.TAp)

# The same sums by hand after adding 1/2 to the cells ourselves: to2 is "none", "only0" (any zero cell) or "all"
def hand_sums(to2, keep2):
    a, b, c, d = ai, bi, ci, di
    dbl = ((a == 0) & (c == 0)) | ((b == 0) & (d == 0))
    keep = np.ones(len(a), dtype=bool) if keep2 else ~dbl     # the double-zero test uses the uncorrected counts
    zero = (a == 0) | (b == 0) | (c == 0) | (d == 0)
    inc = 0.5 * {"none": np.zeros(len(a)), "only0": zero.astype(float), "all": np.ones(len(a))}[to2]
    return mh_hand((a + inc)[keep], (b + inc)[keep], (c + inc)[keep], (d + inc)[keep], "OR")

hand_grid = {nm: hand_sums(to2, keep2) for nm, (to2, keep2) in zip(sums_name, sums_grid)}
print(hand_grid)
```

These snippets run on their own from a clone of the repository (see Getting started).

## Output

What the code above prints:

```text
[-1.20870483] 0.22244542134160086 16.863657291123364
none_drop 0.29858374499983914 0.22244542134160086 16.863657291123364 17
only0_drop 0.3170875925943492 0.21443043583612878 16.406397980499875 17
all_drop 0.35655919490146104 0.199135390719277 15.887211916433035 17
none_keep 0.29858374499983914 0.22244542134160086 16.863657291123364 18
only0_keep 0.32048579239346686 0.21293318524090699 16.33885202836967 18
all_keep 0.35953366248991764 0.19797585657000805 15.86914892638598 18
(np.float64(-1.2087048327337666), np.float64(0.2224454213416008)) (np.float64(-1.1777719441845285), np.float64(0.21816794389561894)) (np.float64(-0.0242621874447245), np.float64(0.004224309156665365))
32.35445932648121 1.2846206826038351e-08 25.67948893450905 0.058708173247758254
{'none_drop': (np.float64(-1.2087048327337666), np.float64(0.2224454213416008)), 'only0_drop': (np.float64(-1.1485772259411273), np.float64(0.21443043583612872)), 'all_drop': (np.float64(-1.031255008307287), np.float64(0.19913539071927702)), 'none_keep': (np.float64(-1.2087048327337666), np.float64(0.2224454213416008)), 'only0_keep': (np.float64(-1.1379173331095576), np.float64(0.21293318524090696)), 'all_keep': (np.float64(-1.0229474692369205), np.float64(0.19797585657000805))}
```

## Results

For the odds ratio the pooled estimate is 0.299 (95% interval 0.193 to 0.462), so the odds of an event are roughly 70 percent lower in the treatment arm.

### Odds ratio, default settings (log scale)

| Odds ratio, default settings (log scale) | Python |
|---|---|
| Estimate | -1.2087 |
| Standard error | 0.222445 |
| z value | -5.43371 |
| p value | 5.5193e-08 |
| CI lower | -1.64469 |
| CI upper | -0.77272 |
| Q statistic | 16.8637 |
| p value of Q | 0.394472 |
| Cochran-Mantel-Haenszel chi-square | 32.3545 |
| Tarone chi-square | 25.6795 |

### Risk ratio, default settings (log scale)

| Risk ratio, default settings (log scale) | Python |
|---|---|
| Estimate | -1.17777 |
| Standard error | 0.218168 |
| z value | -5.39846 |
| p value | 6.72136e-08 |
| CI lower | -1.60537 |
| CI upper | -0.750171 |
| Q statistic | 16.3881 |
| p value of Q | 0.426215 |

### Risk difference, default settings

| Risk difference, default settings | Python |
|---|---|
| Estimate | -0.0242622 |
| Standard error | 0.00422431 |
| z value | -5.74347 |
| p value | 9.27565e-09 |
| CI lower | -0.0325417 |
| CI upper | -0.0159827 |
| Q statistic | 56.2514 |
| p value of Q | 2.21151e-06 |

### What the continuity correction and the double-zero rule change

There are two places where a program can add 1/2 to the cells, and they have different consequences. In `rma.mh`, a single value of `add`, `to` or `drop00`
(the scalar form) acts only on the study-level effect sizes and sampling variances, which feed the Q statistic. The pooled MH estimate is built from the raw counts, because a
study with a zero cell still adds a valid term to both sums and a study with no events in either arm adds zero to both. So under the scalar settings the pooled estimate cannot change
(first table below) and only Q moves (second table).

| Odds ratio, other settings: Q statistic | Python |
|---|---|
| Default (1/2 added where a cell is zero, double-zero studies dropped) | 16.8637 |
| 1/2 added to every study (to = all) | 18.701 |
| No correction (add = 0) | 14.2992 |
| Double-zero studies kept (drop00 = FALSE) | 17.1607 |

The second place is inside the MH sums. Giving `add`, `to` and `drop00` as vectors of length two sends the second element to the sums themselves (the first stays with the study-level effects).
This is the version that matters when you compare with a program that corrects the cells before pooling, and it does change the pooled odds ratio. Here the odds ratio is
0.2986 with no correction in the sums, 0.3171 with 1/2 added to studies with a zero cell (double-zero studies dropped, k = 17),
and 0.3566 with 1/2 added to every study. The standard error falls from 0.2224 to 0.2144 and 0.1991 along the same sequence.
Keeping the double-zero study makes no difference without a correction (it adds 0 to both sums), but it does once 1/2 is added, as the rows with double-zero studies kept show.
Q and the Cochran-Mantel-Haenszel statistic move with the correction as well.

| Correction inside the MH sums: Cochran-Mantel-Haenszel chi-square | Python |
|---|---|
| no 1/2 in the sums; double-zero studies dropped (k = 17) | 32.3545 |
| 1/2 in the sums for studies with a zero cell; double-zero studies dropped (k = 17) | 31.0544 |
| 1/2 in the sums for every study; double-zero studies dropped (k = 17) | 28.4406 |
| no 1/2 in the sums; double-zero studies kept (k = 18) | 32.3545 |
| 1/2 in the sums for studies with a zero cell; double-zero studies kept (k = 18) | 30.8447 |
| 1/2 in the sums for every study; double-zero studies kept (k = 18) | 28.2704 |

### The same numbers by hand

The point estimates are ratios of sums over studies. With cell counts a, b (treated events, non-events) and c, d (control), group sizes n1 = a + b and n2 = c + d, and
n = n1 + n2, the odds ratio is the sum of a d / n divided by the sum of b c / n; the risk ratio is the sum of a n2 / n divided by the sum of c n1 / n; the risk difference is the sum of (a n2 - c n1) / n divided by the sum of n1 n2 / n.
The standard errors use the Robins-Breslow-Greenland variance for the two log ratios and the Sato variance for the risk difference. The code above implements all three in a few lines per measure.

The same function also reproduces every correction-inside-the-sums fit: add 1/2 to the chosen cells yourself, drop the double-zero studies if wanted, and apply the sums to the corrected counts.

## How to read this

If a program reports the same pooled odds ratio to several decimals but a different standard error, it is almost certainly using another variance formula; if the standard error also matches, look at the heterogeneity statistics. If the program adds it to the study-level effect sizes only, the pooled MH estimate stays at the raw-count value and only Q and the study-level display change. If it adds it to the cells before the sums are formed, the pooled estimate itself moves (here from 0.2986 to 0.3171 for studies with a zero cell with double-zero studies dropped, and to 0.3566 for every study). Match the setting before comparing numbers; `rma.mh` can reproduce either with length-two `add`, `to` and `drop00`. Whether a particular external program does one or the other was not checked here. A study with no events in either arm carries no information about the odds ratio or the risk ratio in the MH sums, but it does carry weight in the risk difference.


## Not yet available

Nothing needed for this page is missing in Python: `rma_mh` supports the three measures and the options used above. Output from Stata, RevMan or other R packages is not reproduced here, because those programs were not run.

## Source

Inspired by the page "Comparison of the Mantel-Haenszel method in different software" on the <code>metafor</code> project website (https://www.metafor-project.org/doku.php/tips:comp_mh_different_software); see the original for the R version. This page is written independently, with its own text, code and analysis.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
