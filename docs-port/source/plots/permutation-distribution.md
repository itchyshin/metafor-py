# Plot of a permutation distribution

```{raw} html
<p class="crumb"><a href="../plots.html">Plots</a> / Plot of a permutation distribution</p>
```

Checked against R <code>metafor</code> 5.3-4: 58 values, largest difference 9.1e-15. [Details](../r-check/plots/permutation-distribution.md)

## Description

A permutation test asks how unusual the observed test statistic is among the values it would take if the data were rearranged in every way the null hypothesis allows. For an
intercept-only meta-analysis the null hypothesis says the effects are symmetric around zero, so the rearrangements are all the ways of flipping the signs of the effects; for a meta-regression
the moderator values are shuffled among the studies. `permutest` fits the model to each rearrangement and keeps the test statistics, and `plot` draws that permutation distribution as a histogram,
marks the observed value with a dashed line, and shades the part of the distribution at least as extreme as the observed value. The p value is the share of that distribution that is shaded.

This page uses the six trials of `dat.hine1989` of the metadat package (events and group sizes in a treatment and a control group). Part 1 draws the distribution of the z value of the pooled estimate. Part 2 regresses the log odds ratios on the standard error (an Egger-type small-study regression) and draws the distributions of the slope's z value and of the omnibus QM test. A further figure shows the distribution of the slope itself (`stat = "coef"`).

## Code

1. Load `dat.hine1989` and compute log odds ratios with `escalc`; add the standard error as a column.
2. Fit the random-effects model (REML) and run `permutest` with `exact = TRUE`; draw the permutation distribution of the z value.
3. Fit the meta-regression on the standard error, run the exact test, and draw the distributions of the slope's z value and of QM; draw the distribution of the slope itself with `stat = "coef"`.
5. Run the random version on a case with too many rearrangements (BCG trials) and draw it.

```python
# Permutation distribution of a test statistic: the six trials of dat.hine1989
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import metafor as mf

# Log odds ratios of the six trials (events and group sizes in a treatment and a control arm)
dat = pd.DataFrame(mf.load_dataset("dat.hine1989"))
dat = mf.escalc(measure="OR", ai=dat["ai"], n1i=dat["n1i"], ci=dat["ci"], n2i=dat["n2i"], data=dat)
dat["sei"] = np.sqrt(dat["vi"])

# Part 1: random-effects model with an intercept only; permutest() flips the signs of the effects
res = mf.rma(dat["yi"], dat["vi"], method="REML")
perm = mf.permutest(res, exact=True, progbar=False)          # all 2^6 = 64 sign patterns
print(perm)

p1 = mf.plot_permutest(perm, breaks=16, lwd=(2, 2, 0, 4), legend=True)  # histogram of the 64 z values, with the standard normal curve
p1["fig"].set_size_inches(7, 4.5); p1["fig"].savefig("perm_Python.png", dpi=200); plt.close(p1["fig"])

# Part 2: meta-regression on the standard error; permutest() permutes the rows of the model matrix
res2 = mf.rma(dat["yi"], dat["vi"], mods="~ sei", data=dat, method="REML")
perm2 = mf.permutest(res2, exact=True, progbar=False)        # all 6! = 720 orderings
print(perm2)

p2 = mf.plot_permutest(perm2, QM=True)                            # slope and omnibus test (the intercept is skipped by default)
p2["fig"].set_size_inches(7, 7); p2["fig"].savefig("perm_mods_Python.png", dpi=200); plt.close(p2["fig"])

# The same distribution of the coefficient itself instead of the test statistic
perm3 = mf.permutest(res2, exact=True, progbar=False, control={"stat": "coef"})
p3 = mf.plot_permutest(perm3, beta=2)
p3["fig"].set_size_inches(7, 4.5); p3["fig"].savefig("perm_coef_Python.png", dpi=200); plt.close(p3["fig"])

# The random version: iter = 1000 random rearrangements instead of all of them (a Monte Carlo approximation of the exact test)
permr = mf.permutest(res2, iter=1000, seed=1234, progbar=False)
print(permr)

# Part 3: too many rearrangements to list (13 BCG trials, latitude): the random version is then a real Monte Carlo approximation
dat3 = pd.DataFrame(mf.load_dataset("dat.bcg"))
dat3 = mf.escalc(measure="RR", ai=dat3["tpos"], bi=dat3["tneg"], ci=dat3["cpos"], di=dat3["cneg"], data=dat3)
res3 = mf.rma(dat3["yi"], dat3["vi"], mods="~ ablat", data=dat3, method="REML")
permr3 = mf.permutest(res3, iter=2000, seed=1234, progbar=False)
print(permr3)
p4 = mf.plot_permutest(permr3, lwd=(2, 2, 0, 4), legend=True)
p4["fig"].set_size_inches(7, 4.5); p4["fig"].savefig("perm_bcg_Python.png", dpi=200); plt.close(p4["fig"])
```

These snippets run on their own from a clone of the repository (see Getting started).

## Figures

The permutation distribution of the z value, intercept-only model, drawn with 16 bins; the dashed lines mark the observed value and its mirror image, the solid line is zero and the curve is the standard normal distribution
that normal theory would use.

![Permutation distribution, intercept-only model, Python](permutation-distribution_files/perm_Python.png)

Meta-regression on the standard error: the omnibus test (top) and the slope (bottom).

![Permutation distributions, meta-regression, Python](permutation-distribution_files/perm_mods_Python.png)

The permutation distribution of the slope itself (`stat = "coef"`).

![Permutation distribution of the slope, Python](permutation-distribution_files/perm_coef_Python.png)

The random version for the BCG trials (latitude as the moderator, 2000 random rearrangements).

![Random permutation distribution, BCG trials, Python](permutation-distribution_files/perm_bcg_Python.png)

One further visible difference is in the meta-regression figure, in the title of the coefficient panel: R titles it "Coefficient: sei" (the name of the moderator), Python "Coefficient: X2". Python falls back to a generic label "X" plus a number when the result carries no coefficient names, and counts the intercept in that number. Why the name is missing in Python was not investigated, so the cause is untested; the slope itself is the same coefficient in both.

## Results

### Intercept-only model, exact permutation test (64 sign patterns)

| Intercept-only model, exact permutation test (64 sign patterns) | Python |
|---|---|
| Estimated tau^2 | 0 |
| Pooled log odds ratio | 0.567683 |
| z value | 1.99421 |
| p value, normal theory | 0.0461293 |
| Number of permutations | 64 |
| p value, permutation | 0.0625 |
| Permutations with \|z\| at least the observed \|z\| | 4 |

### Permutation distribution of the z value (64 values)

| Permutation distribution of the z value (64 values) | Python |
|---|---|
| Mean | 0 |
| Standard deviation | 1.02833 |
| Minimum | -1.99421 |
| 5th percentile | -1.66184 |
| First quartile | -0.721939 |
| Median | 0 |
| Third quartile | 0.721939 |
| 95th percentile | 1.66184 |
| Maximum | 1.99421 |

### Meta-regression on the standard error, exact test (720 orderings)

| Meta-regression on the standard error, exact test (720 orderings) | Python |
|---|---|
| Estimated tau^2 | 0 |
| Intercept | 0.582918 |
| Slope | -0.0223213 |
| z value of the slope | -0.0111868 |
| QM statistic | 0.000125144 |
| p value of QM, normal theory (chi-square) | 0.991074 |
| Number of permutations | 720 |
| Permutation p value, intercept | 0.536111 |
| Permutation p value, slope | 0.9875 |
| Permutation p value, QM | 0.9875 |
| Permutations with \|z\| of the slope at least the observed | 711 |
| Permutations with QM at least the observed | 711 |

### Permutation distribution of the slope's z value (720 values)

| Permutation distribution of the slope's z value (720 values) | Python |
|---|---|
| Mean | -0.000362338 |
| Standard deviation | 0.563096 |
| Minimum | -1.03727 |
| 5th percentile | -0.883207 |
| First quartile | -0.44555 |
| Median | -0.0372726 |
| Third quartile | 0.49782 |
| 95th percentile | 0.869802 |
| Maximum | 0.983326 |

### Permutation distribution of the QM statistic (720 values)

| Permutation distribution of the QM statistic (720 values) | Python |
|---|---|
| Mean | 0.316637 |
| Standard deviation | 0.287856 |
| Minimum | 5.94712e-07 |
| 5th percentile | 0.00344488 |
| First quartile | 0.0679415 |
| Median | 0.212611 |
| Third quartile | 0.534502 |
| 95th percentile | 0.870899 |
| Maximum | 1.07594 |

### Distribution of the slope itself (stat = coef)

| Distribution of the slope itself (stat = coef) | Python |
|---|---|
| Number of permutations | 720 |
| Permutation p value, slope | 0.983333 |
| Permutations with \|slope\| at least the observed | 708 |
| Mean of the permuted slopes | 0.00869848 |
| Standard deviation of the permuted slopes | 0.722414 |
| Minimum of the permuted slopes | -1.38326 |
| 5th percentile of the permuted slopes | -1.17265 |
| First quartile of the permuted slopes | -0.522161 |
| Median of the permuted slopes | -0.0522303 |
| Third quartile of the permuted slopes | 0.713112 |
| 95th percentile of the permuted slopes | 1.0276 |
| Maximum of the permuted slopes | 1.32205 |

### The random version (not compared draw for draw)

The random version fits the model to randomly chosen rearrangements, so its p value is an estimate that depends on the random numbers.

| Quantity | Python |
|---|---|
| Slope on latitude (BCG trials) | -0.0291017 |
| z value | -4.04439 |
| p value, normal theory | 5.24586e-05 |
| Number of random rearrangements | 2000 |
| p value, 2000 random rearrangements | 0.004 |

That is why the random-version section uses the BCG trials, with about 3.9e8 distinct rearrangements.

## How to read this

With 64 sign patterns the smallest permutation p value is 2/64 = 0.03125, and here the observed z of 1.994 gives 0.0625: normal theory says 0.0461, the permutation test says the result is not significant at the 5% level. With six trials the permutation test simply has little resolution. The z value is largest when every effect is positive, and equally large (with the opposite sign) when every effect is negative. The data also contain a trial with a log odds ratio of exactly zero (trial 2, 4 events in 44 and 4 in 44), whose sign flip changes nothing, so each of those two patterns occurs twice: 4 of 64 patterns, p = 0.0625. This is also why the histogram has gaps and spikes rather than a smooth shape. The permutation distribution of the z value is symmetric around zero by construction, and its spread (1.03) is close to the 1 of the standard normal curve drawn for comparison.

## What each language provides

Everything this page uses runs in both languages: exact and random `permutest` on `rma.uni` fits, the plot of the permutation distribution of the z value, of the coefficient (`stat = "coef"`) and of the omnibus test, and the switch from random to exact enumeration when the number of rearrangements is below `iter`. Checked by running each option above. What cannot match R is the random version, as explained above: Python does not reproduce R's `set.seed()` stream.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```