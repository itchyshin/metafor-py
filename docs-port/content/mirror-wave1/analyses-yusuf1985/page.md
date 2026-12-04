# Peto's method for sparse trials: beta blockers after a heart attack

## Description

Randomised trials of a treatment for a rare outcome often report small counts, and some arms have no events at all. Pooling such
trials with an ordinary inverse-variance model on the log odds ratio is awkward, because a table with a zero cell has no finite odds ratio.
Peto's one-step method sidesteps this: for each trial it uses the difference between the observed and the expected number of events in
the treated arm, and it works when events are rare and the two arms are of similar size. In metafor it is `rma.peto`, and the same
estimate can be reached with `escalc(measure = "PETO")` followed by an equal-effects `rma`.

The data are the short-term oral beta blocker trials of Yusuf and colleagues (1985), a meta-analysis of treatments after a myocardial
infarction, available as `dat.yusuf1985` in the metadat packages (the R package, `metadat` for Python and `Metadat.jl` for Julia). The
outcome is death. The data set holds several tables of the article; this page uses the first table of oral trials (table "6"), which has
22 trials. One of them has no counts at all, so 21 trials are analysed, and three of those have no events in either arm and therefore
contribute nothing to the pooled estimate. Rows of the data are not printed on this page.

The page runs the same steps in R metafor 5.3-4, metafor for Python and metafor for Julia, and checks that the numbers agree.

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

1. Load the data, keep table 6, drop the trial without counts, and add the counts of patients without the event (`bi`, `di`).
2. Look at the size ratio of the two arms, because Peto's method is accurate when the arms are of similar size.
3. Fit the Peto model with `rma.peto` and read off the pooled log odds ratio, its test, and the heterogeneity statistics.
4. Back-transform to the odds ratio with `predict(..., transf = exp)`.
5. Compute the Peto effect sizes with `escalc` (no continuity correction) and fit an inverse-variance equal-effects model: the estimate is the same.
6. Draw the likelihood of the log odds ratio for each trial, scaled to equal area and unscaled.
7. Compare the numbers across languages.

### R

```r
# Peto's method for sparse 2x2 tables: beta blockers after myocardial infarction (short-term oral trials)
library(metafor)
library(metadat)

# Keep the trials of the short-term oral beta blocker table; one trial has no counts, so drop it
d <- subset(dat.yusuf1985, table == "6" & !is.na(ai))
d$bi <- d$n1i - d$ai          # treated patients without the event
d$di <- d$n2i - d$ci          # control patients without the event
nrow(d)
summary(d$n1i / d$n2i)        # how unbalanced are the two arms?

# Fit the Peto one-step model (an equal-effects model for the log odds ratio)
fit <- rma.peto(ai = ai, bi = bi, ci = ci, di = di, data = d, slab = trial)
fit
predict(fit, transf = exp)    # pooled odds ratio with its 95% confidence interval

# The same estimate from an inverse-variance equal-effects model on the Peto effect sizes
# (add = 0: trials with no events in either arm have no usable effect size and are left out)
d2 <- escalc(measure = "PETO", ai = ai, bi = bi, ci = ci, di = di, data = d, add = 0)
fit2 <- rma(yi, vi, data = d2, method = "EE")
fit2

# Likelihood of the log odds ratio, one curve per trial. llplot() needs the BiasedUrn package for the
# conditional (noncentral hypergeometric) likelihood; the function below computes the same likelihood
# in base R, using the same plotting window as llplot (the 99.99% interval of each trial).
cond_lik <- function(theta, a, b, c, d) {
  theta <- min(max(theta, log(1e-12)), log(1e12))
  m1 <- a + b; m2 <- c + d; n <- a + c
  x <- max(0, n - m2):min(m1, n)
  lw <- lchoose(m1, x) + lchoose(m2, n - x) + x * theta
  exp(lw[x == a] - (max(lw) + log(sum(exp(lw - max(lw))))))
}
ll_curves <- function(d, xlim = NULL, xvals = 1000, scale = TRUE, level = 99.99) {
  a <- d$ai; b <- d$bi; c <- d$ci; dd <- d$di
  drop <- (a == 0 & c == 0) | (b == 0 & dd == 0)          # trials with no information on the odds ratio
  a <- a[!drop]; b <- b[!drop]; c <- c[!drop]; dd <- dd[!drop]
  es <- escalc(measure = "OR", ai = a, bi = b, ci = c, di = dd)  # +1/2 only for trials with a zero cell
  z <- qnorm((1 - level / 100) / 2, lower.tail = FALSE)
  lb <- es$yi - z * sqrt(es$vi); ub <- es$yi + z * sqrt(es$vi)
  if (is.null(xlim)) xlim <- c(min(lb), max(ub))
  xs <- seq(xlim[1], xlim[2], length.out = xvals)
  lls <- t(sapply(seq_along(a), function(i) sapply(xs, cond_lik, a[i], b[i], c[i], dd[i])))
  if (scale) lls <- t(sapply(seq_len(nrow(lls)), function(i) lls[i, ] / sum(diff(xs) * (lls[i, -1] + lls[i, -xvals]) / 2)))
  for (i in seq_len(nrow(lls))) lls[i, xs < lb[i] | xs > ub[i]] <- NA
  list(x = xs, lls = lls)
}
cv <- ll_curves(d)            # scaled likelihoods (each curve has area 1)
png("likelihood-r.png", width = 1400, height = 560, res = 150)
par(mfrow = c(1, 2), mar = c(4.2, 4.2, 2, 1))
matplot(cv$x, t(cv$lls), type = "l", lty = 1, col = "grey35", xlab = "Log odds ratio",
        ylab = "Scaled likelihood", main = "Equal area")
abline(v = 0, lwd = 2)
cu <- ll_curves(d, scale = FALSE)
matplot(cu$x, t(cu$lls), type = "l", lty = 1, col = "grey35", xlab = "Log odds ratio",
        ylab = "Likelihood", main = "Unscaled")
abline(v = 0, lwd = 2)
dev.off()
```

### Python

```python
# Peto's method for sparse 2x2 tables: beta blockers after myocardial infarction (short-term oral trials)
import numpy as np
import metadat
import metafor as mf

raw = metadat.load("dat.yusuf1985")
t = {k: np.asarray(v) for k, v in raw.items()}

# Keep the trials of the short-term oral beta blocker table; one trial has no counts, so drop it
keep = (t["table"] == "6") & ~np.isnan(t["ai"].astype(float))
ai, n1i, ci, n2i = (t[k][keep].astype(float) for k in ("ai", "n1i", "ci", "n2i"))
trial = t["trial"][keep]
bi = n1i - ai                 # treated patients without the event
di = n2i - ci                 # control patients without the event
print(len(ai))
print(np.percentile(n1i / n2i, [0, 25, 50, 75, 100]), np.mean(n1i / n2i))   # how unbalanced are the arms?

# Fit the Peto one-step model (an equal-effects model for the log odds ratio)
fit = mf.rma_peto(ai=ai, bi=bi, ci=ci, di=di, slab=trial)
print(fit)
print(mf.predict(fit, transf=np.exp))    # pooled odds ratio with its 95% confidence interval

# The same estimate from an inverse-variance equal-effects model on the Peto effect sizes
# (add = 0: trials with no events in either arm have no usable effect size and are left out)
d2 = mf.escalc(measure="PETO", ai=ai, bi=bi, ci=ci, di=di, add=0)
fit2 = mf.rma(d2.yi, d2.vi, method="EE")
print(fit2)

# Likelihood of the log odds ratio, one curve per trial (conditional likelihood, as in llplot)
pl = mf.llplot("OR", ai=ai, bi=bi, ci=ci, di=di, scale=True, draw=True)    # equal-area curves
pl.fig.savefig("likelihood-py-scaled.png", dpi=150)
pu = mf.llplot("OR", ai=ai, bi=bi, ci=ci, di=di, scale=False, draw=True)   # unscaled curves
pu.fig.savefig("likelihood-py-unscaled.png", dpi=150)
```

### Julia

```julia
# Peto's method for sparse 2x2 tables: beta blockers after myocardial infarction (short-term oral trials)
using Metafor, Metadat, CairoMakie, Statistics

d = Metadat.dat_yusuf1985()

# Keep the trials of the short-term oral beta blocker table; one trial has no counts, so drop it
keep = (d.table .== "6") .& .!ismissing.(d.ai)
ai, n1i, ci, n2i = (Float64.(getproperty(d, k)[keep]) for k in (:ai, :n1i, :ci, :n2i))
trial = d.trial[keep]
bi = n1i .- ai                # treated patients without the event
di = n2i .- ci                # control patients without the event
println(length(ai))
println(quantile(n1i ./ n2i, [0, 0.25, 0.5, 0.75, 1]), " ", mean(n1i ./ n2i))   # how unbalanced are the arms?

# Fit the Peto one-step model (an equal-effects model for the log odds ratio)
fit = rma_peto(ai = ai, bi = bi, ci = ci, di = di, slab = trial)
display(fit)
display(predict(fit, transf = exp))      # pooled odds ratio with its 95% confidence interval

# The same estimate from an inverse-variance equal-effects model on the Peto effect sizes
# (add = 0: trials with no events in either arm have no usable effect size and are left out)
d2 = escalc("PETO"; ai = ai, bi = bi, ci = ci, di = di, add = 0)
fit2 = rma(d2.yi, d2.vi; method = "EE")
display(fit2)

# Likelihood of the log odds ratio, one curve per trial (conditional likelihood, as in llplot)
pl = llplot("OR"; ai = ai, bi = bi, ci = ci, di = di, scale = true)       # equal-area curves
Metafor.render_trace(pl.trace; file = "likelihood-jl-scaled.png", size = (700, 500))
pu = llplot("OR"; ai = ai, bi = bi, ci = ci, di = di, scale = false)      # unscaled curves
Metafor.render_trace(pu.trace; file = "likelihood-jl-unscaled.png", size = (700, 500))
```

These snippets run on their own once the packages are installed (Python also needs matplotlib, Julia needs CairoMakie for the figures). The scripts
that produced the saved results (`yusuf1985.R`, `yusuf1985.py`, `yusuf1985.jl`) run these snippets and additionally write the numbers to a results file.

## Results

The summary shows the R 5.3-4 values. The tables after it set R, Python and Julia side by side.

| Quantity | R metafor 5.3-4 |
|---|---|
| Trials (short-term oral beta blocker table, trials with data) | 21 |
| Trials with at least one event (usable effect size) | 18 |
| Pooled log odds ratio (standard error) | -0.0692 (0.1194) |
| Pooled odds ratio | 0.9332 |
| 95% confidence interval for the odds ratio | 0.7385 to 1.1792 |
| z value, p value | -0.579, 0.5623 |
| Q statistic (17 df), p value | 10.827, 0.8654 |
| I^2 | 0.00 percent |

### Data summary

| Data summary | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Trials analysed | 21 | 21 | 21 | 0 | ok |
| Events, treated arm (total) | 165 | 165 | 165 | 0 | ok |
| Events, control arm (total) | 165 | 165 | 165 | 0 | ok |
| Group-size ratio, minimum | 0.913043 | 0.913043 | 0.913043 | 4.4e-16 | ok |
| Group-size ratio, first quartile | 0.991228 | 0.991228 | 0.991228 | 4.4e-16 | ok |
| Group-size ratio, median | 1.03125 | 1.03125 | 1.03125 | 0 | ok |
| Group-size ratio, mean | 1.09964 | 1.09964 | 1.09964 | 1.3e-15 | ok |
| Group-size ratio, third quartile | 1.125 | 1.125 | 1.125 | 0 | ok |
| Group-size ratio, maximum | 2.00775 | 2.00775 | 2.00775 | 4.0e-15 | ok |

### Peto model, rma.peto (log odds ratio scale)

| Peto model, rma.peto (log odds ratio scale) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Estimate (log odds ratio) | -0.0691676 | -0.0691676 | -0.0691676 | 4.2e-17 | ok |
| Standard error | 0.119381 | 0.119381 | 0.119381 | 1.5e-16 | ok |
| z value | -0.579387 | -0.579387 | -0.579387 | 3.3e-16 | ok |
| p value | 0.562328 | 0.562328 | 0.562328 | 3.3e-16 | ok |
| CI lower | -0.30315 | -0.30315 | -0.30315 | 7.8e-16 | ok |
| CI upper | 0.164814 | 0.164814 | 0.164814 | 4.7e-16 | ok |
| Q statistic (17 df) | 10.8275 | 10.8275 | 10.8275 | 5.0e-14 | ok |
| p value of the Q test | 0.86539 | 0.86539 | 0.86539 | 4.4e-16 | ok |
| I^2 (percent) | 0 | 0 | 0 | 0 | ok |
| H^2 | 0.636911 | 0.636911 | 0.636911 | 1.1e-16 | ok |
| Trials in the model, k | 21 | 21 | 21 | 0 | ok |
| Pooled odds ratio, exp(estimate) | 0.93317 | 0.93317 | 0.93317 | 4.4e-16 | ok |
| Odds ratio CI lower (predict, transf = exp) | 0.738489 | 0.738489 | 0.738489 | 8.9e-16 | ok |
| Odds ratio CI upper (predict, transf = exp) | 1.17917 | 1.17917 | 1.17917 | 2.0e-15 | ok |

### Inverse-variance equal-effects model on the Peto effect sizes

| Inverse-variance equal-effects model on the Peto effect sizes | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Trial 1 effect size yi | -0.0450514 | -0.0450514 | -0.0450514 | 2.8e-17 | ok |
| Trial 1 sampling variance vi | 0.183424 | 0.183424 | 0.183424 | 1.4e-16 | ok |
| Sum of yi over usable trials | -3.44053 | -3.44053 | -3.44053 | 4.4e-16 | ok |
| Sum of vi over usable trials | 9.09581 | 9.09581 | 9.09581 | 3.6e-15 | ok |
| Trials dropped (no events in either arm) | 3 | 3 | 3 | 0 | ok |
| Trials in the fit, k | 18 | 18 | 18 | 0 | ok |
| Estimate (log odds ratio) | -0.0691676 | -0.0691676 | -0.0691676 | 5.6e-17 | ok |
| Standard error | 0.119381 | 0.119381 | 0.119381 | 1.7e-16 | ok |
| p value | 0.562328 | 0.562328 | 0.562328 | 5.6e-16 | ok |
| CI lower | -0.30315 | -0.30315 | -0.30315 | 8.3e-16 | ok |
| CI upper | 0.164814 | 0.164814 | 0.164814 | 5.0e-16 | ok |
| Q statistic (17 df) | 10.8275 | 10.8275 | 10.8275 | 5.0e-14 | ok |
| I^2 (percent) | 0 | 0 | 0 | 0 | ok |

### Likelihood curves

Each curve is the conditional likelihood of the log odds ratio given the margins of one trial's 2 x 2 table (Fisher's noncentral hypergeometric
distribution), drawn over the range where the trial's 99.99 percent confidence interval lies. Trials with no event in either arm carry no
information about the odds ratio and are not drawn, so 18 curves remain. A thick, dark curve is a trial with a small sampling variance; a thin, pale
curve is a small trial. A dashed or dotted curve marks a trial with a zero cell, which has a half added to each cell for the plotting window; the one that
runs off to the far left in the unscaled plots is a trial with no events in the treated arm and some in the control arm, whose likelihood keeps rising towards a log odds ratio of minus infinity.

![R: equal-area and unscaled likelihood curves](likelihood-r.png)

*R, drawn with base R graphics (see the note on `llplot` below).*

![Python: equal-area likelihood curves](likelihood-py-scaled.png)

*Python, `llplot("OR", scale=True)`.*

![Python: unscaled likelihood curves](likelihood-py-unscaled.png)

*Python, `llplot("OR", scale=False)`.*

![Julia: equal-area likelihood curves](likelihood-jl-scaled.png)

*Julia, `llplot("OR"; scale = true)`.*

![Julia: unscaled likelihood curves](likelihood-jl-unscaled.png)

*Julia, `llplot("OR"; scale = false)`.*

The curves cannot be compared by eye across languages, so the last table evaluates all of them on one grid (401 points from -2 to 2,
unscaled and equal-area) and compares sums and two single curves:

| Likelihood curves on a common grid (18 trials, 401 points from -2 to 2) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| unscaled: sum over trials at log OR = -0.5 | 3.08104 | 3.08104 | 3.08104 | 2.3e-14 | ok |
| unscaled: sum over trials at log OR = 0 | 3.52322 | 3.52322 | 3.52322 | 1.4e-13 | ok |
| unscaled: sum over trials at log OR = 0.5 | 2.57087 | 2.57087 | 2.57087 | 3.1e-15 | ok |
| unscaled: trial 1 at log OR = 0 | 0.169125 | 0.169125 | 0.169125 | 1.2e-14 | ok |
| unscaled: trial 5 at log OR = 0 | 0.113353 | 0.113353 | 0.113353 | 8.1e-14 | ok |
| unscaled: curves drawn | 18 | 18 | 18 | 0 | ok |
| equal-area: sum over trials at log OR = -0.5 | 7.96062 | 7.96062 | 7.96062 | 5.0e-14 | ok |
| equal-area: sum over trials at log OR = 0 | 10.8083 | 10.8083 | 10.8083 | 8.8e-13 | ok |
| equal-area: sum over trials at log OR = 0.5 | 6.52609 | 6.52609 | 6.52609 | 2.0e-14 | ok |
| equal-area: trial 1 at log OR = 0 | 0.921388 | 0.921388 | 0.921388 | 6.5e-14 | ok |
| equal-area: trial 5 at log OR = 0 | 1.1467 | 1.1467 | 1.1467 | 9.0e-13 | ok |
| equal-area: curves drawn | 18 | 18 | 18 | 0 | ok |

## Compared with R

The tables above set the R 5.3-4 value beside the Python and Julia value for 48 quantities. The largest absolute difference from R in any of them is
9.0e-13; no quantity differs by more than 1e-6. The tolerance used for the check column is 1e-6. The largest difference
among the likelihood values is 9.0e-13. Every value was produced by the scripts in this folder and written to `results_R.json`, `results_Python.json` and `results_Julia.json`.

## How to read it

- **Peto's estimate.** The pooled odds ratio is 0.933 with a 95 percent confidence interval from 0.738 to 1.179
  (log scale -0.0692, standard error 0.1194, p = 0.562). Beta blockers given in the short term after a heart attack, in these trials, show no clear
  change in the odds of death; the interval allows both a reduction and an increase.
- **Heterogeneity.** Q = 10.83 on 17 degrees of freedom (p = 0.865) and I^2 is 0 percent. The Q statistic is below its degrees of freedom, so there is no sign of
  differences between trials beyond sampling variation. With very few events per trial the Q test has little power, so this is weak reassurance.
- **Rare events and arm sizes.** The arms are close in size (the ratio of the treated to the control group size has median 1.03, ranging from 0.91 to 2.01), which is the situation where Peto's
  method behaves well. With a large imbalance, or with large effects, the method can be biased, and the Mantel-Haenszel estimator or a model for the counts is a safer choice.
- **Zero-event trials.** In `rma.peto` the three trials without events enter the count (k = 21) but have no effect size, so the estimate is based on 18 trials. In the equal-effects fit on the `escalc` output, those trials are dropped with a warning and k is 18.
  The pooled estimate, standard error and Q statistic are identical in the two routes, as the table shows.
- **Likelihood curves.** Most curves peak close to a log odds ratio of 0 and overlap heavily, which agrees with the weak pooled effect. The equal-area scaling makes curves of different trials comparable in shape; the unscaled curves show how much information each trial carries.

## Not yet available

- `llplot` in R supports `measure = "GEN"` and `"OR"` only; a Peto-specific likelihood plot does not exist in any of the three languages.
- The R `llplot` function needs the BiasedUrn package for the noncentral hypergeometric density. That package was not installed on the machine used for this page, so the R figure and the R column of the likelihood table were produced with a base R function that computes the same conditional likelihood and applies the same plotting window; `llplot` itself was not run in R. Python and Julia compute the density inside metafor.
- In Julia, `llplot` is recorded as partly complete: its likelihood values for the odds ratio agree with the reference implementation only to about 1e-10 in relative terms, and the figure is drawn by replaying the recorded drawing calls with CairoMakie. The differences in the tables above are far below the 1e-6 check.

## Credit

Inspired by the Yusuf et al. (1985) page of the metafor project wiki (https://www.metafor-project.org/doku.php/analyses:yusuf1985); see the original for the R version. The code, the figures and the text on this page were written for this project.
