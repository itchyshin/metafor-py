# Numbers checked against R: Repeated measurements over time: autoregressive structures

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Repeated measurements over time: autoregressive structures</p>
```

This page is for readers who want to see how closely the numbers of [Repeated measurements over time: autoregressive structures](../../analyses/ishak2007.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Repeated measurements over time: autoregressive structures](../../analyses/ishak2007.md)

```{raw} html
<p class="count-line" data-n="128" data-big="8.3e-05" data-bad="16"><strong>Values listed on this page: 128</strong> (Python beside R, in the tables below). Largest difference 8.3e-05; 16 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

```r
# Repeated measurements over time: deep-brain stimulation and motor scores in Parkinson's disease
library(metafor)
library(metadat)

wide <- dat.ishak2007                        # one row per study; y1i..y4i and v1i..v4i are the four occasions
wide$id <- seq_len(nrow(wide))

# Long format: one row per study and occasion, occasions that were not measured are dropped
long <- do.call(rbind, lapply(1:4, function(t)
   data.frame(id = wide$id, study = wide$study, time = t, yi = wide[[paste0("y", t, "i")]], vi = wide[[paste0("v", t, "i")]])))
long <- long[!is.na(long$yi), ]
long <- long[order(long$id, long$time), ]
long$occasion <- paste0("t", long$time)      # t1 = 3 months, t2 = 6 months, t3 = 12 months, t4 = long term
long$months <- c(3, 6, 12, 24)[long$time]    # 24 is a stand-in: the data only say "long term"

# Sampling covariance matrix: same patients at every occasion, autocorrelation 0.97 between neighbouring occasions
V <- vcalc(vi, cluster = study, time1 = time, phi = 0.97, data = long)

# One mean per occasion; true effects follow a first-order autoregressive structure within a study
res_har <- rma.mv(yi, V, mods = ~ 0 + occasion, random = ~ time | study, struct = "HAR", data = long)   # one variance per occasion
res_ar  <- rma.mv(yi, V, mods = ~ 0 + occasion, random = ~ time | study, struct = "AR",  data = long)   # one common variance
res_car <- rma.mv(yi, V, mods = ~ 0 + occasion, random = ~ months | study, struct = "CAR", data = long) # correlation decays with the months apart

# Does the model need a separate variance per occasion?
lrt <- anova(res_har, res_ar)

# Do the four occasion means differ, and is the long-term effect different from the effect at 3 months?
omni <- anova(res_ar, X = rbind(c(-1, 1, 0, 0), c(0, -1, 1, 0), c(0, 0, -1, 1)))
late <- anova(res_ar, X = c(-1, 0, 0, 1))

# Mean at each occasion with confidence and prediction intervals
pr <- predict(res_ar, newmods = diag(4), tau2.levels = 1:4)
```

## Python beside R

### Data and sampling covariance matrix V (82 x 82)

| Data and sampling covariance matrix V (82 x 82) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Rows in long format | 82 | 82 | 0 | ok |
| Studies | 46 | 46 | 0 | ok |
| Studies measured at 3 months | 24 | 24 | 0 | ok |
| Studies measured at 6 months | 22 | 22 | 0 | ok |
| Studies measured at 12 months | 25 | 25 | 0 | ok |
| Studies measured at long term | 11 | 11 | 0 | ok |
| Sum of the diagonal | 1980.6 | 1980.6 | 0 | ok |
| Sum of all elements | 3882.95 | 3882.95 | 4.5e-13 | ok |
| Burchiel (1999): covariance, 3 and 6 months | 7.76 | 7.76 | 8.9e-16 | ok |
| Burchiel (1999): covariance, 3 and 12 months | 5.95077 | 5.95077 | 4.4e-15 | ok |
| Burchiel (1999): covariance, 6 and 12 months | 6.13482 | 6.13482 | 4.4e-15 | ok |

### HAR: autoregressive, one variance per occasion

| HAR: autoregressive, one variance per occasion | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Mean at 3 months: estimate | -25.9047 | -25.9047 | 7.0e-07 | ok |
| Mean at 3 months: standard error | 1.01182 | 1.01182 | 7.3e-07 | ok |
| Mean at 3 months: z value | -25.6022 | -25.6021 | 1.8e-05 | DIFFERENCE over 1e-6 |
| Mean at 3 months: CI lower | -27.8879 | -27.8879 | 2.1e-06 | DIFFERENCE over 1e-6 |
| Mean at 3 months: CI upper | -23.9216 | -23.9216 | 7.3e-07 | ok |
| Mean at 6 months: estimate | -27.4608 | -27.4608 | 4.0e-07 | ok |
| Mean at 6 months: standard error | 1.14055 | 1.14055 | 9.4e-07 | ok |
| Mean at 6 months: z value | -24.0768 | -24.0768 | 2.0e-05 | DIFFERENCE over 1e-6 |
| Mean at 6 months: CI lower | -29.6963 | -29.6963 | 2.2e-06 | DIFFERENCE over 1e-6 |
| Mean at 6 months: CI upper | -25.2254 | -25.2254 | 1.5e-06 | DIFFERENCE over 1e-6 |
| Mean at 12 months: estimate | -28.6559 | -28.6559 | 3.7e-07 | ok |
| Mean at 12 months: standard error | 1.03215 | 1.03215 | 3.1e-07 | ok |
| Mean at 12 months: z value | -27.7634 | -27.7634 | 8.6e-06 | DIFFERENCE over 1e-6 |
| Mean at 12 months: CI lower | -30.6789 | -30.6789 | 2.3e-07 | ok |
| Mean at 12 months: CI upper | -26.633 | -26.633 | 9.7e-07 | ok |
| Mean at long term: estimate | -26.4934 | -26.4934 | 2.0e-06 | DIFFERENCE over 1e-6 |
| Mean at long term: standard error | 1.38171 | 1.38172 | 1.6e-06 | DIFFERENCE over 1e-6 |
| Mean at long term: z value | -19.1743 | -19.1743 | 2.1e-05 | DIFFERENCE over 1e-6 |
| Mean at long term: CI lower | -29.2015 | -29.2015 | 5.1e-06 | DIFFERENCE over 1e-6 |
| Mean at long term: CI upper | -23.7853 | -23.7853 | 1.1e-06 | DIFFERENCE over 1e-6 |
| tau2, 3 months | 22.7258 | 22.7258 | 3.6e-05 | DIFFERENCE over 1e-6 |
| tau2, 6 months | 33.7295 | 33.7294 | 8.3e-05 | DIFFERENCE over 1e-6 |
| tau2, 12 months | 26.1426 | 26.1425 | 3.1e-05 | DIFFERENCE over 1e-6 |
| tau2, long term | 31.1803 | 31.1804 | 7.4e-05 | DIFFERENCE over 1e-6 |
| rho (autocorrelation of the true effects) | 0.883153 | 0.883153 | 2.7e-07 | ok |
| QE | 856.164 | 856.164 | 3.4e-13 | ok |
| QM | 873.157 | 873.157 | 3.6e-05 | DIFFERENCE over 1e-6 |
| Log-likelihood (REML) | -231.362 | -231.362 | 1.3e-10 | ok |
| AIC | 480.725 | 480.725 | 2.6e-10 | ok |
| BIC | 501.935 | 501.935 | 2.6e-10 | ok |

### AR: autoregressive, one common variance

| AR: autoregressive, one common variance | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Mean at 3 months: estimate | -25.9418 | -25.9418 | 2.7e-10 | ok |
| Mean at 3 months: standard error | 1.0836 | 1.0836 | 4.2e-10 | ok |
| Mean at 3 months: z value | -23.9404 | -23.9404 | 9.0e-09 | ok |
| Mean at 3 months: CI lower | -28.0656 | -28.0656 | 1.1e-09 | ok |
| Mean at 3 months: CI upper | -23.818 | -23.818 | 5.5e-10 | ok |
| Mean at 6 months: estimate | -27.3937 | -27.3937 | 3.2e-11 | ok |
| Mean at 6 months: standard error | 1.05193 | 1.05193 | 4.1e-10 | ok |
| Mean at 6 months: z value | -26.0414 | -26.0414 | 1.0e-08 | ok |
| Mean at 6 months: CI lower | -29.4554 | -29.4554 | 8.4e-10 | ok |
| Mean at 6 months: CI upper | -25.3319 | -25.3319 | 7.8e-10 | ok |
| Mean at 12 months: estimate | -28.7054 | -28.7054 | 9.4e-11 | ok |
| Mean at 12 months: standard error | 1.04979 | 1.04979 | 4.3e-10 | ok |
| Mean at 12 months: z value | -27.3438 | -27.3438 | 1.1e-08 | ok |
| Mean at 12 months: CI lower | -30.7629 | -30.7629 | 9.4e-10 | ok |
| Mean at 12 months: CI upper | -26.6478 | -26.6478 | 7.5e-10 | ok |
| Mean at long term: estimate | -26.397 | -26.397 | 1.8e-10 | ok |
| Mean at long term: standard error | 1.34208 | 1.34208 | 3.8e-10 | ok |
| Mean at long term: z value | -19.6687 | -19.6687 | 5.4e-09 | ok |
| Mean at long term: CI lower | -29.0274 | -29.0274 | 9.1e-10 | ok |
| Mean at long term: CI upper | -23.7666 | -23.7666 | 5.6e-10 | ok |
| tau2 (common to all occasions) | 26.6874 | 26.6874 | 3.5e-08 | ok |
| rho (autocorrelation of the true effects) | 0.865613 | 0.865613 | 1.6e-10 | ok |
| QE | 856.164 | 856.164 | 3.4e-13 | ok |
| QM | 848.063 | 848.063 | 7.9e-07 | ok |
| Log-likelihood (REML) | -232.27 | -232.27 | 4.3e-13 | ok |
| AIC | 476.54 | 476.54 | 1.1e-13 | ok |
| BIC | 490.681 | 490.681 | 4.5e-13 | ok |

### CAR: correlation decays with the months apart

| CAR: correlation decays with the months apart | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Mean at 3 months: estimate | -26.0293 | -26.0293 | 1.2e-11 | ok |
| Mean at 3 months: standard error | 1.06957 | 1.06957 | 8.6e-13 | ok |
| Mean at 3 months: z value | -24.3361 | -24.3361 | 8.6e-12 | ok |
| Mean at 3 months: CI lower | -28.1256 | -28.1256 | 1.3e-11 | ok |
| Mean at 3 months: CI upper | -23.9329 | -23.9329 | 9.8e-12 | ok |
| Mean at 6 months: estimate | -27.3838 | -27.3838 | 3.1e-13 | ok |
| Mean at 6 months: standard error | 1.05045 | 1.05045 | 7.3e-13 | ok |
| Mean at 6 months: z value | -26.0686 | -26.0686 | 1.8e-11 | ok |
| Mean at 6 months: CI lower | -29.4426 | -29.4426 | 1.8e-12 | ok |
| Mean at 6 months: CI upper | -25.3249 | -25.3249 | 1.2e-12 | ok |
| Mean at 12 months: estimate | -28.7339 | -28.7339 | 5.5e-12 | ok |
| Mean at 12 months: standard error | 1.06366 | 1.06366 | 8.6e-13 | ok |
| Mean at 12 months: z value | -27.0143 | -27.0143 | 1.7e-11 | ok |
| Mean at 12 months: CI lower | -30.8186 | -30.8186 | 7.1e-12 | ok |
| Mean at 12 months: CI upper | -26.6491 | -26.6491 | 3.9e-12 | ok |
| Mean at long term: estimate | -26.0515 | -26.0515 | 3.2e-11 | ok |
| Mean at long term: standard error | 1.53722 | 1.53722 | 9.6e-12 | ok |
| Mean at long term: z value | -16.9472 | -16.9472 | 1.3e-10 | ok |
| Mean at long term: CI lower | -29.0644 | -29.0644 | 1.3e-11 | ok |
| Mean at long term: CI upper | -23.0387 | -23.0387 | 5.1e-11 | ok |
| tau2 (common to all occasions) | 26.9825 | 26.9825 | 3.5e-10 | ok |
| rho (autocorrelation of the true effects) | 0.971571 | 0.971571 | 1.8e-12 | ok |
| QE | 856.164 | 856.164 | 3.4e-13 | ok |
| QM | 844.867 | 844.867 | 9.0e-09 | ok |
| Log-likelihood (REML) | -233.294 | -233.294 | 4.8e-13 | ok |
| AIC | 478.587 | 478.587 | 5.7e-14 | ok |
| BIC | 492.728 | 492.728 | 5.1e-13 | ok |

### Tests

| Tests | Python | R | Python minus R | Check |
|---|---|---|---|---|
| HAR against AR: likelihood ratio statistic (3 df) | 1.81563 | 1.81563 | 2.6e-10 | ok |
| HAR against AR: p value | 0.611539 | 0.611539 | 5.7e-11 | ok |
| AR: omnibus test that the four means are equal, QM (3 df) | 13.4842 | 13.4842 | 3.6e-09 | ok |
| AR: omnibus test, p value | 0.00369829 | 0.00369829 | 6.3e-12 | ok |
| AR: 6 months minus 3 months | -1.45191 | -1.45191 | 2.4e-10 | ok |
| AR: 6 months minus 3 months, p value | 0.0558787 | 0.0558787 | 5.8e-11 | ok |
| AR: 12 months minus 6 months | -1.31167 | -1.31167 | 6.2e-11 | ok |
| AR: 12 months minus 6 months, p value | 0.0819369 | 0.0819369 | 9.6e-12 | ok |
| AR: long term minus 12 months | 2.30837 | 2.30837 | 8.4e-11 | ok |
| AR: long term minus 12 months, p value | 0.0181559 | 0.0181559 | 1.2e-11 | ok |
| AR: long term minus 3 months | -0.455212 | -0.455212 | 9.4e-11 | ok |
| AR: long term minus 3 months, standard error | 1.30633 | 1.30633 | 1.6e-10 | ok |
| AR: long term minus 3 months, p value | 0.727489 | 0.727489 | 8.5e-11 | ok |

### Predicted mean per occasion (AR model)

| Predicted mean per occasion (AR model) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| 3 months: prediction | -25.9418 | -25.9418 | 2.7e-10 | ok |
| 3 months: CI lower | -28.0656 | -28.0656 | 1.1e-09 | ok |
| 3 months: CI upper | -23.818 | -23.818 | 5.5e-10 | ok |
| 3 months: prediction interval lower | -36.2873 | -36.2873 | 7.0e-09 | ok |
| 3 months: prediction interval upper | -15.5963 | -15.5963 | 6.5e-09 | ok |
| 6 months: prediction | -27.3937 | -27.3937 | 3.2e-11 | ok |
| 6 months: CI lower | -29.4554 | -29.4554 | 8.4e-10 | ok |
| 6 months: CI upper | -25.3319 | -25.3319 | 7.8e-10 | ok |
| 6 months: prediction interval lower | -37.7266 | -37.7266 | 6.8e-09 | ok |
| 6 months: prediction interval upper | -17.0608 | -17.0608 | 6.7e-09 | ok |
| 12 months: prediction | -28.7054 | -28.7054 | 9.4e-11 | ok |
| 12 months: CI lower | -30.7629 | -30.7629 | 9.4e-10 | ok |
| 12 months: CI upper | -26.6478 | -26.6478 | 7.5e-10 | ok |
| 12 months: prediction interval lower | -39.0375 | -39.0375 | 6.8e-09 | ok |
| 12 months: prediction interval upper | -18.3733 | -18.3733 | 6.6e-09 | ok |
| long term: prediction | -26.397 | -26.397 | 1.8e-10 | ok |
| long term: CI lower | -29.0274 | -29.0274 | 9.1e-10 | ok |
| long term: CI upper | -23.7666 | -23.7666 | 5.6e-10 | ok |
| long term: prediction interval lower | -36.8582 | -36.8582 | 6.8e-09 | ok |
| long term: prediction interval upper | -15.9357 | -15.9357 | 6.5e-09 | ok |

## Figures drawn in R

The lesson shows the Python figure. The same figure drawn by R:

![Study trajectories over the four occasions with the pooled means, R](../../analyses/ishak2007_files/fig_ishak2007_R.png)

## Summary of the check

*About the counts.* The tables on this page list 128 values. The text below may count saved quantities that are not all listed in a table (it names 16, 128), so its numbers can differ from the 128 listed here.

The tables above set the R value beside the Python value for 128 quantities. The largest absolute difference from R in any of them is 8.3e-05;
16 quantities differ by more than 1e-6. The tolerance used for the check column is 1e-6. Every value was written by the scripts in this folder to
`results_R.json` and `results_Python.json`.

All 16 flagged rows belong to the HAR model. The differences show up in the sixth significant digit at most. The between-study variances of the HAR model are numbers between 22 and 34, and they differ from R by at most 8.3e-05 in absolute terms,
which is 2.5e-06 in relative terms. The differences in the z values, the interval limits and QM of that model follow from these. In the data table, the AR table, the CAR table and the prediction table the largest difference is 7.9e-07.

The cause is the stopping point of the optimiser, not the model. The HAR likelihood is flat near its maximum (five variance parameters, and only 11 studies with a long-term value), and R's default optimiser stops a little
earlier than Python's optimiser (and than R's other optimisers). This was measured by refitting the HAR model in R with other optimisers (script `check_har_optimum.R`, results in `check_har_optimum.json`):

| HAR fit | tau2, 3 months | tau2, 6 months | tau2, 12 months | tau2, long term | rho | Restricted log-likelihood |
|---|---|---|---|---|---|---|
| R, default optimiser (nlminb) | 22.72579 | 33.72937 | 26.14254 | 31.18040 | 0.8831529 | -231.36235921116 |
| R, nlminb with rel.tol = 1e-12 | did not converge | | | | | |
| R, optimizer = "BFGS" | 22.72575 | 33.72945 | 26.14257 | 31.18032 | 0.8831531 | -231.36235921103 |
| R, optimizer = "Nelder-Mead" | 22.72576 | 33.72946 | 26.14257 | 31.18033 | 0.8831532 | -231.36235921103 |
| Python, default | 22.72575 | 33.72945 | 26.14257 | 31.18033 | 0.8831531 | -231.36235921103 |

The restricted log-likelihood reached by Python is higher than the one reached by R's default by about 1.3e-10, and it equals the value R itself reaches with `optimizer = "BFGS"` or `"Nelder-Mead"`.
So the Python value sits a hair closer to the maximum. Asking R's default optimiser for a tighter tolerance (`rel.tol = 1e-12`) ends with a convergence error. None of this matters for interpretation: every version of the fit gives the same estimates to five significant digits.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
