# Convergence problems with rma.mv()

```{raw} html
<p class="crumb"><a href="index.html">Tips and notes</a> / Convergence problems with rma.mv()</p>
```

R version of this note: [the <code>metafor</code> project tip](https://www.metafor-project.org/doku.php/tips:convergence_problems_rma_mv).

Checked against R <code>metafor</code> 5.3-4: 43 values, 11 of them above the tolerance of the check (largest difference 4.3e-03). The recorded reason is on the [details page](../r-check/notes/convergence-problems-rma-mv.md).

## Description

`rma.mv` estimates variance components and correlations by maximising a (restricted) likelihood with a numerical optimiser. With many parameters and few data the likelihood surface can be flat or have ridges, and the optimiser may stop without having converged, stop at a worse point than another optimiser, or fail at the starting values. This page shows how such a problem looks and four things to try: another optimiser, more iterations, different starting values and a simpler covariance structure.

The data are constructed here (46 effect sizes, 12 studies nested in 5 clusters, up to 4 outcomes per study, seed 20261130; the generating script is `make_data.R` and the file is `sim-convergence.csv`). No real data are used. Two models are fitted. The first has three nested random effects (cluster, study within cluster, effect size within study) and converges easily. The second is an unstructured covariance matrix (`struct = "UN"`) for the 4 outcomes within studies, that is 4 variances and 6 correlations estimated from 12 studies; this is the kind of model that gives convergence trouble.

## Code

1. Fit the three-level model and check the estimates and the log-likelihood.
2. Fit the unstructured model with the default optimiser (`nlminb`).
3. Refit it with other optimisers, with more iterations for Nelder-Mead, and with good and impossible starting values; record whether each fit succeeded and what it gives.
4. Compare the unstructured model with two simpler structures (`HCS`, `CS`) by AIC and BIC.

```python
# Convergence problems in rma_mv(): compare optimizers and starting values (46 constructed effect sizes)
import warnings
import numpy as np
import pandas as pd
import metafor as mf

dat = pd.read_csv("sim-convergence.csv")   # columns: cluster, study, outcome, esid, yi, vi (simulated, seed 20261130)
dat["outcome"] = "o" + dat["outcome"].astype(str)   # outcome as a factor: o1, o2, o3, o4

# A three-level model (clusters, studies in clusters, effect sizes in studies): the easy case
fit3 = mf.rma_mv(dat["yi"], dat["vi"], random="~ 1 | cluster/study/esid", data=dat)
print(fit3.sigma2, mf.logLik(fit3))

# Does the choice of optimiser matter for the easy model? Refit it with each optimiser and keep the log-likelihood and variance components
opt3 = {
    "nlminb": {"optimizer": "nlminb"},
    "NelderMead": {"optimizer": "optim", "optmethod": "Nelder-Mead"},
    "BFGS": {"optimizer": "optim", "optmethod": "BFGS"},
    "LBFGSB": {"optimizer": "optim", "optmethod": "L-BFGS-B"},
    "nlm": {"optimizer": "nlm"},
}
def try_fit3(control):
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            m = mf.rma_mv(dat["yi"], dat["vi"], random="~ 1 | cluster/study/esid", data=dat, control=control)
        return dict(ok=True, ll=float(mf.logLik(m)), sigma2=np.asarray(m.sigma2), msg="")
    except Exception as e:
        return dict(ok=False, ll=np.nan, sigma2=np.full(3, np.nan), msg=str(e))
fits3 = {k: try_fit3(v) for k, v in opt3.items()}
print({k: v["ll"] for k, v in fits3.items()})

# A harder model: unstructured covariance matrix of 4 outcomes within studies (4 variances + 6 correlations)
fit_un = mf.rma_mv(dat["yi"], dat["vi"], random="~ outcome | study", struct="UN", data=dat)
print(fit_un.tau2, fit_un.rho, mf.logLik(fit_un))

# Refit under different settings; a failed fit gives the error message instead of stopping the script
def try_fit(control):
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            m = mf.rma_mv(dat["yi"], dat["vi"], random="~ outcome | study", struct="UN", data=dat, control=control)
        return dict(ok=True, ll=float(mf.logLik(m)), tau2=np.asarray(m.tau2), rho=np.asarray(m.rho), msg="")
    except Exception as e:
        return dict(ok=False, ll=np.nan, tau2=np.full(4, np.nan), rho=np.full(6, np.nan), msg=str(e))

settings = {
    "nlminb": {"optimizer": "nlminb"},
    "NelderMead": {"optimizer": "optim", "optmethod": "Nelder-Mead"},
    "BFGS": {"optimizer": "optim", "optmethod": "BFGS"},
    "LBFGSB": {"optimizer": "optim", "optmethod": "L-BFGS-B"},
    "nlm": {"optimizer": "nlm"},
    "NM_maxit": {"optimizer": "optim", "optmethod": "Nelder-Mead", "maxit": 10000},          # more iterations for Nelder-Mead
    "bad_start": {"optimizer": "nlminb", "tau2_init": [0.5] * 4, "rho_init": [-0.5] * 6},   # impossible starting correlations
    "good_start": {"optimizer": "nlminb", "tau2_init": [0.1] * 4, "rho_init": [0.5] * 6},
}
fits = {k: try_fit(v) for k, v in settings.items()}
tab = pd.DataFrame({"setting": list(fits), "converged": [f["ok"] for f in fits.values()], "logLik": [f["ll"] for f in fits.values()],
                    "tau2_1": [f["tau2"][0] for f in fits.values()], "message": [f["msg"] for f in fits.values()]})
print(mf.dfround(tab, 4).to_pandas())

# How many iterations do BFGS and Nelder-Mead need on this problem? Refit with increasing iteration limits
iter_grid = [("BFGS", k) for k in (20, 30, 50, 100, 120, 200)] + [("Nelder-Mead", k) for k in (500, 2000, 10000)]
iter_fits = [try_fit({"optimizer": "optim", "optmethod": m, "maxit": k}) for m, k in iter_grid]
print(pd.DataFrame({"method": [m for m, k in iter_grid], "maxit": [k for m, k in iter_grid],
                    "converged": [f["ok"] for f in iter_fits], "logLik": [round(f["ll"], 6) for f in iter_fits]}))

# If the full structure will not behave, compare it with simpler ones (same optimizer)
fit_hcs = mf.rma_mv(dat["yi"], dat["vi"], random="~ outcome | study", struct="HCS", data=dat)
fit_cs = mf.rma_mv(dat["yi"], dat["vi"], random="~ outcome | study", struct="CS", data=dat)
print(mf.fitstats(fit_un, fit_hcs, fit_cs))
```

The snippets run on their own from a clone of the repository (see Getting started) and `sim-convergence.csv` is in the working directory.

## Output

What the code above prints:

```text
[0.01791005 0.04121567 0.02589354] -10.478788678493267
{'nlminb': -10.478788678493267, 'NelderMead': -10.478788730274378, 'BFGS': -10.478788678506234, 'LBFGSB': -10.478788678493258, 'nlm': -10.478788678493254}
[0.11699038 0.038396   0.09669719 0.11231064] [0.66192179 0.35676871 0.95775849 0.93639856 0.84951871 0.61034758] -7.222957272294771
      setting  ...                                            message
0      nlminb  ...                                                   
1  NelderMead  ...  Optimizer (optim) did not achieve convergence ...
2        BFGS  ...                                                   
3      LBFGSB  ...                                                   
4         nlm  ...                                                   
5    NM_maxit  ...                                                   
6   bad_start  ...  Cannot take Choleski decomposition of initial ...
7  good_start  ...                                                   

[8 rows x 5 columns]
        method  maxit  converged    logLik
0         BFGS     20      False       NaN
1         BFGS     30       True -7.222957
2         BFGS     50       True -7.222957
3         BFGS    100       True -7.222957
4         BFGS    120       True -7.222957
5         BFGS    200       True -7.222957
6  Nelder-Mead    500      False       NaN
7  Nelder-Mead   2000      False       NaN
8  Nelder-Mead  10000       True -7.223432
              obj1      obj2      obj3
logLik   -7.222957 -10.00465 -10.69445
deviance 14.445915  20.00929  21.38890
AIC      36.445915  32.00929  27.38890
BIC      56.319202  42.84927  32.80889
AICc     44.445915  34.21982  27.97427
```

## Results

### The easy model

REML log-likelihood of the three-level model under each optimiser:

| Optimiser | Python |
|---|---|
| nlminb | -10.47878868 |
| optim, Nelder-Mead | -10.47878868 |
| optim, BFGS | -10.47878868 |
| optim, L-BFGS-B | -10.47878868 |
| nlm | -10.47878868 |

### The unstructured model with the default optimiser

The default optimiser `nlminb` converges. The log-likelihood is -7.2230. The correlations between outcomes are large and uncertain: the six estimates range from 0.36 to 0.96, which is typical when there are only 12 studies. 

| Quantity | Python |
|---|---|
| tau2, outcome o1 | 0.11699 |
| tau2, outcome o2 | 0.038396 |
| tau2, outcome o3 | 0.0966972 |
| tau2, outcome o4 | 0.112311 |
| correlation o1-o2 | 0.661922 |
| correlation o1-o3 | 0.356769 |
| correlation o1-o4 | 0.957758 |
| correlation o2-o3 | 0.936399 |
| correlation o2-o4 | 0.849519 |
| correlation o3-o4 | 0.610348 |
| overall mean | 0.22322 |
| SE of the overall mean | 0.0753182 |
| REML log-likelihood | -7.22296 |

### Other optimisers and starting values

Each row refits the unstructured model with one change. A fit that fails is reported with the error text of the package.

| Setting | Python |
|---|---|
| nlminb (default) | fitted, log-likelihood -7.222957, tau2 for o1 0.11699 |
| optim, Nelder-Mead | fitted, log-likelihood -7.222957, tau2 for o1 0.11699 |
| optim, BFGS | fitted, log-likelihood -7.222957, tau2 for o1 0.11699 |
| optim, L-BFGS-B | fitted, log-likelihood -7.222957, tau2 for o1 0.11699 |
| nlm | fitted, log-likelihood -7.222957, tau2 for o1 0.11699 |
| Nelder-Mead, maxit = 10000 | fitted, log-likelihood -7.222957, tau2 for o1 0.11699 |
| nlminb, starting values tau2 = 0.5, rho = -0.5 | failed: Cannot take Choleski decomposition of initial 'G' matrix. |
| nlminb, starting values tau2 = 0.1, rho = 0.5 | fitted, log-likelihood -7.222957, tau2 for o1 0.11699 |

Nelder-Mead fails with the message that `optim` did not converge; giving it more iterations (`maxit = 10000`) makes it converge, but to a log-likelihood that is 0.000474 lower than the maximum found by the other optimisers, so the Nelder-Mead result is slightly short of the optimum. The impossible starting correlations (all equal to -0.5, which no 4 x 4 correlation matrix can have) stop the fit before the optimisation starts. Sensible starting values give the same result as the default.

Python failed in 1 of the 8 settings (impossible starting values).

#### Which optimiser is R's own routine?

The table shows how the iteration limit changes the result (a fit that reaches the limit is reported as failed).

### A simpler covariance structure

When the full structure cannot be estimated reliably, a restricted structure may be enough. Here the unstructured model has the best log-likelihood (-7.2230) but uses 10 variance parameters; the heteroscedastic compound-symmetry model (`HCS`, one variance per outcome and
one common correlation) and the compound-symmetry model (`CS`, one variance and one correlation) have lower log-likelihoods (-10.0046 and -10.6944) but fewer parameters, and `CS` has the lowest AIC (27.39) and BIC (32.81).

## How to read this

Five optimisers reach the same REML log-likelihood (-10.4788) for the easy three-level model, so that answer can be trusted. For the unstructured model the default optimiser reaches -7.2230. Nelder-Mead stops without converging at first, and with 10000 iterations it ends about 0.0005 lower, so it is slightly short of the best value. Impossible starting correlations stop the fit before it begins, because no 4 x 4 correlation matrix can have all its correlations equal to -0.5.


## Credit

Inspired by the <code>metafor</code> project page "Convergence Problems with the rma.mv() Function" (https://www.metafor-project.org/doku.php/tips:convergence_problems_rma_mv); see the original for the R version.
The text, code and the constructed data on this page were written for this project.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
