# Funnel asymmetry tests and their options: the magnesium trials

```{raw} html
<p class="crumb"><a href="index.html">Analysis examples</a> / Funnel asymmetry tests and their options: the magnesium trials</p>
```

R functions used here: [`regtest`](https://wviechtb.github.io/metafor/reference/regtest.html), [`trimfill`](https://wviechtb.github.io/metafor/reference/trimfill.html) (R has no separate write-up of this analysis).

Checked against R <code>metafor</code> 5.3-4: 234 values, largest difference 1.1e-12. [Details](../r-check/analyses/funnel-asymmetry-magnesium.md)

## Description

A funnel plot sets each trial's effect against its precision. When small trials report larger benefits than large ones, the plot is lopsided, and a family of methods tries to put a number on that: regression tests, a rank correlation test, trim and fill, and fail-safe N. Each of them has options, and the options are not cosmetic.

The outcome is death. Fifteen of the trials are small or of moderate size and most of them favour magnesium. The sixteenth, ISIS-4, randomised about 58000 patients and found no benefit. The set is a standard teaching example for small-study effects, because here the answer is known: the largest trial disagrees with the pooled small ones.

## Code

1. Load the data and pool the log odds ratios with an equal-effects and a random-effects (REML) model.
2. Run the regression test with both models (`"rma"`: a meta-regression with the same heterogeneity model as the fit; `"lm"`: the classical weighted regression) and all six predictors.
3. Run the rank correlation test.
4. Run trim and fill with two estimators of the number of missing trials (`"L0"`, `"R0"`), on both sides, for both models. Try the third estimator (`"Q0"`) as well.
5. Compute the fail-safe N in its four definitions.
6. Run a cumulative meta-analysis, adding the trials from the most precise to the least precise, and in order of publication.

```python
# Funnel plot asymmetry in the magnesium trials: how much the answer depends on the options
from itertools import product
import numpy as np
import pandas as pd
import metafor as mf

dat = pd.DataFrame(mf.load_dataset("dat.egger2001"))   # 16 trials of intravenous magnesium after a heart attack
dat["label"] = dat["study"] + " " + dat["year"].astype(int).astype(str)

# Log odds ratios pooled with an equal-effects and a random-effects model
tabs = dict(measure="OR", ai=dat["ai"], n1i=dat["n1i"], ci=dat["ci"], n2i=dat["n2i"], slab=list(dat["label"]))
ee = mf.rma(method="EE", **tabs)
re = mf.rma(method="REML", **tabs)

# 1. Regression tests: two models times six predictors
rows = []
for model, predictor in product(["rma", "lm"], ["sei", "vi", "ni", "ninv", "sqrtni", "sqrtninv"]):
    r = mf.regtest(re, model=model, predictor=predictor)
    rows.append(dict(model=model, predictor=predictor, statistic=r.zval, pval=r.pval,
                     limit=np.nan if r.est is None else r.est))   # estimate for an infinitely large trial
grid = pd.DataFrame(rows)
print(grid.round(4))

# 2. Rank correlation test
rank = mf.ranktest(re)
print(rank)

# 3. Trim and fill: two estimators, both sides, both models
fills = {(name, est, side): mf.trimfill(fit, estimator=est, side=side)
         for (name, fit), est, side in product([("EE", ee), ("RE", re)], ["L0", "R0"], ["left", "right"])}
tf = pd.DataFrame([dict(model=key[0], estimator=key[1], side=key[2], k0=f.k0, odds_ratio=np.exp(f.beta[0]),
                        lb=np.exp(f.ci_lb[0]), ub=np.exp(f.ci_ub[0])) for key, f in fills.items()])
print(tf.round(3))
tf_default = mf.trimfill(re)   # side chosen by the function, estimator L0

# 4. Fail-safe N: four definitions
yi, vi = np.asarray(re.yi), np.asarray(re.vi)
fs_rosenthal = mf.fsn(yi, vi)                                        # Rosenthal: how many null trials until p > 0.05
fs_orwin     = mf.fsn(yi, type="Orwin", target=np.log(0.9))          # Orwin: until the plain mean reaches OR = 0.9
fs_rosenberg = mf.fsn(yi, vi, type="Rosenberg")                      # Rosenberg: weighted, equal-effects version
fs_general   = mf.fsn(yi, vi, type="General")                        # General: random-effects version
fs_general_t = mf.fsn(yi, vi, type="General", target=np.log(0.9))    # General with an effect size target
print([f.fsnum for f in (fs_rosenthal, fs_orwin, fs_rosenberg, fs_general, fs_general_t)])

# 5. Cumulative meta-analysis, adding trials from the most to the least precise, and in order of publication
cum_precision = mf.cumul(re, order=vi)
cum_year      = mf.cumul(re, order=dat["year"])
print(cum_precision)
```

These snippets run on their own from a clone of the repository (see Getting started).

R builds the grid of options with `expand.grid` and `sapply`. Python loops over `itertools.product` and collects the rows in a pandas `DataFrame`.

## Output

What the code above prints:

```text
   model predictor  statistic    pval   limit
0    rma       sei    -4.6686  0.0000  0.0419
1    rma        vi    -2.0914  0.0365 -0.4001
2    rma        ni     2.0117  0.0442     NaN
3    rma      ninv    -2.1125  0.0346 -0.3591
4    rma    sqrtni     2.3460  0.0190     NaN
5    rma  sqrtninv    -4.9772  0.0000  0.0735
6     lm       sei    -5.7846  0.0000  0.0996
7     lm        vi    -3.3473  0.0048  0.0336
8     lm        ni     4.2822  0.0008     NaN
9     lm      ninv    -3.6162  0.0028  0.0372
10    lm    sqrtni     4.6410  0.0004     NaN
11    lm  sqrtninv    -5.6083  0.0001  0.1050

Rank Correlation Test for Funnel Plot Asymmetry

Kendall's tau = 0.1500, p = 0.4503

  model estimator   side  k0  odds_ratio     lb     ub
0    EE        L0   left   0       1.015  0.956  1.077
1    EE        L0  right   8       1.036  0.976  1.099
2    EE        R0   left   0       1.015  0.956  1.077
3    EE        R0  right  12       1.043  0.983  1.107
4    RE        L0   left   0       0.465  0.307  0.704
5    RE        L0  right   7       0.676  0.443  1.031
6    RE        R0   left   0       0.465  0.307  0.704
7    RE        R0  right   3       0.556  0.372  0.832
[131.0, 139.0, 0.0, 17.0, 52.0]

                   k estimate     se    zval   pval   ci.lb   ci.ub       Q 
ISIS-4 1995        1   0.0576 0.0316  1.8200 0.0688 -0.0044  0.1196  0.0000 
LIMIT-2 1992       2  -0.0922 0.1761 -0.5233 0.6007 -0.4374  0.2530  5.6659 
Rasmussen 1986     3  -0.3141 0.2756 -1.1394 0.2545 -0.8543  0.2262 12.6553 
Feldstedt 1988     4  -0.2161 0.2166 -0.9976 0.3185 -0.6405  0.2084 12.8017 
Singh 1990         5  -0.2612 0.2001 -1.3051 0.1919 -0.6534  0.1310 14.6599 
Shechter 1995      6  -0.4361 0.2459 -1.7737 0.0761 -0.9180  0.0458 22.4524 
Golf 1991          7  -0.4646 0.2268 -2.0482 0.0405 -0.9091 -0.0200 24.4698 
Thogersen 1991     8  -0.4817 0.2111 -2.2820 0.0225 -0.8954 -0.0680 26.1841 
Shechter 1991      9  -0.5998 0.2272 -2.6407 0.0083 -1.0451 -0.1546 33.1583 
Smith 1986        10  -0.6358 0.2208 -2.8789 0.0040 -1.0687 -0.2029 35.7439 
Shechter 1989     11  -0.7159 0.2279 -3.1408 0.0017 -1.1626 -0.2692 40.8665 
Pereira 1990      12  -0.7783 0.2308 -3.3727 0.0007 -1.2306 -0.3260 44.8895 
Ceremuzynski 1989 13  -0.7895 0.2256 -3.4987 0.0005 -1.2317 -0.3472 46.0701 
Morton 1984       14  -0.7840 0.2197 -3.5691 0.0004 -1.2146 -0.3535 46.5301 
Abraham 1987      15  -0.7623 0.2143 -3.5573 0.0004 -1.1823 -0.3423 46.5318 
Bertschat 1989    16  -0.7666 0.2118 -3.6194 0.0003 -1.1817 -0.3515 47.0593 
                      Qp   tau2      I2      H2 
ISIS-4 1995       1.0000 0.0000  0.0000  1.0000 
LIMIT-2 1992      0.0173 0.0525 82.3506  5.6659 
Rasmussen 1986    0.0018 0.1827 90.1406 10.1426 
Feldstedt 1988    0.0051 0.1217 81.4102  5.3793 
Singh 1990        0.0055 0.1136 76.4828  4.2522 
Shechter 1995     0.0004 0.2321 84.8088  6.5828 
Golf 1991         0.0004 0.2103 81.4452  5.3894 
Thogersen 1991    0.0005 0.1913 78.0391  4.5536 
Shechter 1991     0.0001 0.2618 81.3275  5.3555 
Smith 1986        0.0000 0.2612 79.7807  4.9458 
Shechter 1989     0.0000 0.3049 80.7501  5.1948 
Pereira 1990      0.0000 0.3346 80.8810  5.2304 
Ceremuzynski 1989 0.0000 0.3265 79.2516  4.8196 
Morton 1984       0.0000 0.3121 77.2728  4.4000 
Abraham 1987      0.0000 0.2969 75.1425  4.0229 
Bertschat 1989    0.0000 0.2926 73.6401  3.7936 
```

## Results

### The two pooled estimates already disagree

The equal-effects odds ratio is 1.01 (0.96 to 1.08): no effect. The random-effects odds ratio is
0.46 (0.31 to 0.70): the odds of death roughly halved. The equal-effects model weights by precision alone, so ISIS-4
decides the result. The random-effects model adds the same between-trial variance to every trial, which evens out the weights and lets the
fifteen smaller trials speak. A gap of this size between the two models is itself a sign of small-study effects.

### Regression tests: twelve versions

The statistic is a z value for `model = "rma"` and a t value with 14 degrees of freedom for `model = "lm"`. The limit
estimate is the intercept of the regression: the log odds ratio predicted for a trial with a standard error (or sampling
variance, or inverse sample size) of zero.

Three things stand out.

- **All twelve tests reject symmetry at the 5% level, but the p values span five orders of magnitude**, from 6.4e-07 (`rma`, `sqrtninv`) to 0.044 (`rma`, `ni`).
  With fewer trials or a weaker pattern, the choice of predictor would decide whether the test is "significant".
- **The sign of the statistic depends on the predictor.** It is negative for `sei`, `vi`, `ninv` and `sqrtninv`, which grow as trials get smaller, and positive for
  `ni` and `sqrtni`, which grow as trials get larger. Both signs say the same thing: smaller trials show lower odds ratios.
- **The limit estimate is not robust.** With `sei` or `sqrtninv` it is close to zero in both models (odds ratios near 1, in line with ISIS-4).
  With `vi` or `ninv` in the mixed-effects model it is -0.40 and -0.36 (odds ratios near 0.7). The assumed shape of the
  relation between effect and precision drives the extrapolation. No limit estimate is given for `ni` and `sqrtni`, because the intercept would describe a trial of size zero.

The last two rows of the table repeat the default test on the equal-effects fit. The statistic is larger in size than for the random-effects fit, because without a
between-trial variance all scatter is read as a relation with precision.

### Rank correlation test: no signal at all

Kendall's tau is 0.15 with p = 0.45. This is not a contradiction of the regression tests but a property of the test: it
standardises each trial around the equal-effects estimate, and that estimate is ISIS-4 in all but name. Seen from there, almost every
trial lies on the same side, and the ranks of the standardised deviations carry little information about precision. The test has
no options to change this. With one dominant trial, do not read a non-significant rank test as evidence of symmetry.

### Trim and fill: side, estimator and model all matter

The number of trials that the method adds (`k0`) and the pooled odds ratio after adding them:

- **Side.** Left to itself, `trimfill` picks the side from the sign of the regression test and chooses the right-hand side here, where the missing trials would show harm.
  Forcing `side = "left"` adds no trial in any of the four combinations, so the result equals the original fit. A wrong side does not produce an error, only a
  reassuring and empty answer.
- **Estimator.** For the random-effects fit, `L0` adds 7 trials and `R0` adds 3. The adjusted odds ratio is
  0.68 (0.44 to 1.03) with `L0`, whose interval includes 1, and
  0.56 (0.37 to 0.83) with `R0`, whose interval does not. `R0` also gives a test of
  "no missing trials" (p = 0.0625 for the random-effects fit).
- **Model.** For the equal-effects fit the method adds more trials (8 with `L0`, 12 with `R0`) and the estimate hardly moves
  (1.015 before, 1.036 and 1.043 after), because the added trials are small and ISIS-4 keeps its weight.

None of the adjusted random-effects estimates comes close to the result of ISIS-4. Trim and fill assumes that the asymmetry comes from suppressed
trials on one side of a symmetric funnel; it shrinks the estimate but does not replace a large, well-run trial.

The funnel plot of the default call (random-effects fit, `L0`, right-hand side), with the filled-in trials as open circles:

R:

```r
# Funnel plot of the random-effects fit after trim and fill (estimator L0); open circles are the filled-in trials.
# Writes fig_funnel_r.png.
library(metafor)

dat <- dat.egger2001
re <- rma(measure = "OR", ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = dat, method = "REML")
tf <- trimfill(re)
png("fig_funnel_r.png", width = 8, height = 6.5, units = "in", res = 150)
funnel(tf, xlab = "Log odds ratio")
abline(v = coef(re), lty = "dashed")   # the estimate before filling
legend("topleft", bg = "white", pch = c(19, 1, NA, NA), lty = c(NA, NA, "dotted", "dashed"),
       legend = c("Observed trials", "Filled-in trials", "Estimate after filling", "Estimate before filling"))
dev.off()
```

Python:

```python
# Funnel plot of the random-effects fit after trim and fill (estimator L0); open circles are the filled-in trials.
# Writes fig_funnel_py.png.
import matplotlib
matplotlib.use("Agg")
import pandas as pd
from matplotlib.lines import Line2D
import metafor as mf
from metafor.plot_render import render

dat = pd.DataFrame(mf.load_dataset("dat.egger2001"))
re = mf.rma(measure="OR", ai=dat["ai"], n1i=dat["n1i"], ci=dat["ci"], n2i=dat["n2i"], method="REML")
tf = mf.trimfill(re)
plot = mf.funnel(tf, xlab="Log odds ratio", draw=False)
plot["trace"].abline(v=float(re.beta[0]), lty="dashed")   # the estimate before filling
fig, ax = render(plot["trace"], figsize=(8, 6.5))
fig.set_size_inches(8, 6.5)
handles = [Line2D([], [], marker="o", color="black", linestyle="none", label="Observed trials"),
           Line2D([], [], marker="o", color="black", markerfacecolor="white", linestyle="none", label="Filled-in trials"),
           Line2D([], [], color="black", linestyle=":", label="Estimate after filling"),
           Line2D([], [], color="black", linestyle="--", label="Estimate before filling")]
ax.legend(handles=handles, loc="upper left", framealpha=1)
fig.savefig("fig_funnel_py.png", dpi=150)
```

![Python: funnel plot after trim and fill](funnel-asymmetry-magnesium_files/fig_funnel_py.png)

The figure comes from the `funnel` function, with a legend added by matplotlib.

### Fail-safe N: four numbers that answer four questions

| Type | Question it answers | N |
|---|---|---|
| Rosenthal | How many trials with a z value of zero until the combined (unweighted) test is no longer significant? | 131 |
| Orwin, target odds ratio 0.9 | How many null trials until the plain average of the log odds ratios reaches the target? | 139 |
| Rosenberg | How many null trials of average precision until the equal-effects estimate is no longer significant? | 0 |
| General | The same for the random-effects estimate | 17 |
| General, target odds ratio 0.9 | How many until the random-effects estimate reaches the target? | 52 |

The answers run from 0 to 139. Rosenthal and Orwin ignore the size of the trials, so the fifteen small trials outvote ISIS-4 and the result
looks safe. Rosenberg weights by precision, the equal-effects estimate is not significant to begin with (p = 0.63), and so
the number is zero. The general version sits in between. A fail-safe N without its type says very little.

### Cumulative meta-analysis: the order tells the story

Random-effects odds ratio after each added trial, most precise trial first:

And in order of publication (year; trials of the same year in the order of the data set):

Sorted by precision, the pooled odds ratio starts at 1.06 with ISIS-4 alone and drifts down as the smaller trials are added, to
0.46 with all sixteen. A drift in one direction as precision falls is the cumulative picture of a small-study effect.
Sorted by year, the estimate was 0.39 after the thirteen trials up to 1991 and still 0.42 just before ISIS-4;
adding ISIS-4 under a random-effects model moves it only to 0.46.

R:

```r
# Cumulative forest plot: trials added from the most to the least precise. Writes fig_cumul_r.png.
library(metafor)

dat <- dat.egger2001
re <- rma(measure = "OR", ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = dat, method = "REML",
          slab = paste(study, year))
cum <- cumul(re, order = re$vi)
png("fig_cumul_r.png", width = 8, height = 6.5, units = "in", res = 150)
forest(cum, atransf = exp, at = log(c(0.25, 0.5, 1, 2)), xlab = "Pooled odds ratio (log scale)",
       header = c("Trial added", "Odds ratio [95% CI]"))
dev.off()
```

Python:

```python
# Cumulative forest plot: trials added from the most to the least precise. Writes fig_cumul_py.png.
import matplotlib
matplotlib.use("Agg")
import numpy as np
import pandas as pd
import metafor as mf
from metafor.plot_render import render

dat = pd.DataFrame(mf.load_dataset("dat.egger2001"))
labels = list(dat["study"] + " " + dat["year"].astype(int).astype(str))
re = mf.rma(measure="OR", ai=dat["ai"], n1i=dat["n1i"], ci=dat["ci"], n2i=dat["n2i"], method="REML", slab=labels)
cum = mf.cumul(re, order=np.asarray(re.vi))
plot = mf.forest(cum, atransf=np.exp, at=np.log([0.25, 0.5, 1, 2]), xlab="Pooled odds ratio (log scale)",
                 header=["Trial added", "Odds ratio [95% CI]"], draw=False)
fig, ax = render(plot["trace"], figsize=(8, 6.5))
fig.set_size_inches(8, 6.5)
fig.savefig("fig_cumul_py.png", dpi=150)
```

![Python: cumulative forest plot by precision](funnel-asymmetry-magnesium_files/fig_cumul_py.png)

## How to read this

"Egger's test was significant" is incomplete: say which model and which predictor. The same holds for the trim-and-fill estimator and side and for the type of fail-safe N. For log odds ratios the standard error is tied to the effect size by construction, which can produce asymmetry on its own; predictors based on the sample size (`ninv`, `sqrtninv`) avoid that. The test of Peters and colleagues follows this idea; `model = "lm"` with `predictor = "ninv"` is the closest version here. **Do not trust the limit estimate as an adjusted effect** unless the conclusions are the same across predictors. Here they are not. If `k0` is zero, look at the funnel plot before concluding that nothing is missing.

Wolfgang Viechtbauer's reference pages for the functions used here: [`regtest`](https://wviechtb.github.io/metafor/reference/regtest.html), [`trimfill`](https://wviechtb.github.io/metafor/reference/trimfill.html).

## Not yet available

Each point below was tried in Python and R for this page.

- **`funnel(..., legend=True)`.** The plot is drawn, but the legend shows unformatted expression text. The Python figure above adds its legend with matplotlib. In R `legend = TRUE` gives a readable legend.

Everything else on this page (twelve regression tests, rank test, `L0` and `R0` on both sides, four types of fail-safe N, cumulative analysis in either order) runs in R and in Python.

## Credit

Inspired by the worked analyses and plot pages of the <code>metafor</code> project wiki (https://www.metafor-project.org/doku.php/metafor); see the wiki for the R originals. This page has no single counterpart there. The code, the figures and the text were written for this project. The data are those in `dat.egger2001` of the metadat package.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
