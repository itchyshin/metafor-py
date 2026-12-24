# Equal-effects, DerSimonian-Laird and REML models compared on two small data sets

## Description

A random-effects meta-analysis needs an estimate of the between-study variance tau^2, and the estimator you choose can change the answer. Normand (1999) wrote a tutorial that
walks through such analyses for two sets of clinical trials and shows how the equal-effects model and the random-effects model fitted by moment (DerSimonian-Laird)
or likelihood (REML) methods behave. This page redoes that kind of comparison with the two data sets that metafor ships with the metadat package: `dat.hine1989`
(six trials, events in a treated and a control group, analysed as risk differences) and `dat.normand1999` (nine trials, length of hospital stay, analysed as raw mean differences).
Each is fitted with `method = "EE"`, `"DL"` and `"REML"` in R metafor 5.3-4, metafor for Python and metafor for Julia, with the data read from the metadat companion package of each language.
Versions: R metafor 5.3-4, Python metafor, Julia Metafor. The data rows are not reproduced here; `escalc` computes the effect sizes from them and the results are compared.

## Steps

1. Load `dat.hine1989` and compute risk differences with `escalc` and the measure `RD`.
2. Fit an equal-effects, a DerSimonian-Laird and a REML model to them.
3. Load `dat.normand1999` and compute raw mean differences with `escalc` and the measure `MD`.
4. Fit the same three models.
5. Put the pooled estimate, its standard error and tau^2 side by side for the three methods, and draw a forest plot of the second set.
6. Compare the numbers across languages.

### R

```r
# Comparing equal-effects, DerSimonian-Laird and REML models on two classic small data sets
library(metafor)

## Part 1: six trials of an intervention after myocardial infarction (events in treated and control groups), risk difference
dat1 <- escalc(measure = "RD", ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = dat.hine1989)

ee1  <- rma(yi, vi, data = dat1, method = "EE")
dl1  <- rma(yi, vi, data = dat1, method = "DL")
reml1 <- rma(yi, vi, data = dat1, method = "REML")
ee1; dl1; reml1

## Part 2: nine trials of length of hospital stay (mean, SD and n per group), raw mean difference
dat2 <- escalc(measure = "MD", m1i = m1i, sd1i = sd1i, n1i = n1i, m2i = m2i, sd2i = sd2i, n2i = n2i, data = dat.normand1999)

ee2  <- rma(yi, vi, data = dat2, method = "EE")
dl2  <- rma(yi, vi, data = dat2, method = "DL")
reml2 <- rma(yi, vi, data = dat2, method = "REML")
ee2; dl2; reml2

# Side by side: pooled estimate, standard error and tau^2 for each method
data.frame(method = c("EE", "DL", "REML"),
           estimate = c(coef(ee2), coef(dl2), coef(reml2)),
           se = c(ee2$se, dl2$se, reml2$se),
           tau2 = c(ee2$tau2, dl2$tau2, reml2$tau2))

# Forest plot of the length-of-stay data with the REML model
png("forest-r.png", width = 1100, height = 750, res = 150)
forest(reml2, slab = dat2$source, xlab = "Mean difference in length of stay (days)", header = TRUE)
dev.off()
```

### Python

```python
# Comparing equal-effects, DerSimonian-Laird and REML models on two classic small data sets
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import metadat
import metafor as mf
from metafor.plot_render import render

## Part 1: six trials of an intervention after myocardial infarction (events in treated and control groups), risk difference
d1 = metadat.load("dat.hine1989")
dat1 = mf.escalc("RD", ai=d1["ai"], n1i=d1["n1i"], ci=d1["ci"], n2i=d1["n2i"])
yi1, vi1 = np.asarray(dat1["yi"], float), np.asarray(dat1["vi"], float)

ee1 = mf.rma(yi1, vi1, method="EE")
dl1 = mf.rma(yi1, vi1, method="DL")
reml1 = mf.rma(yi1, vi1, method="REML")
print(ee1); print(dl1); print(reml1)

## Part 2: nine trials of length of hospital stay (mean, SD and n per group), raw mean difference
d2 = metadat.load("dat.normand1999")
dat2 = mf.escalc("MD", m1i=d2["m1i"], sd1i=d2["sd1i"], n1i=d2["n1i"], m2i=d2["m2i"], sd2i=d2["sd2i"], n2i=d2["n2i"])
yi2, vi2 = np.asarray(dat2["yi"], float), np.asarray(dat2["vi"], float)

ee2 = mf.rma(yi2, vi2, method="EE")
dl2 = mf.rma(yi2, vi2, method="DL")
reml2 = mf.rma(yi2, vi2, method="REML", slab=list(d2["source"]))
print(ee2); print(dl2); print(reml2)

# Side by side: pooled estimate, standard error and tau^2 for each method
for name, m in (("EE", ee2), ("DL", dl2), ("REML", reml2)):
    print(name, float(m.beta[0]), float(m.se[0]), float(m.tau2))

# Forest plot of the length-of-stay data with the REML model
fp = mf.forest(reml2, xlab="Mean difference in length of stay (days)", header=True, draw=False)
fig, ax = render(fp["trace"], figsize=(7.3, 5.0)); fig.set_size_inches(7.3, 5.0)
fig.savefig("forest-py.png", dpi=150); plt.close(fig)
```

### Julia

```julia
# Comparing equal-effects, DerSimonian-Laird and REML models on two classic small data sets
using Metafor, CairoMakie, Metadat

## Part 1: six trials of an intervention after myocardial infarction (events in treated and control groups), risk difference
d1 = Metadat.dat_hine1989()
dat1 = escalc("RD"; ai = d1.ai, n1i = d1.n1i, ci = d1.ci, n2i = d1.n2i)
yi1, vi1 = dat1.yi, dat1.vi

ee1 = rma(yi1, vi1; method = "EE")
dl1 = rma(yi1, vi1; method = "DL")
reml1 = rma(yi1, vi1; method = "REML")
ee1, dl1, reml1

## Part 2: nine trials of length of hospital stay (mean, SD and n per group), raw mean difference
d2 = Metadat.dat_normand1999()
dat2 = escalc("MD"; m1i = d2.m1i, sd1i = d2.sd1i, n1i = d2.n1i, m2i = d2.m2i, sd2i = d2.sd2i, n2i = d2.n2i)
yi2, vi2 = dat2.yi, dat2.vi

ee2 = rma(yi2, vi2; method = "EE")
dl2 = rma(yi2, vi2; method = "DL")
reml2 = rma(yi2, vi2; method = "REML", slab = d2.source)
ee2, dl2, reml2

# Side by side: pooled estimate, standard error and tau^2 for each method
for (name, m) in (("EE", ee2), ("DL", dl2), ("REML", reml2))
    println(name, " ", m.beta[1], " ", m.se[1], " ", m.tau2)
end

# Forest plot of the length-of-stay data with the REML model
fp = forest_trace(reml2; xlab = "Mean difference in length of stay (days)", header = true)
Metafor.render_trace(fp.trace; file = "forest-jl.png", size = (550, 375))
```

These snippets run on their own once the package and the metadat companion package are installed. The scripts that produced the saved results (`normand1999.R`, `normand1999.py`, `normand1999.jl`) run these snippets and
additionally write the numbers to a results file; `run_all.sh` runs the three in turn. Python reads the data with `metadat.load("dat.hine1989")` and Julia with `Metadat.dat_hine1989()`.

## Results

**Part 1, risk differences.** The six trials are homogeneous (Q = 0.8597 on 5 df, p = 0.9731), so all three methods estimate tau^2 as 0.0000 and give the same pooled risk difference
of 0.0294 (standard error 0.0131, 95% interval 0.0038 to 0.0551).

**Part 2, mean differences.** The nine trials are extremely heterogeneous (Q = 238.9 on 8 df, I^2 = 96.7 percent), and the choice of method now matters a great deal:

| Method | Pooled mean difference (days) | Standard error | tau^2 | 95% interval |
|---|---|---|---|---|
| Equal-effects | -3.46 | 0.76 | 0 | -4.96 to -1.96 |
| DerSimonian-Laird | -13.98 | 5.13 | 205.4 | -24.03 to -3.93 |
| REML | -15.11 | 8.95 | 684.6 | -32.64 to 2.43 |

(R metafor 5.3-4 values.) The equal-effects model gives a narrow interval because it treats the nine trials as estimating one common effect. Both random-effects models widen it; REML estimates a larger tau^2 than DerSimonian-Laird and its interval
now includes zero. The tables below set R, Python and Julia side by side for every model.

### Part 1: risk differences, effect sizes

| Part 1: risk differences, effect sizes | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Risk differences yi | 0.0280262, 0, 0.0197111, ... (6 values) | 0.0280262, 0, 0.0197111, ... (6 values) | 0.0280262, 0, 0.0197111, ... (6 values) | 2.4e-17 | ok |
| Sampling variances vi | 0.00177575, 0.00375657, 0.000813234, ... (6 values) | 0.00177575, 0.00375657, 0.000813234, ... (6 values) | 0.00177575, 0.00375657, 0.000813234, ... (6 values) | 3.7e-18 | ok |

### Part 1: equal-effects model

| Part 1: equal-effects model | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Estimate | 0.0294443 | 0.0294443 | 0.0294443 | 5.9e-17 | ok |
| Standard error | 0.0130683 | 0.0130683 | 0.0130683 | 6.9e-18 | ok |
| z value | 2.25311 | 2.25311 | 2.25311 | 4.4e-15 | ok |
| p value | 0.0242524 | 0.0242524 | 0.0242524 | 6.9e-18 | ok |
| CI lower | 0.00383089 | 0.00383089 | 0.00383089 | 6.5e-17 | ok |
| CI upper | 0.0550578 | 0.0550578 | 0.0550578 | 9.7e-17 | ok |
| tau^2 | 0 | 0 | 0 | 0 | ok |
| I^2 (percent) | 0 | 0 | 0 | 0 | ok |
| Q statistic | 0.859693 | 0.859693 | 0.859693 | 4.4e-16 | ok |
| p value of Q | 0.973071 | 0.973071 | 0.973071 | 0 | ok |
| Log-likelihood | 14.2466 | 14.2466 | 14.2466 | 3.2e-14 | ok |

### Part 1: DerSimonian-Laird model

| Part 1: DerSimonian-Laird model | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Estimate | 0.0294443 | 0.0294443 | 0.0294443 | 5.9e-17 | ok |
| Standard error | 0.0130683 | 0.0130683 | 0.0130683 | 6.9e-18 | ok |
| z value | 2.25311 | 2.25311 | 2.25311 | 4.4e-15 | ok |
| p value | 0.0242524 | 0.0242524 | 0.0242524 | 6.9e-18 | ok |
| CI lower | 0.00383089 | 0.00383089 | 0.00383089 | 6.5e-17 | ok |
| CI upper | 0.0550578 | 0.0550578 | 0.0550578 | 9.7e-17 | ok |
| tau^2 | 0 | 0 | 0 | 0 | ok |
| I^2 (percent) | 0 | 0 | 0 | 0 | ok |
| Q statistic | 0.859693 | 0.859693 | 0.859693 | 4.4e-16 | ok |
| p value of Q | 0.973071 | 0.973071 | 0.973071 | 0 | ok |
| Log-likelihood | 14.2466 | 14.2466 | 14.2466 | 3.2e-14 | ok |

### Part 1: REML model

| Part 1: REML model | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Estimate | 0.0294443 | 0.0294443 | 0.0294443 | 5.9e-17 | ok |
| Standard error | 0.0130683 | 0.0130683 | 0.0130683 | 6.9e-18 | ok |
| z value | 2.25311 | 2.25311 | 2.25311 | 4.4e-15 | ok |
| p value | 0.0242524 | 0.0242524 | 0.0242524 | 6.9e-18 | ok |
| CI lower | 0.00383089 | 0.00383089 | 0.00383089 | 6.5e-17 | ok |
| CI upper | 0.0550578 | 0.0550578 | 0.0550578 | 9.7e-17 | ok |
| tau^2 | 0 | 0 | 0 | 0 | ok |
| I^2 (percent) | 0 | 0 | 0 | 0 | ok |
| Q statistic | 0.859693 | 0.859693 | 0.859693 | 4.4e-16 | ok |
| p value of Q | 0.973071 | 0.973071 | 0.973071 | 0 | ok |
| Log-likelihood | 11.7239 | 11.7239 | 11.7239 | 1.2e-14 | ok |

### Part 2: mean differences, effect sizes

| Part 2: mean differences, effect sizes | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Mean differences yi (days) | -20, -2, -55, ... (9 values) | -20, -2, -55, ... (9 values) | -20, -2, -55, ... (9 values) | 0 | ok |
| Sampling variances vi | 40.508, 2.08065, 15.6984, ... (9 values) | 40.508, 2.08065, 15.6984, ... (9 values) | 40.508, 2.08065, 15.6984, ... (9 values) | 2.3e-13 | ok |

### Part 2: equal-effects model

| Part 2: equal-effects model | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Estimate | -3.46361 | -3.46361 | -3.46361 | 4.9e-15 | ok |
| Standard error | 0.764828 | 0.764828 | 0.764828 | 0 | ok |
| z value | -4.52862 | -4.52862 | -4.52862 | 2.7e-15 | ok |
| p value | 5.93704e-06 | 5.93704e-06 | 5.93704e-06 | 6.7e-20 | ok |
| CI lower | -4.96265 | -4.96265 | -4.96265 | 7.1e-15 | ok |
| CI upper | -1.96458 | -1.96458 | -1.96458 | 7.5e-15 | ok |
| tau^2 | 0 | 0 | 0 | 0 | ok |
| I^2 (percent) | 96.6515 | 96.6515 | 96.6515 | 5.7e-14 | ok |
| Q statistic | 238.916 | 238.916 | 238.916 | 4.5e-13 | ok |
| p value of Q | 3.84181e-47 | 3.84181e-47 | 3.84181e-47 | 1.2e-60 | ok |
| Log-likelihood | -140.021 | -140.021 | -140.021 | 2.0e-13 | ok |

### Part 2: DerSimonian-Laird model

| Part 2: DerSimonian-Laird model | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Estimate | -13.9817 | -13.9817 | -13.9817 | 4.1e-14 | ok |
| Standard error | 5.1267 | 5.1267 | 5.1267 | 4.4e-15 | ok |
| z value | -2.72724 | -2.72724 | -2.72724 | 3.1e-15 | ok |
| p value | 0.00638671 | 0.00638671 | 0.00638671 | 2.2e-17 | ok |
| CI lower | -24.0299 | -24.0299 | -24.0299 | 7.1e-14 | ok |
| CI upper | -3.93358 | -3.93358 | -3.93358 | 2.7e-14 | ok |
| tau^2 | 205.409 | 205.409 | 205.409 | 1.7e-13 | ok |
| I^2 (percent) | 96.6515 | 96.6515 | 96.6515 | 4.3e-14 | ok |
| Q statistic | 238.916 | 238.916 | 238.916 | 4.5e-13 | ok |
| p value of Q | 3.84181e-47 | 3.84181e-47 | 3.84181e-47 | 1.2e-60 | ok |
| Log-likelihood | -44.5501 | -44.5501 | -44.5501 | 5.0e-14 | ok |

### Part 2: REML model

| Part 2: REML model | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Estimate | -15.106 | -15.106 | -15.106 | 1.2e-14 | ok |
| Standard error | 8.94655 | 8.94655 | 8.94655 | 1.8e-15 | ok |
| z value | -1.68847 | -1.68847 | -1.68847 | 4.4e-16 | ok |
| p value | 0.0913202 | 0.0913202 | 0.0913202 | 5.6e-17 | ok |
| CI lower | -32.6409 | -32.6409 | -32.6409 | 2.8e-14 | ok |
| CI upper | 2.42889 | 2.42889 | 2.42889 | 4.4e-14 | ok |
| tau^2 | 684.646 | 684.646 | 684.646 | 3.4e-13 | ok |
| I^2 (percent) | 98.9713 | 98.9713 | 98.9713 | 2.8e-14 | ok |
| Q statistic | 238.916 | 238.916 | 238.916 | 4.5e-13 | ok |
| p value of Q | 3.84181e-47 | 3.84181e-47 | 3.84181e-47 | 1.2e-60 | ok |
| Log-likelihood | -37.9082 | -37.9082 | -37.9082 | 1.4e-14 | ok |

### Forest plot

The same forest plot of the length-of-stay data drawn by each language (R first, then Python, then Julia).

![Forest plot of nine length-of-stay differences, R](forest-r.png)

![Forest plot of nine length-of-stay differences, Python](forest-py.png)

![Forest plot of nine length-of-stay differences, Julia](forest-jl.png)

## Compared with R

The tables above set the R 5.3-4 value beside the Python and Julia value for 70 quantities (vectors count as one quantity; the difference shown is the largest over all elements). The largest absolute difference from R in any of them is 4.5e-13, so no quantity differs by more than 1e-6. The tolerance used for the check column is 1e-6. Every value was produced by the scripts in this folder and written to
`results_R.json`, `results_Python.json` and `results_Julia.json`. The DerSimonian-Laird estimate is a closed-form moment estimate; REML uses an iterative optimiser, and the largest
difference in tau^2 between R and either other language, over both of those methods in part 2, is 3.4e-13.

## How to read it

- **Why the first set shows nothing.** With six homogeneous trials every estimator returns tau^2 = 0, so equal-effects and random-effects models coincide. That is a property of these data, not a general rule: with few trials a tau^2 of zero often just means the data cannot tell.
- **Why the second set matters.** The equal-effects weights are the inverse sampling variances, so the pooled value is dominated by trials with small standard deviations and gets close to zero. With a large tau^2 the random-effects weights become much more even, so the trials with larger
  reductions in stay count for more and the pooled value moves away from zero. The standard error grows with it, which is why the intervals differ so much.
- **DerSimonian-Laird against REML.** In these data the moment estimator DerSimonian-Laird gives a smaller tau^2 than REML; REML is the default in metafor. The difference in the interval for the pooled difference here (excluding zero or not) shows that the estimator is part of the analysis and should be reported.
- **Equal-effects is not a random-effects model with tau^2 = 0 by choice.** It assumes one true effect and is only justified on those grounds, not because a test of heterogeneity was not significant.
- **Credit.** Inspired by the metafor project page on Normand (1999), https://www.metafor-project.org/doku.php/analyses:normand1999 ; see the original for the R version. The code, figures and text on this page were written for this project.
