# Funnel plot with a limit estimate

```{raw} html
<p class="crumb"><a href="../plots.html">Plots</a> / Funnel plot with a limit estimate</p>
```

R version of this plot: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/plots:funnel_plot_with_limit_estimate).

Checked against R <code>metafor</code> 5.3-4: 25 values, largest difference 1.8e-14. [Details](../r-check/plots/funnel-plot-with-limit-estimate.md)

*Related page on the same subject:* [funnel](funnel.md), the basic funnel plot, which this page builds on.


## Description

In a funnel plot each study is a point: its effect size on the horizontal axis and its standard error on the vertical axis, with the most precise studies at the top. With no
small-study effects the points scatter symmetrically around the pooled estimate and form a funnel. When small studies report larger effects than large ones the funnel leans.
A regression of the effect sizes on their standard errors measures that lean. The intercept of this regression, the value at a standard error of zero,
is called the limit estimate: the effect that a hypothetical study of infinite size would show if the lean is taken at face value. `regtest` reports it together with the test of the slope.

This page uses the 37 studies of the `dat.hackshaw1998` data set of the metadat package (log odds ratios `yi` and sampling variances `vi`, from studies of lung cancer risk in women exposed to environmental tobacco smoke). It fits a random-effects model, runs `regtest` three ways, and draws a funnel plot to which the regression line and the limit estimate are added. The data are read with `load_dataset`, which reads the copy of the data set that ships with <code>metafor</code> for Python; no rows are printed here.

## Code

1. Load `dat.hackshaw1998` (37 studies).
2. Fit a random-effects model with REML.
3. Run `regtest` with the standard error as predictor (a meta-regression with the standard error as moderator), then with the sampling variance, then the weighted-regression version (`model = "lm"`).
4. Refit the meta-regression to get the line: effect = intercept + slope x standard error.
5. Draw the funnel plot and add the dashed line from standard error 0 to the largest standard error, a triangle at the limit estimate and a legend.

```python
# Funnel plot with a regression-based limit estimate: what the pooled effect would be for a study with no sampling error
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import metafor as mf
from metafor.plot_render import render

dat = pd.DataFrame(mf.load_dataset("dat.hackshaw1998"))   # 37 studies, log odds ratios (yi) and sampling variances (vi)

# Random-effects model for all studies
res = mf.rma(dat["yi"], dat["vi"], method="REML")

# Regression test for funnel plot asymmetry: the standard error as a moderator of the effect size
reg = mf.regtest(res, predictor="sei")
print(reg)

# The same test with the sampling variance as the predictor, and the classical weighted-regression version
reg_vi = mf.regtest(res, predictor="vi")
reg_lm = mf.regtest(res, model="lm", predictor="sei")

# Line of the meta-regression: effect = limit estimate + slope * standard error, drawn from se = 0 to the largest se
fit = mf.rma(dat["yi"], dat["vi"], mods=np.sqrt(np.asarray(dat["vi"], dtype=float)).reshape(-1, 1), method="REML")
b = np.asarray(fit.beta, dtype=float)    # limit estimate (intercept) and slope
semax = float(np.sqrt(dat["vi"]).max())

r = mf.funnel(res, yaxis="sei", xlab="Log odds ratio", draw=False)       # pseudo confidence region around the pooled estimate
tr = r["trace"]
tr.lines([b[0], b[0] + b[1] * semax], [0, semax], lty="dashed", lwd=2)    # regression line
tr.points(b[0], 0, pch=17, cex=1.4)                                       # limit estimate
tr.legend("topright", legend=["Regression line", "Limit estimate"], lty=["dashed", None], pch=[None, 17], lwd=2, bty="n")
fig, ax = render(tr, figsize=(8, 6.5)); fig.set_size_inches(8, 6.5)
fig.savefig("funnel_Python.png", dpi=200); plt.close(fig)
```

These snippets run on their own from a clone of the repository (see Getting started).

## Figures

![Funnel plot with the regression line and limit estimate, drawn in Python](funnel-plot-with-limit-estimate_files/funnel_Python.png)

## Results

### Random-effects model (all 37 studies, REML)

| Random-effects model (all 37 studies, REML) | Python |
|---|---|
| Pooled log odds ratio | 0.21889 |
| Standard error | 0.0493958 |
| CI lower | 0.122076 |
| CI upper | 0.315704 |
| tau^2 | 0.0223952 |
| I^2 (percent) | 29.57 |

### Regression test, standard error as predictor (meta-regression)

| Regression test, standard error as predictor (meta-regression) | Python |
|---|---|
| z value | 2.10551 |
| p value | 0.0352472 |
| Limit estimate | 0.0216097 |
| Limit estimate, CI lower | -0.177442 |
| Limit estimate, CI upper | 0.220661 |

### Regression test, sampling variance as predictor (meta-regression)

| Regression test, sampling variance as predictor (meta-regression) | Python |
|---|---|
| z value | 1.83961 |
| p value | 0.0658259 |
| Limit estimate | 0.140547 |
| Limit estimate, CI lower | 0.0194981 |
| Limit estimate, CI upper | 0.261596 |

### Regression test, standard error as predictor (weighted regression)

| Regression test, standard error as predictor (weighted regression) | Python |
|---|---|
| t value | 2.38241 |
| p value | 0.0227642 |
| Degrees of freedom | 35 |
| Limit estimate | 0.00503732 |
| Limit estimate, CI lower | -0.169354 |
| Limit estimate, CI upper | 0.179428 |

### Line drawn in the figure

| Line drawn in the figure | Python |
|---|---|
| Intercept (limit estimate) | 0.0216097 |
| Slope on the standard error | 0.844685 |
| Largest standard error (end of the line) | 0.73498 |

## How to read this

The random-effects estimate is 0.219 on the log odds ratio scale (odds ratio 1.24), with moderate heterogeneity (I^2 = 30%). With the standard error as predictor, the slope test gives z = 2.11 (p = 0.035): the smaller studies lean towards larger odds ratios. In the figure the dashed line tilts to the right as the standard error grows, and the lower part of the funnel has more points on the right than on the left. Where the line meets a standard error of zero the effect is 0.022 (odds ratio 1.02, 95% CI -0.177 to 0.221), well below the pooled 0.219 and with an interval that includes 0. If the small-study lean were entirely due to bias, little effect would remain. With the sampling variance as predictor the test is weaker (p = 0.066) and the limit estimate is 0.141 (95% CI 0.019 to 0.262), which excludes 0.

Wolfgang Viechtbauer's own page on this plot: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/plots:funnel_plot_with_limit_estimate).

## Not yet available

Nothing needed on this page is missing. One small note on plotting: the line, triangle and legend are added to the finished funnel plot by calling the plot recorder of the package
(`lines`, `points`, `legend` on the recorded figure in Python), which stands in for R's base-graphics calls of the same names.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```