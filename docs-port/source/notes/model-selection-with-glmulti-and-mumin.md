# Model selection and multimodel inference for a meta-regression

```{raw} html
<p class="crumb"><a href="index.html">Tips and notes</a> / Model selection and multimodel inference for a meta-regression</p>
```

R version of this note: [the <code>metafor</code> project tip](https://www.metafor-project.org/doku.php/tips:model_selection_with_glmulti_and_mumin).

Checked against R <code>metafor</code> 5.3-4: 63 values, largest difference 7.8e-14. [Details](../r-check/notes/model-selection-with-glmulti-and-mumin.md)

*Related page on the same subject:* [model selection with glmulti](model-selection-with-glmulti.md), the shorter version that uses glmulti alone.


## Description

With several candidate moderators there are many possible meta-regression models, and picking one by a sequence of significance
tests tends to overstate what the data can tell. An information-theoretic alternative fits every model in a candidate set, ranks the
models by an information criterion, and then draws conclusions from the whole set: how much support each model has, how much
each moderator matters across the set, and what the coefficients and predictions are once model uncertainty is carried along.

Neither exists for Python, so **this page writes the whole procedure out by hand** in about forty lines per language, using only `rma`, `logLik` and `predict`. The steps are plain arithmetic on the fitted models, which also makes it easy to see what each number means.

## Code

1. Keep the studies with no missing value in any of the seven moderators (41 of 48). All models must be fitted to the same studies, or their likelihoods cannot be compared.
2. List all 2^7 = 128 subsets of the moderators (main effects only) and fit each model with `method = "ML"`.
3. Compute AICc for each model from its log-likelihood, and from it the difference to the best model and the Akaike weight.
4. Rank the models and look at the best ones.
5. Sum the weights of the models that contain each moderator (its importance).
6. Average the coefficients over all models with the weights, and compute a standard error that includes the disagreement between models.
7. Predict the average effect for one profile of moderator values from every model and average those predictions in the same way.

```python
# All-subsets model selection and multimodel inference for a meta-regression, written out by hand
# (48 studies on writing-to-learn interventions, 7 candidate moderators, 128 models)
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import metafor as mf

dat = mf.load_dataset("dat.bangertdrowns2004")
mods = ["length", "wic", "feedback", "info", "pers", "imag", "meta"]
dat = dat.dropna(subset=mods).reset_index(drop=True)   # every model must use the same studies
print(len(dat))

# All 2^7 = 128 subsets of the moderators (model 1 has none, model 128 has all seven)
subsets = [[m for j, m in enumerate(mods) if (i >> j) & 1] for i in range(128)]
label = [" + ".join(s) if s else "1" for s in subsets]

# Fit each model by maximum likelihood (REML likelihoods are not comparable across sets of moderators)
fits = [mf.rma("yi", "vi", mods="~ " + l, data=dat, method="ML") for l in label]

# AICc: AIC with a small-sample correction; npar counts the coefficients and tau^2
def aicc_of(fit):
    npar = len(np.ravel(fit.beta)) + 1
    return -2 * float(mf.logLik(fit)) + 2 * npar + 2 * npar * (npar + 1) / (fit.k - npar - 1)
aicc = np.array([aicc_of(f) for f in fits])

# Akaike weights: relative support for each model within this set
delta = aicc - aicc.min()
w = np.exp(-delta / 2) / np.exp(-delta / 2).sum()
order = np.argsort(aicc, kind="stable")
top10 = pd.DataFrame({"model": [label[i] for i in order], "AICc": aicc[order], "delta": delta[order], "weight": w[order]}).head(10)
print(top10)
best = fits[order[0]]
print(best)

# Importance of a moderator: the summed weight of the models that contain it
importance = pd.Series({m: sum(w[i] for i, s in enumerate(subsets) if m in s) for m in mods})
print(importance.sort_values(ascending=False))

# Model-averaged coefficients: a moderator that is not in a model has coefficient 0 (and variance 0) there
terms = ["intrcpt"] + mods
B = np.zeros((128, 8)); V = np.zeros((128, 8))
for i, s in enumerate(subsets):
    cols = [0] + [1 + mods.index(m) for m in s]
    B[i, cols] = np.ravel(fits[i].beta)
    V[i, cols] = np.ravel(fits[i].se) ** 2
avg = w @ B
# unconditional standard error (Buckland, Burnham and Augustin 1997): adds the spread of the estimates across models
avg_se = w @ np.sqrt(V + (B - avg) ** 2)
# the same idea in its later form (Burnham and Anderson 2004): average the variances, then take the root
avg_se2 = np.sqrt(w @ (V + (B - avg) ** 2))
averaged = pd.DataFrame({"estimate": avg, "se": avg_se, "se2": avg_se2, "ci.lb": avg - 1.959963984540054 * avg_se, "ci.ub": avg + 1.959963984540054 * avg_se}, index=terms)
print(averaged)

# Multimodel prediction for one profile of moderator values (our own choice of profile)
new = {"length": 10, "wic": 1, "feedback": 1, "info": 0, "pers": 1, "imag": 0, "meta": 1}
pr = np.zeros((128, 2))
for i, s in enumerate(subsets):
    p = mf.predict(fits[i], newmods=[new[m] for m in s]) if s else mf.predict(fits[i])
    pr[i] = [np.ravel(p.pred)[0], np.ravel(p.se)[0]]
mm_pred = w @ pr[:, 0]
mm_se = w @ np.sqrt(pr[:, 1] ** 2 + (pr[:, 0] - mm_pred) ** 2)
mm_se2 = np.sqrt(w @ (pr[:, 1] ** 2 + (pr[:, 0] - mm_pred) ** 2))
print(mm_pred, mm_se, mm_se2, mm_pred - 1.959963984540054 * mm_se, mm_pred + 1.959963984540054 * mm_se)

# Figures (matplotlib): AICc of all models in rank order, and the importance of each moderator
fig, ax = plt.subplots(figsize=(7, 5))
ax.plot(np.arange(1, 129), aicc[order], "o", color="black", markersize=3)
ax.axhline(aicc.min() + 2, color="black", linestyle="--", linewidth=1)
ax.set_xlabel("Model rank"); ax.set_ylabel("AICc")
fig.savefig("aicc_Python.png", dpi=150); plt.close(fig)
imp = importance.sort_values()
fig, ax = plt.subplots(figsize=(7, 5))
ax.barh(imp.index, imp.values, color="lightgray", edgecolor="black")
ax.axvline(0.8, color="black", linestyle="--", linewidth=1)
ax.set_xlim(0, 1); ax.set_xlabel("Importance (summed Akaike weight)")
fig.savefig("importance_Python.png", dpi=150); plt.close(fig)
```

## Output

What the code above prints:

```text
41
                    model       AICc     delta    weight
0                    imag  13.502247  0.000000  0.067057
1             imag + meta  13.504515  0.002267  0.066981
2         feedback + imag  14.003149  0.500902  0.052200
3           length + imag  14.130949  0.628702  0.048969
4  feedback + imag + meta  14.434335  0.932088  0.042077
5       wic + imag + meta  14.748334  1.246087  0.035963
6  feedback + pers + imag  14.986646  1.484399  0.031923
7             pers + imag  15.058191  1.555944  0.030802
8    length + imag + meta  15.210613  1.708366  0.028541
9              wic + imag  15.410733  1.908486  0.025824

Mixed-Effects Model (k = 41; tau^2 estimator: ML)

tau^2 (estimated amount of residual heterogeneity):     0.0088 (SE = 0.0084)
tau (square root of estimated tau^2 value):             0.0937
I^2 (residual heterogeneity / unaccounted variability): 20.92%
H^2 (unaccounted variability / sampling variability):   1.26
R^2 (amount of heterogeneity accounted for):            66.58%

Test for Residual Heterogeneity:
QE(df = 39) = 57.8357, p-val = 0.0265

Test of Moderators (coefficient 2):
QM(df = 1) = 9.4642, p-val = 0.0021

Model Results:

         estimate      se    zval    pval   ci.lb   ci.ub      
intrcpt    0.1439  0.0347  4.1477  <.0001  0.0759  0.2119  *** 
imag       0.4437  0.1442  3.0764  0.0021  0.1610  0.7264   ** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1

imag        0.847824
meta        0.424365
feedback    0.367132
length      0.325539
pers        0.291322
wic         0.264263
info        0.241566
dtype: float64
          estimate        se       se2     ci.lb     ci.ub
intrcpt   0.108404  0.095613  0.103105 -0.078995  0.295802
length    0.002272  0.004138  0.005019 -0.005839  0.010383
wic      -0.017004  0.039337  0.054466 -0.094103  0.060095
feedback  0.036604  0.060711  0.068926 -0.082388  0.155596
info     -0.018272  0.051631  0.079911 -0.119466  0.082922
pers      0.013244  0.044679  0.068788 -0.074324  0.100813
imag      0.351153  0.189530  0.201648 -0.020318  0.722625
meta      0.051201  0.076700  0.085290 -0.099128  0.201531
0.21517049198514854 0.08942902791155664 0.10024490861245149 0.03989281810607026 0.3904481658642268
```

## Results

### Figure: AICc of all 128 models

![Python AICc plot](model-selection-with-glmulti-and-mumin_files/aicc_Python.png)

Models in rank order, best on the left. The dashed line is 2 units above the smallest AICc.

### Figure: importance of the moderators

![Python importance plot](model-selection-with-glmulti-and-mumin_files/importance_Python.png)

The dashed line at 0.8 is a common rule of thumb for a moderator that deserves attention. It is a guide, not a test.

The R version of this note, with its own figure, is at [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/tips:model_selection_with_glmulti_and_mumin).

### Multimodel prediction

The profile is our own choice: a treatment of 10 weeks with writing in class, feedback, personal writing and metacognitive prompts, and without
informational or imaginative components (`length = 10, wic = 1, feedback = 1, info = 0, pers = 1, imag = 0, meta = 1`).

With the 1997 form of the standard error the 95% interval is 0.0399 to 0.3904.

## How to read this

All 128 models are fitted by maximum likelihood so that their AICc values can be compared, and the chosen model is refitted by REML for reporting. With 41 studies and up to 9 parameters the AICc correction matters, and a smaller AICc is better. The first figure ranks the models, and the second shows how strongly each moderator is supported, with 0.8 as a rough guide and not a test. The multimodel prediction for the chosen profile has a 95% interval of 0.0399 to 0.3904.


## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
