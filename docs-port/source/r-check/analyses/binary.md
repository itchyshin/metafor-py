# Numbers checked against R: Binary data: Mantel-Haenszel and Peto against inverse variance

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Binary data: Mantel-Haenszel and Peto against inverse variance</p>
```

This page is for readers who want to see how closely the numbers of [Binary data: Mantel-Haenszel and Peto against inverse variance](../../analyses/binary.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Binary data: Mantel-Haenszel and Peto against inverse variance](../../analyses/binary.md)

```{raw} html
<p class="count-line" data-n="44" data-big="3.4e-13" data-bad="0"><strong>Values listed on this page: 44</strong> (Python beside R, in the tables below). Largest difference 3.4e-13; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

```r
# Binary data: three ways to pool 13 BCG vaccine trials (2 x 2 tables)
library(metafor)

dat <- dat.bcg

# Inverse variance: turn each table into a log odds ratio / log risk ratio, then pool
d_or <- escalc(measure = "OR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat)
d_rr <- escalc(measure = "RR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat)
iv_or <- rma(yi, vi, data = d_or, method = "FE")
iv_rr <- rma(yi, vi, data = d_rr, method = "FE")

# Mantel-Haenszel and Peto: pool the tables directly from the cell counts
mh_or <- rma.mh(ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat, measure = "OR")
mh_rr <- rma.mh(ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat, measure = "RR")
peto  <- rma.peto(ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat)

# Pooled log odds ratio and log risk ratio from each method
sapply(list(iv_or = iv_or, mh_or = mh_or, peto = peto, iv_rr = iv_rr, mh_rr = mh_rr), coef)
```

## Python beside R

### Inverse variance, log odds ratio

| Inverse variance, log odds ratio | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Estimate (log scale) | -0.436139 | -0.436139 | 1.1e-16 | ok |
| Standard error | 0.0422655 | 0.0422655 | 3.5e-17 | ok |
| z value | -10.319 | -10.319 | 1.1e-14 | ok |
| p value | 5.77962e-25 | 5.77962e-25 | 1.2e-38 | ok |
| CI lower | -0.518978 | -0.518978 | 3.3e-16 | ok |
| CI upper | -0.3533 | -0.3533 | 1.1e-16 | ok |
| Q statistic (12 df) | 163.165 | 163.165 | 2.0e-13 | ok |
| p value of Q | 1.18877e-28 | 1.18877e-28 | 1.5e-42 | ok |

### Mantel-Haenszel, log odds ratio

| Mantel-Haenszel, log odds ratio | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Estimate (log scale) | -0.473411 | -0.473411 | 3.3e-16 | ok |
| Standard error | 0.0410078 | 0.0410078 | 4.2e-17 | ok |
| z value | -11.5444 | -11.5444 | 5.0e-14 | ok |
| p value | 7.87717e-31 | 7.87717e-31 | 6.8e-45 | ok |
| CI lower | -0.553785 | -0.553785 | 3.3e-16 | ok |
| CI upper | -0.393037 | -0.393037 | 2.8e-16 | ok |
| Q statistic (12 df) | 163.943 | 163.943 | 1.7e-13 | ok |
| p value of Q | 8.24945e-29 | 8.24945e-29 | 5.6e-44 | ok |
| Cochran-Mantel-Haenszel test statistic | 135.689 | 135.689 | 3.4e-13 | ok |
| p value of that test | 2.3337e-31 | 2.3337e-31 | 7.4e-46 | ok |
| Tarone test of homogeneity | 171.757 | 171.757 | 1.4e-13 | ok |
| p value of Tarone test | 2.08678e-30 | 2.08678e-30 | 8.4e-45 | ok |

### Peto, log odds ratio

| Peto, log odds ratio | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Estimate (log scale) | -0.474446 | -0.474446 | 4.4e-16 | ok |
| Standard error | 0.0406591 | 0.0406591 | 2.1e-17 | ok |
| z value | -11.6689 | -11.6689 | 7.1e-15 | ok |
| p value | 1.83807e-31 | 1.83807e-31 | 7.0e-46 | ok |
| CI lower | -0.554137 | -0.554137 | 2.2e-16 | ok |
| CI upper | -0.394756 | -0.394756 | 1.1e-16 | ok |
| Q statistic (12 df) | 167.73 | 167.73 | 3.4e-13 | ok |
| p value of Q | 1.38975e-29 | 1.38975e-29 | 2.8e-44 | ok |

### Inverse variance, log risk ratio

| Inverse variance, log risk ratio | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Estimate (log scale) | -0.430285 | -0.430285 | 0 | ok |
| Standard error | 0.0404988 | 0.0404988 | 1.4e-17 | ok |
| z value | -10.6247 | -10.6247 | 1.4e-14 | ok |
| p value | 2.28863e-26 | 2.28863e-26 | 3.0e-40 | ok |
| CI lower | -0.509661 | -0.509661 | 1.1e-16 | ok |
| CI upper | -0.350909 | -0.350909 | 0 | ok |
| Q statistic (12 df) | 152.233 | 152.233 | 2.6e-13 | ok |
| p value of Q | 1.99676e-26 | 1.99676e-26 | 8.0e-41 | ok |

### Mantel-Haenszel, log risk ratio

| Mantel-Haenszel, log risk ratio | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Estimate (log scale) | -0.45371 | -0.45371 | 5.6e-17 | ok |
| Standard error | 0.0393374 | 0.0393374 | 2.1e-17 | ok |
| z value | -11.5338 | -11.5338 | 2.5e-14 | ok |
| p value | 8.91138e-31 | 8.91138e-31 | 1.4e-45 | ok |
| CI lower | -0.530809 | -0.530809 | 1.1e-16 | ok |
| CI upper | -0.37661 | -0.37661 | 0 | ok |
| Q statistic (12 df) | 152.568 | 152.568 | 2.8e-13 | ok |
| p value of Q | 1.70759e-26 | 1.70759e-26 | 4.3e-41 | ok |

## Summary of the check

The tables above set the R 5.3-4 value beside the Python value for 44 quantities. The largest absolute difference from R
in any of them is 3.4e-13; no quantity differs by more than 1e-6. Every value was produced by the scripts
in this folder and written to `results_R.json` and `results_Python.json`.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
