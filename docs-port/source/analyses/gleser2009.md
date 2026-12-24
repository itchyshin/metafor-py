# Several treatments against one control: correlated effects and a block-diagonal covariance matrix

```{raw} html
<p class="crumb"><a href="index.html">Analysis examples</a> / Several treatments against one control: correlated effects and a block-diagonal covariance matrix</p>
```

R version of this analysis: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:gleser2009).

Checked against R <code>metafor</code> 5.3-4: 76 values, largest difference 3.7e-14. [Details](../r-check/analyses/gleser2009.md)

## Description

Some trials compare more than one treatment with the same control group. The two treatment-versus-control effects from such a trial are not independent,
because they share the control arm and its sampling error. Treating them as independent double-counts the control group and understates the standard error of the pooled
effect. Gleser and Olkin (2009) describe the remedy: write down the covariance between the shared-control effects, assemble a full sampling variance-covariance matrix
that is block-diagonal across trials, and fit a model that uses the whole matrix. This page does that with `escalc`, `bldiag` and `rma.mv` for four effect measures:
the risk difference (`RD`), the log risk ratio (`RR`), the log odds ratio (`OR`) and the arcsine difference (`AS`).

The data are eight treatment-versus-control contrasts from six invented trials (events and group sizes; typed into the scripts, not taken from any publication). Trials 1 to 4
each compare one treatment (A or B) with a control. In trials 5 and 6 both treatments are compared with the same control arm, so each contributes two correlated rows.

## Code

1. Put the eight contrasts in a table, with the trial number, the treatment label and the event counts and sizes.
2. For each measure, compute `yi` and `vi` for every row with `escalc`.
3. Build the matrix `V`: the variances on the diagonal, the shared-control covariance between the two rows of trials 5 and 6, then `bldiag` over the six trials.
4. Fit the common-effect model, the model with a treatment indicator, and the model with a random trial effect, each with `V` as the sampling covariance matrix.

```python
# Trials with two treatments and one shared control: correlated effect sizes and a block-diagonal covariance matrix
import numpy as np
import pandas as pd
import metafor as mf

# Invented trials. Each row is one treatment-versus-control contrast: events and group sizes in the
# treatment arm (ai, n1i) and in the control arm (ci, n2i). Trials 5 and 6 compare A and B with the SAME control arm.
dat = pd.DataFrame(dict(study=[1, 2, 3, 4, 5, 5, 6, 6],
                        trt=["A", "A", "B", "B", "A", "B", "A", "B"],
                        ai=[20, 33, 12, 36, 28, 22, 17, 15],
                        n1i=[100, 150, 80, 200, 120, 120, 90, 90],
                        ci=[30, 45, 22, 58, 40, 40, 27, 27],
                        n2i=[100, 150, 80, 200, 120, 120, 90, 90]))

# Covariance between two contrasts of one trial: it is the sampling variance of the shared control term
def cov_shared(measure, ci, n2i):
    return {"RD": ci * (n2i - ci) / n2i**3,     # risk difference
            "RR": 1 / ci - 1 / n2i,             # log risk ratio
            "OR": 1 / ci + 1 / (n2i - ci),      # log odds ratio
            "AS": 1 / (4 * n2i)}[measure]       # arcsine difference

isB = (dat["trt"] == "B").astype(float).to_numpy()
fits, Vs = {}, {}
for m in ["RD", "RR", "OR", "AS"]:
    es = mf.escalc(m, ai=dat["ai"], n1i=dat["n1i"], ci=dat["ci"], n2i=dat["n2i"], data=dat)
    # One small matrix per trial, then bldiag() puts them on the diagonal of the full matrix
    blocks = []
    for s in np.unique(dat["study"]):
        ix = np.where(dat["study"].to_numpy() == s)[0]
        V = np.diag(np.asarray(es["vi"], dtype=float)[ix])
        if len(ix) == 2:
            V[0, 1] = V[1, 0] = cov_shared(m, dat["ci"].iloc[ix[0]], dat["n2i"].iloc[ix[0]])
        blocks.append(V)
    V = mf.bldiag(blocks)
    Vs[m] = np.asarray(V)
    fits[m] = dict(
        common=mf.rma_mv(es["yi"], V, data=es, method="FE"),                                # one effect for both treatments
        bytrt=mf.rma_mv(es["yi"], V, mods=isB, data=es, method="FE"),                       # A, and B minus A
        random=mf.rma_mv(es["yi"], V, random=["~ 1 | study"], data=es, method="REML"))     # random trial effect on top
print(fits["OR"]["common"])
```

## Output

What the code above prints:

```text
Multivariate Meta-Analysis Model (k = 8; method: FE)

Variance Components: none

Test for Heterogeneity:
Q(df = 7) = 1.8293, p-val = 0.9687

Model Results:

estimate      se     zval    pval    ci.lb    ci.ub      
 -0.5963  0.1166  -5.1141  <.0001  -0.8248  -0.3677  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1
```

## Results

The covariance between the two contrasts of trial 5 on the log odds ratio scale is 0.03750.

### RD: risk difference

| RD: risk difference | Python |
|---|---|
| trace of V (sum of the 8 variances) | 0.0264518 |
| sum of all elements of V | 0.0348221 |
| V[5,6] (trial 5, shared control) | 0.00185185 |
| V[7,8] (trial 6, shared control) | 0.00233333 |
| Common effect: estimate | -0.110019 |
| Common effect: standard error | 0.0213826 |
| Common effect: p value | 2.67169e-07 |
| Common effect: QE (7 df) | 1.66996 |
| Common effect: log-likelihood | 15.2057 |
| By treatment: Treatment A effect | -0.0918552 |
| By treatment: Treatment A effect, standard error | 0.0272678 |
| By treatment: B minus A | -0.0333142 |
| By treatment: B minus A, standard error | 0.0310348 |
| By treatment: p value of B minus A | 0.283072 |
| By treatment: QM (B minus A) | 1.15228 |
| Random trial effect: estimate | -0.110019 |
| Random trial effect: standard error | 0.0213826 |
| Random trial effect: sigma2 | 1.53039e-12 |
| Random trial effect: log-likelihood | 13.3192 |

### RR: log risk ratio

| RR: log risk ratio | Python |
|---|---|
| trace of V (sum of the 8 variances) | 0.494288 |
| sum of all elements of V | 0.579473 |
| V[5,6] (trial 5, shared control) | 0.0166667 |
| V[7,8] (trial 6, shared control) | 0.0259259 |
| Common effect: estimate | -0.447274 |
| Common effect: standard error | 0.0878008 |
| Common effect: p value | 3.50242e-07 |
| Common effect: QE (7 df) | 1.93703 |
| Common effect: log-likelihood | 3.19026 |
| By treatment: Treatment A effect | -0.363485 |
| By treatment: Treatment A effect, standard error | 0.11176 |
| By treatment: B minus A | -0.180435 |
| By treatment: B minus A, standard error | 0.148906 |
| By treatment: p value of B minus A | 0.225612 |
| By treatment: QM (B minus A) | 1.46832 |
| Random trial effect: estimate | -0.447274 |
| Random trial effect: standard error | 0.0878008 |
| Random trial effect: sigma2 | 6.26844e-12 |
| Random trial effect: log-likelihood | 2.71624 |

### OR: log odds ratio

| OR: log odds ratio | Python |
|---|---|
| trace of V (sum of the 8 variances) | 0.835194 |
| sum of all elements of V | 1.01601 |
| V[5,6] (trial 5, shared control) | 0.0375 |
| V[7,8] (trial 6, shared control) | 0.0529101 |
| Common effect: estimate | -0.59626 |
| Common effect: standard error | 0.11659 |
| Common effect: p value | 3.15162e-07 |
| Common effect: QE (7 df) | 1.8293 |
| Common effect: log-likelihood | 1.1612 |
| By treatment: Treatment A effect | -0.48866 |
| By treatment: Treatment A effect, standard error | 0.148612 |
| By treatment: B minus A | -0.220541 |
| By treatment: B minus A, standard error | 0.188882 |
| By treatment: p value of B minus A | 0.242962 |
| By treatment: QM (B minus A) | 1.36332 |
| Random trial effect: estimate | -0.59626 |
| Random trial effect: standard error | 0.11659 |
| Random trial effect: sigma2 | 4.23766e-12 |
| Random trial effect: log-likelihood | 0.97077 |

### AS: arcsine difference

| AS: arcsine difference | Python |
|---|---|
| trace of V (sum of the 8 variances) | 0.0365278 |
| sum of all elements of V | 0.04625 |
| V[5,6] (trial 5, shared control) | 0.00208333 |
| V[7,8] (trial 6, shared control) | 0.00277778 |
| Common effect: estimate | -0.128224 |
| Common effect: standard error | 0.0248452 |
| Common effect: p value | 2.45724e-07 |
| Common effect: QE (7 df) | 1.73802 |
| Common effect: log-likelihood | 13.7751 |
| By treatment: Treatment A effect | -0.106012 |
| By treatment: Treatment A effect, standard error | 0.0317821 |
| By treatment: B minus A | -0.042839 |
| By treatment: B minus A, standard error | 0.0382235 |
| By treatment: p value of B minus A | 0.262395 |
| By treatment: QM (B minus A) | 1.25608 |
| Random trial effect: estimate | -0.128224 |
| Random trial effect: standard error | 0.0248452 |
| Random trial effect: sigma2 | 2.53032e-12 |
| Random trial effect: log-likelihood | 12.0387 |

### Figure

The eight log odds ratios with 95% intervals (red: treatment A, blue: treatment B; the dashed line is the common-effect estimate). Rows from trials 5 and 6 share a control group.

![Log odds ratios of the eight contrasts, Python](gleser2009_files/fig_gleser2009_Python.png)

The R version of this analysis, with its own figure, is at [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:gleser2009).

## How to read this

The covariance for trial 5 on the log odds ratio scale is 0.0375, against variances of about 0.104 on average. Ignoring it would treat the shared control group as if it had been counted twice. On the log odds ratio scale the pooled effect is -0.596 (standard error 0.117), a risk of the event lower in treated groups. The same direction and similar significance appear on the other three scales; the numbers differ because the scales differ. B minus A is -0.221 on the log odds ratio scale with p = 0.243. With six trials, only two of which have both treatments, there is little power to separate A from B, so a large p value is not evidence that they are equal.

Wolfgang Viechtbauer's own explanation: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:gleser2009).

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
