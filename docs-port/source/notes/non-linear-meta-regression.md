# Curved relationships in meta-regression

```{raw} html
<p class="crumb"><a href="index.html">Tips and notes</a> / Curved relationships in meta-regression</p>
```

R version of this note: [the <code>metafor</code> project tip](https://www.metafor-project.org/doku.php/tips:non_linear_meta_regression).

Checked against R <code>metafor</code> 5.3-4: 26 values, largest difference 8.6e-11. [Details](../r-check/notes/non-linear-meta-regression.md)

## Description

A meta-regression with a single numeric moderator fits a straight line through the effect sizes. Many relationships are not straight:
an effect may grow quickly at first and then level off, or rise and fall again. A straight line fitted to such data gives a slope that
describes no part of the range well, and the lack of fit is counted as heterogeneity.

A curve can be fitted with the ordinary model-fitting function, because the model only has to be linear in its coefficients, not in
the moderator. The moderator is replaced by several columns computed from it (a basis), and `rma` estimates one coefficient per column.
This page uses two families of bases: polynomials (the moderator, its square, its cube) and a restricted cubic spline, a smooth curve made of
cubic pieces joined at chosen points called knots and forced to be a straight line beyond the first and last knot.

## Code

1. Read the simulated data (columns `id`, `xi` for weeks, `yi`, `vi`).
2. Fit a linear, a quadratic and a cubic polynomial meta-regression, all by maximum likelihood.
3. Build the restricted cubic spline basis with a short function of our own and fit the spline model. With four knots the basis has three columns
   (the moderator and two non-linear terms), so the model has the same number of coefficients as the cubic polynomial.
4. Test whether the curve is needed: a Wald test of the two non-linear spline terms, and likelihood ratio tests of the spline and the cubic model against the line.
5. Compare the four models with `fitstats`.
6. Predict the mean effect on a grid of weeks with `predict`, and at 25 weeks, outside the range of the data.
7. Draw the bubble plot of the cubic model with `regplot`, passing the `predict` result through `pred` and `xvals` to draw its curve and band, and add the line and the spline.

```python
# Curved relationships in meta-regression: polynomials and a restricted cubic spline (80 simulated estimates)
import numpy as np
import pandas as pd
import metafor as mf

dat = pd.read_csv("nonlinear-sim.csv")   # columns: id, xi (weeks), yi, vi (simulated, seed 4127)
xi, yi, vi = (dat[c].to_numpy(float) for c in ("xi", "yi", "vi"))

# Maximum likelihood, so that models with different moderators can be compared by likelihood, AIC and BIC
fit_lin  = mf.rma(yi, vi, mods=xi, method="ML")
fit_quad = mf.rma(yi, vi, mods=np.column_stack([xi, xi**2]), method="ML")
fit_cub  = mf.rma(yi, vi, mods=np.column_stack([xi, xi**2, xi**3]), method="ML")

# Restricted cubic spline basis: cubic between the knots, straight lines beyond the outer knots
def rcs_basis(x, knots):
    x = np.atleast_1d(np.asarray(x, float))
    t = np.asarray(knots, float)
    p3 = lambda u: np.maximum(u, 0.0) ** 3
    cols = [x]
    for j in range(len(t) - 2):
        term = (p3(x - t[j])
                - p3(x - t[-2]) * (t[-1] - t[j]) / (t[-1] - t[-2])
                + p3(x - t[-1]) * (t[-2] - t[j]) / (t[-1] - t[-2]))
        cols.append(term / (t[-1] - t[0]) ** 2)
    return np.column_stack(cols)

# Four knots at fixed quantiles of the moderator: the same number of coefficients as the cubic polynomial
knots   = np.quantile(xi, [0.05, 0.35, 0.65, 0.95])
fit_rcs = mf.rma(yi, vi, mods=rcs_basis(xi, knots), method="ML")

# Is the curve needed? Wald test of the two non-linear spline terms, and likelihood ratio tests against the line
wald_rcs = mf.anova(fit_rcs, btt=[3, 4])
lrt_rcs  = mf.anova(fit_rcs, fit_lin)
lrt_cub  = mf.anova(fit_cub, fit_lin)

# Fit statistics of the four models side by side
fs = mf.fitstats(fit_lin, fit_quad, fit_cub, fit_rcs)

# Predicted mean effects on a grid, and at 25 weeks (beyond the data, which stop at 20 weeks)
grid_wk       = np.arange(1, 20.01, 0.25)
pred_lin = mf.predict(fit_lin, newmods=grid_wk)
pred_cub = mf.predict(fit_cub, newmods=np.column_stack([grid_wk, grid_wk**2, grid_wk**3]))
pred_rcs = mf.predict(fit_rcs, newmods=rcs_basis(grid_wk, knots))
out_lin  = mf.predict(fit_lin, newmods=25.0)
out_cub  = mf.predict(fit_cub, newmods=np.array([[25.0, 25.0**2, 25.0**3]]))
out_rcs  = mf.predict(fit_rcs, newmods=rcs_basis(25.0, knots))

# Figure: bubble plot of the cubic model, its curve and band taken from predict() through pred and xvals,
# plus the line of the linear model, the spline curve and the knots
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from metafor.plot_render import render
r  = mf.regplot(fit_cub, mod=2, pred=pred_cub, xvals=grid_wk, xlab="Programme length (weeks)", ylab="Effect size", xlim=(0, 21), draw=False)
tr = r["trace"]
tr.lines(grid_wk, np.asarray(pred_lin.pred, float), col="red", lwd=2, lty="dashed")
tr.lines(grid_wk, np.asarray(pred_rcs.pred, float), col="blue", lwd=2)
tr.abline(v=list(knots), lty="dotted", col="gray50")
tr.legend("bottomright", legend=["Cubic polynomial (with 95% CI)", "Linear", "Restricted cubic spline"],
          col=["black", "red", "blue"], lty=["solid", "dashed", "solid"], lwd=[3, 2, 2])
fig, ax = render(tr, figsize=(7, 5.5)); fig.set_size_inches(7, 5.5)
fig.savefig("curves_Python.png", dpi=150); plt.close(fig)
```

The snippets run on their own from a clone of the repository (see Getting started) and `nonlinear-sim.csv` is in the working directory .

## Output

The code above fits the models and prints nothing. Add these lines at the end to print the results:

```python
print(fs)
print(wald_rcs)
print(lrt_rcs)
print(lrt_cub)
print("prediction at 25 weeks (linear, cubic, spline):", out_lin.pred, out_cub.pred, out_rcs.pred)
```

What the code prints with those lines added:

```text
              obj1      obj2      obj3      obj4
logLik    28.41964  32.10638  32.89069  32.56470
deviance 122.15835 114.78485 113.21624 113.86821
AIC      -50.83927 -56.21276 -55.78138 -55.12941
BIC      -43.69319 -46.68466 -43.87125 -43.21928
AICc     -50.52348 -55.67943 -54.97057 -54.31860

Test of Moderators (coefficients 3:4):
QM(df = 2) = 8.5961, p-val = 0.0136


        df      AIC      BIC     AICc  logLik    LRT   pval       QE  tau^2 
Full     5 -55.1294 -43.2193 -54.3186 32.5647               123.7832 0.0085 
Reduced  3 -50.8393 -43.6932 -50.5235 28.4196 8.2901 0.0158 136.6657 0.0107 
             R^2 
Full             
Reduced 20.6537% 


        df      AIC      BIC     AICc  logLik    LRT   pval       QE  tau^2 
Full     5 -55.7814 -43.8712 -54.9706 32.8907               122.8848 0.0084 
Reduced  3 -50.8393 -43.6932 -50.5235 28.4196 8.9421 0.0114 136.6657 0.0107 
             R^2 
Full             
Reduced 22.0911% 

prediction at 25 weeks (linear, cubic, spline): [0.95363901] [1.04626693] [0.84732106]
```

## Results

The coefficient count includes the intercept; each model also estimates tau2. Lower AIC, BIC and AICc are better.

| Weeks | Linear | Cubic | Spline | True mean used in the simulation |
|---|---|---|---|---|
| 2 | 0.559 | 0.442 | 0.455 | 0.441 |
| 5 | 0.610 | 0.628 | 0.619 | 0.668 |
| 10 | 0.696 | 0.752 | 0.753 | 0.775 |
| 15 | 0.782 | 0.768 | 0.767 | 0.795 |
| 19 | 0.851 | 0.798 | 0.798 | 0.799 |

Tests of curvature: Wald test of the two non-linear spline terms QM(2) = 8.596, p = 0.0136; likelihood ratio test of the spline against the line
8.290, p = 0.0158; likelihood ratio test of the cubic against the line 8.942, p = 0.0114.

Predicted mean effect at 25 weeks (95% confidence interval), five weeks beyond the longest programme in the data: linear 0.954 (0.843 to 1.064); cubic 1.046 (0.286 to 1.806); spline 0.847 (0.567 to 1.128).

### Figure

The bubble plot (point size by precision) is drawn by `regplot` for the cubic model. Because that model has three moderator columns, the curve and its 95%
confidence band come from the `predict` result passed through `pred`, together with the grid of weeks in `xvals`. The line of the linear model (red, dashed), the restricted
cubic spline (blue) and the knot positions (dotted) are added to the same plot.

![Fitted line and curves drawn in Python](non-linear-meta-regression_files/curves_Python.png)

The R version of this note, with its own figure, is at [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/tips:non_linear_meta_regression).

### Spline basis

| Spline basis | Python |
|---|---|
| knots (5th, 35th, 65th, 95th percentile of weeks) | 2.495, 7.665, 12.3, 18.3 |
| basis values for the first study | 3.4, 0.00296727, 0 |
| column sums of the basis | 802, 308.71, 59.0727 |

### Model fits

| Model fits (ML) | Python |
|---|---|
| linear: coefficients | 0.524711, 0.0171571 |
| linear: standard errors | 0.040439, 0.00356251 |
| linear: tau2 | 0.0107272 |
| linear: QM | 23.1941 |
| linear: QM p value | 1.46449e-06 |
| linear: QE | 136.666 |
| linear: R2 (%) | 45.4725 |
| quadratic: coefficients | 0.367914, 0.0575579, -0.00194122 |
| quadratic: standard errors | 0.0682448, 0.0148965, 0.000699625 |
| quadratic: tau2 | 0.00844746 |
| quadratic: QM | 33.6603 |
| quadratic: QM p value | 4.90646e-08 |
| quadratic: QE | 124.331 |
| quadratic: R2 (%) | 57.0606 |
| cubic: coefficients | 0.252932, 0.109779, -0.00789348, 0.000190865 |
| cubic: standard errors | 0.114293, 0.0442599, 0.00480299, 0.000152368 |
| cubic: tau2 | 0.00835743 |
| cubic: QM | 35.3805 |
| cubic: QM p value | 1.01237e-07 |
| cubic: QE | 122.885 |
| cubic: R2 (%) | 57.5182 |
| spline: coefficients | 0.341392, 0.0568568, -0.0997869, 0.231569 |
| spline: standard errors | 0.0786613, 0.0166725, 0.0574659, 0.174699 |
| spline: tau2 | 0.00851162 |
| spline: QM | 34.4704 |
| spline: QM p value | 1.57618e-07 |
| spline: QE | 123.783 |
| spline: R2 (%) | 56.7344 |

### Fit statistics

| Fit statistics (linear, quadratic, cubic, spline) | Python |
|---|---|
| log-likelihood | 28.4196, 32.1064, 32.8907, 32.5647 |
| deviance | 122.158, 114.785, 113.216, 113.868 |
| AIC | -50.8393, -56.2128, -55.7814, -55.1294 |
| BIC | -43.6932, -46.6847, -43.8712, -43.2193 |
| AICc | -50.5235, -55.6794, -54.9706, -54.3186 |

### Predictions

| Predicted mean effects | Python |
|---|---|
| linear: all 77 grid values (1 to 20 weeks) | 0.541868, 0.546157, 0.550447, ... (77 values) |
| linear: CI lower bounds on the grid | 0.468747, 0.474547, 0.480335, ... (77 values) |
| linear: CI upper bounds on the grid | 0.614989, 0.617768, 0.620558, ... (77 values) |
| linear: at 25 weeks (estimate, CI lower, CI upper) | 0.953639, 0.843403, 1.06387 |
| cubic: all 77 grid values (1 to 20 weeks) | 0.355009, 0.378196, 0.400485, ... (77 values) |
| cubic: CI lower bounds on the grid | 0.202534, 0.240493, 0.276303, ... (77 values) |
| cubic: CI upper bounds on the grid | 0.507485, 0.515899, 0.524668, ... (77 values) |
| cubic: at 25 weeks (estimate, CI lower, CI upper) | 1.04627, 0.286176, 1.80636 |
| spline: all 77 grid values (1 to 20 weeks) | 0.398249, 0.412463, 0.426677, ... (77 values) |
| spline: CI lower bounds on the grid | 0.273864, 0.295284, 0.31657, ... (77 values) |
| spline: CI upper bounds on the grid | 0.522634, 0.529642, 0.536784, ... (77 values) |
| spline: at 25 weeks (estimate, CI lower, CI upper) | 0.847321, 0.567141, 1.1275 |

## How to read this

The linear model predicts 0.559 at 2 weeks, where the simulated truth is 0.441, and keeps rising at the long end where the truth is flat. Both curves stay much closer to the truth across the observed range. The Wald test of the non-linear spline terms and the two likelihood ratio tests all have p values near 0.01 to 0.02. The likelihood ratio tests are valid because the models are nested (the line is the spline or the cubic with the extra coefficients set to zero) and were fitted by maximum likelihood. Likelihoods from REML fits must not be compared between models with different moderators, which is why `method = "ML"` is used throughout. AIC and AICc prefer all three curves to the line and rank the quadratic model first.


## Not yet available

- The spline basis functions of R (`rms::rcs`, `splines::ns`) and the penalised smooths of mgcv are not part of <code>metafor</code> in any language. The restricted cubic spline basis here is
  written out as a short function; thin plate and other penalised smooths are not covered.

## Credit

Inspired by the "Modeling Non-Linear Associations in Meta-Regression" page of the <code>metafor</code> project documentation, [https://www.metafor-project.org/doku.php/tips:non_linear_meta_regression](https://www.metafor-project.org/doku.php/tips:non_linear_meta_regression); see the original for the R version. The text, code, simulated data and figures on this page were written for this project. The restricted cubic spline basis follows the formula in Harrell (2015), Regression Modeling Strategies, 2nd edition.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
