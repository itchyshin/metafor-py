# Curved relationships in meta-regression

## Description

A meta-regression with a single numeric moderator fits a straight line through the effect sizes. Many relationships are not straight:
an effect may grow quickly at first and then level off, or rise and fall again. A straight line fitted to such data gives a slope that
describes no part of the range well, and the lack of fit is counted as heterogeneity.

A curve can be fitted with the ordinary model-fitting function, because the model only has to be linear in its coefficients, not in
the moderator. The moderator is replaced by several columns computed from it (a basis), and `rma` estimates one coefficient per column.
This page uses two families of bases: polynomials (the moderator, its square, its cube) and a restricted cubic spline, a smooth curve made of
cubic pieces joined at chosen points called knots and forced to be a straight line beyond the first and last knot.

The data are simulated for this page: 80 effect size estimates from programmes lasting 1 to 20 weeks, where the true mean effect
rises steeply over the first weeks and then flattens (true mean 0.10 + 0.70 (1 - exp(-weeks / 3)), heterogeneity variance 0.01). The
generating script is `make_data.R` and the file is `nonlinear-sim.csv`. No real data are used.

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

1. Read the simulated data (columns `id`, `xi` for weeks, `yi`, `vi`).
2. Fit a linear, a quadratic and a cubic polynomial meta-regression, all by maximum likelihood.
3. Build the restricted cubic spline basis with a short function of our own and fit the spline model. With four knots the basis has three columns
   (the moderator and two non-linear terms), so the model has the same number of coefficients as the cubic polynomial.
4. Test whether the curve is needed: a Wald test of the two non-linear spline terms, and likelihood ratio tests of the spline and the cubic model against the line.
5. Compare the four models with `fitstats`.
6. Predict the mean effect on a grid of weeks with `predict`, and at 25 weeks, outside the range of the data.
7. Draw the bubble plot of the cubic model with `regplot`, passing the `predict` result through `pred` and `xvals` to draw its curve and band, and add the line and the spline.
8. Compare R, Python and Julia.

### R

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

### Python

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

### Julia

```julia
# Curved relationships in meta-regression: polynomials and a restricted cubic spline (80 simulated estimates)
using Metafor, Statistics
using Metafor: render_trace, TraceCall

dat = read_metadat("nonlinear-sim"; file = "nonlinear-sim.csv")   # columns: id, xi (weeks), yi, vi (simulated, seed 4127)
xi = Float64.(dat.xi); yi = Float64.(dat.yi); vi = Float64.(dat.vi)

# Maximum likelihood, so that models with different moderators can be compared by likelihood, AIC and BIC
fit_lin  = rma(yi, vi; mods = xi, method = "ML")
fit_quad = rma(yi, vi; mods = hcat(xi, xi .^ 2), method = "ML")
fit_cub  = rma(yi, vi; mods = hcat(xi, xi .^ 2, xi .^ 3), method = "ML")

# Restricted cubic spline basis: cubic between the knots, straight lines beyond the outer knots
function rcs_basis(x, knots)
    x = Float64.(collect(x)); t = Float64.(knots); nk = length(t)
    p3(u) = max.(u, 0.0) .^ 3
    X = reshape(x, :, 1)
    for j in 1:(nk - 2)
        term = p3(x .- t[j]) .-
               p3(x .- t[nk - 1]) .* (t[nk] - t[j]) ./ (t[nk] - t[nk - 1]) .+
               p3(x .- t[nk]) .* (t[nk - 1] - t[j]) ./ (t[nk] - t[nk - 1])
        X = hcat(X, term ./ (t[nk] - t[1])^2)
    end
    X
end

# Four knots at fixed quantiles of the moderator: the same number of coefficients as the cubic polynomial
knots   = quantile(xi, [0.05, 0.35, 0.65, 0.95])
fit_rcs = rma(yi, vi; mods = rcs_basis(xi, knots), method = "ML")

# Is the curve needed? Wald test of the two non-linear spline terms, and likelihood ratio tests against the line
wald_rcs = anova(fit_rcs; btt = [3, 4])
lrt_rcs  = anova(fit_rcs, fit_lin)
lrt_cub  = anova(fit_cub, fit_lin)

# Fit statistics of the four models side by side
fs = fitstats(fit_lin, fit_quad, fit_cub, fit_rcs)

# Predicted mean effects on a grid, and at 25 weeks (beyond the data, which stop at 20 weeks)
grid_wk       = collect(1:0.25:20)
pred_lin = predict(fit_lin; newmods = grid_wk)
pred_cub = predict(fit_cub; newmods = hcat(grid_wk, grid_wk .^ 2, grid_wk .^ 3))
pred_rcs = predict(fit_rcs; newmods = rcs_basis(grid_wk, knots))
out_lin  = predict(fit_lin; newmods = [25.0])
out_cub  = predict(fit_cub; newmods = [25.0 25.0^2 25.0^3])
out_rcs  = predict(fit_rcs; newmods = rcs_basis([25.0], knots))

# Figure: bubble plot of the cubic model, its curve and band taken from predict() through pred and xvals,
# plus the line of the linear model, the spline curve and the knots
r  = regplot(fit_cub; mod = 2, pred = pred_cub, xvals = grid_wk, xlab = "Programme length (weeks)", ylab = "Effect size", xlim = (0, 21), draw = false)
tr = collect(hasproperty(r, :trace) ? r.trace : r.calls)
push!(tr, TraceCall("lines", Dict{String,Any}("x" => grid_wk, "y" => Float64.(pred_lin.pred), "col" => "red", "lwd" => 2.0, "lty" => "dashed"), nothing))
push!(tr, TraceCall("lines", Dict{String,Any}("x" => grid_wk, "y" => Float64.(pred_rcs.pred), "col" => "blue", "lwd" => 2.0), nothing))
push!(tr, TraceCall("abline", Dict{String,Any}("v" => knots, "lty" => "dotted", "col" => "gray50"), nothing))
push!(tr, TraceCall("legend", Dict{String,Any}("x" => "bottomright", "legend" => ["Cubic polynomial (with 95% CI)", "Linear", "Restricted cubic spline"],
                                              "col" => ["black", "red", "blue"], "lty" => ["solid", "dashed", "solid"]), nothing))
render_trace(tr; file = "curves_Julia.png", size = (700, 550))
```

The snippets run on their own once the packages are installed and `nonlinear-sim.csv` is in the working directory (the Julia figure needs CairoMakie). The scripts that
produced the saved results (`nonlinear.R`, `nonlinear.py`, `nonlinear.jl`) run these snippets and write the numbers to a results file; `build_page.py` turns the three
results files into this page.

## Results

The summaries show the R 5.3-4 values. The tables after them set R, Python and Julia side by side.

| Model | Coefficients | Log-likelihood | AIC | BIC | AICc | tau2 |
|---|---|---|---|---|---|---|
| Linear | 2 | 28.420 | -50.84 | -43.69 | -50.52 | 0.0107 |
| Quadratic | 3 | 32.106 | -56.21 | -46.68 | -55.68 | 0.0084 |
| Cubic | 4 | 32.891 | -55.78 | -43.87 | -54.97 | 0.0084 |
| Restricted cubic spline, 4 knots | 4 | 32.565 | -55.13 | -43.22 | -54.32 | 0.0085 |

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

The bubble plot (point size by precision) is drawn by `regplot` for the cubic model in each package. Because that model has three moderator columns, the curve and its 95%
confidence band come from the `predict` result passed through `pred`, together with the grid of weeks in `xvals`. The line of the linear model (red, dashed), the restricted
cubic spline (blue) and the knot positions (dotted) are added to the same plot.

| R | Python | Julia |
|---|---|---|
| ![Fitted line and curves drawn in R](curves_R.png) | ![Fitted line and curves drawn in Python](curves_Python.png) | ![Fitted line and curves drawn in Julia](curves_Julia.png) |

### Spline basis

| Spline basis | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| knots (5th, 35th, 65th, 95th percentile of weeks) | 2.495, 7.665, 12.3, 18.3 | 2.495, 7.665, 12.3, 18.3 | 2.495, 7.665, 12.3, 18.3 | 0 | ok |
| basis values for the first study | 3.4, 0.00296727, 0 | 3.4, 0.00296727, 0 | 3.4, 0.00296727, 0 | 3.5e-18 | ok |
| column sums of the basis | 802, 308.71, 59.0727 | 802, 308.71, 59.0727 | 802, 308.71, 59.0727 | 5.1e-13 | ok |

### Model fits

| Model fits (ML) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| linear: coefficients | 0.524711, 0.0171571 | 0.524711, 0.0171571 | 0.524711, 0.0171571 | 1.9e-15 | ok |
| linear: standard errors | 0.040439, 0.00356251 | 0.040439, 0.00356251 | 0.040439, 0.00356251 | 2.6e-18 | ok |
| linear: tau2 | 0.0107272 | 0.0107272 | 0.0107272 | 2.1e-17 | ok |
| linear: QM | 23.1941 | 23.1941 | 23.1941 | 3.7e-13 | ok |
| linear: QM p value | 1.46449e-06 | 1.46449e-06 | 1.46449e-06 | 2.9e-19 | ok |
| linear: QE | 136.666 | 136.666 | 136.666 | 5.7e-14 | ok |
| linear: R2 (%) | 45.4725 | 45.4725 | 45.4725 | 1.1e-13 | ok |
| quadratic: coefficients | 0.367914, 0.0575579, -0.00194122 | 0.367914, 0.0575579, -0.00194122 | 0.367914, 0.0575579, -0.00194122 | 1.0e-14 | ok |
| quadratic: standard errors | 0.0682448, 0.0148965, 0.000699625 | 0.0682448, 0.0148965, 0.000699625 | 0.0682448, 0.0148965, 0.000699625 | 6.9e-17 | ok |
| quadratic: tau2 | 0.00844746 | 0.00844746 | 0.00844746 | 2.3e-17 | ok |
| quadratic: QM | 33.6603 | 33.6603 | 33.6603 | 7.1e-12 | ok |
| quadratic: QM p value | 4.90646e-08 | 4.90646e-08 | 4.90646e-08 | 1.7e-19 | ok |
| quadratic: QE | 124.331 | 124.331 | 124.331 | 1.1e-13 | ok |
| quadratic: R2 (%) | 57.0606 | 57.0606 | 57.0606 | 1.7e-13 | ok |
| cubic: coefficients | 0.252932, 0.109779, -0.00789348, 0.000190865 | 0.252932, 0.109779, -0.00789348, 0.000190865 | 0.252932, 0.109779, -0.00789348, 0.000190865 | 2.0e-14 | ok |
| cubic: standard errors | 0.114293, 0.0442599, 0.00480299, 0.000152368 | 0.114293, 0.0442599, 0.00480299, 0.000152368 | 0.114293, 0.0442599, 0.00480299, 0.000152368 | 5.1e-15 | ok |
| cubic: tau2 | 0.00835743 | 0.00835743 | 0.00835743 | 2.3e-15 | ok |
| cubic: QM | 35.3805 | 35.3805 | 35.3805 | 1.2e-10 | ok |
| cubic: QM p value | 1.01237e-07 | 1.01237e-07 | 1.01237e-07 | 5.9e-18 | ok |
| cubic: QE | 122.885 | 122.885 | 122.885 | 1.2e-11 | ok |
| cubic: R2 (%) | 57.5182 | 57.5182 | 57.5182 | 1.2e-11 | ok |
| spline: coefficients | 0.341392, 0.0568568, -0.0997869, 0.231569 | 0.341392, 0.0568568, -0.0997869, 0.231569 | 0.341392, 0.0568568, -0.0997869, 0.231569 | 4.2e-14 | ok |
| spline: standard errors | 0.0786613, 0.0166725, 0.0574659, 0.174699 | 0.0786613, 0.0166725, 0.0574659, 0.174699 | 0.0786613, 0.0166725, 0.0574659, 0.174699 | 1.0e-15 | ok |
| spline: tau2 | 0.00851162 | 0.00851162 | 0.00851162 | 2.9e-16 | ok |
| spline: QM | 34.4704 | 34.4704 | 34.4704 | 7.5e-12 | ok |
| spline: QM p value | 1.57618e-07 | 1.57618e-07 | 1.57618e-07 | 5.7e-19 | ok |
| spline: QE | 123.783 | 123.783 | 123.783 | 5.0e-12 | ok |
| spline: R2 (%) | 56.7344 | 56.7344 | 56.7344 | 1.4e-12 | ok |

### Fit statistics

| Fit statistics (linear, quadratic, cubic, spline) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| log-likelihood | 28.4196, 32.1064, 32.8907, 32.5647 | 28.4196, 32.1064, 32.8907, 32.5647 | 28.4196, 32.1064, 32.8907, 32.5647 | 1.1e-13 | ok |
| deviance | 122.158, 114.785, 113.216, 113.868 | 122.158, 114.785, 113.216, 113.868 | 122.158, 114.785, 113.216, 113.868 | 7.1e-13 | ok |
| AIC | -50.8393, -56.2128, -55.7814, -55.1294 | -50.8393, -56.2128, -55.7814, -55.1294 | -50.8393, -56.2128, -55.7814, -55.1294 | 2.1e-13 | ok |
| BIC | -43.6932, -46.6847, -43.8712, -43.2193 | -43.6932, -46.6847, -43.8712, -43.2193 | -43.6932, -46.6847, -43.8712, -43.2193 | 1.9e-13 | ok |
| AICc | -50.5235, -55.6794, -54.9706, -54.3186 | -50.5235, -55.6794, -54.9706, -54.3186 | -50.5235, -55.6794, -54.9706, -54.3186 | 1.8e-13 | ok |

### Tests of curvature

| Tests of curvature | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Wald test of the two non-linear spline terms, QM (2 df) | 8.5961 | 8.5961 | 8.5961 | 4.6e-12 | ok |
| its p value | 0.0135951 | 0.0135951 | 0.0135951 | 3.1e-14 | ok |
| likelihood ratio test, spline against linear (2 df) | 8.29014 | 8.29014 | 8.29014 | 1.2e-13 | ok |
| its p value | 0.0158423 | 0.0158423 | 0.0158423 | 9.3e-16 | ok |
| likelihood ratio test, cubic against linear (2 df) | 8.94211 | 8.94211 | 8.94211 | 1.3e-13 | ok |
| its p value | 0.0114352 | 0.0114352 | 0.0114352 | 7.5e-16 | ok |

### Predictions

| Predicted mean effects | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| linear: all 77 grid values (1 to 20 weeks) | 0.541868, 0.546157, 0.550447, ... (77 values) | 0.541868, 0.546157, 0.550447, ... (77 values) | 0.541868, 0.546157, 0.550447, ... (77 values) | 3.4e-15 | ok |
| linear: CI lower bounds on the grid | 0.468747, 0.474547, 0.480335, ... (77 values) | 0.468747, 0.474547, 0.480335, ... (77 values) | 0.468747, 0.474547, 0.480335, ... (77 values) | 3.4e-15 | ok |
| linear: CI upper bounds on the grid | 0.614989, 0.617768, 0.620558, ... (77 values) | 0.614989, 0.617768, 0.620558, ... (77 values) | 0.614989, 0.617768, 0.620558, ... (77 values) | 3.7e-15 | ok |
| linear: at 25 weeks (estimate, CI lower, CI upper) | 0.953639, 0.843403, 1.06387 | 0.953639, 0.843403, 1.06387 | 0.953639, 0.843403, 1.06387 | 4.3e-15 | ok |
| cubic: all 77 grid values (1 to 20 weeks) | 0.355009, 0.378196, 0.400485, ... (77 values) | 0.355009, 0.378196, 0.400485, ... (77 values) | 0.355009, 0.378196, 0.400485, ... (77 values) | 8.1e-13 | ok |
| cubic: CI lower bounds on the grid | 0.202534, 0.240493, 0.276303, ... (77 values) | 0.202534, 0.240493, 0.276303, ... (77 values) | 0.202534, 0.240493, 0.276303, ... (77 values) | 8.0e-13 | ok |
| cubic: CI upper bounds on the grid | 0.507485, 0.515899, 0.524668, ... (77 values) | 0.507485, 0.515899, 0.524668, ... (77 values) | 0.507485, 0.515899, 0.524668, ... (77 values) | 8.1e-13 | ok |
| cubic: at 25 weeks (estimate, CI lower, CI upper) | 1.04627, 0.286176, 1.80636 | 1.04627, 0.286176, 1.80636 | 1.04627, 0.286176, 1.80636 | 1.2e-12 | ok |
| spline: all 77 grid values (1 to 20 weeks) | 0.398249, 0.412463, 0.426677, ... (77 values) | 0.398249, 0.412463, 0.426677, ... (77 values) | 0.398249, 0.412463, 0.426677, ... (77 values) | 1.0e-13 | ok |
| spline: CI lower bounds on the grid | 0.273864, 0.295284, 0.31657, ... (77 values) | 0.273864, 0.295284, 0.31657, ... (77 values) | 0.273864, 0.295284, 0.31657, ... (77 values) | 9.7e-14 | ok |
| spline: CI upper bounds on the grid | 0.522634, 0.529642, 0.536784, ... (77 values) | 0.522634, 0.529642, 0.536784, ... (77 values) | 0.522634, 0.529642, 0.536784, ... (77 values) | 1.1e-13 | ok |
| spline: at 25 weeks (estimate, CI lower, CI upper) | 0.847321, 0.567141, 1.1275 | 0.847321, 0.567141, 1.1275 | 0.847321, 0.567141, 1.1275 | 2.0e-13 | ok |

## Compared with R

The tables above set the R 5.3-4 value beside the Python and Julia value for 54 quantities (a vector counts as one quantity, and the difference shown is the largest over its elements). The largest absolute difference from R is 1.2e-10. No quantity differs by more than 1e-6, the tolerance of the check column. Every value was produced by the scripts in this folder and written to `results_R.json`, `results_Python.json` and `results_Julia.json`.

The cubic polynomial is the least well conditioned model on the page, because weeks, weeks squared and weeks cubed are strongly correlated and differ in size by orders
of magnitude; its quantities carry the largest differences, still far below the tolerance. Centring the moderator before taking powers would reduce this further.

## How to read it

- **The line misses the shape.** The linear model predicts 0.559 at 2 weeks, where the simulated truth is 0.441, and keeps rising at the long end
  where the truth is flat. Both curves stay much closer to the truth across the observed range.
- **The tests agree that a curve is needed.** The Wald test of the non-linear spline terms and the two likelihood ratio tests all have p values near 0.01 to 0.02. The likelihood
  ratio tests are valid because the models are nested (the line is the spline or the cubic with the extra coefficients set to zero) and were fitted by maximum likelihood. Likelihoods from
  REML fits must not be compared between models with different moderators, which is why `method = "ML"` is used throughout.
- **Which curve.** AIC and AICc prefer all three curves to the line and rank the quadratic model first. BIC, which charges more for each coefficient, also ranks the quadratic first but puts the two
  four-coefficient curves level with the line. The quadratic wins here because the simulated curve has a single bend; differences of this size between the curves are not decisive. The residual
  heterogeneity drops from 0.0107 (line) to about 0.0085 (curves), against a true value of 0.01.
- **Behaviour outside the data.** At 25 weeks the cubic polynomial gives a confidence interval 1.52 wide, the spline 0.56 and the line 0.22. A polynomial is
  free to bend sharply beyond the last observation, and its highest power dominates there. The restricted cubic spline continues as a straight line beyond the outer knots, which is
  its main practical advantage. Predictions beyond the data need caution with any of these models.
- **Coefficients of a curve are not interpretable one by one.** The slope of a polynomial or spline changes along the moderator. Read such a model from its predicted values and the
  plot, and test the non-linear terms together, as done here with `btt`.
- **Knots.** The four knots sit at the 5th, 35th, 65th and 95th percentiles of the moderator, a common default for four knots. More knots give a more flexible curve and cost one
  coefficient each. Choose the number before looking at the fit, or compare a small set of choices with the information criteria.
- **Other spline bases.** A natural cubic spline with the same knots (inner knots at the two middle positions, boundary knots at the outer two) spans the same family of curves, so it
  gives the same fitted values and fit statistics with different coefficients. Any basis-building tool can be used in place of the function on this page (for example `rms::rcs` or
  `splines::ns` in R, patsy in Python); pass its columns as `mods`.

## Not yet available

- Nothing is missing for the figure. Passing a `predict` result to `pred` of `regplot` together with `xvals` was run for this page in R, Python and Julia, and works in all three.
- The spline basis functions of R (`rms::rcs`, `splines::ns`) and the penalised smooths of mgcv are not part of metafor in any language. The restricted cubic spline basis here is
  written out as a short function; thin plate and other penalised smooths are not covered.

## Credit

Inspired by the "Modeling Non-Linear Associations in Meta-Regression" page of the metafor project documentation, https://www.metafor-project.org/doku.php/tips:non_linear_meta_regression; see the original for the R version. The text, code, simulated data and figures on this page were written for this project. The restricted cubic spline basis follows the formula in Harrell (2015), Regression Modeling Strategies, 2nd edition.
