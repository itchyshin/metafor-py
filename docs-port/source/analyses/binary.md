# Binary data: Mantel-Haenszel and Peto against inverse variance

```{raw} html
<p class="crumb"><a href="index.html">Analysis examples</a> / Binary data: Mantel-Haenszel and Peto against inverse variance</p>
```

Related R write-up: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:rothman2008).

Checked against R <code>metafor</code> 5.3-4: 44 values, largest difference 3.4e-13. [Details](../r-check/analyses/binary.md)

## Description

Thirteen trials of the BCG vaccine against tuberculosis report, for each trial, how many vaccinated and unvaccinated
people did and did not develop the disease. Such a 2 x 2 table per study can be pooled in several ways. The usual
inverse-variance method first turns each table into a log odds ratio (or log risk ratio) and its sampling variance,
then weights by the inverse of that variance. The Mantel-Haenszel method pools the tables directly with weights built
from the cell counts, and Peto's method pools observed minus expected counts in the vaccinated arm. The last two work
without a per-study variance estimate, which makes them behave well when counts are small.

This page fits all three on the same data with a common-effect (fixed-effect) model, so that differences come only from
the way the tables are combined. Data set: `dat.bcg`, shipped with every version of the package.

## Code

1. Load the data and compute log odds ratios and log risk ratios with `escalc`.
2. Fit the inverse-variance model with `rma` using `method = "FE"`.
3. Fit `rma.mh` (R) / `rma_mh` (Python) for the odds ratio and the risk ratio.
4. Fit `rma.peto` / `rma_peto`.

```python
# Binary data: three ways to pool 13 BCG vaccine trials (2 x 2 tables)
import metafor as mf

dat = mf.load_dataset("dat.bcg")
cells = dict(ai=dat["tpos"], bi=dat["tneg"], ci=dat["cpos"], di=dat["cneg"])

# Inverse variance: turn each table into a log odds ratio / log risk ratio, then pool
d_or = mf.escalc("OR", data=dat, **cells)
d_rr = mf.escalc("RR", data=dat, **cells)
iv_or = mf.rma_uni(d_or["yi"], d_or["vi"], method="FE")
iv_rr = mf.rma_uni(d_rr["yi"], d_rr["vi"], method="FE")

# Mantel-Haenszel and Peto: pool the tables directly from the cell counts
mh_or = mf.rma_mh(measure="OR", **cells)
mh_rr = mf.rma_mh(measure="RR", **cells)
peto = mf.rma_peto(**cells)

# Pooled log odds ratio and log risk ratio from each method
for name, fit in dict(iv_or=iv_or, mh_or=mh_or, peto=peto, iv_rr=iv_rr, mh_rr=mh_rr).items():
    print(name, float(fit.beta[0]))
```

These snippets run on their own from a clone of the repository (see Getting started).

## Output

What the code above prints:

```text
iv_or -0.4361390761364099
mh_or -0.4734109883885853
peto -0.47444631094063655
iv_rr -0.430285163654091
mh_rr -0.45370960468375404
```

## Results

Estimates are on the log scale (a negative value means fewer cases among the vaccinated).

### Inverse variance, log odds ratio

| Inverse variance, log odds ratio | Python |
|---|---|
| Estimate (log scale) | -0.436139 |
| Standard error | 0.0422655 |
| z value | -10.319 |
| p value | 5.77962e-25 |
| CI lower | -0.518978 |
| CI upper | -0.3533 |
| Q statistic (12 df) | 163.165 |
| p value of Q | 1.18877e-28 |

### Mantel-Haenszel, log odds ratio

| Mantel-Haenszel, log odds ratio | Python |
|---|---|
| Estimate (log scale) | -0.473411 |
| Standard error | 0.0410078 |
| z value | -11.5444 |
| p value | 7.87717e-31 |
| CI lower | -0.553785 |
| CI upper | -0.393037 |
| Q statistic (12 df) | 163.943 |
| p value of Q | 8.24945e-29 |
| Cochran-Mantel-Haenszel test statistic | 135.689 |
| p value of that test | 2.3337e-31 |
| Tarone test of homogeneity | 171.757 |
| p value of Tarone test | 2.08678e-30 |

### Peto, log odds ratio

| Peto, log odds ratio | Python |
|---|---|
| Estimate (log scale) | -0.474446 |
| Standard error | 0.0406591 |
| z value | -11.6689 |
| p value | 1.83807e-31 |
| CI lower | -0.554137 |
| CI upper | -0.394756 |
| Q statistic (12 df) | 167.73 |
| p value of Q | 1.38975e-29 |

### Inverse variance, log risk ratio

| Inverse variance, log risk ratio | Python |
|---|---|
| Estimate (log scale) | -0.430285 |
| Standard error | 0.0404988 |
| z value | -10.6247 |
| p value | 2.28863e-26 |
| CI lower | -0.509661 |
| CI upper | -0.350909 |
| Q statistic (12 df) | 152.233 |
| p value of Q | 1.99676e-26 |

### Mantel-Haenszel, log risk ratio

| Mantel-Haenszel, log risk ratio | Python |
|---|---|
| Estimate (log scale) | -0.45371 |
| Standard error | 0.0393374 |
| z value | -11.5338 |
| p value | 8.91138e-31 |
| CI lower | -0.530809 |
| CI upper | -0.37661 |
| Q statistic (12 df) | 152.568 |
| p value of Q | 1.70759e-26 |

## How to read this

The pooled log odds ratio is -0.436 with inverse variance, -0.473 with Mantel-Haenszel and -0.474 with Peto. On the odds-ratio scale that is 0.65, 0.62 and 0.62: vaccinated children had roughly 35 to 40 percent lower odds of tuberculosis. All three confidence intervals sit well below zero. Inverse variance works from one estimate and one variance per trial, and those variances are themselves estimated. Mantel-Haenszel and Peto weight the tables by their counts, so they cope better when some cells are small. With 13 trials and mostly large counts the gap is small, about 0.04 on the log scale.

A related write-up by Wolfgang Viechtbauer: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:rothman2008).

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
