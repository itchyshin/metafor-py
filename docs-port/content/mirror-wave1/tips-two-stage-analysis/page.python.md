# Two-stage analysis versus linear mixed-effects models

## Description

Longitudinal (growth curve) data, in which each person is measured repeatedly over time, are usually analysed with a linear mixed-effects model with a random intercept and a random slope for every person. The same
information can be summarised in two stages: first fit a straight line to each person's own data, then combine the intercepts and slopes of all persons in a second step that respects their sampling errors.
That second step is a multivariate meta-analysis, which `rma.mv()` fits with a block-diagonal sampling covariance matrix built by `bldiag()`. This page runs both routes on the same data in R metafor 5.3-4 and metafor for Python, and sets the results side by side.

The data are simulated for this page and described by `make_data.R`: 24 subjects, each measured at four time points (0, 2, 4 and 6 years after baseline), with average intercept 22, average slope 0.6, SD of the true intercepts 2.0,
SD of the true slopes 0.25, correlation 0.2 between them and residual SD 1.3. The file `growth.csv` holds the 96 rows, with the columns subject, age (time in years since baseline) and y (outcome in mm), and is read by R and Python.

Versions used for the saved results: R metafor 5.3-4 with nlme 3.1.169 for the mixed-effects model; metafor for Python with statsmodels 0.15.0 (`MixedLM`).

## Steps

1. One-stage route: fit the mixed-effects model with random intercepts and slopes by REML (`lme()` in R, `MixedLM` in Python).
2. Stage 1: fit a regression line to each subject and keep the two coefficients and their 2 x 2 sampling covariance matrix (the residual variance of that subject times the inverse of X'X).
3. Stack the coefficients into one vector of 48 values and the 24 covariance matrices into a 48 x 48 block-diagonal matrix with `bldiag()`.
4. Stage 2: fit `rma.mv()` to the coefficients with an indicator for the type of coefficient (intercept or slope) as the only moderator, no overall intercept, and an unstructured covariance matrix (`struct = "UN"`) for the true coefficients of a subject.
5. Compare the two sets of estimates, and draw both average lines over the subject profiles.

### Python

```python
# Two-stage analysis versus a linear mixed-effects model for longitudinal data (simulated growth data)
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import metafor as mf

growth = pd.read_csv("growth.csv")     # columns: subject, age (years since baseline, 0 to 6), y; 24 subjects, 4 occasions each

# One-stage approach: random intercept and random slope per subject, REML (statsmodels takes the place of nlme)
fit_lme = smf.mixedlm("y ~ age", growth, groups="subject", re_formula="~ 1 + age").fit(reml=True)
print(fit_lme.summary())

# Stage 1: one least-squares line per subject (loop over the pieces of the data)
ids = list(dict.fromkeys(growth["subject"]))
est, blocks, s2_all = [], [], []
for sid, d in growth.groupby("subject", sort=False):
    X = np.c_[np.ones(len(d)), d["age"].to_numpy(float)]
    yy = d["y"].to_numpy(float)
    XtX_inv = np.linalg.inv(X.T @ X)
    coefs = XtX_inv @ X.T @ yy
    s2 = float(np.sum((yy - X @ coefs) ** 2) / (len(yy) - 2))     # residual variance of this subject
    est.append(coefs); s2_all.append(s2); blocks.append(s2 * XtX_inv)
est = np.concatenate(est)                                # intercept, slope, intercept, slope, ...
Vs = mf.bldiag(blocks)                                   # 48 x 48 block-diagonal sampling covariance matrix
long = dict(id=np.repeat(ids, 2), term=np.tile(["intercept", "slope"], len(ids)))

# Stage 2: multivariate meta-analysis of the 48 coefficients
# (coefficient type as the only moderator, no common intercept, unstructured covariance of the true coefficients)
fit_ts = mf.rma_mv(yi=est, V=Vs, mods="~ 0 + term", random="~ term | id", struct="UN", data=long, method="REML")
print(fit_ts)

# Residual SD as seen from stage 1: root of the average within-subject residual variance
np.sqrt(np.mean(s2_all))

# Figure: subject profiles, with the average line from each approach
fe = fit_lme.fe_params.to_numpy()
cf = np.asarray(fit_ts.beta, float).ravel()
fig, ax = plt.subplots(figsize=(7, 4.5))
for k, (sid, d) in enumerate(growth.groupby("subject", sort=False)):
    ax.plot(d["age"], d["y"], color="0.7", lw=1, label="Subjects" if k == 0 else None)
xs = np.array([0, 6.0])
ax.plot(xs, fe[0] + fe[1] * xs, color="black", lw=3, label="Mixed-effects model")
ax.plot(xs, cf[0] + cf[1] * xs, color="firebrick", lw=3, ls="--", label="Two-stage analysis")
ax.set_xlabel("Time (years since baseline)"); ax.set_ylabel("Outcome (mm)"); ax.legend(frameon=False, loc="upper left")
fig.tight_layout(); fig.savefig("two-stage_Python.png", dpi=200); plt.close(fig)
```

### R

```r
# Two-stage analysis versus a linear mixed-effects model for longitudinal data (simulated growth data)
library(metafor)
library(nlme)

growth <- read.csv("growth.csv")       # columns: subject, age (years since baseline, 0 to 6), y; 24 subjects, 4 occasions each

# One-stage approach: random intercept and random slope per subject, REML
fit_lme <- lme(fixed = y ~ age, data = growth, random = ~ 1 + age | subject, method = "REML")
summary(fit_lme)

# Stage 1: one least-squares line per subject (split the data, fit each piece)
ids <- unique(growth$subject)
pieces <- split(growth, factor(growth$subject, levels = ids))
line_fits <- lapply(pieces, function(d) lm(y ~ age, data = d))
est <- unlist(lapply(line_fits, coef), use.names = FALSE)    # intercept, slope, intercept, slope, ...
Vs <- bldiag(lapply(line_fits, vcov))                        # 48 x 48 block-diagonal sampling covariance matrix
long <- data.frame(id = rep(ids, each = 2), term = rep(c("intercept", "slope"), times = length(ids)), est = est)

# Stage 2: multivariate meta-analysis of the 48 coefficients
# (coefficient type as the only moderator, no common intercept, unstructured covariance of the true coefficients)
fit_ts <- rma.mv(yi = est, V = Vs, mods = ~ 0 + term, random = ~ term | id, struct = "UN", data = long, method = "REML")
fit_ts

# Residual SD as seen from stage 1: root of the average within-subject residual variance
sqrt(mean(sapply(line_fits, sigma)^2))

# Figure: subject profiles, with the average line from each approach
png("two-stage_R.png", width = 7, height = 4.5, units = "in", res = 200)
plot(range(growth$age), range(growth$y), type = "n", xlab = "Time (years since baseline)", ylab = "Outcome (mm)")
for (d in pieces) lines(d$age, d$y, col = "grey70")
abline(coef = fixef(fit_lme), lwd = 3, col = "black")
abline(coef = coef(fit_ts), lwd = 3, lty = 2, col = "firebrick")
legend("topleft", c("Subjects", "Mixed-effects model", "Two-stage analysis"), col = c("grey70", "black", "firebrick"), lty = c(1, 1, 2), lwd = c(1, 3, 3), bty = "n")
dev.off()
```

## Results

R 5.3-4 values first, then Python and R side by side.

| Quantity | R |
|---|---|
| Mixed-effects model: average intercept, slope | 22.058, 0.557 |
| Mixed-effects model: SD of intercepts, SD of slopes, correlation | 1.805, 0.288, 0.285 |
| Mixed-effects model: residual SD | 1.432 |
| Two-stage analysis: average intercept, slope | 22.049, 0.566 |
| Two-stage analysis: SD of true intercepts, SD of true slopes, correlation | 1.798, 0.411, -0.096 |

### One-stage mixed-effects model (REML)

| One-stage mixed-effects model (REML) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Average intercept | 22.0575 | 22.0575 | 2.8e-14 | ok |
| Average slope | 0.556688 | 0.556688 | 1.4e-15 | ok |
| SE of the intercept | 0.442141 | 0.442138 | 3.0e-06 | DIFFERENCE over 1e-6 |
| SE of the slope | 0.0878931 | 0.087893 | 4.3e-08 | ok |
| SD of the subject intercepts | 1.80458 | 1.80456 | 2.0e-05 | DIFFERENCE over 1e-6 |
| SD of the subject slopes | 0.287902 | 0.2879 | 1.6e-06 | DIFFERENCE over 1e-6 |
| Correlation of intercepts and slopes | 0.285335 | 0.285346 | 1.1e-05 | DIFFERENCE over 1e-6 |
| Residual SD | 1.4319 | 1.43191 | 5.0e-06 | DIFFERENCE over 1e-6 |

### Stage 1: separate regressions

| Stage 1: separate regressions | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Number of subjects | 24 | 24 | 0 | ok |
| Dimension of the block-diagonal V | 48 | 48 | 0 | ok |
| Sum of all elements of V | 22.1439 | 22.1439 | 0 | ok |
| V[1, 1], variance of the first intercept | 2.17876 | 2.17876 | 4.9e-15 | ok |
| V[1, 2], covariance within subject 1 | -0.466877 | -0.466877 | 1.1e-15 | ok |
| Subject 1: intercept | 25.868 | 25.868 | 3.6e-15 | ok |
| Subject 1: slope | 0.6115 | 0.6115 | 1.3e-15 | ok |
| Residual SD, root of the mean within-subject variance | 1.43191 | 1.43191 | 1.8e-15 | ok |

### Stage 2: multivariate meta-analysis (REML, struct UN)

| Stage 2: multivariate meta-analysis (REML, struct UN) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Number of coefficients (k) | 48 | 48 | 0 | ok |
| Average intercept | 22.0487 | 22.0487 | 7.7e-12 | ok |
| Average slope | 0.566273 | 0.566273 | 9.6e-13 | ok |
| SE of the intercept | 0.420979 | 0.420979 | 4.0e-11 | ok |
| SE of the slope | 0.100018 | 0.100018 | 1.9e-11 | ok |
| SD of the true intercepts | 1.7978 | 1.7978 | 2.1e-10 | ok |
| SD of the true slopes | 0.410931 | 0.410931 | 1.1e-10 | ok |
| Correlation of true intercepts and slopes | -0.0956294 | -0.0956294 | 9.8e-11 | ok |
| Log-likelihood | -64.5046 | -64.5046 | 2.8e-14 | ok |

### One approach against the other (R values)

| Quantity (R values) | Mixed-effects model | Two-stage analysis | Two-stage minus mixed |
|---|---|---|---|
| Average intercept | 22.0575 | 22.0487 | -0.0088 |
| Average slope | 0.5567 | 0.5663 | +0.0096 |
| SE of the intercept | 0.4421 | 0.4210 | -0.0212 |
| SE of the slope | 0.0879 | 0.1000 | +0.0121 |
| SD of the intercepts | 1.8046 | 1.7978 | -0.0068 |
| SD of the slopes | 0.2879 | 0.4109 | +0.1230 |
| Correlation | 0.2853 | -0.0956 | -0.3810 |
| Residual SD | 1.43191 | 1.43191 | +0.00000 |

## Figures

metafor for Python:

![Subject profiles with the two average lines, drawn in Python](two-stage_Python.png)

R metafor 5.3-4:

![Subject profiles with the two average lines, drawn in R](two-stage_R.png)

The two average lines lie almost on top of each other in both figures. The grey lines are the 24 subjects.

## Compared with R

The tables set the R 5.3-4 value beside the Python value for 25 quantities. The largest absolute difference from R in any of them is 2.0e-05; 5 of them differ by more than the tolerance of 1e-6.
The differences are not spread evenly. Everything computed in closed form (stage 1 regressions, V, the coefficients) and the stage 2 fits by `rma.mv()` agree to 2.1e-10 or better. The
mixed-effects block carries all the larger differences, up to 2.0e-05: the variance components of a mixed model are found by a numerical optimiser, and nlme and statsmodels stop at slightly different
points, so SDs, the correlation and the standard errors agree to about four or five decimal places, not to six. The average intercept and slope agree to rounding error because the design is balanced (the same four time points for every subject), in which case the fixed effects do not depend on the variance components.
The tolerance in the check column is 1e-6 for every row. All values were produced by the scripts in this folder.

## How to read it

- **The averages nearly agree.** The average intercept is 22.058 in the mixed model and 22.049 in the two-stage analysis, the average slope 0.557 and 0.566. The standard error of the intercept is also close
  (0.442 against 0.421), but the standard error of the slope is larger in the two-stage analysis (0.100 against 0.088).
- **The variance components differ more.** The SD of the true slopes is 0.411 in the two-stage analysis and 0.288 in the mixed model (the value used to simulate the data was 0.25), and the correlation even changes sign (-0.096 against 0.285). A single simulated
  data set cannot say which route is closer to the truth in general, but the pattern has a clear reason: stage 2 treats the sampling covariance matrix of every subject as known, while each one is based on a residual variance estimated from just two degrees of freedom (four points, two coefficients). The mixed model pools
  the residual variance over all subjects.
- **The residual SD is not estimated in stage 2.** The meta-analysis has no residual term, because the within-subject scatter sits inside V. The root of the average within-subject residual variance from stage 1 (1.4319) can be compared with the residual SD of the mixed model (1.4319); with equal numbers of observations per subject these two are almost identical.
- **When the two-stage analysis is useful.** It is easy to explain, it works with subjects measured on different occasions (each stage 1 fit uses that subject's own design), and it lets any meta-analytic tool (moderators, robust variance estimates) be applied to the person-level coefficients.
  Its approximation is best when each person has many observations, so that the stage 1 sampling variances are precise. With few observations per subject, prefer the one-stage model.
- **Log-likelihoods are not comparable.** The mixed model is fitted to 96 observations and the stage 2 model to 48 coefficients, so the log-likelihoods in the tables describe different data.

## Not yet available

Nothing needed for this page is missing from the Python copy of metafor: `bldiag()`, `struct = "UN"` and a model matrix built from a formula in `mods` all ran here in Python (the scripts above). `lmList()` and `augPred()` are nlme functions, not metafor functions: a check in R 5.3-4 and in metafor for Python found neither name in metafor, so the per-subject fits are written out in each language (a few lines of least squares) and the profile figure is drawn directly. The mixed-effects model itself is not part of metafor: it is fitted with nlme in R and statsmodels in Python, and the two programs differ slightly in the optimiser and in how they report variance components.

## Credit

Inspired by the "Two-Stage Analysis versus Linear Mixed-Effects Models for Longitudinal Data" page of the metafor project documentation, https://www.metafor-project.org/doku.php/tips:two_stage_analysis; see the original for the R version. The idea is the same as there (one regression line per person, then `rma.mv()` with a block-diagonal `V` from `bldiag()` and an unstructured covariance for the true coefficients), so those central calls necessarily resemble the original. The data, the text, the variable names, the way stage 1 is organised and the figures were written for this project.
