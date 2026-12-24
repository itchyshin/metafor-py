# Cheat sheet: metafor in R and Python

The 60 most used metafor calls, with the R call next to the Python call. This Python package follows the R package **metafor** by Wolfgang Viechtbauer: the functions, their arguments and their printed output are modelled on metafor, so most of what you know from metafor carries over. Please cite metafor (Viechtbauer, 2010, *Journal of Statistical Software*, 36(3), 1-48, https://doi.org/10.18637/jss.v036.i03) when you use these methods.

**How this page was checked.** Every call in the tables was run on the made-up data below in R metafor 5.3-4 (R 4.6.0) and in
Python, on 2026-11-28. The last column says what was compared: *same numbers* means every number the Python call
printed agrees with R's printout after rounding to the digits shown; a note number means the comparison used
named fields because the printout differs (see the notes under each table); *runs* means a plot call that ran
without error (plots are not compared number by number).

## How names change from R

- **Dots become underscores.** `rma.mv` is `mf.rma_mv`, `cooks.distance` is `mf.cooks_distance`, and
  arguments follow the same rule: `var.names` is `var_names`, `ilab.xpos` is `ilab_xpos`, `tau2.levels` is
  `tau2_levels`, `ret.fit` is `ret_fit`.
- **Column names are strings.** Where R writes `rma(yi, vi, data = es)`, Python writes
  `mf.rma("yi", "vi", data=es)`. You can also pass arrays directly: `mf.rma(es["yi"], es["vi"])`.
- **Formulas are strings.** `mods = ~ x + grp` becomes `mods="~ x + grp"`, and `random = ~ 1 | study/esid`
  becomes `random="~ 1 | study/esid"`.
- **Functions as arguments.** `transf = exp` becomes `transf=np.exp`.
- **Vectors.** `c(10, 40)` becomes `[10, 40]`; `NA` becomes `np.nan` (for example `sigma2=[0, np.nan]`).
- **Methods take the model first.** R's `object`/`model` argument is called `x`, but you normally pass it by
  position, as in R.

## The data used on this page

All numbers are invented. Twelve two-group studies (`dat`), their log risk ratios (`es`), a few fitted models, and a second small data set (`mv`) with two outcomes per study.

```python
import numpy as np
import metafor as mf

dat = {
    "study": np.arange(1, 13),
    "ai":   np.array([6, 14, 20, 9, 8, 30, 4, 18, 22, 3, 25, 11]),
    "n1i":  np.array([100, 80, 150, 120, 60, 200, 90, 110, 160, 70, 140, 95]),
    "ci":   np.array([18, 12, 25, 20, 9, 38, 15, 16, 30, 12, 21, 17]),
    "n2i":  np.array([100, 85, 150, 115, 65, 210, 90, 105, 155, 75, 140, 100]),
    "m1i":  np.array([24.1, 22.8, 26.5, 23.0, 21.7, 27.9, 22.4, 25.3, 26.1, 21.9, 24.8, 23.6]),
    "sd1i": np.array([4.2, 3.9, 5.1, 4.4, 3.6, 5.5, 4.0, 4.8, 5.0, 3.7, 4.5, 4.1]),
    "m2i":  np.array([22.0, 22.1, 23.9, 21.2, 21.5, 24.0, 21.0, 23.8, 23.5, 21.6, 22.9, 22.4]),
    "sd2i": np.array([4.0, 4.1, 4.9, 4.3, 3.8, 5.2, 4.2, 4.6, 4.8, 3.9, 4.4, 4.0]),
    "ri":   np.array([0.32, 0.15, 0.41, 0.27, 0.05, 0.48, 0.22, 0.36, 0.30, 0.10, 0.39, 0.25]),
    "t1i":  np.array([250, 200, 380, 300, 150, 520, 230, 270, 400, 180, 350, 240]),
    "t2i":  np.array([260, 210, 370, 290, 160, 540, 225, 265, 390, 185, 345, 250]),
    "x":    np.array([12, 25, 8, 30, 45, 5, 38, 20, 15, 50, 10, 28]),
    "grp":  np.array(["A", "B", "C"] * 4),
}
es    = mf.escalc(measure="RR", ai="ai", n1i="n1i", ci="ci", n2i="n2i", data=dat)
res   = mf.rma("yi", "vi", data=es)
res_x = mf.rma("yi", "vi", mods="~ x", data=es)
res_g = mf.rma("yi", "vi", mods="~ grp - 1", data=es)
full  = mf.rma("yi", "vi", mods="~ x + grp", data=es, method="ML")
red   = mf.rma("yi", "vi", mods="~ x", data=es, method="ML")
mv = {
    "study":   np.repeat(np.arange(1, 9), 2),
    "esid":    np.arange(1, 17),
    "outcome": np.array(["growth", "survival"] * 8),
    "yi": np.array([0.35, 0.12, 0.52, 0.30, 0.10, -0.05, 0.61, 0.44, 0.28, 0.20, 0.45, 0.05, 0.70, 0.51, 0.22, 0.18]),
    "vi": np.array([0.030, 0.045, 0.025, 0.040, 0.050, 0.060, 0.020, 0.035, 0.040, 0.050, 0.030, 0.045, 0.022, 0.030, 0.035, 0.040]),
}
V      = mf.vcalc("vi", cluster="study", obs="esid", rho=0.6, data=mv)
res_mv = mf.rma_mv("yi", V, random="~ 1 | study/esid", data=mv)
```

The same objects in R:

```r
dat <- data.frame(
  study = 1:12,
  ai   = c(6, 14, 20, 9, 8, 30, 4, 18, 22, 3, 25, 11),
  n1i  = c(100, 80, 150, 120, 60, 200, 90, 110, 160, 70, 140, 95),
  ci   = c(18, 12, 25, 20, 9, 38, 15, 16, 30, 12, 21, 17),
  n2i  = c(100, 85, 150, 115, 65, 210, 90, 105, 155, 75, 140, 100),
  m1i  = c(24.1, 22.8, 26.5, 23.0, 21.7, 27.9, 22.4, 25.3, 26.1, 21.9, 24.8, 23.6),
  sd1i = c(4.2, 3.9, 5.1, 4.4, 3.6, 5.5, 4.0, 4.8, 5.0, 3.7, 4.5, 4.1),
  m2i  = c(22.0, 22.1, 23.9, 21.2, 21.5, 24.0, 21.0, 23.8, 23.5, 21.6, 22.9, 22.4),
  sd2i = c(4.0, 4.1, 4.9, 4.3, 3.8, 5.2, 4.2, 4.6, 4.8, 3.9, 4.4, 4.0),
  ri   = c(0.32, 0.15, 0.41, 0.27, 0.05, 0.48, 0.22, 0.36, 0.30, 0.10, 0.39, 0.25),
  t1i  = c(250, 200, 380, 300, 150, 520, 230, 270, 400, 180, 350, 240),
  t2i  = c(260, 210, 370, 290, 160, 540, 225, 265, 390, 185, 345, 250),
  x    = c(12, 25, 8, 30, 45, 5, 38, 20, 15, 50, 10, 28),
  grp  = rep(c("A", "B", "C"), 4))
es    <- escalc(measure = "RR", ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = dat)
res   <- rma(yi, vi, data = es)
res_x <- rma(yi, vi, mods = ~ x, data = es)
res_g <- rma(yi, vi, mods = ~ grp - 1, data = es)
full  <- rma(yi, vi, mods = ~ x + grp, data = es, method = "ML")
red   <- rma(yi, vi, mods = ~ x, data = es, method = "ML")
mv <- data.frame(
  study   = rep(1:8, each = 2),
  esid    = 1:16,
  outcome = rep(c("growth", "survival"), 8),
  yi = c(0.35, 0.12, 0.52, 0.30, 0.10, -0.05, 0.61, 0.44, 0.28, 0.20, 0.45, 0.05, 0.70, 0.51, 0.22, 0.18),
  vi = c(0.030, 0.045, 0.025, 0.040, 0.050, 0.060, 0.020, 0.035, 0.040, 0.050, 0.030, 0.045, 0.022, 0.030, 0.035, 0.040))
V      <- vcalc(vi, cluster = study, obs = esid, rho = 0.6, data = mv)
res_mv <- rma.mv(yi, V, random = ~ 1 | study/esid, data = mv)
```

## Effect sizes

| Task | R | Python | Check |
|:---|:---|:---|:---|
| Log risk ratio | `escalc(measure = "RR", ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = dat)` | `mf.escalc(measure="RR", ai="ai", n1i="n1i", ci="ci", n2i="n2i", data=dat)` | same numbers |
| Log odds ratio | `escalc(measure = "OR", ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = dat)` | `mf.escalc(measure="OR", ai="ai", n1i="n1i", ci="ci", n2i="n2i", data=dat)` | same numbers |
| Risk difference | `escalc(measure = "RD", ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = dat)` | `mf.escalc(measure="RD", ai="ai", n1i="n1i", ci="ci", n2i="n2i", data=dat)` | same numbers |
| Standardised mean difference (Hedges' g) | `escalc(measure = "SMD", m1i = m1i, sd1i = sd1i, n1i = n1i, m2i = m2i, sd2i = sd2i, n2i = n2i, data = dat)` | `mf.escalc(measure="SMD", m1i="m1i", sd1i="sd1i", n1i="n1i", m2i="m2i", sd2i="sd2i", n2i="n2i", data=dat)` | same numbers |
| Raw mean difference | `escalc(measure = "MD", m1i = m1i, sd1i = sd1i, n1i = n1i, m2i = m2i, sd2i = sd2i, n2i = n2i, data = dat)` | `mf.escalc(measure="MD", m1i="m1i", sd1i="sd1i", n1i="n1i", m2i="m2i", sd2i="sd2i", n2i="n2i", data=dat)` | same numbers |
| Log response ratio | `escalc(measure = "ROM", m1i = m1i, sd1i = sd1i, n1i = n1i, m2i = m2i, sd2i = sd2i, n2i = n2i, data = dat)` | `mf.escalc(measure="ROM", m1i="m1i", sd1i="sd1i", n1i="n1i", m2i="m2i", sd2i="sd2i", n2i="n2i", data=dat)` | same numbers |
| Fisher's z-transformed correlation | `escalc(measure = "ZCOR", ri = ri, ni = n1i, data = dat)` | `mf.escalc(measure="ZCOR", ri="ri", ni="n1i", data=dat)` | same numbers |
| Raw correlation | `escalc(measure = "COR", ri = ri, ni = n1i, data = dat)` | `mf.escalc(measure="COR", ri="ri", ni="n1i", data=dat)` | same numbers |
| Logit of a proportion | `escalc(measure = "PLO", xi = ai, ni = n1i, data = dat)` | `mf.escalc(measure="PLO", xi="ai", ni="n1i", data=dat)` | same numbers |
| Log incidence rate ratio | `escalc(measure = "IRR", x1i = ai, t1i = t1i, x2i = ci, t2i = t2i, data = dat)` | `mf.escalc(measure="IRR", x1i="ai", t1i="t1i", x2i="ci", t2i="t2i", data=dat)` | same numbers |
| Confidence interval for each study | `summary(es)` | `mf.summary_escalc(es)` | same numbers (note 1) |

Notes:

1. The R name `summary.escalc` becomes `summary_escalc`.


## Fitting models

| Task | R | Python | Check |
|:---|:---|:---|:---|
| Random effects, REML (the default) | `rma(yi, vi, data = es)` | `mf.rma("yi", "vi", data=es)` | same numbers |
| Equal effects (common effect) | `rma(yi, vi, data = es, method = "EE")` | `mf.rma("yi", "vi", data=es, method="EE")` | same numbers |
| DerSimonian and Laird | `rma(yi, vi, data = es, method = "DL")` | `mf.rma("yi", "vi", data=es, method="DL")` | same numbers |
| Hunter and Schmidt | `rma(yi, vi, data = es, method = "HS")` | `mf.rma("yi", "vi", data=es, method="HS")` | same numbers |
| Sidik and Jonkman | `rma(yi, vi, data = es, method = "SJ")` | `mf.rma("yi", "vi", data=es, method="SJ")` | same numbers |
| Maximum likelihood | `rma(yi, vi, data = es, method = "ML")` | `mf.rma("yi", "vi", data=es, method="ML")` | same numbers |
| Empirical Bayes | `rma(yi, vi, data = es, method = "EB")` | `mf.rma("yi", "vi", data=es, method="EB")` | same numbers |
| Paule and Mandel | `rma(yi, vi, data = es, method = "PM")` | `mf.rma("yi", "vi", data=es, method="PM")` | same numbers |
| Knapp and Hartung adjustment | `rma(yi, vi, data = es, test = "knha")` | `mf.rma("yi", "vi", data=es, test="knha")` | same numbers |
| 90% intervals instead of 95% | `rma(yi, vi, data = es, level = 90)` | `mf.rma("yi", "vi", data=es, level=90)` | same numbers |
| Effect sizes computed inside rma | `rma(measure = "RR", ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = dat)` | `mf.rma(measure="RR", ai="ai", n1i="n1i", ci="ci", n2i="n2i", data=dat)` | same numbers |
| Mantel and Haenszel | `rma.mh(measure = "OR", ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = dat)` | `mf.rma_mh(measure="OR", ai="ai", n1i="n1i", ci="ci", n2i="n2i", data=dat)` | same numbers |
| Peto's method | `rma.peto(ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = dat)` | `mf.rma_peto(ai="ai", n1i="n1i", ci="ci", n2i="n2i", data=dat)` | same numbers |

## Moderators

| Task | R | Python | Check |
|:---|:---|:---|:---|
| One continuous moderator | `rma(yi, vi, mods = ~ x, data = es)` | `mf.rma("yi", "vi", mods="~ x", data=es)` | same numbers |
| A categorical moderator | `rma(yi, vi, mods = ~ grp, data = es)` | `mf.rma("yi", "vi", mods="~ grp", data=es)` | same numbers |
| One mean per group (no intercept) | `rma(yi, vi, mods = ~ grp - 1, data = es)` | `mf.rma("yi", "vi", mods="~ grp - 1", data=es)` | same numbers |
| Interaction | `rma(yi, vi, mods = ~ x * grp, data = es)` | `mf.rma("yi", "vi", mods="~ x * grp", data=es)` | same numbers |
| Moderators as a matrix | `rma(yi, vi, mods = cbind(x), data = es)` | `mf.rma("yi", "vi", mods=dat["x"].reshape(-1, 1), data=es)` | same numbers |
| Location-scale model | `rma(yi, vi, scale = ~ x, data = es)` | `mf.rma("yi", "vi", scale="~ x", data=es)` | same numbers |
| Test some coefficients (Wald test) | `anova(full, btt = 3:4)` | `mf.anova(full, btt=[3, 4])` | same numbers |
| Compare two nested models (likelihood ratio test) | `anova(full, red)` | `mf.anova(full, red)` | same numbers |
| Linear contrast of coefficients | `anova(res_g, X = c(1, -1, 0))` | `mf.anova(res_g, X=[1, -1, 0])` | same numbers |

## Results

| Task | R | Python | Check |
|:---|:---|:---|:---|
| Coefficients | `coef(res_x)` | `mf.coef(res_x)` | same numbers |
| Variance-covariance matrix of the coefficients | `vcov(res_x)` | `mf.vcov(res_x)` | same numbers |
| Confidence intervals for tau^2, tau, I^2, H^2 | `confint(res)` | `mf.confint(res)` | same numbers |
| Pooled estimate with prediction interval | `predict(res)` | `mf.predict(res)` | same numbers |
| Back-transform (log ratio to ratio) | `predict(res, transf = exp)` | `mf.predict(res, transf=np.exp)` | same numbers |
| Predicted effect at chosen moderator values | `predict(res_x, newmods = c(10, 40))` | `mf.predict(res_x, newmods=[10, 40])` | same numbers |
| Fit statistics (logLik, AIC, BIC) | `fitstats(res)` | `mf.fitstats(res)` | same numbers |
| Study weights (%) | `weights(res)` | `mf.weights(res)` | same numbers (note 1) |
| Best linear unbiased predictions | `blup(res)` | `mf.blup(res)` | same numbers |
| Standardised residuals | `rstandard(res)` | `mf.rstandard(res)` | same numbers |

Notes:

1. Returns a plain array without study names.


## Plots

| Task | R | Python | Check |
|:---|:---|:---|:---|
| Forest plot | `forest(res)` | `mf.forest(res)` | runs (note 1) |
| Funnel plot | `funnel(res)` | `mf.funnel(res)` | runs (note 2) |
| Bubble plot for a meta-regression | `regplot(res_x)` | `mf.regplot(res_x)` | runs (note 3) |

Notes:

1. Drawing needs matplotlib. `draw=False` returns the plot layout without drawing; that is the form that was run, because matplotlib was not installed in the test environment.
2. As for the forest plot.
3. As for the forest plot.


## Diagnostics

| Task | R | Python | Check |
|:---|:---|:---|:---|
| Leave-one-out analysis | `leave1out(res)` | `mf.leave1out(res)` | same numbers |
| Influence diagnostics | `influence(res)` | `mf.influence(res)` | same numbers (note 1) |
| Cook's distances | `cooks.distance(res)` | `mf.cooks_distance(res)` | same numbers |
| Studentised deleted residuals | `rstudent(res)` | `mf.rstudent(res)` | same numbers |
| Cumulative meta-analysis | `cumul(res)` | `mf.cumul(res)` | same numbers |

Notes:

1. `print(mf.influence(res))` shows a short summary. `print(mf.influence(res)["inf"])` prints R's table (without the DFBETAS column); that table was compared.


## Small-study effects and publication bias

| Task | R | Python | Check |
|:---|:---|:---|:---|
| Egger-type regression test | `regtest(res)` | `mf.regtest(res)` | same numbers |
| Rank correlation test | `ranktest(res)` | `mf.ranktest(res)` | same numbers |
| Trim and fill | `trimfill(res)` | `mf.trimfill(res)` | same numbers (note 1) |
| Fail-safe N | `fsn(yi, vi, data = es)` | `mf.fsn(es["yi"], es["vi"])` | same numbers (note 2) |

Notes:

1. The printed model leaves out R's first line about missing studies. Read `.k0` and `.se_k0`; these and the refitted estimate were compared.
2. There is no `data=` argument: pass the two columns. The printout is a short summary; read `f["fsnum"]` and `f["pval"]`, which were compared.


## Several effects per study

| Task | R | Python | Check |
|:---|:---|:---|:---|
| Effects nested in studies (multilevel) | `rma.mv(yi, vi, random = ~ 1 \| study/esid, data = mv)` | `mf.rma_mv("yi", "vi", random="~ 1 \| study/esid", data=mv)` | same numbers (note 1) |
| Two outcomes per study (bivariate, unstructured) | `rma.mv(yi, vi, mods = ~ outcome - 1, random = ~ outcome \| study, struct = "UN", data = mv)` | `mf.rma_mv("yi", "vi", mods="~ outcome - 1", random="~ outcome \| study", struct="UN", data=mv)` | same numbers (note 2) |
| Covariances from a shared control group | `vcalc(vi, cluster = study, obs = esid, rho = 0.6, data = mv)` | `mf.vcalc("vi", cluster="study", obs="esid", rho=0.6, data=mv)` | same numbers (note 3) |
| Multilevel model with that covariance matrix | `rma.mv(yi, V, random = ~ 1 \| study/esid, data = mv)` | `mf.rma_mv("yi", V, random="~ 1 \| study/esid", data=mv)` | same numbers (note 4) |
| Cluster-robust standard errors | `robust(res_mv, cluster = study)` | `mf.robust(res_mv, cluster="study")` | same numbers (note 5) |

Notes:

1. `print()` of an `rma_mv` fit shows a one-line summary, not R's table. Read `.sigma2`, `.b`, `.se`, `.pval`, `.ci_lb` and `.ci_ub`; these were compared. `anova`, `predict` and `confint` do not accept `rma_mv` fits yet.
2. Same printing note as the multilevel model; `.tau2` and `.rho` hold the two variances and their correlation.
3. Returns a NumPy array (R returns a matrix). The sum of all entries was compared.
4. Same printing note as the multilevel model.
5. Returns an `rma_mv` fit with robust `.se`, `.pval`, `.ci_lb`, `.ci_ub` (t-tests with `.ddf` degrees of freedom); same printing note. `clubSandwich=True` was not checked because the R package clubSandwich is not installed here.

## Not on this sheet

The sheet covers the calls most people use first. Many more metafor functions are available (for example
`selmodel`, `permutest`, `profile`, `gosh`, `matreg` and the `transf_*` helpers); see the reference pages of
this site, which also list known differences from R. The tutorials show these calls in a full analysis with a
plain-language reading of every result.

