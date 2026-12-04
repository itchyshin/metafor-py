# Peto's method for sparse trials: beta blockers after a heart attack

```{raw} html
<p class="crumb"><a href="index.html">Analysis examples</a> / Peto&#x27;s method for sparse trials: beta blockers after a heart attack</p>
```

R version of this analysis: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:yusuf1985).

Checked against R <code>metafor</code> 5.3-4: 48 values, largest difference 4.8e-14. [Details](../r-check/analyses/yusuf1985.md)

## Description

Randomised trials of a treatment for a rare outcome often report small counts, and some arms have no events at all. Pooling such
trials with an ordinary inverse-variance model on the log odds ratio is awkward, because a table with a zero cell has no finite odds ratio.
Peto's one-step method sidesteps this: for each trial it uses the difference between the observed and the expected number of events in
the treated arm, and it works when events are rare and the two arms are of similar size. In <code>metafor</code> it is `rma.peto`, and the same
estimate can be reached with `escalc(measure = "PETO")` followed by an equal-effects `rma`.

The outcome is death. The data set holds several tables of the article; this page uses the first table of oral trials (table "6"), which has 22 trials. One of them has no counts at all, so 21 trials are analysed, and three of those have no events in either arm and therefore contribute nothing to the pooled estimate. Rows of the data are not printed on this page.

## Code

1. Load the data, keep table 6, drop the trial without counts, and add the counts of patients without the event (`bi`, `di`).
2. Look at the size ratio of the two arms, because Peto's method is accurate when the arms are of similar size.
3. Fit the Peto model with `rma.peto` and read off the pooled log odds ratio, its test, and the heterogeneity statistics.
4. Back-transform to the odds ratio with `predict(..., transf = exp)`.
5. Compute the Peto effect sizes with `escalc` (no continuity correction) and fit an inverse-variance equal-effects model: the estimate is the same.
6. Draw the likelihood of the log odds ratio for each trial, scaled to equal area and unscaled.

```python
# Peto's method for sparse 2x2 tables: beta blockers after myocardial infarction (short-term oral trials)
import numpy as np
import metafor as mf

raw = mf.load_dataset("dat.yusuf1985")
t = {k: np.asarray(v) for k, v in raw.items()}

# Keep the trials of the short-term oral beta blocker table; one trial has no counts, so drop it
keep = (t["table"] == "6") & ~np.isnan(t["ai"].astype(float))
ai, n1i, ci, n2i = (t[k][keep].astype(float) for k in ("ai", "n1i", "ci", "n2i"))
trial = t["trial"][keep]
bi = n1i - ai                 # treated patients without the event
di = n2i - ci                 # control patients without the event
print(len(ai))
print(np.percentile(n1i / n2i, [0, 25, 50, 75, 100]), np.mean(n1i / n2i))   # how unbalanced are the arms?

# Fit the Peto one-step model (an equal-effects model for the log odds ratio)
fit = mf.rma_peto(ai=ai, bi=bi, ci=ci, di=di, slab=trial)
print(fit)
print(mf.predict(fit, transf=np.exp))    # pooled odds ratio with its 95% confidence interval

# The same estimate from an inverse-variance equal-effects model on the Peto effect sizes
# (add = 0: trials with no events in either arm have no usable effect size and are left out)
d2 = mf.escalc(measure="PETO", ai=ai, bi=bi, ci=ci, di=di, add=0)
fit2 = mf.rma(d2.yi, d2.vi, method="EE")
print(fit2)

# Likelihood of the log odds ratio, one curve per trial (conditional likelihood, as in llplot)
pl = mf.llplot("OR", ai=ai, bi=bi, ci=ci, di=di, scale=True, draw=True)    # equal-area curves
pl.fig.savefig("likelihood-py-scaled.png", dpi=150)
pu = mf.llplot("OR", ai=ai, bi=bi, ci=ci, di=di, scale=False, draw=True)   # unscaled curves
pu.fig.savefig("likelihood-py-unscaled.png", dpi=150)
```

These snippets run on their own from a clone of the repository (see Getting started) (Python also needs matplotlib for the figures).

## Output

What the code above prints:

```text
21
[0.91304348 0.99122807 1.03125    1.125      2.00775194] 1.0996442303266314

Equal-Effects Model (k = 21)

I^2 (total heterogeneity / total variability):  0.00%
H^2 (total variability / sampling variability): 0.64

Test for Heterogeneity: 
Q(df = 17) = 10.8275, p-val = 0.8654

Model Results (log scale):

estimate      se     zval    pval    ci.lb   ci.ub 
 -0.0692  0.1194  -0.5794  0.5623  -0.3031  0.1648 

Model Results (OR scale):

estimate   ci.lb   ci.ub 
  0.9332  0.7385  1.1792 


   pred  ci.lb  ci.ub 
 0.9332 0.7385 1.1792 


Equal-Effects Model (k = 18)

I^2 (total heterogeneity / total variability):   0.00%
H^2 (total variability / sampling variability):  0.64

Test for Heterogeneity:
Q(df = 17) = 10.8275, p-val = 0.8654

Model Results:

estimate      se     zval    pval    ci.lb   ci.ub    
 -0.0692  0.1194  -0.5794  0.5623  -0.3031  0.1648    

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1
```

## Results

### Likelihood curves

Each curve is the conditional likelihood of the log odds ratio given the margins of one trial's 2 x 2 table (Fisher's noncentral hypergeometric
distribution), drawn over the range where the trial's 99.99 percent confidence interval lies. Trials with no event in either arm carry no
information about the odds ratio and are not drawn, so 18 curves remain. A thick, dark curve is a trial with a small sampling variance; a thin, pale
curve is a small trial. A dashed or dotted curve marks a trial with a zero cell, which has a half added to each cell for the plotting window; the one that
runs off to the far left in the unscaled plots is a trial with no events in the treated arm and some in the control arm, whose likelihood keeps rising towards a log odds ratio of minus infinity.

![Python: equal-area likelihood curves](yusuf1985_files/likelihood-py-scaled.png)

*Python, `llplot("OR", scale=True)`.*

![Python: unscaled likelihood curves](yusuf1985_files/likelihood-py-unscaled.png)

*Python, `llplot("OR", scale=False)`.*

The R version of this analysis, with its own figure, is at [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:yusuf1985).

| Likelihood curves on a common grid (18 trials, 401 points from -2 to 2) | Python |
|---|---|
| unscaled: sum over trials at log OR = -0.5 | 3.08104 |
| unscaled: sum over trials at log OR = 0 | 3.52322 |
| unscaled: sum over trials at log OR = 0.5 | 2.57087 |
| unscaled: trial 1 at log OR = 0 | 0.169125 |
| unscaled: trial 5 at log OR = 0 | 0.113353 |
| unscaled: curves drawn | 18 |
| equal-area: sum over trials at log OR = -0.5 | 7.96062 |
| equal-area: sum over trials at log OR = 0 | 10.8083 |
| equal-area: sum over trials at log OR = 0.5 | 6.52609 |
| equal-area: trial 1 at log OR = 0 | 0.921388 |
| equal-area: trial 5 at log OR = 0 | 1.1467 |
| equal-area: curves drawn | 18 |

## How to read this

The pooled odds ratio is 0.933 with a 95 percent confidence interval from 0.738 to 1.179 (log scale -0.0692, standard error 0.1194, p = 0.562). Beta blockers given in the short term after a heart attack, in these trials, show no clear change in the odds of death; the interval allows both a reduction and an increase. Q = 10.83 on 17 degrees of freedom (p = 0.865) and I^2 is 0 percent. The Q statistic is below its degrees of freedom, so there is no sign of differences between trials beyond sampling variation. With very few events per trial the Q test has little power, so this is weak reassurance. The arms are close in size (the ratio of the treated to the control group size has median 1.03, ranging from 0.91 to 2.01), which is the situation where Peto's method behaves well.

Wolfgang Viechtbauer's own explanation: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:yusuf1985).

## Not yet available

- `llplot` in R supports `measure = "GEN"` and `"OR"` only; a Peto-specific likelihood plot does not exist in R or in Python.
- The R `llplot` function needs the BiasedUrn package for the noncentral hypergeometric density. That package was not installed on the machine used for this page, so the R figure and the R column of the likelihood table were produced with a base R function that computes the same conditional likelihood and applies the same plotting window; `llplot` itself was not run in R. Python computes the density inside <code>metafor</code>.

## Credit

Inspired by the Yusuf et al. (1985) page of the <code>metafor</code> project wiki (https://www.metafor-project.org/doku.php/analyses:yusuf1985); see the original for the R version. The code, the figures and the text on this page were written for this project.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
