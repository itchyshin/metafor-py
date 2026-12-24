# Binary data: Mantel-Haenszel and Peto against inverse variance

## Description

Thirteen trials of the BCG vaccine against tuberculosis report, for each trial, how many vaccinated and unvaccinated
people did and did not develop the disease. Such a 2 x 2 table per study can be pooled in several ways. The usual
inverse-variance method first turns each table into a log odds ratio (or log risk ratio) and its sampling variance,
then weights by the inverse of that variance. The Mantel-Haenszel method pools the tables directly with weights built
from the cell counts, and Peto's method pools observed minus expected counts in the vaccinated arm. The last two work
without a per-study variance estimate, which makes them behave well when counts are small.

This page fits all three on the same data with a common-effect (fixed-effect) model, so that differences come only from
the way the tables are combined. Data set: `dat.bcg`, shipped with every version of the package.

Versions: R metafor 5.3-4, Python metafor.

## Steps

1. Load the data and compute log odds ratios and log risk ratios with `escalc`.
2. Fit the inverse-variance model with `rma` using `method = "FE"`.
3. Fit `rma.mh` (R) / `rma_mh` (Python) for the odds ratio and the risk ratio.
4. Fit `rma.peto` / `rma_peto`.
5. Compare estimates, standard errors, confidence limits and the heterogeneity statistic between R and Python.

### Python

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

### R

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

These snippets run on their own once the package is installed (in Python, with the package on the path). The scripts that
produced the saved results (`binary.R`, `binary.py`) fit the same models and additionally write the numbers to a results file.

## Results

Estimates are on the log scale (a negative value means fewer cases among the vaccinated). The summary table shows the R 5.3-4 values;
the tables after it set R and Python side by side for every method.

| Method | Estimate | Standard error | z | 95% CI | Q (13 trials) |
|---|---|---|---|---|---|
| Inverse variance, log odds ratio | -0.4361 | 0.0423 | -10.32 | -0.5190 to -0.3533 | 163.16 |
| Mantel-Haenszel, log odds ratio | -0.4734 | 0.0410 | -11.54 | -0.5538 to -0.3930 | 163.94 |
| Peto, log odds ratio | -0.4744 | 0.0407 | -11.67 | -0.5541 to -0.3948 | 167.73 |
| Inverse variance, log risk ratio | -0.4303 | 0.0405 | -10.62 | -0.5097 to -0.3509 | 152.23 |
| Mantel-Haenszel, log risk ratio | -0.4537 | 0.0393 | -11.53 | -0.5308 to -0.3766 | 152.57 |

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

## Compared with R

The tables above set the R 5.3-4 value beside the Python value for 44 quantities. The largest absolute difference from R
in any of them is 3.4e-13; no quantity differs by more than 1e-6. Every value was produced by the scripts
in this folder and written to `results_R.json` and `results_Python.json`.

## How to read it

- **The three odds-ratio methods agree.** The pooled log odds ratio is -0.436 with inverse variance, -0.473 with
  Mantel-Haenszel and -0.474 with Peto. On the odds-ratio scale that is 0.65, 0.62 and 0.62: vaccinated children
  had roughly 35 to 40 percent lower odds of tuberculosis. All three confidence intervals sit well below zero.
- **Why the methods differ a little.** Inverse variance works from one estimate and one variance per trial, and those variances are
  themselves estimated. Mantel-Haenszel and Peto weight the tables by their counts, so they cope better when some cells are small. With
  13 trials and mostly large counts the gap is small, about 0.04 on the log scale.
- **Risk ratio.** The pooled log risk ratio is -0.430 (inverse variance) and -0.454 (Mantel-Haenszel), a risk
  ratio of about 0.65 to 0.64. Risk ratios are closer to 1 than odds ratios when the disease is not rare, which is why these
  numbers are closer to zero than the odds-ratio ones.
- **Heterogeneity.** The Q statistics (163 for the odds ratio, 152 for the risk ratio) are very large for
  12 degrees of freedom, so the trials do not share one true effect. A common-effect model describes these data poorly, and the
  random-effects page on BCG is the better summary. Here the point is only that the pooling rules give nearly the same answer.
- **Other tests.** The Cochran-Mantel-Haenszel statistic (135.7) tests whether the odds ratio is 1; it is rejected
  decisively. The Tarone statistic (171.8) tests whether the odds ratio is the same in every trial; it is rejected too, which
  agrees with the Q statistic.
- **Agreement with R.** Mantel-Haenszel and Peto have closed-form answers, so R and Python agree to rounding error.
