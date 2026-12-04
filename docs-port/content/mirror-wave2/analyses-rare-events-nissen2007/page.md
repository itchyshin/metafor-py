# Rare events: Mantel-Haenszel, Peto and exact models compared

## Description

When the outcome is rare, many trials in a meta-analysis have no event in one arm, and some have none in either arm. The
usual two-step analysis, which computes a log odds ratio and a variance per trial and then takes a weighted average, cannot
handle such trials as they are: the log odds ratio of a table with a zero cell is infinite. The standard repair is a
continuity correction, a small number added to the cells. The correction is arbitrary, and with sparse data the result depends on it.

Other methods avoid the per-trial log odds ratio altogether:

| Method | Function | Idea |
|---|---|---|
| Mantel-Haenszel | `rma.mh` | A ratio of sums over trials; a zero cell in one trial does no harm |
| Peto | `rma.peto` | Sum of observed minus expected events in the treated arm, divided by the sum of their variances |
| Unconditional logistic models | `rma.glmm`, `model = "UM.FS"` or `"UM.RS"` | Binomial likelihood for each arm; trial intercepts fixed (`FS`) or random (`RS`) |
| Conditional logistic models | `rma.glmm`, `model = "CM.EL"` or `"CM.AL"` | Likelihood of the treated-arm count given the trial total: exact (noncentral hypergeometric, `EL`) or a binomial approximation (`AL`) |

This page applies all of them to one well-known data set, `dat.nissen2007` in the metadat packages (the R package,
`metadat` for Python and `Metadat.jl` for Julia): the 42 trials of rosiglitazone analysed by Nissen and Wolski (2007, New
England Journal of Medicine, 356, 2457 to 2471). The outcomes are myocardial infarction and death from cardiovascular
causes. There are 86 infarctions among 15556 patients on rosiglitazone and 72 among 12277 patients in the comparator arms. Of the 42 trials, 4 have no
infarction at all and 26 have none in one arm, so only 12 trials have a log odds ratio that exists without a correction.

Versions: R metafor 5.3-4, metafor for Python, Metafor for Julia. In R, `rma.glmm` uses the lme4 package for the
unconditional models; the Python and Julia packages have their own fitting engine.

## Steps

1. Load the data and build the 2x2 counts for myocardial infarction. Count the trials with zero cells.
2. Compute log odds ratios with `escalc` under four treatments of the zero cells (`add`, `to`, `drop00`) and pool each set with an inverse-variance model.
3. Fit the Mantel-Haenszel and Peto models from the counts. Fit the Mantel-Haenszel risk difference as well.
4. Fit four exact likelihood models with `rma.glmm`.
5. Repeat four of the methods for cardiovascular death.
6. Compare the numbers across the three languages.

### R

```r
# Rare events: inverse-variance pooling with corrections, Mantel-Haenszel, Peto and exact models
library(metafor)

dat <- dat.nissen2007   # 42 trials of rosiglitazone against a comparator
mi <- data.frame(ai = dat$treat.infarction, n1i = dat$treat.total,   # myocardial infarctions and patients, rosiglitazone
                 ci = dat$cont.infarction,  n2i = dat$cont.total)    # the same in the comparator arm

# How sparse are the tables?
both_zero <- mi$ai == 0 & mi$ci == 0
one_zero  <- xor(mi$ai == 0, mi$ci == 0)
c(trials = nrow(mi), both_zero = sum(both_zero), one_zero = sum(one_zero), events = sum(mi$ai + mi$ci))

# 1. Inverse-variance pooling of log odds ratios: the answer depends on the continuity correction
es_none    <- escalc(measure = "OR", ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = mi, add = 0)          # no correction
es_default <- escalc(measure = "OR", ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = mi)                   # 1/2 where a cell is zero
es_drop00  <- escalc(measure = "OR", ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = mi, drop00 = TRUE)    # and no-event trials set aside
es_all     <- escalc(measure = "OR", ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = mi, to = "all")       # 1/2 in every trial
iv_none    <- rma(yi, vi, data = es_none,    method = "EE")
iv_default <- rma(yi, vi, data = es_default, method = "EE")
iv_drop00  <- rma(yi, vi, data = es_drop00,  method = "EE")
iv_all     <- rma(yi, vi, data = es_all,     method = "EE")
iv_re      <- rma(yi, vi, data = es_drop00,  method = "REML")   # random-effects version

# 2. Methods that work from the counts and need no correction for the pooled odds ratio
mh    <- rma.mh(ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = mi)                    # Mantel-Haenszel odds ratio
peto  <- rma.peto(ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = mi)                  # Peto's one-step odds ratio
mh_rd <- rma.mh(measure = "RD", ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = mi)    # risk difference: no-event trials count

# 3. Exact within-trial likelihoods
um_fs <- rma.glmm(measure = "OR", ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = mi, model = "UM.FS")   # fixed trial intercepts
um_rs <- rma.glmm(measure = "OR", ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = mi, model = "UM.RS")   # random trial intercepts
cm_al <- rma.glmm(measure = "OR", ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = mi, model = "CM.AL")   # conditional, approximate
cm_el <- rma.glmm(measure = "OR", ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = mi, model = "CM.EL",   # conditional, exact,
                  method = "EE", control = list(dnchgcalc = "dnoncenhypergeom"))                        # without heterogeneity

fits <- list(iv_none = iv_none, iv_default = iv_default, iv_drop00 = iv_drop00, iv_all = iv_all, iv_re = iv_re,
             mh = mh, peto = peto, um_fs = um_fs, um_rs = um_rs, cm_al = cm_al, cm_el = cm_el)
tab <- data.frame(k = sapply(fits, function(f) f$k), or = sapply(fits, function(f) exp(coef(f))),
                  lb = sapply(fits, function(f) exp(f$ci.lb)), ub = sapply(fits, function(f) exp(f$ci.ub)),
                  pval = sapply(fits, function(f) f$pval))
print(round(tab, 3))

# 4. The second outcome, death from cardiovascular causes, with four of the methods
cv <- data.frame(ai = dat$treat.death, n1i = dat$treat.total, ci = dat$cont.death, n2i = dat$cont.total)
cv_iv   <- rma(measure = "OR", ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = cv, method = "EE", drop00 = TRUE)
cv_mh   <- rma.mh(ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = cv)
cv_peto <- rma.peto(ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = cv)
cv_el   <- rma.glmm(measure = "OR", ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = cv, model = "CM.EL",
                    method = "EE", control = list(dnchgcalc = "dnoncenhypergeom"))
predict(cv_peto, transf = exp)
```

### Python

```python
# Rare events: inverse-variance pooling with corrections, Mantel-Haenszel, Peto and exact models
import numpy as np
import pandas as pd
import metadat
import metafor as mf

dat = pd.DataFrame(metadat.load("dat.nissen2007"))   # 42 trials of rosiglitazone against a comparator
mi = dat.rename(columns={"treat.infarction": "ai", "treat.total": "n1i",          # infarctions and patients, rosiglitazone
                         "cont.infarction": "ci", "cont.total": "n2i"})[["ai", "n1i", "ci", "n2i"]]
tabs = {name: mi[name] for name in mi.columns}   # the four count columns as keyword arguments

# How sparse are the tables?
both_zero = (mi["ai"] == 0) & (mi["ci"] == 0)
one_zero = (mi["ai"] == 0) ^ (mi["ci"] == 0)
print(dict(trials=len(mi), both_zero=int(both_zero.sum()), one_zero=int(one_zero.sum()), events=int((mi["ai"] + mi["ci"]).sum())))

# 1. Inverse-variance pooling of log odds ratios: the answer depends on the continuity correction
es_none    = mf.escalc("OR", add=0, **tabs)          # no correction
es_default = mf.escalc("OR", **tabs)                 # 1/2 where a cell is zero
es_drop00  = mf.escalc("OR", drop00=True, **tabs)    # and no-event trials set aside
es_all     = mf.escalc("OR", to="all", **tabs)       # 1/2 in every trial
iv_none    = mf.rma(es_none["yi"], es_none["vi"], method="EE")
iv_default = mf.rma(es_default["yi"], es_default["vi"], method="EE")
iv_drop00  = mf.rma(es_drop00["yi"], es_drop00["vi"], method="EE")
iv_all     = mf.rma(es_all["yi"], es_all["vi"], method="EE")
iv_re      = mf.rma(es_drop00["yi"], es_drop00["vi"], method="REML")   # random-effects version

# 2. Methods that work from the counts and need no correction for the pooled odds ratio
mh    = mf.rma_mh(**tabs)                  # Mantel-Haenszel odds ratio
peto  = mf.rma_peto(**tabs)                # Peto's one-step odds ratio
mh_rd = mf.rma_mh(measure="RD", **tabs)    # risk difference: no-event trials count

# 3. Exact within-trial likelihoods
um_fs = mf.rma_glmm(measure="OR", model="UM.FS", **tabs)                # fixed trial intercepts
um_rs = mf.rma_glmm(measure="OR", model="UM.RS", **tabs)                # random trial intercepts
cm_al = mf.rma_glmm(measure="OR", model="CM.AL", **tabs)                # conditional, approximate
cm_el = mf.rma_glmm(measure="OR", model="CM.EL", method="EE", **tabs)   # conditional, exact, without heterogeneity

fits = dict(iv_none=iv_none, iv_default=iv_default, iv_drop00=iv_drop00, iv_all=iv_all, iv_re=iv_re,
            mh=mh, peto=peto, um_fs=um_fs, um_rs=um_rs, cm_al=cm_al, cm_el=cm_el)
first = lambda v: float(np.ravel(v)[0])
tab = pd.DataFrame({name: dict(k=f.k, odds_ratio=np.exp(first(f.beta)), lb=np.exp(first(f.ci_lb)), ub=np.exp(first(f.ci_ub)),
                               pval=first(f.pval)) for name, f in fits.items()}).T
print(tab.astype({"k": int}).round(3))

# 4. The second outcome, death from cardiovascular causes, with four of the methods
cv = dict(ai=dat["treat.death"], n1i=dat["treat.total"], ci=dat["cont.death"], n2i=dat["cont.total"])
cv_iv   = mf.rma(measure="OR", method="EE", drop00=True, **cv)
cv_mh   = mf.rma_mh(**cv)
cv_peto = mf.rma_peto(**cv)
cv_el   = mf.rma_glmm(measure="OR", model="CM.EL", method="EE", **cv)
print(mf.predict(cv_peto, transf=np.exp))
```

### Julia

```julia
# Rare events: inverse-variance pooling with corrections, Mantel-Haenszel, Peto and exact models
using Metafor
using Metadat
using DataFrames

dat = DataFrame(Metadat.dat_nissen2007())   # 42 trials of rosiglitazone against a comparator
mi = select(dat, "treat.infarction" => :ai, "treat.total" => :n1i,   # infarctions and patients, rosiglitazone
                 "cont.infarction" => :ci, "cont.total" => :n2i)     # the same in the comparator arm
tabs = (ai = mi.ai, n1i = mi.n1i, ci = mi.ci, n2i = mi.n2i)          # the four count columns as keyword arguments

# How sparse are the tables?
both_zero = (mi.ai .== 0) .& (mi.ci .== 0)
one_zero = (mi.ai .== 0) .⊻ (mi.ci .== 0)
println((trials = size(mi, 1), both_zero = sum(both_zero), one_zero = sum(one_zero), events = Int(sum(mi.ai .+ mi.ci))))

# 1. Inverse-variance pooling of log odds ratios: the answer depends on the continuity correction
es_none    = escalc("OR"; add = 0, tabs...)           # no correction
es_default = escalc("OR"; tabs...)                    # 1/2 where a cell is zero
es_drop00  = escalc("OR"; drop00 = true, tabs...)     # and no-event trials set aside
es_all     = escalc("OR"; to = "all", tabs...)        # 1/2 in every trial
iv_none    = rma(es_none.yi, es_none.vi; method = "EE")
iv_default = rma(es_default.yi, es_default.vi; method = "EE")
iv_drop00  = rma(es_drop00.yi, es_drop00.vi; method = "EE")
iv_all     = rma(es_all.yi, es_all.vi; method = "EE")
iv_re      = rma(es_drop00.yi, es_drop00.vi; method = "REML")   # random-effects version

# 2. Methods that work from the counts and need no correction for the pooled odds ratio
mh    = rma_mh(; tabs...)                   # Mantel-Haenszel odds ratio
peto  = rma_peto(; tabs...)                 # Peto's one-step odds ratio
mh_rd = rma_mh(; measure = "RD", tabs...)   # risk difference: no-event trials count

# 3. Exact within-trial likelihoods
um_fs = rma_glmm(; measure = "OR", model = "UM.FS", tabs...)                  # fixed trial intercepts
um_rs = rma_glmm(; measure = "OR", model = "UM.RS", tabs...)                  # random trial intercepts
cm_al = rma_glmm(; measure = "OR", model = "CM.AL", tabs...)                  # conditional, approximate
cm_el = rma_glmm(; measure = "OR", model = "CM.EL", method = "EE", tabs...)   # conditional, exact, without heterogeneity

fits = [:iv_none => iv_none, :iv_default => iv_default, :iv_drop00 => iv_drop00, :iv_all => iv_all, :iv_re => iv_re,
        :mh => mh, :peto => peto, :um_fs => um_fs, :um_rs => um_rs, :cm_al => cm_al, :cm_el => cm_el]
tab = DataFrame([(method = name, k = f.k, odds_ratio = exp(f.beta[1]), lb = exp(f.ci_lb[1]), ub = exp(f.ci_ub[1]), pval = f.pval[1])
                 for (name, f) in fits])
show(tab; allrows = true); println()

# 4. The second outcome, death from cardiovascular causes, with four of the methods
cv = (ai = dat[!, "treat.death"], n1i = dat[!, "treat.total"], ci = dat[!, "cont.death"], n2i = dat[!, "cont.total"])
cv_iv   = rma(; measure = "OR", method = "EE", drop00 = true, cv...)
cv_mh   = rma_mh(; cv...)
cv_peto = rma_peto(; cv...)
cv_el   = rma_glmm(; measure = "OR", model = "CM.EL", method = "EE", cv...)
display(predict(cv_peto; transf = exp))
```

These snippets run on their own once the packages are installed. The scripts that produced the saved results
(`rare-events-nissen2007.R`, `.py`, `.jl`) run these snippets and write the numbers to a results file.

Two remarks on the code.

- The data set has column names with a dot (`treat.infarction`). R reads them with `$`. Python renames them in one `rename` call and passes the four columns as keyword arguments. Julia uses `select` with `"old" => :new` pairs and splats a named tuple.
- In R, `CM.EL` for odds ratios takes the noncentral hypergeometric density from the BiasedUrn package by default. That package was not installed here, and without it the call stops with a request to install it. The R snippet therefore asks for the density that metafor computes itself (`control = list(dnchgcalc = "dnoncenhypergeom")`). This is the same model. Python and Julia need no such setting.

## Results

### The data

| Quantity | R | Python | Julia | Largest difference from R | Check |
|---|---|---|---|---|---|
| Trials | 42 | 42 | 42 | 0 | ok |
| Patients, rosiglitazone | 15556 | 15556 | 15556 | 0 | ok |
| Patients, comparator | 12277 | 12277 | 12277 | 0 | ok |
| Infarctions, rosiglitazone | 86 | 86 | 86 | 0 | ok |
| Infarctions, comparator | 72 | 72 | 72 | 0 | ok |
| Trials without an infarction in either arm | 4 | 4 | 4 | 0 | ok |
| Trials with a zero in one arm only | 26 | 26 | 26 | 0 | ok |
| Trials with a finite log odds ratio, no correction | 12 | 12 | 12 | 0 | ok |
| Trials with a finite log odds ratio, default correction | 42 | 42 | 42 | 0 | ok |
| Trials with a finite log odds ratio, drop00 | 38 | 38 | 38 | 0 | ok |
| Cardiovascular deaths, rosiglitazone | 39 | 39 | 39 | 0 | ok |
| Cardiovascular deaths, comparator | 22 | 22 | 22 | 0 | ok |
| Trials without a cardiovascular death in either arm | 19 | 19 | 19 | 0 | ok |

### Inverse-variance pooling: four corrections, four answers

All fits are equal-effects models unless marked. "Trials used" shows what each choice does to the data.

| Quantity | R | Python | Julia | Largest difference from R | Check |
|---|---|---|---|---|---|
| No correction: trials used | 12 | 12 | 12 | 0 | ok |
| No correction: log odds ratio | 0.251733 | 0.251733 | 0.251733 | 3.9e-16 | ok |
| No correction: standard error | 0.184995 | 0.184995 | 0.184995 | 8.3e-17 | ok |
| No correction: odds ratio | 1.28625 | 1.28625 | 1.28625 | 2.0e-15 | ok |
| No correction: CI lower | 0.895072 | 0.895072 | 0.895072 | 6.7e-16 | ok |
| No correction: CI upper | 1.84839 | 1.84839 | 1.84839 | 2.2e-15 | ok |
| No correction: p value | 0.173591 | 0.173591 | 0.173591 | 5.8e-16 | ok |
| 1/2 where a cell is zero: trials used | 42 | 42 | 42 | 0 | ok |
| 1/2 where a cell is zero: log odds ratio | 0.231705 | 0.231705 | 0.231705 | 5.6e-17 | ok |
| 1/2 where a cell is zero: standard error | 0.157875 | 0.157875 | 0.157875 | 3.9e-16 | ok |
| 1/2 where a cell is zero: odds ratio | 1.26075 | 1.26075 | 1.26075 | 3.8e-15 | ok |
| 1/2 where a cell is zero: CI lower | 0.925219 | 0.925219 | 0.925219 | 1.2e-15 | ok |
| 1/2 where a cell is zero: CI upper | 1.71796 | 1.71796 | 1.71796 | 3.3e-15 | ok |
| 1/2 where a cell is zero: p value | 0.142201 | 0.142201 | 0.142201 | 8.3e-17 | ok |
| 1/2 where a cell is zero, no-event trials dropped: trials used | 38 | 38 | 38 | 0 | ok |
| 1/2 where a cell is zero, no-event trials dropped: log odds ratio | 0.251215 | 0.251215 | 0.251215 | 2.8e-16 | ok |
| 1/2 where a cell is zero, no-event trials dropped: standard error | 0.159873 | 0.159873 | 0.159873 | 3.6e-16 | ok |
| 1/2 where a cell is zero, no-event trials dropped: odds ratio | 1.28559 | 1.28559 | 1.28559 | 4.4e-15 | ok |
| 1/2 where a cell is zero, no-event trials dropped: CI lower | 0.93976 | 0.93976 | 0.93976 | 4.4e-16 | ok |
| 1/2 where a cell is zero, no-event trials dropped: CI upper | 1.75868 | 1.75868 | 1.75868 | 2.0e-15 | ok |
| 1/2 where a cell is zero, no-event trials dropped: p value | 0.116104 | 0.116104 | 0.116104 | 3.1e-16 | ok |
| 1/2 in every trial: trials used | 42 | 42 | 42 | 0 | ok |
| 1/2 in every trial: log odds ratio | 0.200876 | 0.200876 | 0.200876 | 2.8e-16 | ok |
| 1/2 in every trial: standard error | 0.152015 | 0.152015 | 0.152015 | 4.2e-16 | ok |
| 1/2 in every trial: odds ratio | 1.22247 | 1.22247 | 1.22247 | 2.4e-15 | ok |
| 1/2 in every trial: CI lower | 0.907494 | 0.907494 | 0.907494 | 5.6e-16 | ok |
| 1/2 in every trial: CI upper | 1.64678 | 1.64678 | 1.64678 | 2.0e-15 | ok |
| 1/2 in every trial: p value | 0.186362 | 0.186362 | 0.186362 | 3.1e-16 | ok |
| Random-effects, no-event trials dropped: trials used | 38 | 38 | 38 | 0 | ok |
| Random-effects, no-event trials dropped: log odds ratio | 0.251215 | 0.251215 | 0.251215 | 2.8e-16 | ok |
| Random-effects, no-event trials dropped: standard error | 0.159873 | 0.159873 | 0.159873 | 3.6e-16 | ok |
| Random-effects, no-event trials dropped: odds ratio | 1.28559 | 1.28559 | 1.28559 | 4.4e-15 | ok |
| Random-effects, no-event trials dropped: CI lower | 0.93976 | 0.93976 | 0.93976 | 4.4e-16 | ok |
| Random-effects, no-event trials dropped: CI upper | 1.75868 | 1.75868 | 1.75868 | 2.0e-15 | ok |
| Random-effects, no-event trials dropped: p value | 0.116104 | 0.116104 | 0.116104 | 3.1e-16 | ok |
| Random-effects, no-event trials dropped: tau^2 | 0 | 0 | 0 | 0 | ok |

- With no correction (`add = 0`), only the 12 trials with events in both arms can be used. The rest of the evidence is thrown away.
- The default adds 1/2 to all four cells of every trial with a zero cell. That includes the 4 trials with no infarction at all, which then enter with an "odds ratio" that reflects only the sizes of their arms. Setting them aside (`drop00 = TRUE`) moves the pooled odds ratio from 1.261 to 1.286.
- Adding 1/2 in every trial (`to = "all"`) gives 1.222.
- The random-effects model estimates tau^2 as 0 and so repeats the equal-effects result.

Across the corrections the odds ratio lies between 1.22 and 1.29, and no interval excludes 1 (p between 0.12 and 0.19).

### Mantel-Haenszel and Peto

| Quantity | R | Python | Julia | Largest difference from R | Check |
|---|---|---|---|---|---|
| Mantel-Haenszel: trials used | 42 | 42 | 42 | 0 | ok |
| Mantel-Haenszel: log odds ratio | 0.355517 | 0.355517 | 0.355517 | 2.8e-16 | ok |
| Mantel-Haenszel: standard error | 0.166621 | 0.166621 | 0.166621 | 3.1e-16 | ok |
| Mantel-Haenszel: odds ratio | 1.42692 | 1.42692 | 1.42692 | 3.8e-15 | ok |
| Mantel-Haenszel: CI lower | 1.02937 | 1.02937 | 1.02937 | 3.1e-15 | ok |
| Mantel-Haenszel: CI upper | 1.978 | 1.978 | 1.978 | 2.2e-15 | ok |
| Mantel-Haenszel: p value | 0.0328683 | 0.0328683 | 0.0328683 | 6.9e-17 | ok |
| Peto: trials used | 42 | 42 | 42 | 0 | ok |
| Peto: log odds ratio | 0.356489 | 0.356489 | 0.356489 | 3.9e-16 | ok |
| Peto: standard error | 0.16634 | 0.16634 | 0.16634 | 2.8e-16 | ok |
| Peto: odds ratio | 1.42831 | 1.42831 | 1.42831 | 2.2e-16 | ok |
| Peto: CI lower | 1.03094 | 1.03094 | 1.03094 | 3.1e-15 | ok |
| Peto: CI upper | 1.97884 | 1.97884 | 1.97884 | 4.2e-15 | ok |
| Peto: p value | 0.032102 | 0.032102 | 0.032102 | 5.6e-17 | ok |
| Mantel-Haenszel: Cochran-Mantel-Haenszel statistic | 4.24347 | 4.24347 | 4.24347 | 4.4e-15 | ok |
| Mantel-Haenszel: its p value | 0.0394015 | 0.0394015 | 0.0394015 | 1.2e-16 | ok |
| Mantel-Haenszel: Tarone heterogeneity statistic | 32.2588 | 32.2588 | 32.2588 | 2.1e-14 | ok |
| Mantel-Haenszel: its p value (Tarone) | 0.690819 | 0.690819 | 0.690819 | 1.1e-15 | ok |
| Peto: heterogeneity statistic | 29.3607 | 29.3607 | 29.3607 | 2.5e-14 | ok |
| Peto: heterogeneity p value | 0.810237 | 0.810237 | 0.810237 | 4.4e-16 | ok |
| Risk difference (Mantel-Haenszel): trials used | 42 | 42 | 42 | 0 | ok |
| Risk difference (Mantel-Haenszel): estimate | 0.00204422 | 0.00204422 | 0.00204422 | 5.2e-18 | ok |
| Risk difference (Mantel-Haenszel): standard error | 0.000951828 | 0.000951828 | 0.000951828 | 2.2e-19 | ok |
| Risk difference (Mantel-Haenszel): CI lower | 0.000178672 | 0.000178672 | 0.000178672 | 4.3e-18 | ok |
| Risk difference (Mantel-Haenszel): CI upper | 0.00390977 | 0.00390977 | 0.00390977 | 2.6e-18 | ok |
| Risk difference (Mantel-Haenszel): p value | 0.0317393 | 0.0317393 | 0.0317393 | 4.9e-17 | ok |

The Mantel-Haenszel odds ratio is 1.43 (1.03 to 1.98) and the Peto odds ratio is 1.43 (1.03 to 1.98, p = 0.03). The Peto
result is the one reported in the original article. Both functions list 42 trials, but the trials without events add nothing to either sum: they are counted, not used.

For the risk difference this is different. A trial with no events in 500 patients per arm is good evidence that the difference in risk is small, and the
Mantel-Haenszel risk difference uses it. The pooled difference is 0.0020 (0.0002 to 0.0039), about two additional infarctions per 1000 patients.

### Exact likelihood models

| Quantity | R | Python | Julia | Largest difference from R | Check |
|---|---|---|---|---|---|
| UM.FS: trials used | 38 | 38 | 38 | 0 | ok |
| UM.FS: log odds ratio | 0.35535 | 0.35535 | 0.35535 | 1.0e-15 | ok |
| UM.FS: standard error | 0.166372 | 0.166372 | 0.166372 | 1.7e-16 | ok |
| UM.FS: odds ratio | 1.42668 | 1.42668 | 1.42668 | 1.8e-15 | ok |
| UM.FS: CI lower | 1.0297 | 1.0297 | 1.0297 | 6.0e-15 | ok |
| UM.FS: CI upper | 1.97671 | 1.97671 | 1.97671 | 7.5e-15 | ok |
| UM.FS: p value | 0.0326894 | 0.0326894 | 0.0326894 | 5.3e-16 | ok |
| UM.FS: tau^2 | 0 | 0 | 0 | 0 | ok |
| UM.FS: log-likelihood | -80.4035 | -80.4035 | -80.4035 | 1.6e-10 | ok |
| UM.RS: trials used | 38 | 38 | 38 | 0 | ok |
| UM.RS: log odds ratio | 0.296203 | 0.296203 | 0.296203 | 7.2e-10 | ok |
| UM.RS: standard error | 0.168362 | 0.168362 | 0.168362 | 9.8e-12 | ok |
| UM.RS: odds ratio | 1.34474 | 1.34474 | 1.34474 | 9.7e-10 | ok |
| UM.RS: CI lower | 0.966784 | 0.966784 | 0.966784 | 7.2e-10 | ok |
| UM.RS: CI upper | 1.87046 | 1.87046 | 1.87046 | 1.3e-09 | ok |
| UM.RS: p value | 0.0785225 | 0.0785225 | 0.0785225 | 7.5e-10 | ok |
| UM.RS: tau^2 | 0 | 0 | 0 | 0 | ok |
| UM.RS: log-likelihood | -109.662 | -109.662 | -109.662 | 4.9e-12 | ok |
| CM.AL: trials used | 38 | 38 | 38 | 0 | ok |
| CM.AL: log odds ratio | 0.351047 | 0.351047 | 0.351047 | 5.6e-17 | ok |
| CM.AL: standard error | 0.165315 | 0.165315 | 0.165315 | 1.9e-16 | ok |
| CM.AL: odds ratio | 1.42055 | 1.42055 | 1.42055 | 1.1e-15 | ok |
| CM.AL: CI lower | 1.0274 | 1.0274 | 1.0274 | 3.8e-15 | ok |
| CM.AL: CI upper | 1.96415 | 1.96415 | 1.96415 | 6.4e-15 | ok |
| CM.AL: p value | 0.033712 | 0.033712 | 0.033712 | 3.5e-17 | ok |
| CM.AL: tau^2 | 0 | 0 | 0 | 0 | ok |
| CM.AL: log-likelihood | -32.1137 | -32.1137 | -32.1137 | 3.6e-14 | ok |
| CM.EL, no heterogeneity: trials used | 38 | 38 | 38 | 0 | ok |
| CM.EL, no heterogeneity: log odds ratio | 0.354841 | 0.35484 | 0.35484 | 7.0e-07 | ok |
| CM.EL, no heterogeneity: standard error | 0.166245 | 0.166261 | 0.166201 | 4.4e-05 | differs by more than 1e-6 |
| CM.EL, no heterogeneity: odds ratio | 1.42595 | 1.42595 | 1.42595 | 1.0e-06 | differs by more than 1e-6 |
| CM.EL, no heterogeneity: CI lower | 1.02943 | 1.0294 | 1.02952 | 8.8e-05 | differs by more than 1e-6 |
| CM.EL, no heterogeneity: CI upper | 1.97521 | 1.97527 | 1.97504 | 1.7e-04 | differs by more than 1e-6 |
| CM.EL, no heterogeneity: p value | 0.0328062 | 0.0328236 | 0.0327602 | 4.6e-05 | differs by more than 1e-6 |
| CM.EL, no heterogeneity: tau^2 | 0 | 0 | 0 | 0 | ok |
| CM.EL, no heterogeneity: log-likelihood | -32.0778 | -32.0778 | -32.0778 | 8.0e-12 | ok |

`UM.FS`, `CM.AL` and `CM.EL` give odds ratios of 1.43, 1.42 and 1.43, next to the Mantel-Haenszel and Peto values. All of them
estimate tau^2 as zero. `UM.RS` gives a lower value, 1.34 (0.97 to 1.87). It is the only one of the four that does not remove the
baseline risk of each trial (by a separate intercept or by conditioning) but models the baseline risks as draws from a normal distribution, which lets comparisons between
trials enter the estimate. The log-likelihoods of different model types have different constants and cannot be compared with each other.

The `CM.EL` model is fitted here without heterogeneity (`method = "EE"`). The version with heterogeneity is discussed under "Compared with R", because the three
languages behave differently for it and because the estimate of tau^2 is zero in any case.

### All methods in one figure

Grey: inverse-variance pooling, which needs a continuity correction. Black: methods that work from the counts.

R:

```r
# Pooled odds ratio of myocardial infarction by method, with 95% confidence intervals. Writes fig_methods_r.png.
library(metafor)

dat <- dat.nissen2007
mi <- data.frame(ai = dat$treat.infarction, n1i = dat$treat.total, ci = dat$cont.infarction, n2i = dat$cont.total)
iv <- function(...) rma(yi, vi, data = escalc(measure = "OR", ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = mi, ...), method = "EE")
glmm <- function(model, ...) rma.glmm(measure = "OR", ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = mi, model = model, ...)
fits <- list(
   "Inverse variance, no correction"         = iv(add = 0),
   "Inverse variance, 1/2 where zero"        = iv(),
   "Inverse variance, 1/2 where zero, drop00" = iv(drop00 = TRUE),
   "Inverse variance, 1/2 in every trial"    = iv(to = "all"),
   "Mantel-Haenszel"                         = rma.mh(ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = mi),
   "Peto"                                    = rma.peto(ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = mi),
   "UM.FS"                                   = glmm("UM.FS"),
   "UM.RS"                                   = glmm("UM.RS"),
   "CM.AL"                                   = glmm("CM.AL"),
   "CM.EL"                                   = glmm("CM.EL", method = "EE", control = list(dnchgcalc = "dnoncenhypergeom")))
or <- sapply(fits, function(f) exp(coef(f))); lb <- sapply(fits, function(f) exp(f$ci.lb)); ub <- sapply(fits, function(f) exp(f$ci.ub))
rows <- rev(seq_along(fits))
shade <- ifelse(seq_along(fits) <= 4, "grey50", "black")   # grey: needs a continuity correction

png("fig_methods_r.png", width = 8, height = 5, units = "in", res = 150)
par(mar = c(4.5, 17, 1, 1))
plot(or, rows, log = "x", xlim = c(0.8, 2.1), pch = 15, col = shade, yaxt = "n", ylab = "", bty = "l",
     xlab = "Odds ratio of myocardial infarction (log scale)")
segments(lb, rows, ub, rows, lwd = 2, col = shade)
abline(v = 1, lty = "dotted")
axis(2, at = rows, labels = names(fits), las = 1, tick = FALSE)
dev.off()
```

![R: pooled odds ratio by method](fig_methods_r.png)

Python:

```python
# Pooled odds ratio of myocardial infarction by method, with 95% confidence intervals. Writes fig_methods_py.png.
import warnings
warnings.simplefilter("ignore")
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import metadat
import metafor as mf

dat = pd.DataFrame(metadat.load("dat.nissen2007"))
tabs = dict(ai=dat["treat.infarction"], n1i=dat["treat.total"], ci=dat["cont.infarction"], n2i=dat["cont.total"])

def iv(**kw):
    es = mf.escalc("OR", **kw, **tabs)
    return mf.rma(es["yi"], es["vi"], method="EE")

fits = {
    "Inverse variance, no correction": iv(add=0),
    "Inverse variance, 1/2 where zero": iv(),
    "Inverse variance, 1/2 where zero, drop00": iv(drop00=True),
    "Inverse variance, 1/2 in every trial": iv(to="all"),
    "Mantel-Haenszel": mf.rma_mh(**tabs),
    "Peto": mf.rma_peto(**tabs),
    "UM.FS": mf.rma_glmm(measure="OR", model="UM.FS", **tabs),
    "UM.RS": mf.rma_glmm(measure="OR", model="UM.RS", **tabs),
    "CM.AL": mf.rma_glmm(measure="OR", model="CM.AL", **tabs),
    "CM.EL": mf.rma_glmm(measure="OR", model="CM.EL", method="EE", **tabs),
}
first = lambda v: float(np.ravel(v)[0])
res = pd.DataFrame({name: dict(odds_ratio=np.exp(first(f.beta)), lb=np.exp(first(f.ci_lb)), ub=np.exp(first(f.ci_ub)))
                    for name, f in fits.items()}).T
rows = np.arange(len(res), 0, -1)
shade = ["0.5"] * 4 + ["black"] * (len(res) - 4)   # grey: needs a continuity correction

fig, ax = plt.subplots(figsize=(8, 5))
ax.hlines(rows, res["lb"], res["ub"], color=shade, linewidth=2)
ax.scatter(res["odds_ratio"], rows, marker="s", color=shade, zorder=3)
ax.axvline(1, color="black", linestyle=":")
ax.set_xscale("log")
ax.set_xticks([0.8, 1, 1.25, 1.5, 2], ["0.8", "1", "1.25", "1.5", "2"])
ax.minorticks_off()
ax.set_xlim(0.8, 2.1)
ax.set_yticks(rows, res.index)
ax.set_xlabel("Odds ratio of myocardial infarction (log scale)")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig("fig_methods_py.png", dpi=150)
```

![Python: pooled odds ratio by method](fig_methods_py.png)

Julia:

```julia
# Pooled odds ratio of myocardial infarction by method, with 95% confidence intervals. Writes fig_methods_jl.png.
using Logging
disable_logging(Logging.Warn)
using Metafor
using Metadat
using DataFrames
using CairoMakie

dat = DataFrame(Metadat.dat_nissen2007())
tabs = (ai = dat[!, "treat.infarction"], n1i = dat[!, "treat.total"], ci = dat[!, "cont.infarction"], n2i = dat[!, "cont.total"])
iv(; kw...) = (es = escalc("OR"; kw..., tabs...); rma(es.yi, es.vi; method = "EE"))

fits = [
    "Inverse variance, no correction" => iv(; add = 0),
    "Inverse variance, 1/2 where zero" => iv(),
    "Inverse variance, 1/2 where zero, drop00" => iv(; drop00 = true),
    "Inverse variance, 1/2 in every trial" => iv(; to = "all"),
    "Mantel-Haenszel" => rma_mh(; tabs...),
    "Peto" => rma_peto(; tabs...),
    "UM.FS" => rma_glmm(; measure = "OR", model = "UM.FS", tabs...),
    "UM.RS" => rma_glmm(; measure = "OR", model = "UM.RS", tabs...),
    "CM.AL" => rma_glmm(; measure = "OR", model = "CM.AL", tabs...),
    "CM.EL" => rma_glmm(; measure = "OR", model = "CM.EL", method = "EE", tabs...),
]
res = DataFrame([(method = name, odds_ratio = exp(f.beta[1]), lb = exp(f.ci_lb[1]), ub = exp(f.ci_ub[1])) for (name, f) in fits])
rows = size(res, 1):-1:1
shade = [i <= 4 ? :gray50 : :black for i in 1:size(res, 1)]   # grey: needs a continuity correction

fig = Figure(size = (800, 500))
ax = Axis(fig[1, 1]; xlabel = "Odds ratio of myocardial infarction (log scale)", xscale = log10,
          xticks = ([0.8, 1, 1.25, 1.5, 2], ["0.8", "1", "1.25", "1.5", "2"]), yticks = (rows, res.method),
          xgridvisible = false, ygridvisible = false)
rangebars!(ax, rows, res.lb, res.ub; direction = :x, color = shade, linewidth = 2)
scatter!(ax, res.odds_ratio, rows; marker = :rect, color = shade, markersize = 12)
vlines!(ax, 1; color = :black, linestyle = :dot)
xlims!(ax, 0.8, 2.1)
hidespines!(ax, :t, :r)
save(joinpath(@__DIR__, "fig_methods_jl.png"), fig; px_per_unit = 1.5)
```

![Julia: pooled odds ratio by method](fig_methods_jl.png)

The three figures are drawn with the plotting tools of each language (base graphics, matplotlib, CairoMakie) from the fitted models.

### The second outcome: cardiovascular death

Deaths are rarer still: 39 against 22, and 19 of the 42 trials have none in either arm.

| Quantity | R | Python | Julia | Largest difference from R | Check |
|---|---|---|---|---|---|
| Inverse-variance, 1/2 where a cell is zero, no-event trials dropped: trials used | 23 | 23 | 23 | 0 | ok |
| Inverse-variance, 1/2 where a cell is zero, no-event trials dropped: log odds ratio | 0.268648 | 0.268648 | 0.268648 | 1.1e-16 | ok |
| Inverse-variance, 1/2 where a cell is zero, no-event trials dropped: standard error | 0.247796 | 0.247796 | 0.247796 | 3.1e-16 | ok |
| Inverse-variance, 1/2 where a cell is zero, no-event trials dropped: odds ratio | 1.30819 | 1.30819 | 1.30819 | 2.9e-15 | ok |
| Inverse-variance, 1/2 where a cell is zero, no-event trials dropped: CI lower | 0.804911 | 0.804911 | 0.804911 | 1.2e-15 | ok |
| Inverse-variance, 1/2 where a cell is zero, no-event trials dropped: CI upper | 2.12616 | 2.12616 | 2.12616 | 2.2e-15 | ok |
| Inverse-variance, 1/2 where a cell is zero, no-event trials dropped: p value | 0.278299 | 0.278299 | 0.278299 | 1.1e-16 | ok |
| Mantel-Haenszel: trials used | 42 | 42 | 42 | 0 | ok |
| Mantel-Haenszel: log odds ratio | 0.529404 | 0.529404 | 0.529404 | 3.3e-16 | ok |
| Mantel-Haenszel: standard error | 0.278358 | 0.278358 | 0.278358 | 1.1e-16 | ok |
| Mantel-Haenszel: odds ratio | 1.69792 | 1.69792 | 1.69792 | 1.6e-15 | ok |
| Mantel-Haenszel: CI lower | 0.983963 | 0.983963 | 0.983963 | 1.2e-15 | ok |
| Mantel-Haenszel: CI upper | 2.92992 | 2.92992 | 2.92992 | 8.0e-15 | ok |
| Mantel-Haenszel: p value | 0.0571865 | 0.0571865 | 0.0571865 | 7.6e-17 | ok |
| Peto: trials used | 42 | 42 | 42 | 0 | ok |
| Peto: log odds ratio | 0.494705 | 0.494705 | 0.494705 | 2.2e-16 | ok |
| Peto: standard error | 0.262667 | 0.262667 | 0.262667 | 2.8e-16 | ok |
| Peto: odds ratio | 1.64001 | 1.64001 | 1.64001 | 1.8e-15 | ok |
| Peto: CI lower | 0.980088 | 0.980088 | 0.980088 | 8.9e-16 | ok |
| Peto: CI upper | 2.74429 | 2.74429 | 2.74429 | 4.4e-15 | ok |
| Peto: p value | 0.0596471 | 0.0596471 | 0.0596471 | 3.5e-17 | ok |
| CM.EL, no heterogeneity: trials used | 23 | 23 | 23 | 0 | ok |
| CM.EL, no heterogeneity: log odds ratio | 0.508467 | 0.508467 | 0.508467 | 5.0e-07 | ok |
| CM.EL, no heterogeneity: standard error | 0.272568 | 0.272547 | 0.272588 | 2.0e-05 | differs by more than 1e-6 |
| CM.EL, no heterogeneity: odds ratio | 1.66274 | 1.66274 | 1.66274 | 8.3e-07 | ok |
| CM.EL, no heterogeneity: CI lower | 0.974573 | 0.974612 | 0.974535 | 3.9e-05 | differs by more than 1e-6 |
| CM.EL, no heterogeneity: CI upper | 2.83684 | 2.83672 | 2.83695 | 1.1e-04 | differs by more than 1e-6 |
| CM.EL, no heterogeneity: p value | 0.0621157 | 0.0620959 | 0.0621347 | 2.0e-05 | differs by more than 1e-6 |
| CM.EL, no heterogeneity: tau^2 | 0 | 0 | 0 | 0 | ok |
| CM.EL, no heterogeneity: log-likelihood | -14.7348 | -14.7348 | -14.7348 | 3.9e-12 | ok |

The gap between the approaches is wider here: 1.31 for inverse-variance pooling with the default correction, against 1.70 (Mantel-Haenszel),
1.64 (Peto; 0.98 to 2.74, as in the original article) and 1.66 (`CM.EL`).

## Compared with R

The tables set the R 5.3-4 value beside the Python and Julia value for 143 quantities. 132 of them agree with R to within 1e-6 in both languages. 11 differ by more than 1e-6 in at least one language (Python: 10, Julia: 10); the largest difference is 1.0e+00. The quantities that differ:

| Section | Quantity | Python minus R | Julia minus R |
|---|---|---|---|
| Exact likelihood models | CM.EL, no heterogeneity: standard error | 1.6e-05 | -4.4e-05 |
| Exact likelihood models | CM.EL, no heterogeneity: odds ratio | -1.0e-06 | -1.0e-06 |
| Exact likelihood models | CM.EL, no heterogeneity: CI lower | -3.4e-05 | 8.8e-05 |
| Exact likelihood models | CM.EL, no heterogeneity: CI upper | 6.2e-05 | -1.7e-04 |
| Exact likelihood models | CM.EL, no heterogeneity: p value | 1.7e-05 | -4.6e-05 |
| Cardiovascular death | CM.EL, no heterogeneity: standard error | -2.0e-05 | 2.0e-05 |
| Cardiovascular death | CM.EL, no heterogeneity: CI lower | 3.9e-05 | -3.8e-05 |
| Cardiovascular death | CM.EL, no heterogeneity: CI upper | -1.1e-04 | 1.1e-04 |
| Cardiovascular death | CM.EL, no heterogeneity: p value | -2.0e-05 | 1.9e-05 |
| CM.EL with heterogeneity | Default optimizer stops with an error (1 = yes) | -1.0e+00 | 0.0e+00 |
| CM.EL with heterogeneity | Nelder-Mead stops with an error (1 = yes) | 0.0e+00 | 1.0e+00 |

4 quantities could not be compared because at least one language did not produce them: CM.EL with heterogeneity, First fit that runs: log odds ratio; CM.EL with heterogeneity, First fit that runs: standard error; CM.EL with heterogeneity, First fit that runs: tau^2; CM.EL with heterogeneity, First fit that runs: log-likelihood.

What lies behind this:

- **Closed-form methods agree.** `escalc` with `add`, `to` and `drop00`, the inverse-variance fits, `rma.mh` (odds ratio and risk difference, with the Cochran-Mantel-Haenszel and Tarone statistics) and `rma.peto` agree with R to 1e-6 or better in Python and Julia.
- **`UM.FS`, `UM.RS` and `CM.AL` agree** with R to 1e-6 or better for these data, although Python and Julia do not use lme4.
- **`CM.EL` without heterogeneity: the estimate agrees to about 1e-6, the standard error does not agree as closely.** The standard error differs from R by 1.6e-05 (Python) and -4.4e-05 (Julia) for infarction. For this model the answer can be worked out without numerical derivatives: the score is the sum of observed minus expected treated-arm counts under the noncentral hypergeometric distribution, and the information is the sum of its variances. `check_cmel_se.py` does this with numpy and scipy only:

| Outcome | Quantity | Analytic value | R minus analytic | Python minus analytic | Julia minus analytic |
|---|---|---|---|---|---|
| Myocardial infarction | log odds ratio | 0.3548399831 | 7.0e-07 | -1.3e-14 | 7.2e-14 |
| Myocardial infarction | standard error | 0.1662610527 | -1.6e-05 | 3.2e-14 | -6.0e-05 |
| Cardiovascular death | log odds ratio | 0.5084670604 | -5.0e-07 | -2.7e-14 | -9.0e-14 |
| Cardiovascular death | standard error | 0.2725472904 | 2.0e-05 | 1.1e-14 | 4.1e-05 |

  Python reproduces the analytic values. R and Julia find the estimate (R to about 7e-7, Julia to about 1e-13) and their standard errors differ from the analytic value by about 2e-5 (R) and 6e-5 (Julia). Both packages obtain the standard error from a numerically differentiated Hessian, which is a plausible source of such a difference, but I did not test that attribution. For R there is a second possible source: the fit here uses the non-default density setting described above, and the estimate itself is off by 7e-7, which could come from that density or from the optimizer tolerance. So the statement that R is slightly off is established only for R under this setting. The confidence limits and p values inherit these differences. None of them is visible at the precision at which results are reported.
- **`CM.EL` with heterogeneity behaves differently in each language.** The maximum likelihood estimate of tau^2 is zero, on the edge of the parameter space, and the optimizers react to that in different ways. `check_cmel_re.R`, `.py` and `.jl` try four optimizers each (`control = list(optimizer = "optim", optmethod = ...)`; in R always with the density setting described above):

| Optimizer | R | Python | Julia |
|---|---|---|---|
| nlminb (default) | stops: Cannot fit ML model. Optimizer (nlminb) did not achieve convergence (convergence = 1). | estimate 0.35483998 se 0.16626105 tau2 1.06e-06 logLik -18.877960 | stops: Cannot fit ML model. Optimizer (nlminb) did not achieve convergence (convergence = 1). |
| Nelder-Mead | estimate 0.35481390 se 0.16624944 tau2 3.1e-05 logLik -32.078202 | estimate 0.35483998 se 0.16626105 tau2 1.06e-06 logLik -18.877960 | stops: Cannot fit ML model. Optimizer (optim) did not achieve convergence (convergence = 1). |
| BFGS | estimate 0.35483998 se 0.16616864 tau2 5.85e-05 logLik -32.078465 | estimate 0.35483998 se 0.16626105 tau2 1.06e-06 logLik -18.877960 | stops: Cannot fit ML model. Optimizer (optim) did not achieve convergence (convergence = 1). |
| L-BFGS-B | stops: Cannot fit ML model (set 'verbose=TRUE' to obtain further details). | estimate 0.35483998 se 0.16626105 tau2 1.06e-06 logLik -18.877960 | stops: Cannot fit ML model. Optimizer (optim) did not achieve convergence (convergence = 1). |

  The Julia error text names `nlminb` for the default optimizer; that is the message as the package produces it, shown unchanged. The rows "stops with an error" in the tables record the first two lines of this as 1 or 0, and they differ between languages for that reason. Where a fit is returned, the log odds ratio and its standard error equal those of the model without heterogeneity to about 4 decimals and tau^2 is zero for practical purposes. Two things do not line up, and I did not trace the cause of either: Python returns the same numbers whichever optimizer is requested, and the log-likelihood that Python reports for this fit (-32.078 in R, see the table for Python) differs from R by about 13, while for the model without heterogeneity the three languages report the same log-likelihood. For these data, use `method = "EE"` with `CM.EL`, or `CM.AL`.

| Quantity | R | Python | Julia | Largest difference from R | Check |
|---|---|---|---|---|---|
| Default optimizer stops with an error (1 = yes) | 1 | 0 | 1 | 1.0e+00 | differs by more than 1e-6 |
| Nelder-Mead stops with an error (1 = yes) | 0 | 0 | 1 | 1.0e+00 | differs by more than 1e-6 |
| First fit that runs: log odds ratio | 0.354814 | 0.35484 | not available |  | not compared |
| First fit that runs: standard error | 0.166249 | 0.166261 | not available |  | not compared |
| First fit that runs: tau^2 | 3.09751e-05 | 1.0555e-06 | not available |  | not compared |
| First fit that runs: log-likelihood | -32.0782 | -18.878 | not available |  | not compared |

## How to read it

- **The conclusion turns on the method.** Every method that works from the counts except `UM.RS` puts the odds ratio for infarction near 1.4 with an interval that just excludes 1; `UM.RS` gives 1.34 with an interval that includes 1 (see the exact likelihood section). Every inverse-variance analysis with a continuity correction puts it near 1.25 with an interval that includes 1. The data are the same.
- **Why the correction pulls toward 1.** Adding 1/2 to a trial with 0 against 2 events turns an unbounded odds ratio into a moderate one, and the many trials with a zero cell are exactly the ones that get changed. Many of these trials also have arms of unequal size, in which case a fixed correction is known to distort the per-trial odds ratio further.
- **Trials without events.** They carry no information about an odds ratio and are ignored by the Mantel-Haenszel, Peto and likelihood methods. Inverse-variance pooling with the default settings includes them, with made-up values; use `drop00 = TRUE` if you pool this way at all. They do carry information about a risk difference.
- **Peto's method** is accurate when effects are small, events are rare and the arms are of similar size. For infarction it agrees with the exact conditional model to the second decimal (1.428 against 1.426); for cardiovascular death the two differ a little more (1.640 against 1.663).
- **`CM.AL` is a cheap stand-in for `CM.EL`** when events are rare: 1.421 against 1.426 here, and it runs without numerical integration.
- **Zero heterogeneity is an estimate, not a finding.** With counts this small there is little information about tau^2; an estimate of zero does not show that the trials are alike.
- **Borderline results stay borderline.** The p values of the count-based methods other than `UM.RS` (p = 0.079) sit near 0.03 for infarction and near 0.06 for cardiovascular death. The choice among them does not change that picture; the choice between them and a corrected inverse-variance analysis does.

## Not yet available

Each point below was tried in the three languages for this page.

- **Julia, `CM.EL` with heterogeneity for these data.** The fit stops with a convergence error under all four optimizers tried, where R succeeds with Nelder-Mead and BFGS (table above). `CM.EL` with `method = "EE"` works in Julia, as do `UM.FS`, `UM.RS` and `CM.AL`.
- **Python, `CM.EL` with heterogeneity for these data.** The fit runs, but the `optimizer` and `optmethod` settings have no visible effect and the reported log-likelihood does not match R (see above). The estimate and its standard error are sound (they equal the analytic values of the model without heterogeneity).
- **Julia and R, standard error of `CM.EL`.** Differs from the analytic value by 2e-5 (R, with the non-default density setting) and 6e-5 (Julia); the cause was not tested, and a numerical Hessian is one candidate. Python is accurate to machine precision for the model without heterogeneity.
- **R, `CM.EL` for odds ratios without BiasedUrn.** Needs `control = list(dnchgcalc = "dnoncenhypergeom")`; the default call stops and asks for the package. Not an issue in Python or Julia.
- **Python and Julia, the engine behind `rma.glmm`.** lme4 is not used. For these data this made no difference to `UM.FS` and `UM.RS` at the 1e-6 level; for other data it can (see the page on Stijnen et al., 2010).

Everything else on this page (`escalc` with `add`, `to`, `drop00`; `rma`; `rma.mh` for odds ratios and risk differences; `rma.peto`; `rma.glmm` with `UM.FS`, `UM.RS`, `CM.AL` and `CM.EL` without heterogeneity; `predict` with a back-transformation) runs in all three languages.

## Credit

Inspired by the Stijnen et al. (2010) page (https://www.metafor-project.org/doku.php/analyses:stijnen2010) and the Yusuf et al. (1985) page (https://www.metafor-project.org/doku.php/analyses:yusuf1985) of the metafor project wiki; see the originals for the R version. This page has no direct counterpart there. The code, the figures and the text were written for this project. The data are those of Nissen and Wolski (2007), as provided in `dat.nissen2007` of the metadat package.
