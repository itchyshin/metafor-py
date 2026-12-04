# Repeated measurements over time: autoregressive structures

## Description

Studies that follow the same patients often report the outcome at several occasions. The estimates of one study are then dependent in two ways.
Their sampling errors are correlated, because the same patients are measured each time, and their true effects are correlated, because a study with a
large effect at one occasion tends to have a large effect at the next. A natural model for both is autoregressive: the correlation is strongest
between neighbouring occasions and fades as the occasions lie further apart.

The example is deep-brain stimulation for Parkinson's disease. Ishak, Platt, Joseph, Hanley and Caro (2007) collected 46 studies that measured motor
function with the UPDRS scale before implantation of the stimulator and at up to four occasions afterwards (3 months, 6 months, 12 months and a
long-term follow-up). The effect size is the mean difference from baseline, so negative values mean better motor function. This page is an independent worked example written for this project.

The data are the `dat.ishak2007` data set of the metadat package (the companion data packages for Python and Julia carry the same data). It is in wide format,
one row per study, with `y1i` to `y4i` and `v1i` to `v4i` for the four occasions and missing values where a study did not measure. The first rows:

| study | y1i | v1i | y2i | v2i | y3i | v3i | y4i | v4i |
|---|---|---|---|---|---|---|---|---|
| Alegret (2001) | -33.4 | 14.3 | | | | | | |
| Barichella (2003) | -20.0 | 7.3 | | | -30.0 | 5.7 | | |
| Berney (2002) | -21.1 | 7.3 | | | | | | |
| Burchiel (1999) | -20.0 | 8.0 | -20.0 | 8.0 | -18.0 | 5.0 | | |

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

1. Reshape the data to long format, one row per study and occasion, and drop the occasions that were not measured (82 rows remain).
2. Build the sampling covariance matrix with `vcalc`: `time1` gives the occasion and `phi = 0.97` the autocorrelation of the sampling errors between neighbouring occasions, so two occasions that are d steps apart correlate 0.97 to the power d.
3. Fit three models with `rma.mv`, each with one mean per occasion and random effects `~ time | study`:
   `HAR` (autoregressive with a separate between-study variance per occasion), `AR` (one common variance) and `CAR` (continuous-time autoregressive, where the correlation depends on the months between occasions).
4. Compare HAR with AR by a likelihood ratio test (`anova` with two models).
5. Test contrasts of the occasion means with `anova` and a contrast matrix.
6. Get the mean per occasion with confidence and prediction intervals from `predict`.

### R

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

### Python

```python
# Repeated measurements over time: deep-brain stimulation and motor scores in Parkinson's disease
import numpy as np
import pandas as pd
import metadat
import metafor as mf

wide = metadat.load("dat.ishak2007", as_frame=True)   # one row per study; y1i..y4i and v1i..v4i are the four occasions
wide["id"] = np.arange(1, len(wide) + 1)

# Long format: one row per study and occasion, occasions that were not measured are dropped
long = (pd.concat([wide[["id", "study"]].assign(time=t, yi=wide[f"y{t}i"], vi=wide[f"v{t}i"]) for t in range(1, 5)])
          .dropna(subset=["yi"])
          .sort_values(["id", "time"])
          .reset_index(drop=True))
long["occasion"] = "t" + long["time"].astype(str)      # t1 = 3 months, t2 = 6 months, t3 = 12 months, t4 = long term
long["months"] = long["time"].map({1: 3, 2: 6, 3: 12, 4: 24})   # 24 is a stand-in: the data only say "long term"

# Sampling covariance matrix: same patients at every occasion, autocorrelation 0.97 between neighbouring occasions
V = mf.vcalc(long["vi"], long["study"], time1=long["time"], phi=0.97)

# One mean per occasion; true effects follow a first-order autoregressive structure within a study
fit = dict(mods="~ 0 + occasion", data=long)
res_har = mf.rma_mv(long["yi"], V, random="~ time | study", struct="HAR", **fit)     # one variance per occasion
res_ar = mf.rma_mv(long["yi"], V, random="~ time | study", struct="AR", **fit)       # one common variance
res_car = mf.rma_mv(long["yi"], V, random="~ months | study", struct="CAR", **fit)   # correlation decays with the months apart

# Does the model need a separate variance per occasion?
lrt = mf.anova(res_har, res_ar)

# Do the four occasion means differ, and is the long-term effect different from the effect at 3 months?
omni = mf.anova(res_ar, X=np.array([[-1, 1, 0, 0], [0, -1, 1, 0], [0, 0, -1, 1]]))
late = mf.anova(res_ar, X=[-1, 0, 0, 1])

# Mean at each occasion with confidence and prediction intervals
pr = mf.predict(res_ar, newmods=np.eye(4), tau2_levels=[1, 2, 3, 4])
```

### Julia

```julia
# Repeated measurements over time: deep-brain stimulation and motor scores in Parkinson's disease
using Metafor, Metadat, DataFrames, LinearAlgebra

wide = DataFrame(Metadat.dat_ishak2007())    # one row per study; y1i..y4i and v1i..v4i are the four occasions
wide.id = 1:size(wide, 1)

# Long format: one row per study and occasion, occasions that were not measured are dropped
long = reduce(vcat, [DataFrame(id = wide.id, study = wide.study, time = t, yi = wide[!, "y$(t)i"], vi = wide[!, "v$(t)i"]) for t in 1:4])
long = sort(dropmissing(long, :yi), [:id, :time])
long.occasion = "t" .* string.(long.time)    # t1 = 3 months, t2 = 6 months, t3 = 12 months, t4 = long term
long.months = [3, 6, 12, 24][long.time]      # 24 is a stand-in: the data only say "long term"

# Sampling covariance matrix: same patients at every occasion, autocorrelation 0.97 between neighbouring occasions
V = vcalc(long.vi; cluster = long.study, time1 = long.time, phi = 0.97)

# One mean per occasion; true effects follow a first-order autoregressive structure within a study
fit = (mods = "~ 0 + occasion", data = long)
res_har = rma_mv(long.yi, V; random = "~ time | study", struct_ = "HAR", fit...)     # one variance per occasion
res_ar = rma_mv(long.yi, V; random = "~ time | study", struct_ = "AR", fit...)       # one common variance
res_car = rma_mv(long.yi, V; random = "~ months | study", struct_ = "CAR", fit...)   # correlation decays with the months apart

# Does the model need a separate variance per occasion?
lrt = anova(res_har, res_ar)

# Do the four occasion means differ, and is the long-term effect different from the effect at 3 months?
omni = anova(res_ar; X = [-1 1 0 0; 0 -1 1 0; 0 0 -1 1])
late = anova(res_ar; X = [-1 0 0 1])

# Mean at each occasion with confidence and prediction intervals
pr = predict(res_ar; newmods = Matrix(1.0I, 4, 4), tau2_levels = 1:4)
```

Each language reshapes in its own way: R stacks four data frames with `rbind`, Python concatenates four pandas frames built with `assign` and then chains `dropna`, `sort_values` and `reset_index`,
and Julia stacks four `DataFrame`s with `reduce(vcat, ...)` followed by `dropmissing` and `sort`. Common keyword arguments are kept in a dict in Python (`**fit`) and in a named tuple in Julia (`fit...`).
For the CAR structure the long-term follow-up was placed at 24 months. That number is a stand-in chosen for this page, because the data set only says "long term"; the AR and HAR models do not use it.
The scripts that produced the saved results (`ishak2007.R`, `ishak2007.py`, `ishak2007.jl`) run these snippets and additionally write the numbers to `results_*.json`.

## Results

The summary shows R 5.3-4 values. The tables after it set R, Python and Julia side by side.

| Quantity | R metafor 5.3-4 |
|---|---|
| Mean difference at 3, 6, 12 months and long term (AR model) | -25.94, -27.39, -28.71, -26.40 |
| Between-study variance and autocorrelation (AR model) | 26.69 and 0.866 |
| Between-study variances per occasion (HAR model) | 22.73, 33.73, 26.14, 31.18 |
| HAR against AR | likelihood ratio statistic 1.816 on 3 df, p = 0.612 |
| AIC of HAR, AR, CAR | 480.72, 476.54, 478.59 |
| Test that the four means are equal (AR model) | QM = 13.48 on 3 df, p = 0.0037 |
| Long term minus 3 months (AR model) | -0.46, p = 0.73 |

### Data and sampling covariance matrix V (82 x 82)

| Data and sampling covariance matrix V (82 x 82) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Rows in long format | 82 | 82 | 82 | 0 | ok |
| Studies | 46 | 46 | 46 | 0 | ok |
| Studies measured at 3 months | 24 | 24 | 24 | 0 | ok |
| Studies measured at 6 months | 22 | 22 | 22 | 0 | ok |
| Studies measured at 12 months | 25 | 25 | 25 | 0 | ok |
| Studies measured at long term | 11 | 11 | 11 | 0 | ok |
| Sum of the diagonal | 1980.6 | 1980.6 | 1980.6 | 2.3e-13 | ok |
| Sum of all elements | 3882.95 | 3882.95 | 3882.95 | 4.5e-13 | ok |
| Burchiel (1999): covariance, 3 and 6 months | 7.76 | 7.76 | 7.76 | 8.9e-16 | ok |
| Burchiel (1999): covariance, 3 and 12 months | 5.95077 | 5.95077 | 5.95077 | 4.4e-15 | ok |
| Burchiel (1999): covariance, 6 and 12 months | 6.13482 | 6.13482 | 6.13482 | 4.4e-15 | ok |

### HAR: autoregressive, one variance per occasion

| HAR: autoregressive, one variance per occasion | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Mean at 3 months: estimate | -25.9047 | -25.9047 | -25.9047 | 7.2e-07 | ok |
| Mean at 3 months: standard error | 1.01182 | 1.01182 | 1.01182 | 7.3e-07 | ok |
| Mean at 3 months: z value | -25.6021 | -25.6022 | -25.6022 | 1.8e-05 | DIFFERENCE over 1e-6 |
| Mean at 3 months: CI lower | -27.8879 | -27.8879 | -27.8879 | 2.1e-06 | DIFFERENCE over 1e-6 |
| Mean at 3 months: CI upper | -23.9216 | -23.9216 | -23.9216 | 7.3e-07 | ok |
| Mean at 6 months: estimate | -27.4608 | -27.4608 | -27.4608 | 4.2e-07 | ok |
| Mean at 6 months: standard error | 1.14055 | 1.14055 | 1.14055 | 9.6e-07 | ok |
| Mean at 6 months: z value | -24.0768 | -24.0768 | -24.0768 | 2.0e-05 | DIFFERENCE over 1e-6 |
| Mean at 6 months: CI lower | -29.6963 | -29.6963 | -29.6963 | 2.3e-06 | DIFFERENCE over 1e-6 |
| Mean at 6 months: CI upper | -25.2254 | -25.2254 | -25.2254 | 1.5e-06 | DIFFERENCE over 1e-6 |
| Mean at 12 months: estimate | -28.6559 | -28.6559 | -28.6559 | 4.0e-07 | ok |
| Mean at 12 months: standard error | 1.03215 | 1.03215 | 1.03215 | 3.1e-07 | ok |
| Mean at 12 months: z value | -27.7634 | -27.7634 | -27.7634 | 8.6e-06 | DIFFERENCE over 1e-6 |
| Mean at 12 months: CI lower | -30.6789 | -30.6789 | -30.6789 | 2.3e-07 | ok |
| Mean at 12 months: CI upper | -26.633 | -26.633 | -26.633 | 9.7e-07 | ok |
| Mean at long term: estimate | -26.4934 | -26.4934 | -26.4934 | 2.0e-06 | DIFFERENCE over 1e-6 |
| Mean at long term: standard error | 1.38172 | 1.38171 | 1.38171 | 1.6e-06 | DIFFERENCE over 1e-6 |
| Mean at long term: z value | -19.1743 | -19.1743 | -19.1743 | 2.1e-05 | DIFFERENCE over 1e-6 |
| Mean at long term: CI lower | -29.2015 | -29.2015 | -29.2015 | 5.1e-06 | DIFFERENCE over 1e-6 |
| Mean at long term: CI upper | -23.7853 | -23.7853 | -23.7853 | 1.1e-06 | DIFFERENCE over 1e-6 |
| tau2, 3 months | 22.7258 | 22.7258 | 22.7258 | 3.6e-05 | DIFFERENCE over 1e-6 |
| tau2, 6 months | 33.7294 | 33.7295 | 33.7295 | 8.3e-05 | DIFFERENCE over 1e-6 |
| tau2, 12 months | 26.1425 | 26.1426 | 26.1426 | 3.1e-05 | DIFFERENCE over 1e-6 |
| tau2, long term | 31.1804 | 31.1803 | 31.1803 | 7.4e-05 | DIFFERENCE over 1e-6 |
| rho (autocorrelation of the true effects) | 0.883153 | 0.883153 | 0.883153 | 2.7e-07 | ok |
| QE | 856.164 | 856.164 | 856.164 | 3.4e-13 | ok |
| QM | 873.157 | 873.157 | 873.157 | 3.6e-05 | DIFFERENCE over 1e-6 |
| Log-likelihood (REML) | -231.362 | -231.362 | -231.362 | 1.3e-10 | ok |
| AIC | 480.725 | 480.725 | 480.725 | 2.6e-10 | ok |
| BIC | 501.935 | 501.935 | 501.935 | 2.6e-10 | ok |

### AR: autoregressive, one common variance

| AR: autoregressive, one common variance | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Mean at 3 months: estimate | -25.9418 | -25.9418 | -25.9418 | 4.2e-10 | ok |
| Mean at 3 months: standard error | 1.0836 | 1.0836 | 1.0836 | 6.5e-10 | ok |
| Mean at 3 months: z value | -23.9404 | -23.9404 | -23.9404 | 1.4e-08 | ok |
| Mean at 3 months: CI lower | -28.0656 | -28.0656 | -28.0656 | 1.7e-09 | ok |
| Mean at 3 months: CI upper | -23.818 | -23.818 | -23.818 | 8.5e-10 | ok |
| Mean at 6 months: estimate | -27.3937 | -27.3937 | -27.3937 | 5.0e-11 | ok |
| Mean at 6 months: standard error | 1.05193 | 1.05193 | 1.05193 | 6.4e-10 | ok |
| Mean at 6 months: z value | -26.0414 | -26.0414 | -26.0414 | 1.6e-08 | ok |
| Mean at 6 months: CI lower | -29.4554 | -29.4554 | -29.4554 | 1.3e-09 | ok |
| Mean at 6 months: CI upper | -25.3319 | -25.3319 | -25.3319 | 1.2e-09 | ok |
| Mean at 12 months: estimate | -28.7054 | -28.7054 | -28.7054 | 1.4e-10 | ok |
| Mean at 12 months: standard error | 1.04979 | 1.04979 | 1.04979 | 6.7e-10 | ok |
| Mean at 12 months: z value | -27.3438 | -27.3438 | -27.3438 | 1.7e-08 | ok |
| Mean at 12 months: CI lower | -30.7629 | -30.7629 | -30.7629 | 1.5e-09 | ok |
| Mean at 12 months: CI upper | -26.6478 | -26.6478 | -26.6478 | 1.2e-09 | ok |
| Mean at long term: estimate | -26.397 | -26.397 | -26.397 | 2.7e-10 | ok |
| Mean at long term: standard error | 1.34208 | 1.34208 | 1.34208 | 5.8e-10 | ok |
| Mean at long term: z value | -19.6687 | -19.6687 | -19.6687 | 8.4e-09 | ok |
| Mean at long term: CI lower | -29.0274 | -29.0274 | -29.0274 | 1.4e-09 | ok |
| Mean at long term: CI upper | -23.7666 | -23.7666 | -23.7666 | 8.7e-10 | ok |
| tau2 (common to all occasions) | 26.6874 | 26.6874 | 26.6874 | 5.5e-08 | ok |
| rho (autocorrelation of the true effects) | 0.865613 | 0.865613 | 0.865613 | 2.5e-10 | ok |
| QE | 856.164 | 856.164 | 856.164 | 3.4e-13 | ok |
| QM | 848.063 | 848.063 | 848.063 | 1.2e-06 | DIFFERENCE over 1e-6 |
| Log-likelihood (REML) | -232.27 | -232.27 | -232.27 | 4.3e-13 | ok |
| AIC | 476.54 | 476.54 | 476.54 | 1.7e-13 | ok |
| BIC | 490.681 | 490.681 | 490.681 | 4.5e-13 | ok |

### CAR: correlation decays with the months apart

| CAR: correlation decays with the months apart | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Mean at 3 months: estimate | -26.0293 | -26.0293 | -26.0293 | 4.5e-11 | ok |
| Mean at 3 months: standard error | 1.06957 | 1.06957 | 1.06957 | 8.6e-11 | ok |
| Mean at 3 months: z value | -24.3361 | -24.3361 | -24.3361 | 1.9e-09 | ok |
| Mean at 3 months: CI lower | -28.1256 | -28.1256 | -28.1256 | 2.1e-10 | ok |
| Mean at 3 months: CI upper | -23.9329 | -23.9329 | -23.9329 | 1.2e-10 | ok |
| Mean at 6 months: estimate | -27.3838 | -27.3838 | -27.3838 | 1.1e-11 | ok |
| Mean at 6 months: standard error | 1.05045 | 1.05045 | 1.05045 | 8.6e-11 | ok |
| Mean at 6 months: z value | -26.0686 | -26.0686 | -26.0686 | 2.1e-09 | ok |
| Mean at 6 months: CI lower | -29.4426 | -29.4426 | -29.4426 | 1.8e-10 | ok |
| Mean at 6 months: CI upper | -25.3249 | -25.3249 | -25.3249 | 1.6e-10 | ok |
| Mean at 12 months: estimate | -28.7339 | -28.7339 | -28.7339 | 1.7e-11 | ok |
| Mean at 12 months: standard error | 1.06366 | 1.06366 | 1.06366 | 8.9e-11 | ok |
| Mean at 12 months: z value | -27.0143 | -27.0143 | -27.0143 | 2.2e-09 | ok |
| Mean at 12 months: CI lower | -30.8186 | -30.8186 | -30.8186 | 1.9e-10 | ok |
| Mean at 12 months: CI upper | -26.6491 | -26.6491 | -26.6491 | 1.6e-10 | ok |
| Mean at long term: estimate | -26.0515 | -26.0515 | -26.0515 | 4.8e-11 | ok |
| Mean at long term: standard error | 1.53722 | 1.53722 | 1.53722 | 9.0e-11 | ok |
| Mean at long term: z value | -16.9472 | -16.9472 | -16.9472 | 9.6e-10 | ok |
| Mean at long term: CI lower | -29.0644 | -29.0644 | -29.0644 | 2.2e-10 | ok |
| Mean at long term: CI upper | -23.0387 | -23.0387 | -23.0387 | 1.3e-10 | ok |
| tau2 (common to all occasions) | 26.9825 | 26.9825 | 26.9825 | 7.2e-09 | ok |
| rho (autocorrelation of the true effects) | 0.971571 | 0.971571 | 0.971571 | 6.9e-12 | ok |
| QE | 856.164 | 856.164 | 856.164 | 3.4e-13 | ok |
| QM | 844.867 | 844.867 | 844.867 | 1.6e-07 | ok |
| Log-likelihood (REML) | -233.294 | -233.294 | -233.294 | 5.1e-13 | ok |
| AIC | 478.587 | 478.587 | 478.587 | 5.7e-14 | ok |
| BIC | 492.728 | 492.728 | 492.728 | 5.7e-13 | ok |

### Tests

| Tests | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| HAR against AR: likelihood ratio statistic (3 df) | 1.81563 | 1.81563 | 1.81563 | 2.6e-10 | ok |
| HAR against AR: p value | 0.611539 | 0.611539 | 0.611539 | 5.7e-11 | ok |
| AR: omnibus test that the four means are equal, QM (3 df) | 13.4842 | 13.4842 | 13.4842 | 5.7e-09 | ok |
| AR: omnibus test, p value | 0.00369829 | 0.00369829 | 0.00369829 | 9.9e-12 | ok |
| AR: 6 months minus 3 months | -1.45191 | -1.45191 | -1.45191 | 3.7e-10 | ok |
| AR: 6 months minus 3 months, p value | 0.0558787 | 0.0558787 | 0.0558787 | 9.1e-11 | ok |
| AR: 12 months minus 6 months | -1.31167 | -1.31167 | -1.31167 | 9.4e-11 | ok |
| AR: 12 months minus 6 months, p value | 0.0819369 | 0.0819369 | 0.0819369 | 1.6e-11 | ok |
| AR: long term minus 12 months | 2.30837 | 2.30837 | 2.30837 | 1.3e-10 | ok |
| AR: long term minus 12 months, p value | 0.0181559 | 0.0181559 | 0.0181559 | 1.9e-11 | ok |
| AR: long term minus 3 months | -0.455212 | -0.455212 | -0.455212 | 1.5e-10 | ok |
| AR: long term minus 3 months, standard error | 1.30633 | 1.30633 | 1.30633 | 2.5e-10 | ok |
| AR: long term minus 3 months, p value | 0.727489 | 0.727489 | 0.727489 | 1.3e-10 | ok |

### Predicted mean per occasion (AR model)

| Predicted mean per occasion (AR model) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| 3 months: prediction | -25.9418 | -25.9418 | -25.9418 | 4.2e-10 | ok |
| 3 months: CI lower | -28.0656 | -28.0656 | -28.0656 | 1.7e-09 | ok |
| 3 months: CI upper | -23.818 | -23.818 | -23.818 | 8.5e-10 | ok |
| 3 months: prediction interval lower | -36.2873 | -36.2873 | -36.2873 | 1.1e-08 | ok |
| 3 months: prediction interval upper | -15.5963 | -15.5963 | -15.5963 | 1.0e-08 | ok |
| 6 months: prediction | -27.3937 | -27.3937 | -27.3937 | 5.0e-11 | ok |
| 6 months: CI lower | -29.4554 | -29.4554 | -29.4554 | 1.3e-09 | ok |
| 6 months: CI upper | -25.3319 | -25.3319 | -25.3319 | 1.2e-09 | ok |
| 6 months: prediction interval lower | -37.7266 | -37.7266 | -37.7266 | 1.0e-08 | ok |
| 6 months: prediction interval upper | -17.0608 | -17.0608 | -17.0608 | 1.0e-08 | ok |
| 12 months: prediction | -28.7054 | -28.7054 | -28.7054 | 1.4e-10 | ok |
| 12 months: CI lower | -30.7629 | -30.7629 | -30.7629 | 1.5e-09 | ok |
| 12 months: CI upper | -26.6478 | -26.6478 | -26.6478 | 1.2e-09 | ok |
| 12 months: prediction interval lower | -39.0375 | -39.0375 | -39.0375 | 1.1e-08 | ok |
| 12 months: prediction interval upper | -18.3733 | -18.3733 | -18.3733 | 1.0e-08 | ok |
| long term: prediction | -26.397 | -26.397 | -26.397 | 2.7e-10 | ok |
| long term: CI lower | -29.0274 | -29.0274 | -29.0274 | 1.4e-09 | ok |
| long term: CI upper | -23.7666 | -23.7666 | -23.7666 | 8.7e-10 | ok |
| long term: prediction interval lower | -36.8582 | -36.8582 | -36.8582 | 1.1e-08 | ok |
| long term: prediction interval upper | -15.9357 | -15.9357 | -15.9357 | 1.0e-08 | ok |

### Figure

Each panel is drawn with the plotting tools of its own language (base graphics in R, matplotlib in Python, CairoMakie in Julia). Grey lines join the estimates of one study,
larger points are more precise estimates, the red diamonds and bars are the pooled means of the AR model with their 95% confidence intervals, and the shaded band is the 95% prediction interval.

**R**

![Study trajectories over the four occasions with the pooled means, R](fig_ishak2007_R.png)

**Python**

![Study trajectories over the four occasions with the pooled means, Python](fig_ishak2007_Python.png)

**Julia**

![Study trajectories over the four occasions with the pooled means, Julia](fig_ishak2007_Julia.png)

## Compared with R

The tables above set the R value beside the Python and Julia value for 128 quantities. The largest absolute difference from R in any of them is 8.3e-05;
17 quantities differ by more than 1e-6. The tolerance used for the check column is 1e-6. Every value was written by the scripts in this folder to
`results_R.json`, `results_Python.json` and `results_Julia.json`.

16 of the 17 flagged rows belong to the HAR model; the remaining one is the QM statistic of the AR model, which differs by 1.2e-06 on a value of 848. The differences show up in the sixth significant digit at most. The between-study variances of the HAR model are numbers between 22 and 34, and they differ from R by at most 8.3e-05 in absolute terms,
which is 2.5e-06 in relative terms; Python and Julia differ from each other by at most 1.5e-06. The differences in the z values, the interval limits and QM of that model follow from these. In the data table, the AR table, the CAR table and the prediction table the largest difference is 1.2e-06.

The cause is the stopping point of the optimiser, not the model. The HAR likelihood is flat near its maximum (five variance parameters, and only 11 studies with a long-term value), and R's default optimiser stops a little
earlier than the other two. This was measured by refitting the HAR model in R with other optimisers (script `check_har_optimum.R`, results in `check_har_optimum.json`):

| HAR fit | tau2, 3 months | tau2, 6 months | tau2, 12 months | tau2, long term | rho | Restricted log-likelihood |
|---|---|---|---|---|---|---|
| R, default optimiser (nlminb) | 22.72579 | 33.72937 | 26.14254 | 31.18040 | 0.8831529 | -231.36235921116 |
| R, nlminb with rel.tol = 1e-12 | did not converge | | | | | |
| R, optimizer = "BFGS" | 22.72575 | 33.72945 | 26.14257 | 31.18032 | 0.8831531 | -231.36235921103 |
| R, optimizer = "Nelder-Mead" | 22.72576 | 33.72946 | 26.14257 | 31.18033 | 0.8831532 | -231.36235921103 |
| Python, default | 22.72575 | 33.72945 | 26.14257 | 31.18033 | 0.8831531 | -231.36235921103 |
| Julia, default | 22.72575 | 33.72945 | 26.14257 | 31.18033 | 0.8831531 | -231.36235921103 |

The restricted log-likelihood reached by Python and Julia is higher than the one reached by R's default by about 1.3e-10, and it equals the value R itself reaches with `optimizer = "BFGS"` or `"Nelder-Mead"`.
So the Python and Julia values sit a hair closer to the maximum. Asking R's default optimiser for a tighter tolerance (`rel.tol = 1e-12`) ends with a convergence error. None of this matters for interpretation: every version of the fit gives the same estimates to five significant digits.

## How to read it

- **A large and lasting improvement.** The motor score is about 26 points lower than at baseline three months after implantation, and 29 points lower after a year. The long-term mean (-26.4) is close to the 3-month mean (difference -0.46, p = 0.73), so there is no sign that the benefit is lost.
- **The means are not all equal.** The omnibus test of the three successive differences gives p = 0.0037. The pattern is a small further improvement up to 12 months and a partial return afterwards (long term minus 12 months: 2.31, p = 0.018). Only 11 studies have a long-term value, and these are before and after comparisons without a control group, so read the time course with care.
- **Strong autocorrelation of the true effects.** The estimated rho of 0.87 says that a study with a larger than average effect at one occasion keeps it at the next. This is what lets a study with one occasion contribute to the means of the others.
- **One variance is enough.** The HAR model estimates four variances (22.7, 33.7, 26.1, 31.2), but the likelihood ratio test against the AR model gives p = 0.61 and the AIC is lower for AR (476.5 against 480.7). The simpler model is preferred, and the means hardly differ between the two.
- **AR or CAR.** AR treats the four occasions as equally spaced steps. CAR uses the months between them, so its rho (0.972) is a correlation per month, and occasions 12 months apart correlate 0.972 to the power 12 = 0.71. Its AIC (478.6) is a little higher than that of AR, and it rests on our stand-in of 24 months for "long term". Prefer CAR when the actual times are known and unequally spaced.
- **Heterogeneity remains large.** The prediction interval at 12 months runs from -39.0 to -18.4: studies differ a lot in the size of the improvement, although every interval stays well below zero.
- **The value 0.97 is an assumption.** The sampling autocorrelation `phi` is not reported by the studies. Refit with other values (for example 0.9 and 0.8) before relying on the standard errors.
- **Not yet available.** Nothing needed for this page was missing. The structures `AR`, `HAR` and `CAR`, `vcalc` with `time1` and `phi`, the likelihood ratio test, contrasts and `predict` with `tau2.levels` (`tau2_levels` in Python and Julia) were each run in R, Python and Julia.

Inspired by the worked analyses on the metafor project site (https://www.metafor-project.org/doku.php/analyses) and by the example that accompanies this data set in the metadat package; see the originals for the R version. The code, text and figures on this page were written for this project.
