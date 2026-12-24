# Two-stage analysis versus linear mixed-effects models

```{raw} html
<p class="crumb"><a href="index.html">Tips and notes</a> / Two-stage analysis versus linear mixed-effects models</p>
```

R version of this note: [the <code>metafor</code> project tip](https://www.metafor-project.org/doku.php/tips:two_stage_analysis).

Checked against R <code>metafor</code> 5.3-4: 25 values, 5 of them above the tolerance of the check (largest difference 2.0e-05). The recorded reason is on the [details page](../r-check/notes/two-stage-analysis.md).

## Description

Longitudinal (growth curve) data, in which each person is measured repeatedly over time, are usually analysed with a linear mixed-effects model with a random intercept and a random slope for every person. The same information can be summarised in two stages: first fit a straight line to each person's own data, then combine the intercepts and slopes of all persons in a second step that respects their sampling errors. That second step is a multivariate meta-analysis, which `rma.mv()` fits with a block-diagonal sampling covariance matrix built by `bldiag()`.

The data are simulated for this page and described by `make_data.R`: 24 subjects, each measured at four time points (0, 2, 4 and 6 years after baseline), with average intercept 22, average slope 0.6, SD of the true intercepts 2.0, SD of the true slopes 0.25, correlation 0.2 between them and residual SD 1.3.

## Code

2. Stage 1: fit a regression line to each subject and keep the two coefficients and their 2 x 2 sampling covariance matrix (the residual variance of that subject times the inverse of X'X).
3. Stack the coefficients into one vector of 48 values and the 24 covariance matrices into a 48 x 48 block-diagonal matrix with `bldiag()`.
4. Stage 2: fit `rma.mv()` to the coefficients with an indicator for the type of coefficient (intercept or slope) as the only moderator, no overall intercept, and an unstructured covariance matrix (`struct = "UN"`) for the true coefficients of a subject.
5. Compare the two sets of estimates, and draw both average lines over the subject profiles.

```python
# Two-stage analysis versus a linear mixed-effects model for longitudinal data (simulated growth data)
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import metafor as mf

growth = pd.read_csv("growth.csv")     # columns: subject, age (years since baseline, 0 to 6), y; 24 subjects, 4 occasions each

# One-stage approach: random intercept and random slope per subject, REML (statsmodels takes the place of nlme)
fit_lme = smf.mixedlm("y ~ age", growth, groups="subject", re_formula="~ 1 + age").fit(reml=True)
print(fit_lme.summary())

# Stage 1: one least-squares line per subject (loop over the pieces of the data)
ids = list(dict.fromkeys(growth["subject"]))
est, blocks, s2_all = [], [], []
for sid, d in growth.groupby("subject", sort=False):
    X = np.c_[np.ones(len(d)), d["age"].to_numpy(float)]
    yy = d["y"].to_numpy(float)
    XtX_inv = np.linalg.inv(X.T @ X)
    coefs = XtX_inv @ X.T @ yy
    s2 = float(np.sum((yy - X @ coefs) ** 2) / (len(yy) - 2))     # residual variance of this subject
    est.append(coefs); s2_all.append(s2); blocks.append(s2 * XtX_inv)
est = np.concatenate(est)                                # intercept, slope, intercept, slope, ...
Vs = mf.bldiag(blocks)                                   # 48 x 48 block-diagonal sampling covariance matrix
long = dict(id=np.repeat(ids, 2), term=np.tile(["intercept", "slope"], len(ids)))

# Stage 2: multivariate meta-analysis of the 48 coefficients
# (coefficient type as the only moderator, no common intercept, unstructured covariance of the true coefficients)
fit_ts = mf.rma_mv(yi=est, V=Vs, mods="~ 0 + term", random="~ term | id", struct="UN", data=long, method="REML")
print(fit_ts)

# Residual SD as seen from stage 1: root of the average within-subject residual variance
np.sqrt(np.mean(s2_all))

# Figure: subject profiles, with the average line from each approach
fe = fit_lme.fe_params.to_numpy()
cf = np.asarray(fit_ts.beta, float).ravel()
fig, ax = plt.subplots(figsize=(7, 4.5))
for k, (sid, d) in enumerate(growth.groupby("subject", sort=False)):
    ax.plot(d["age"], d["y"], color="0.7", lw=1, label="Subjects" if k == 0 else None)
xs = np.array([0, 6.0])
ax.plot(xs, fe[0] + fe[1] * xs, color="black", lw=3, label="Mixed-effects model")
ax.plot(xs, cf[0] + cf[1] * xs, color="firebrick", lw=3, ls="--", label="Two-stage analysis")
ax.set_xlabel("Time (years since baseline)"); ax.set_ylabel("Outcome (mm)"); ax.legend(frameon=False, loc="upper left")
fig.tight_layout(); fig.savefig("two-stage_Python.png", dpi=200); plt.close(fig)
```

## Output

This code imports statsmodels, which <code>metafor</code> for Python does not install and which is not in the environment that builds this site. Install it yourself first (`python -m pip install statsmodels`) to run the code. The output below was printed by a run in a separate Python 3.13 environment that already had statsmodels 0.15.0 (NumPy 2.3.3, SciPy 1.16.2, pandas 2.3.3); nothing was installed to make it. What the code prints:

```text
           Mixed Linear Model Regression Results
============================================================
Model:               MixedLM  Dependent Variable:  y        
No. Observations:    96       Method:              REML     
No. Groups:          24       Scale:               2.0503   
Min. group size:     4        Log-Likelihood:      -204.4310
Max. group size:     4        Converged:           Yes      
Mean group size:     4.0                                    
------------------------------------------------------------
                  Coef.  Std.Err.   z    P>|z| [0.025 0.975]
------------------------------------------------------------
Intercept         22.058    0.442 49.888 0.000 21.191 22.924
age                0.557    0.088  6.334 0.000  0.384  0.729
subject Var        3.256    1.175                           
subject x age Cov  0.148    0.140                           
age Var            0.083    0.046                           
============================================================


Multivariate Meta-Analysis Model (k = 48; method: REML)

Variance Components:

outer factor: id   (nlvls = 24)
inner factor: term (nlvls = 2)

            estim    sqrt  k.lvl  fixed      level 
tau^2.1    3.2321  1.7978     24     no  intercept 
tau^2.2    0.1689  0.4109     24     no      slope 

           rho.intr  rho.slop    intr  slop 
intercept         1                 -    24 
slope       -0.0956         1      no     - 

Test for Residual Heterogeneity:
QE(df = 46) = 432.0658, p-val < .0001

Test of Moderators (coefficients 1:2):
QM(df = 2) = 3164.5008, p-val < .0001

Model Results:

               estimate      se     zval    pval    ci.lb    ci.ub      
termintercept   22.0487  0.4210  52.3749  <.0001  21.2236  22.8738  *** 
termslope        0.5663  0.1000   5.6617  <.0001   0.3702   0.7623  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1
```

## Results

### One-stage mixed-effects model (REML)

| One-stage mixed-effects model (REML) | Python |
|---|---|
| Average intercept | 22.0575 |
| Average slope | 0.556688 |
| SE of the intercept | 0.442141 |
| SE of the slope | 0.0878931 |
| SD of the subject intercepts | 1.80458 |
| SD of the subject slopes | 0.287902 |
| Correlation of intercepts and slopes | 0.285335 |
| Residual SD | 1.4319 |

### Stage 1: separate regressions

| Stage 1: separate regressions | Python |
|---|---|
| Number of subjects | 24 |
| Dimension of the block-diagonal V | 48 |
| Sum of all elements of V | 22.1439 |
| V[1, 1], variance of the first intercept | 2.17876 |
| V[1, 2], covariance within subject 1 | -0.466877 |
| Subject 1: intercept | 25.868 |
| Subject 1: slope | 0.6115 |
| Residual SD, root of the mean within-subject variance | 1.43191 |


## How to read this

The average intercept is 22.058 in the mixed model and 22.049 in the two-stage analysis, the average slope 0.557 and 0.566. The standard error of the intercept is also close (0.442 against 0.421), but the standard error of the slope is larger in the two-stage analysis (0.100 against 0.088). The SD of the true slopes is 0.411 in the two-stage analysis and 0.288 in the mixed model (the value used to simulate the data was 0.25), and the correlation even changes sign (-0.096 against 0.285). A single simulated data set cannot say which route is closer to the truth in general, but the pattern has a clear reason: stage 2 treats the sampling covariance matrix of every subject as known, while each one is based on a residual variance estimated from just two degrees of freedom (four points, two coefficients). The mixed model pools the residual variance over all subjects. The meta-analysis has no residual term, because the within-subject scatter sits inside V.


## Figures

![Subject profiles with the two average lines, drawn in Python](two-stage-analysis_files/two-stage_Python.png)

The two average lines lie almost on top of each other. The grey lines are the 24 subjects.

The R version of this note, with its own figure, is at [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/tips:two_stage_analysis).

## Not yet available

Nothing needed for this page is missing from the Python copy of <code>metafor</code>: `bldiag()`, `struct = "UN"` and a model matrix built from a formula in `mods` all ran here in Python (the scripts above). The mixed-effects model itself is not part of <code>metafor</code>: it is fitted with nlme in R and statsmodels in Python, and the two programs differ slightly in the optimiser and in how they report variance components.

## Credit

Inspired by the "Two-Stage Analysis versus Linear Mixed-Effects Models for Longitudinal Data" page of the <code>metafor</code> project documentation, [https://www.metafor-project.org/doku.php/tips:two_stage_analysis](https://www.metafor-project.org/doku.php/tips:two_stage_analysis); see the original for the R version. The idea is the same as there (one regression line per person, then `rma.mv()` with a block-diagonal `V` from `bldiag()` and an unstructured covariance for the true coefficients), so those central calls necessarily resemble the original. The data, the text, the variable names, the way stage 1 is organised and the figures were written for this project.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
