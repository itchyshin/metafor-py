# Model selection with an all-subsets search (replaces the glmulti page)

```{raw} html
<p class="crumb"><a href="index.html">Tips and notes</a> / Model selection with an all-subsets search (replaces the glmulti page)</p>
```

R version of this note: [the <code>metafor</code> project tip](https://www.metafor-project.org/doku.php/tips:model_selection_with_glmulti).

Checked against R <code>metafor</code> 5.3-4: 43 values, largest difference 6.4e-14. [Details](../r-check/notes/model-selection-with-glmulti.md)

*Related page on the same subject:* [model selection with glmulti and mumin](model-selection-with-glmulti-and-mumin.md), the same tip, extended to a second model-selection package.


## Description

The example uses the BCG vaccine trials (13 trials, log risk ratio; Python `load_dataset("dat.bcg")`) with three candidate moderators: absolute latitude (`ablat`), publication year (`year`) and allocation method (`alloc`, three levels). With three
terms there are eight models, including the model with no moderator. Larger searches (many terms, interactions) need a smarter search than a full enumeration, which is where `glmulti` and similar tools help; they are not available here.

## Code

1. Compute log risk ratios with `escalc`.
2. List all subsets of the three moderators (eight models, from none to all three).
3. Fit each by ML (REML likelihoods of models with different fixed effects are not comparable) and extract the log-likelihood and the number of parameters (coefficients plus tau^2).
4. Compute AICc, the difference to the best model, and the Akaike weights; sum the weights per term.

```python
# All-subsets model selection by AICc for a meta-regression, written with a plain loop (the BCG vaccine trials)
from itertools import combinations
import numpy as np
import metafor as mf

dat = mf.load_dataset("dat.bcg")
dat = mf.escalc(measure="RR", ai=dat["tpos"], bi=dat["tneg"], ci=dat["cpos"], di=dat["cneg"], data=dat)

terms = ["ablat", "year", "alloc"]
subsets = [()] + [s for m in (1, 2, 3) for s in combinations(terms, m)]

def fit_one(s):
    if len(s) == 0:
        return mf.rma(dat["yi"], dat["vi"], method="ML")
    return mf.rma(dat["yi"], dat["vi"], mods="~ " + " + ".join(s), data=dat, method="ML")
fits = [fit_one(s) for s in subsets]

# ML log-likelihood, number of parameters (coefficients plus tau^2) and AICc
ll   = np.array([float(mf.logLik(f)) for f in fits])
npar = np.array([int(f.p) + 1 for f in fits])
k    = len(dat["yi"])
aicc = -2 * ll + 2 * npar + 2 * npar * (npar + 1) / (k - npar - 1)

delta = aicc - aicc.min()
w     = np.exp(-delta / 2) / np.exp(-delta / 2).sum()    # Akaike weights
label = ["(none)" if len(s) == 0 else " + ".join(s) for s in subsets]
for i in np.argsort(aicc):
    print(f"{label[i]:24s} {npar[i]} {ll[i]:9.4f} {aicc[i]:9.4f} {delta[i]:8.4f} {w[i]:7.4f}")

# Importance of each term: the summed weight of the models that contain it
importance = {t: float(sum(w[i] for i, s in enumerate(subsets) if t in s)) for t in terms}
print(importance)
```

These snippets run on their own from a clone of the repository (see Getting started).

## Output

What the code above prints:

```text
ablat                    3   -7.6857   24.0380   0.0000  0.8306
ablat + year             4   -7.6461   28.2922   4.2542  0.0990
(none)                   2  -12.6651   30.5302   6.4922  0.0323
year                     3  -11.2361   31.1388   7.1008  0.0238
ablat + alloc            5   -7.0135   32.5984   8.5604  0.0115
alloc                    4  -11.6781   36.3563  12.3183  0.0018
year + alloc             5   -9.8529   38.2772  14.2392  0.0007
ablat + year + alloc     6   -6.9206   39.8412  15.8032  0.0003
{'ablat': 0.9413905577597926, 'year': 0.12381952756662812, 'alloc': 0.014231033153845407}
```

## Results

Ranked by AICc, the best model has `ablat` as its only moderator (AICc 24.0380, weight 0.8306); the runner-up has `ablat + year` (AICc 28.2922, weight 0.0990). The summed weights are 0.9414 for `ablat`, 0.1238 for `year` and 0.0142 for `alloc`.


## How to read this

Ranked by AICc, the best of the eight models has latitude (ablat) as its only moderator (AICc 24.04, weight 0.83). The runner-up has latitude and year (28.29, weight 0.10). Summed over the models, latitude has weight 0.94, year 0.12 and allocation 0.01. With 13 trials the ranking describes these data, and the p values of the chosen model do not account for the selection.


## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
