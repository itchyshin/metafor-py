# Figures checked against R: Funnel plot with a limit estimate

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Funnel plot with a limit estimate</p>
```

[Back to the lesson: Funnel plot with a limit estimate](../../plots/funnel-plot-with-limit-estimate.md)

```{raw} html
<p class="count-line" data-n="25" data-big="1.8e-14" data-bad="0"><strong>Values listed on this page: 25</strong> (Python beside R, in the tables below). Largest difference 1.8e-14; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```


R version of this plot: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/plots:funnel_plot_with_limit_estimate).

## Description

In a funnel plot each study is a point: its effect size on the horizontal axis and its standard error on the vertical axis, with the most precise studies at the top. With no
small-study effects the points scatter symmetrically around the pooled estimate and form a funnel. When small studies report larger effects than large ones the funnel leans.
A regression of the effect sizes on their standard errors measures that lean. The intercept of this regression, the value at a standard error of zero,
is called the limit estimate: the effect that a hypothetical study of infinite size would show if the lean is taken at face value. `regtest` reports it together with the test of the slope.

This page uses the 37 studies of the `dat.hackshaw1998` data set of the metadat package (log odds ratios `yi` and sampling variances `vi`, from studies of lung cancer risk in
women exposed to environmental tobacco smoke). It fits a random-effects model, runs `regtest` three ways, and draws a funnel plot to which the regression line and the limit
estimate are added. The same steps run in R <code>metafor</code> 5.3-4 and <code>metafor</code> for Python. The data are read with `load_dataset`, which reads the copy of the data set that ships with <code>metafor</code> for Python; no rows are printed here.

Versions: R <code>metafor</code> 5.3-4, Python <code>metafor</code>.

## Steps

1. Load `dat.hackshaw1998` (37 studies).
2. Fit a random-effects model with REML.
3. Run `regtest` with the standard error as predictor (a meta-regression with the standard error as moderator), then with the sampling variance, then the weighted-regression version (`model = "lm"`).
4. Refit the meta-regression to get the line: effect = intercept + slope x standard error.
5. Draw the funnel plot and add the dashed line from standard error 0 to the largest standard error, a triangle at the limit estimate and a legend.
6. Compare the numbers across languages.

```{raw} html
<div class="tabs" role="group" aria-label="Code in Python and R"><input type="radio" class="t-py" name="tabs-plots-funnel-plot-with-limit-estimate-1" id="tabs-plots-funnel-plot-with-limit-estimate-1-py" checked><label for="tabs-plots-funnel-plot-with-limit-estimate-1-py">Python</label><input type="radio" class="t-r" name="tabs-plots-funnel-plot-with-limit-estimate-1" id="tabs-plots-funnel-plot-with-limit-estimate-1-r"><label for="tabs-plots-funnel-plot-with-limit-estimate-1-r">R</label><div class="tabpanel p-py"><pre><code># Funnel plot with a regression-based limit estimate: what the pooled effect would be for a study with no sampling error
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use(&quot;Agg&quot;)
import matplotlib.pyplot as plt
import metafor as mf
from metafor.plot_render import render

dat = pd.DataFrame(mf.load_dataset(&quot;dat.hackshaw1998&quot;))   # 37 studies, log odds ratios (yi) and sampling variances (vi)

# Random-effects model for all studies
res = mf.rma(dat[&quot;yi&quot;], dat[&quot;vi&quot;], method=&quot;REML&quot;)

# Regression test for funnel plot asymmetry: the standard error as a moderator of the effect size
reg = mf.regtest(res, predictor=&quot;sei&quot;)
print(reg)

# The same test with the sampling variance as the predictor, and the classical weighted-regression version
reg_vi = mf.regtest(res, predictor=&quot;vi&quot;)
reg_lm = mf.regtest(res, model=&quot;lm&quot;, predictor=&quot;sei&quot;)

# Line of the meta-regression: effect = limit estimate + slope * standard error, drawn from se = 0 to the largest se
fit = mf.rma(dat[&quot;yi&quot;], dat[&quot;vi&quot;], mods=np.sqrt(np.asarray(dat[&quot;vi&quot;], dtype=float)).reshape(-1, 1), method=&quot;REML&quot;)
b = np.asarray(fit.beta, dtype=float)    # limit estimate (intercept) and slope
semax = float(np.sqrt(dat[&quot;vi&quot;]).max())

r = mf.funnel(res, yaxis=&quot;sei&quot;, xlab=&quot;Log odds ratio&quot;, draw=False)       # pseudo confidence region around the pooled estimate
tr = r[&quot;trace&quot;]
tr.lines([b[0], b[0] + b[1] * semax], [0, semax], lty=&quot;dashed&quot;, lwd=2)    # regression line
tr.points(b[0], 0, pch=17, cex=1.4)                                       # limit estimate
tr.legend(&quot;topright&quot;, legend=[&quot;Regression line&quot;, &quot;Limit estimate&quot;], lty=[&quot;dashed&quot;, None], pch=[None, 17], lwd=2, bty=&quot;n&quot;)
fig, ax = render(tr, figsize=(8, 6.5)); fig.set_size_inches(8, 6.5)
fig.savefig(&quot;funnel_Python.png&quot;, dpi=200); plt.close(fig)</code></pre></div><div class="tabpanel p-r"><pre><code># Funnel plot with a regression-based limit estimate: what the pooled effect would be for a study with no sampling error
library(metafor)

dat &lt;- dat.hackshaw1998   # 37 studies, log odds ratios (yi) and sampling variances (vi)

# Random-effects model for all studies
res &lt;- rma(yi, vi, data = dat, method = &quot;REML&quot;)

# Regression test for funnel plot asymmetry: the standard error as a moderator of the effect size
reg &lt;- regtest(res, predictor = &quot;sei&quot;)
reg

# The same test with the sampling variance as the predictor, and the classical weighted-regression version
reg_vi &lt;- regtest(res, predictor = &quot;vi&quot;)
reg_lm &lt;- regtest(res, model = &quot;lm&quot;, predictor = &quot;sei&quot;)

# Line of the meta-regression: effect = limit estimate + slope * standard error, drawn from se = 0 to the largest se
fit  &lt;- rma(yi, vi, mods = ~ sqrt(vi), data = dat, method = &quot;REML&quot;)
b    &lt;- unname(coef(fit))        # limit estimate (intercept) and slope
semax &lt;- max(sqrt(dat$vi))

png(&quot;funnel_R.png&quot;, width = 8, height = 6.5, units = &quot;in&quot;, res = 200)
funnel(res, yaxis = &quot;sei&quot;, xlab = &quot;Log odds ratio&quot;)                      # pseudo confidence region around the pooled estimate
lines(c(b[1], b[1] + b[2] * semax), c(0, semax), lty = 2, lwd = 2)       # regression line
points(b[1], 0, pch = 17, cex = 1.4)                                     # limit estimate
legend(&quot;topright&quot;, legend = c(&quot;Regression line&quot;, &quot;Limit estimate&quot;), lty = c(2, NA), pch = c(NA, 17), lwd = 2, bty = &quot;n&quot;)
dev.off()</code></pre></div></div>
```

These snippets run on their own from a clone of the repository (see Getting started). The scripts that produced the saved results (`plots-funnel-plot-with-limit-estimate.R`, `plots-funnel-plot-with-limit-estimate.py`)
run these snippets and additionally write the numbers to a results file.

## Figures

<code>metafor</code> for Python:

![Funnel plot with the regression line and limit estimate, drawn in Python](../../plots/funnel-plot-with-limit-estimate_files/funnel_Python.png)

R <code>metafor</code> 5.3-4:

![Funnel plot with the regression line and limit estimate, drawn in R](../../plots/funnel-plot-with-limit-estimate_files/funnel_R.png)

The two figures show the same points, the same pseudo confidence region (grey outside the 95% limits around the pooled estimate), the same dashed line and the same triangle.
They differ in styling only: fonts, the legend box and the fill of the legend triangle come from each language's own drawing code.

## Results

The summary shows the R 5.3-4 values. The tables after it set R and Python side by side.

| Quantity | R <code>metafor</code> 5.3-4 |
|---|---|
| Pooled log odds ratio (SE) | 0.2189 (0.0494); odds ratio 1.24 |
| tau^2, I^2 | 0.0224, 29.6% |
| Asymmetry test, standard error as predictor | z = 2.106, p = 0.0352 |
| Limit estimate (standard error as predictor) | 0.0216 (95% CI -0.1774 to 0.2207); odds ratio 1.02 |
| Asymmetry test, sampling variance as predictor | z = 1.840, p = 0.0658 |
| Limit estimate (sampling variance as predictor) | 0.1405 (95% CI 0.0195 to 0.2616) |
| Weighted-regression test, standard error | t = 2.382, df = 35, p = 0.0228 |

### Random-effects model (all 37 studies, REML)

| Random-effects model (all 37 studies, REML) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Pooled log odds ratio | 0.21889 | 0.21889 | 1.7e-16 | ok |
| Standard error | 0.0493958 | 0.0493958 | 3.5e-17 | ok |
| CI lower | 0.122076 | 0.122076 | 1.5e-16 | ok |
| CI upper | 0.315704 | 0.315704 | 5.0e-16 | ok |
| tau^2 | 0.0223952 | 0.0223952 | 1.7e-17 | ok |
| I^2 (percent) | 29.57 | 29.57 | 1.8e-14 | ok |

### Regression test, standard error as predictor (meta-regression)

| Regression test, standard error as predictor (meta-regression) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| z value | 2.10551 | 2.10551 | 4.9e-15 | ok |
| p value | 0.0352472 | 0.0352472 | 2.0e-16 | ok |
| Limit estimate | 0.0216097 | 0.0216097 | 1.7e-16 | ok |
| Limit estimate, CI lower | -0.177442 | -0.177442 | 3.6e-16 | ok |
| Limit estimate, CI upper | 0.220661 | 0.220661 | 1.1e-16 | ok |

### Regression test, sampling variance as predictor (meta-regression)

| Regression test, sampling variance as predictor (meta-regression) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| z value | 1.83961 | 1.83961 | 1.1e-15 | ok |
| p value | 0.0658259 | 0.0658259 | 4.0e-16 | ok |
| Limit estimate | 0.140547 | 0.140547 | 1.4e-16 | ok |
| Limit estimate, CI lower | 0.0194981 | 0.0194981 | 1.0e-16 | ok |
| Limit estimate, CI upper | 0.261596 | 0.261596 | 3.3e-16 | ok |

### Regression test, standard error as predictor (weighted regression)

| Regression test, standard error as predictor (weighted regression) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| t value | 2.38241 | 2.38241 | 4.4e-15 | ok |
| p value | 0.0227642 | 0.0227642 | 1.0e-17 | ok |
| Degrees of freedom | 35 | 35 | 0 | ok |
| Limit estimate | 0.00503732 | 0.00503732 | 9.7e-17 | ok |
| Limit estimate, CI lower | -0.169354 | -0.169354 | 5.6e-17 | ok |
| Limit estimate, CI upper | 0.179428 | 0.179428 | 1.1e-16 | ok |

### Line drawn in the figure

| Line drawn in the figure | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Intercept (limit estimate) | 0.0216097 | 0.0216097 | 1.7e-16 | ok |
| Slope on the standard error | 0.844685 | 0.844685 | 8.9e-16 | ok |
| Largest standard error (end of the line) | 0.73498 | 0.73498 | 1.1e-16 | ok |

## Compared with R

The tables set the R 5.3-4 value beside the Python value for 25 quantities. The largest absolute difference from R in any of them is 1.8e-14;
no quantity differs by more than 1e-6. The tolerance for the check column is 1e-6. The tau^2 estimate and the meta-regression come from an iterative REML fit, so they agree less tightly than closed-form
quantities (tau^2: 1.7e-17 for Python). Every value was produced by the scripts in this folder and written to `results_R.json` and `results_Python.json`.

## Not yet available

Nothing needed on this page is missing. One small note on plotting: the line, triangle and legend are added to the finished funnel plot by calling the plot recorder of the package
(`lines`, `points`, `legend` on the recorded figure in Python), which stands in for R's base-graphics calls of the same names.

## How to read it

- **Pooled effect.** The random-effects estimate is 0.219 on the log odds ratio scale (odds ratio 1.24), with moderate heterogeneity (I^2 = 30%).
- **Asymmetry.** With the standard error as predictor, the slope test gives z = 2.11 (p = 0.035): the smaller studies lean towards larger odds ratios. In the figure the dashed line tilts to the right as the standard error grows,
  and the lower part of the funnel has more points on the right than on the left.
- **Limit estimate.** Where the line meets a standard error of zero the effect is 0.022 (odds ratio 1.02, 95% CI -0.177 to 0.221), well below the pooled 0.219 and with an interval that includes 0.
  If the small-study lean were entirely due to bias, little effect would remain.
- **The answer depends on the predictor.** With the sampling variance as predictor the test is weaker (p = 0.066) and the limit estimate is 0.141 (95% CI 0.019 to 0.262), which excludes 0. The two predictors extrapolate
  to zero differently, so report which one was used. The weighted-regression version (`model = "lm"`) gives a limit estimate of 0.005 and p = 0.023.
- **Caution.** Funnel asymmetry has other causes than selective publication: heterogeneity linked to study size, differences in study quality or design, and chance. The limit estimate is an extrapolation to a standard error of zero, far from where most of the data lie.
  Treat it as a sensitivity check, not as a corrected effect.
- **Credit.** The idea of marking the regression line and the limit estimate on a funnel plot follows the topic of the page named below. The code and figures on this page were written for this project.

Inspired by the page "Funnel Plot with Limit Estimate" on the <code>metafor</code> project website (https://www.metafor-project.org/doku.php/plots:funnel_plot_with_limit_estimate); see the original for the R version.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```

