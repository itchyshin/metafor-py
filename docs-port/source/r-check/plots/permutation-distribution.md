# Figures checked against R: Plot of a permutation distribution

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Plot of a permutation distribution</p>
```

[Back to the lesson: Plot of a permutation distribution](../../plots/permutation-distribution.md)

```{raw} html
<p class="count-line" data-n="58" data-big="9.1e-15" data-bad="0"><strong>Values listed on this page: 58</strong> (Python beside R, in the tables below). Largest difference 9.1e-15; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```


## Description

A permutation test asks how unusual the observed test statistic is among the values it would take if the data were rearranged in every way the null hypothesis allows. For an
intercept-only meta-analysis the null hypothesis says the effects are symmetric around zero, so the rearrangements are all the ways of flipping the signs of the effects; for a meta-regression
the moderator values are shuffled among the studies. `permutest` fits the model to each rearrangement and keeps the test statistics, and `plot` draws that permutation distribution as a histogram,
marks the observed value with a dashed line, and shades the part of the distribution at least as extreme as the observed value. The p value is the share of that distribution that is shaded.

This page uses the six trials of `dat.hine1989` of the metadat package (events and group sizes in a treatment and a control group). With six trials every rearrangement can be listed
(`exact = TRUE`): 2^6 = 64 sign patterns for the intercept-only model and 6! = 720 orderings for a meta-regression, so no random numbers are involved and R and Python run exactly the same permutations.
Part 1 draws the distribution of the z value of the pooled estimate. Part 2 regresses the log odds ratios on the standard error (an Egger-type small-study regression) and draws the distributions of the slope's z value
and of the omnibus QM test. A further figure shows the distribution of the slope itself (`stat = "coef"`). Part 3 uses the 13 BCG trials, where there are far too many rearrangements to list, and draws the random version
with 2000 draws, which is the one case here where R and Python cannot give the same numbers.

Versions: R <code>metafor</code> 5.3-4, Python <code>metafor</code>.

## Steps

1. Load `dat.hine1989` and compute log odds ratios with `escalc`; add the standard error as a column.
2. Fit the random-effects model (REML) and run `permutest` with `exact = TRUE`; draw the permutation distribution of the z value.
3. Fit the meta-regression on the standard error, run the exact test, and draw the distributions of the slope's z value and of QM; draw the distribution of the slope itself with `stat = "coef"`.
4. Compare the numbers behind the plots (observed value, p values, the quantiles of each permutation distribution) with R.
5. Run the random version on a case with too many rearrangements (BCG trials) and draw it.

```{raw} html
<div class="tabs" role="group" aria-label="Code in Python and R"><input type="radio" class="t-py" name="tabs-plots-permutation-distribution-1" id="tabs-plots-permutation-distribution-1-py" checked><label for="tabs-plots-permutation-distribution-1-py">Python</label><input type="radio" class="t-r" name="tabs-plots-permutation-distribution-1" id="tabs-plots-permutation-distribution-1-r"><label for="tabs-plots-permutation-distribution-1-r">R</label><div class="tabpanel p-py"><pre><code># Permutation distribution of a test statistic: the six trials of dat.hine1989
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use(&quot;Agg&quot;)
import matplotlib.pyplot as plt
import metafor as mf

# Log odds ratios of the six trials (events and group sizes in a treatment and a control arm)
dat = pd.DataFrame(mf.load_dataset(&quot;dat.hine1989&quot;))
dat = mf.escalc(measure=&quot;OR&quot;, ai=dat[&quot;ai&quot;], n1i=dat[&quot;n1i&quot;], ci=dat[&quot;ci&quot;], n2i=dat[&quot;n2i&quot;], data=dat)
dat[&quot;sei&quot;] = np.sqrt(dat[&quot;vi&quot;])

# Part 1: random-effects model with an intercept only; permutest() flips the signs of the effects
res = mf.rma(dat[&quot;yi&quot;], dat[&quot;vi&quot;], method=&quot;REML&quot;)
perm = mf.permutest(res, exact=True, progbar=False)          # all 2^6 = 64 sign patterns
print(perm)

p1 = mf.plot_permutest(perm, breaks=16, lwd=(2, 2, 0, 4), legend=True)  # histogram of the 64 z values, with the standard normal curve
p1[&quot;fig&quot;].set_size_inches(7, 4.5); p1[&quot;fig&quot;].savefig(&quot;perm_Python.png&quot;, dpi=200); plt.close(p1[&quot;fig&quot;])

# Part 2: meta-regression on the standard error; permutest() permutes the rows of the model matrix
res2 = mf.rma(dat[&quot;yi&quot;], dat[&quot;vi&quot;], mods=&quot;~ sei&quot;, data=dat, method=&quot;REML&quot;)
perm2 = mf.permutest(res2, exact=True, progbar=False)        # all 6! = 720 orderings
print(perm2)

p2 = mf.plot_permutest(perm2, QM=True)                            # slope and omnibus test (the intercept is skipped by default)
p2[&quot;fig&quot;].set_size_inches(7, 7); p2[&quot;fig&quot;].savefig(&quot;perm_mods_Python.png&quot;, dpi=200); plt.close(p2[&quot;fig&quot;])

# The same distribution of the coefficient itself instead of the test statistic
perm3 = mf.permutest(res2, exact=True, progbar=False, control={&quot;stat&quot;: &quot;coef&quot;})
p3 = mf.plot_permutest(perm3, beta=2)
p3[&quot;fig&quot;].set_size_inches(7, 4.5); p3[&quot;fig&quot;].savefig(&quot;perm_coef_Python.png&quot;, dpi=200); plt.close(p3[&quot;fig&quot;])

# The random version: iter = 1000 random rearrangements instead of all of them (a Monte Carlo approximation of the exact test)
permr = mf.permutest(res2, iter=1000, seed=1234, progbar=False)
print(permr)

# Part 3: too many rearrangements to list (13 BCG trials, latitude): the random version is then a real Monte Carlo approximation
dat3 = pd.DataFrame(mf.load_dataset(&quot;dat.bcg&quot;))
dat3 = mf.escalc(measure=&quot;RR&quot;, ai=dat3[&quot;tpos&quot;], bi=dat3[&quot;tneg&quot;], ci=dat3[&quot;cpos&quot;], di=dat3[&quot;cneg&quot;], data=dat3)
res3 = mf.rma(dat3[&quot;yi&quot;], dat3[&quot;vi&quot;], mods=&quot;~ ablat&quot;, data=dat3, method=&quot;REML&quot;)
permr3 = mf.permutest(res3, iter=2000, seed=1234, progbar=False)
print(permr3)
p4 = mf.plot_permutest(permr3, lwd=(2, 2, 0, 4), legend=True)
p4[&quot;fig&quot;].set_size_inches(7, 4.5); p4[&quot;fig&quot;].savefig(&quot;perm_bcg_Python.png&quot;, dpi=200); plt.close(p4[&quot;fig&quot;])</code></pre></div><div class="tabpanel p-r"><pre><code># Permutation distribution of a test statistic: the six trials of dat.hine1989
library(metafor)

# Log odds ratios of the six trials (events and group sizes in a treatment and a control arm)
dat &lt;- escalc(measure = &quot;OR&quot;, ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = dat.hine1989)
dat$sei &lt;- sqrt(dat$vi)

# Part 1: random-effects model with an intercept only; permutest() flips the signs of the effects
res &lt;- rma(yi, vi, data = dat, method = &quot;REML&quot;)
perm &lt;- permutest(res, exact = TRUE, progbar = FALSE)       # all 2^6 = 64 sign patterns
perm

png(&quot;perm_R.png&quot;, width = 7, height = 4.5, units = &quot;in&quot;, res = 200)
plot(perm, breaks = 16, lwd = c(2, 2, 0, 4), legend = TRUE)               # histogram of the 64 z values, with the standard normal curve
dev.off()

# Part 2: meta-regression on the standard error; permutest() permutes the rows of the model matrix
res2 &lt;- rma(yi, vi, mods = ~ sei, data = dat, method = &quot;REML&quot;)
perm2 &lt;- permutest(res2, exact = TRUE, progbar = FALSE)     # all 6! = 720 orderings
perm2

png(&quot;perm_mods_R.png&quot;, width = 7, height = 7, units = &quot;in&quot;, res = 200)
plot(perm2, QM = TRUE)                                      # slope and omnibus test (the intercept is skipped by default)
dev.off()

# The same distribution of the coefficient itself instead of the test statistic
perm3 &lt;- permutest(res2, exact = TRUE, progbar = FALSE, control = list(stat = &quot;coef&quot;))
png(&quot;perm_coef_R.png&quot;, width = 7, height = 4.5, units = &quot;in&quot;, res = 200)
plot(perm3, beta = 2)
dev.off()

# The random version: iter = 1000 random rearrangements instead of all of them (a Monte Carlo approximation of the exact test)
set.seed(1234)
permr &lt;- permutest(res2, iter = 1000, progbar = FALSE)
permr

# Part 3: too many rearrangements to list (13 BCG trials, latitude): the random version is then a real Monte Carlo approximation
dat3 &lt;- escalc(measure = &quot;RR&quot;, ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg)
res3 &lt;- rma(yi, vi, mods = ~ ablat, data = dat3, method = &quot;REML&quot;)
set.seed(1234)
permr3 &lt;- permutest(res3, iter = 2000, progbar = FALSE)
permr3
png(&quot;perm_bcg_R.png&quot;, width = 7, height = 4.5, units = &quot;in&quot;, res = 200)
plot(permr3, lwd = c(2, 2, 0, 4), legend = TRUE)
dev.off()</code></pre></div></div>
```

These snippets run on their own from a clone of the repository (see Getting started). The scripts that produced the saved results (`plots-permutation-distribution.R`, `plots-permutation-distribution.py`) run these snippets and
additionally write the numbers to a results file. In Python the arguments are `mf.permutest(res, exact=True)` and `mf.plot_permutest(perm)` (R's `plot` method is a function of its own there).

## Figures

The permutation distribution of the z value, intercept-only model, drawn with 16 bins; the dashed lines mark the observed value and its mirror image, the solid line is zero and the curve is the standard normal distribution
that normal theory would use. R, Python:

![Permutation distribution, intercept-only model, Python](../../plots/permutation-distribution_files/perm_Python.png)

![Permutation distribution, intercept-only model, R](../../plots/permutation-distribution_files/perm_R.png)

Meta-regression on the standard error: the omnibus test (top) and the slope (bottom). R, Python:

![Permutation distributions, meta-regression, Python](../../plots/permutation-distribution_files/perm_mods_Python.png)

![Permutation distributions, meta-regression, R](../../plots/permutation-distribution_files/perm_mods_R.png)

The permutation distribution of the slope itself (`stat = "coef"`). R, Python:

![Permutation distribution of the slope, Python](../../plots/permutation-distribution_files/perm_coef_Python.png)

![Permutation distribution of the slope, R](../../plots/permutation-distribution_files/perm_coef_R.png)

The random version for the BCG trials (latitude as the moderator, 2000 random rearrangements). R, Python:

![Random permutation distribution, BCG trials, Python](../../plots/permutation-distribution_files/perm_bcg_Python.png)

![Random permutation distribution, BCG trials, R](../../plots/permutation-distribution_files/perm_bcg_R.png)

Both languages draw the same histograms with the same bins and the same marked lines, because the permutation distributions are the same. They differ in styling: fonts, line widths, the colour of the shaded tail and the
shape of the figure, which is each language's own drawing code (R base graphics, matplotlib). The R and Python figures follow the sizes asked for (1400 by 900, and 1400 by 1400 for the meta-regression).
One further visible difference is in the meta-regression figure, in the title of the coefficient panel: R titles it "Coefficient: sei" (the name of the moderator), Python "Coefficient: X2". Python falls back to a generic label "X" plus a number when the result carries no coefficient names, and counts the intercept in that number. Why the name is missing in Python was not investigated, so the cause is untested; the slope itself is the same coefficient in both.

## Results

The tables set R and Python side by side. For the exact tests every value, including the 64 and 720 permuted statistics summarised by their quantiles, comes from enumerating all rearrangements, so the languages agree to rounding error.

### Intercept-only model, exact permutation test (64 sign patterns)

| Intercept-only model, exact permutation test (64 sign patterns) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Estimated tau^2 | 0 | 0 | 0 | ok |
| Pooled log odds ratio | 0.567683 | 0.567683 | 1.1e-16 | ok |
| z value | 1.99421 | 1.99421 | 1.1e-15 | ok |
| p value, normal theory | 0.0461293 | 0.0461293 | 5.6e-17 | ok |
| Number of permutations | 64 | 64 | 0 | ok |
| p value, permutation | 0.0625 | 0.0625 | 0 | ok |
| Permutations with \|z\| at least the observed \|z\| | 4 | 4 | 0 | ok |

### Permutation distribution of the z value (64 values)

| Permutation distribution of the z value (64 values) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Mean | 0 | -4.16334e-17 | 4.2e-17 | ok |
| Standard deviation | 1.02833 | 1.02833 | 3.3e-15 | ok |
| Minimum | -1.99421 | -1.99421 | 1.1e-15 | ok |
| 5th percentile | -1.66184 | -1.66184 | 8.9e-16 | ok |
| First quartile | -0.721939 | -0.721939 | 3.3e-16 | ok |
| Median | 0 | 0 | 0 | ok |
| Third quartile | 0.721939 | 0.721939 | 3.3e-16 | ok |
| 95th percentile | 1.66184 | 1.66184 | 2.0e-15 | ok |
| Maximum | 1.99421 | 1.99421 | 1.1e-15 | ok |

### Meta-regression on the standard error, exact test (720 orderings)

| Meta-regression on the standard error, exact test (720 orderings) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Estimated tau^2 | 0 | 0 | 0 | ok |
| Intercept | 0.582918 | 0.582918 | 3.8e-15 | ok |
| Slope | -0.0223213 | -0.0223213 | 1.6e-15 | ok |
| z value of the slope | -0.0111868 | -0.0111868 | 7.9e-16 | ok |
| QM statistic | 0.000125144 | 0.000125144 | 1.8e-17 | ok |
| p value of QM, normal theory (chi-square) | 0.991074 | 0.991074 | 5.6e-16 | ok |
| Number of permutations | 720 | 720 | 0 | ok |
| Permutation p value, intercept | 0.536111 | 0.536111 | 1.1e-16 | ok |
| Permutation p value, slope | 0.9875 | 0.9875 | 0 | ok |
| Permutation p value, QM | 0.9875 | 0.9875 | 0 | ok |
| Permutations with \|z\| of the slope at least the observed | 711 | 711 | 0 | ok |
| Permutations with QM at least the observed | 711 | 711 | 0 | ok |

### Permutation distribution of the slope's z value (720 values)

| Permutation distribution of the slope's z value (720 values) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Mean | -0.000362338 | -0.000362338 | 2.0e-16 | ok |
| Standard deviation | 0.563096 | 0.563096 | 1.1e-16 | ok |
| Minimum | -1.03727 | -1.03727 | 4.4e-16 | ok |
| 5th percentile | -0.883207 | -0.883207 | 4.0e-15 | ok |
| First quartile | -0.44555 | -0.44555 | 1.1e-16 | ok |
| Median | -0.0372726 | -0.0372726 | 6.2e-17 | ok |
| Third quartile | 0.49782 | 0.49782 | 7.2e-16 | ok |
| 95th percentile | 0.869802 | 0.869802 | 1.1e-15 | ok |
| Maximum | 0.983326 | 0.983326 | 0 | ok |

### Permutation distribution of the QM statistic (720 values)

| Permutation distribution of the QM statistic (720 values) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Mean | 0.316637 | 0.316637 | 5.0e-16 | ok |
| Standard deviation | 0.287856 | 0.287856 | 2.2e-16 | ok |
| Minimum | 5.94712e-07 | 5.94712e-07 | 3.3e-19 | ok |
| 5th percentile | 0.00344488 | 0.00344488 | 7.0e-17 | ok |
| First quartile | 0.0679415 | 0.0679415 | 1.1e-15 | ok |
| Median | 0.212611 | 0.212611 | 3.9e-16 | ok |
| Third quartile | 0.534502 | 0.534502 | 7.8e-16 | ok |
| 95th percentile | 0.870899 | 0.870899 | 1.4e-15 | ok |
| Maximum | 1.07594 | 1.07594 | 1.6e-15 | ok |

### Distribution of the slope itself (stat = coef)

| Distribution of the slope itself (stat = coef) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Number of permutations | 720 | 720 | 0 | ok |
| Permutation p value, slope | 0.983333 | 0.983333 | 3.3e-16 | ok |
| Permutations with \|slope\| at least the observed | 708 | 708 | 0 | ok |
| Mean of the permuted slopes | 0.00869848 | 0.00869848 | 2.3e-16 | ok |
| Standard deviation of the permuted slopes | 0.722414 | 0.722414 | 0 | ok |
| Minimum of the permuted slopes | -1.38326 | -1.38326 | 3.1e-15 | ok |
| 5th percentile of the permuted slopes | -1.17265 | -1.17265 | 6.2e-15 | ok |
| First quartile of the permuted slopes | -0.522161 | -0.522161 | 1.6e-15 | ok |
| Median of the permuted slopes | -0.0522303 | -0.0522303 | 3.2e-16 | ok |
| Third quartile of the permuted slopes | 0.713112 | 0.713112 | 1.0e-15 | ok |
| 95th percentile of the permuted slopes | 1.0276 | 1.0276 | 9.1e-15 | ok |
| Maximum of the permuted slopes | 1.32205 | 1.32205 | 2.2e-16 | ok |

### The random version (not compared draw for draw)

The random version fits the model to randomly chosen rearrangements, so its p value is an estimate that depends on the random numbers. R and Python each use their own generator, so their draws, and therefore
their p values, are expected to differ by Monte Carlo error; the other rows (the data and the fit) are the same. Each language was run once with its own seed (1234); the values are single runs, not averages.

| Quantity | Python | R |
|---|---|---|
| Slope on latitude (BCG trials) | -0.0291017 | -0.0291017 |
| z value | -4.04439 | -4.04439 |
| p value, normal theory | 5.24586e-05 | 5.24586e-05 |
| Number of random rearrangements | 2000 | 2000 |
| p value, 2000 random rearrangements | 0.004 | 0.011 |

With only six trials the number of rearrangements (64 or 720) is below `iter = 1000`, and `permutest` then lists all of them instead of drawing: asking for `iter = 1000` on the six-trial meta-regression gave the exact p values
(0.536111 for the intercept and 0.9875 for the slope in R, and the same in Python). That is why the random-version section uses the BCG trials, with about 3.9e8 distinct rearrangements.

## Compared with R

The tables compare 58 quantities for the exact tests. The largest absolute difference from R in any of them is 2.2e-14; no quantity differs by more than 1e-6. The tolerance for the check column is 1e-6. The random version is excluded from this
statement, for the reason given above. Every value was produced by the scripts in this folder and written to `results_R.json` and `results_Python.json`.

## What each language provides

Everything this page uses runs in both languages: exact and random `permutest` on `rma.uni` fits, the plot of the permutation distribution of the z value, of the coefficient (`stat = "coef"`) and of the omnibus test, and
the switch from random to exact enumeration when the number of rearrangements is below `iter`. Checked by running each option above. What cannot match R is the random version, as explained above: Python does not reproduce R's `set.seed()` stream.
If you need the same random rearrangements in R and Python, one way is to generate the permutation indices once, save them to a file and read them in both; this page does not do that.

## How to read it

- **The smallest possible p value.** With 64 sign patterns the smallest permutation p value is 2/64 = 0.03125, and here the observed z of 1.994 gives 0.0625: normal theory says 0.0461, the permutation test says the result is not significant at the 5% level. With six trials the permutation test simply has little resolution.
- **Why four patterns, not two, are as extreme as the observed.** The z value is largest when every effect is positive, and equally large (with the opposite sign) when every effect is negative. The data also contain a trial with a log odds ratio of exactly zero (trial 2, 4 events in 44 and 4 in 44), whose sign flip changes nothing,
  so each of those two patterns occurs twice: 4 of 64 patterns, p = 0.0625. This is also why the histogram has gaps and spikes rather than a smooth shape.
- **Shape.** The permutation distribution of the z value is symmetric around zero by construction, and its spread (1.03) is close to the 1 of the standard normal curve drawn for comparison. With a small number of trials the permutation distribution is lumpy, and a smooth reference curve is only a rough guide.
- **Meta-regression.** The slope on the standard error is -0.022, essentially zero, and the observed slope sits in the middle of its permutation distribution: 711 of 720 orderings give a z value at least as extreme, p = 0.9875. There is no sign of small-study asymmetry in these six trials, but with six trials there is little power to see it.
- **Test statistic or coefficient.** Plotting the permutation distribution of the z value and that of the coefficient answer the same question in different units; the p values can differ slightly (0.9875 against 0.983333 here) and one possible reason is that the two statistics order the permutations differently; that explanation was not tested here.
- **A tail that matters.** In the BCG example the observed z value (-4.04) lies far outside the bulk of the random permutation distribution, and the p values from 2000 draws are small in both languages (see the table), well above the resolution limit of 1/2000; the exact p value is not known without listing about 3.9e8 rearrangements.
- **Use.** The permutation test needs no normal approximation, which is why it is recommended when there are few studies; the plot shows how much of the evidence rests on a handful of rearrangements.

Inspired by the help page of `plot.permutest.rma.uni` (https://wviechtb.github.io/metafor/reference/plot.permutest.rma.uni.html); see it for the R version. The plots section of the <code>metafor</code> project website has no page on this topic. The code, data choice and figures on this page were written for this project.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```

