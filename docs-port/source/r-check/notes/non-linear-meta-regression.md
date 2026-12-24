# Numbers checked against R: Curved relationships in meta-regression

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Curved relationships in meta-regression</p>
```

This page is for readers who want to see how closely the numbers of [Curved relationships in meta-regression](../../notes/non-linear-meta-regression.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Curved relationships in meta-regression](../../notes/non-linear-meta-regression.md)

```{raw} html
<p class="count-line" data-n="26" data-big="8.6e-11" data-bad="0"><strong>Values listed on this page: 26</strong> (Python beside R, in the tables below). Largest difference 8.6e-11; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

```r
# Curved relationships in meta-regression: polynomials and a restricted cubic spline (80 simulated estimates)
library(metafor)

dat <- read.csv("nonlinear-sim.csv")   # columns: id, xi (weeks), yi, vi (simulated, seed 4127)

# Maximum likelihood, so that models with different moderators can be compared by likelihood, AIC and BIC
fit_lin  <- rma(yi, vi, mods = ~ xi, data = dat, method = "ML")
fit_quad <- rma(yi, vi, mods = ~ xi + I(xi^2), data = dat, method = "ML")
fit_cub  <- rma(yi, vi, mods = ~ xi + I(xi^2) + I(xi^3), data = dat, method = "ML")

# Restricted cubic spline basis: cubic between the knots, straight lines beyond the outer knots
rcs_basis <- function(x, knots) {
   nk <- length(knots)
   p3 <- function(u) pmax(u, 0)^3
   X  <- cbind(x)
   for (j in seq_len(nk - 2)) {
      term <- p3(x - knots[j]) -
              p3(x - knots[nk - 1]) * (knots[nk] - knots[j]) / (knots[nk] - knots[nk - 1]) +
              p3(x - knots[nk]) * (knots[nk - 1] - knots[j]) / (knots[nk] - knots[nk - 1])
      X <- cbind(X, term / (knots[nk] - knots[1])^2)
   }
   unname(X)
}

# Four knots at fixed quantiles of the moderator: the same number of coefficients as the cubic polynomial
knots   <- quantile(dat$xi, c(0.05, 0.35, 0.65, 0.95), names = FALSE)
fit_rcs <- rma(yi, vi, mods = rcs_basis(dat$xi, knots), data = dat, method = "ML")

# Is the curve needed? Wald test of the two non-linear spline terms, and likelihood ratio tests against the line
wald_rcs <- anova(fit_rcs, btt = 3:4)
lrt_rcs  <- anova(fit_rcs, fit_lin)
lrt_cub  <- anova(fit_cub, fit_lin)

# Fit statistics of the four models side by side
fs <- fitstats(fit_lin, fit_quad, fit_cub, fit_rcs)

# Predicted mean effects on a grid, and at 25 weeks (beyond the data, which stop at 20 weeks)
grid_wk       <- seq(1, 20, by = 0.25)
pred_lin <- predict(fit_lin, newmods = grid_wk)
pred_cub <- predict(fit_cub, newmods = cbind(grid_wk, grid_wk^2, grid_wk^3))
pred_rcs <- predict(fit_rcs, newmods = rcs_basis(grid_wk, knots))
out_lin  <- predict(fit_lin, newmods = 25)
out_cub  <- predict(fit_cub, newmods = cbind(25, 25^2, 25^3))
out_rcs  <- predict(fit_rcs, newmods = rcs_basis(25, knots))

# Figure: bubble plot of the cubic model, its curve and band taken from predict() through pred and xvals,
# plus the line of the linear model, the spline curve and the knots
png("curves_R.png", width = 7, height = 5.5, units = "in", res = 150)
regplot(fit_cub, mod = 2, pred = pred_cub, xvals = grid_wk, xlab = "Programme length (weeks)", ylab = "Effect size", xlim = c(0, 21))
lines(grid_wk, pred_lin$pred, col = "red", lwd = 2, lty = "dashed")
lines(grid_wk, pred_rcs$pred, col = "blue", lwd = 2)
abline(v = knots, lty = "dotted", col = "gray50")
legend("bottomright", legend = c("Cubic polynomial (with 95% CI)", "Linear", "Restricted cubic spline"),
       col = c("black", "red", "blue"), lty = c("solid", "dashed", "solid"), lwd = c(3, 2, 2))
dev.off()
```

## Python beside R

### Spline basis

| Spline basis | Python | R | Python minus R | Check |
|---|---|---|---|---|
| knots (5th, 35th, 65th, 95th percentile of weeks) | 2.495, 7.665, 12.3, 18.3 | 2.495, 7.665, 12.3, 18.3 |  | not compared |
| basis values for the first study | 3.4, 0.00296727, 0 | 3.4, 0.00296727, 0 |  | not compared |
| column sums of the basis | 802, 308.71, 59.0727 | 802, 308.71, 59.0727 |  | not compared |

### Model fits

| Model fits (ML) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| linear: coefficients | 0.524711, 0.0171571 | 0.524711, 0.0171571 |  | not compared |
| linear: standard errors | 0.040439, 0.00356251 | 0.040439, 0.00356251 |  | not compared |
| linear: tau2 | 0.0107272 | 0.0107272 | 2.1e-17 | ok |
| linear: QM | 23.1941 | 23.1941 | 3.7e-13 | ok |
| linear: QM p value | 1.46449e-06 | 1.46449e-06 | 2.9e-19 | ok |
| linear: QE | 136.666 | 136.666 | 5.7e-14 | ok |
| linear: R2 (%) | 45.4725 | 45.4725 | 7.1e-14 | ok |
| quadratic: coefficients | 0.367914, 0.0575579, -0.00194122 | 0.367914, 0.0575579, -0.00194122 |  | not compared |
| quadratic: standard errors | 0.0682448, 0.0148965, 0.000699625 | 0.0682448, 0.0148965, 0.000699625 |  | not compared |
| quadratic: tau2 | 0.00844746 | 0.00844746 | 2.3e-17 | ok |
| quadratic: QM | 33.6603 | 33.6603 | 7.1e-12 | ok |
| quadratic: QM p value | 4.90646e-08 | 4.90646e-08 | 1.7e-19 | ok |
| quadratic: QE | 124.331 | 124.331 | 1.1e-13 | ok |
| quadratic: R2 (%) | 57.0606 | 57.0606 | 1.7e-13 | ok |
| cubic: coefficients | 0.252932, 0.109779, -0.00789348, 0.000190865 | 0.252932, 0.109779, -0.00789348, 0.000190865 |  | not compared |
| cubic: standard errors | 0.114293, 0.0442599, 0.00480299, 0.000152368 | 0.114293, 0.0442599, 0.00480299, 0.000152368 |  | not compared |
| cubic: tau2 | 0.00835743 | 0.00835743 | 1.7e-15 | ok |
| cubic: QM | 35.3805 | 35.3805 | 8.6e-11 | ok |
| cubic: QM p value | 1.01237e-07 | 1.01237e-07 | 4.2e-18 | ok |
| cubic: QE | 122.885 | 122.885 | 6.2e-12 | ok |
| cubic: R2 (%) | 57.5182 | 57.5182 | 8.7e-12 | ok |
| spline: coefficients | 0.341392, 0.0568568, -0.0997869, 0.231569 | 0.341392, 0.0568568, -0.0997869, 0.231569 |  | not compared |
| spline: standard errors | 0.0786613, 0.0166725, 0.0574659, 0.174699 | 0.0786613, 0.0166725, 0.0574659, 0.174699 |  | not compared |
| spline: tau2 | 0.00851162 | 0.00851162 | 2.0e-16 | ok |
| spline: QM | 34.4704 | 34.4704 | 5.5e-12 | ok |
| spline: QM p value | 1.57618e-07 | 1.57618e-07 | 4.2e-19 | ok |
| spline: QE | 123.783 | 123.783 | 5.0e-12 | ok |
| spline: R2 (%) | 56.7344 | 56.7344 | 9.9e-13 | ok |

### Fit statistics

| Fit statistics (linear, quadratic, cubic, spline) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| log-likelihood | 28.4196, 32.1064, 32.8907, 32.5647 | 28.4196, 32.1064, 32.8907, 32.5647 |  | not compared |
| deviance | 122.158, 114.785, 113.216, 113.868 | 122.158, 114.785, 113.216, 113.868 |  | not compared |
| AIC | -50.8393, -56.2128, -55.7814, -55.1294 | -50.8393, -56.2128, -55.7814, -55.1294 |  | not compared |
| BIC | -43.6932, -46.6847, -43.8712, -43.2193 | -43.6932, -46.6847, -43.8712, -43.2193 |  | not compared |
| AICc | -50.5235, -55.6794, -54.9706, -54.3186 | -50.5235, -55.6794, -54.9706, -54.3186 |  | not compared |

### Tests of curvature

| Tests of curvature | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Wald test of the two non-linear spline terms, QM (2 df) | 8.5961 | 8.5961 | 1.9e-12 | ok |
| its p value | 0.0135951 | 0.0135951 | 1.3e-14 | ok |
| likelihood ratio test, spline against linear (2 df) | 8.29014 | 8.29014 | 6.0e-14 | ok |
| its p value | 0.0158423 | 0.0158423 | 4.8e-16 | ok |
| likelihood ratio test, cubic against linear (2 df) | 8.94211 | 8.94211 | 1.3e-13 | ok |
| its p value | 0.0114352 | 0.0114352 | 7.5e-16 | ok |

### Predictions

| Predicted mean effects | Python | R | Python minus R | Check |
|---|---|---|---|---|
| linear: all 77 grid values (1 to 20 weeks) | 0.541868, 0.546157, 0.550447, ... (77 values) | 0.541868, 0.546157, 0.550447, ... (77 values) |  | not compared |
| linear: CI lower bounds on the grid | 0.468747, 0.474547, 0.480335, ... (77 values) | 0.468747, 0.474547, 0.480335, ... (77 values) |  | not compared |
| linear: CI upper bounds on the grid | 0.614989, 0.617768, 0.620558, ... (77 values) | 0.614989, 0.617768, 0.620558, ... (77 values) |  | not compared |
| linear: at 25 weeks (estimate, CI lower, CI upper) | 0.953639, 0.843403, 1.06387 | 0.953639, 0.843403, 1.06387 |  | not compared |
| cubic: all 77 grid values (1 to 20 weeks) | 0.355009, 0.378196, 0.400485, ... (77 values) | 0.355009, 0.378196, 0.400485, ... (77 values) |  | not compared |
| cubic: CI lower bounds on the grid | 0.202534, 0.240493, 0.276303, ... (77 values) | 0.202534, 0.240493, 0.276303, ... (77 values) |  | not compared |
| cubic: CI upper bounds on the grid | 0.507485, 0.515899, 0.524668, ... (77 values) | 0.507485, 0.515899, 0.524668, ... (77 values) |  | not compared |
| cubic: at 25 weeks (estimate, CI lower, CI upper) | 1.04627, 0.286176, 1.80636 | 1.04627, 0.286176, 1.80636 |  | not compared |
| spline: all 77 grid values (1 to 20 weeks) | 0.398249, 0.412463, 0.426677, ... (77 values) | 0.398249, 0.412463, 0.426677, ... (77 values) |  | not compared |
| spline: CI lower bounds on the grid | 0.273864, 0.295284, 0.31657, ... (77 values) | 0.273864, 0.295284, 0.31657, ... (77 values) |  | not compared |
| spline: CI upper bounds on the grid | 0.522634, 0.529642, 0.536784, ... (77 values) | 0.522634, 0.529642, 0.536784, ... (77 values) |  | not compared |
| spline: at 25 weeks (estimate, CI lower, CI upper) | 0.847321, 0.567141, 1.1275 | 0.847321, 0.567141, 1.1275 |  | not compared |

## Figures drawn in R

The lesson shows the Python figure. The same figure drawn by R:

![Fitted line and curves drawn in R](../../notes/non-linear-meta-regression_files/curves_R.png)

## Summary of the check

*About the counts.* The tables on this page list 26 values. The text below may count saved quantities that are not all listed in a table (it names 54), so its numbers can differ from the 26 listed here.

The tables above set the R 5.3-4 value beside the Python value for 54 quantities (a vector counts as one quantity, and the difference shown is the largest over its elements). The largest absolute difference from R is 1.2e-10. No quantity differs by more than 1e-6, the tolerance of the check column. Every value was produced by the scripts in this folder and written to `results_R.json` and `results_Python.json`.

The cubic polynomial is the least well conditioned model on the page, because weeks, weeks squared and weeks cubed are strongly correlated and differ in size by orders
of magnitude; its quantities carry the largest differences, still far below the tolerance. Centring the moderator before taking powers would reduce this further.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
