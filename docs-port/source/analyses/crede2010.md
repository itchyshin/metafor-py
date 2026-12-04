# Crede et al. (2010): class attendance and grades

```{raw} html
<p class="crumb"><a href="index.html">Analysis examples</a> / Crede et al. (2010): class attendance and grades</p>
```

R version of this analysis: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:crede2010).

Checked against R <code>metafor</code> 5.3-4: 71 values, largest difference 1.6e-08. [Details](../r-check/analyses/crede2010.md)

## Description

Do students who attend class more often get better grades? Crede, Roch and Kieszczynka (2010) collected correlations between class attendance
and two outcomes in college students: the grade in the class concerned, and the grade point average (GPA). The data set `dat.crede2010`
(in the metadat collection; the source is a personal communication, so it is not shipped with <code>metafor</code> for Python and you export it from R, see the code) has 97 correlations, one per sample: 67 with a class grade (54 studies) and 30 with GPA (24 studies).

Two things make this more than a one-line meta-analysis. First, the effect size is a correlation, so there is a choice of scale: Fisher's z
(variance stabilising, back-transformed at the end) or the raw correlation with sample-size weights, which is the Hunter and Schmidt tradition the
original authors worked in. Second, some studies report several samples, and samples from one study tend to resemble each other. A model with samples
nested in studies allows for that.

## Code

1. Load the data and keep the samples with a class grade as the criterion. Compute Fisher's z and its sampling variance, `1 / (n - 3)`, with `escalc` (`ZCOR`).
2. Fit a random-effects model that treats all samples as independent, and express the result as a correlation with `predict` and the `transf.ztor` transformation
   (`transf_ztor` in Python).
3. Fit the three-level model with `rma.mv` (`rma_mv`): a random effect for studies and one for samples within studies. Test whether the study level is needed.
4. Fit the Hunter-Schmidt version: raw correlations (`COR`) whose variances use the average correlation (`vtype = "AV"`), weights equal to the sample sizes, and the `HS` estimator of the heterogeneity variance.
5. Add one moderator at a time to the three-level model: the type of class, and the year of the study.
6. Repeat the two- and three-level models for GPA.
7. Draw all 67 correlations in order with their intervals and the pooled value.

In Python the data are a pandas `DataFrame` (`query`, `groupby`, `assign`). The figure is drawn with base R graphics and matplotlib.

```python
# Class attendance and grades in college: correlations from Crede, Roch and Kieszczynka (2010)
# dat.crede2010 is not bundled (its source is a personal communication): export it once from R with
#   write.csv(metadat::dat.crede2010, "export/dat.crede2010.csv", row.names = FALSE)
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.stats import norm
import metafor as mf

dat = pd.DataFrame(mf.load_metadat("dat.crede2010", dir="export"))   # one row per sample: studyid, year, source, sampleid, criterion, class, ni, ri
print(dat["criterion"].value_counts())

# Correlations between attendance and the grade in that class, on Fisher's z scale
grade = dat.query("criterion == 'grade'").reset_index(drop=True)
grade = mf.escalc(measure="ZCOR", ri=grade["ri"], ni=grade["ni"], data=grade).to_pandas()
print(grade.groupby("studyid").size().value_counts())   # how many samples each study contributes

# 1. Random-effects model that treats the 67 samples as independent
res = mf.rma("yi", "vi", data=grade)
print(res)
print(mf.predict(res, transf=mf.transf_ztor))   # back to the correlation scale

# 2. Three-level model: samples nested in studies
res3 = mf.rma_mv("yi", "vi", random="~ 1 | studyid/sampleid", data=grade)
print(res3)
print(mf.predict(res3, transf=mf.transf_ztor))
icc = res3.sigma2[0] / np.sum(res3.sigma2)      # share of the heterogeneity that lies between studies

# Is the study level needed? Likelihood ratio test against a model without it (None means "estimate this one")
res3_nostudy = mf.rma_mv("yi", "vi", random="~ 1 | studyid/sampleid", sigma2=[0, None], data=grade)
lrt = mf.anova(res3, res3_nostudy)
print(lrt)

# 3. The Hunter-Schmidt way: raw correlations, sample-size weights
raw = dat.query("criterion == 'grade'").reset_index(drop=True)
raw = mf.escalc(measure="COR", ri=raw["ri"], ni=raw["ni"], data=raw, vtype="AV").to_pandas()
res_hs = mf.rma("yi", "vi", weights=raw["ni"], data=raw, method="HS")
print(res_hs)

# 4. Moderators in the three-level model: type of class, and year of the study (in decades from 2000)
grade = grade.assign(decade=(grade["year"] - 2000) / 10)
res_class = mf.rma_mv("yi", "vi", mods="~ class", random="~ 1 | studyid/sampleid", data=grade)
res_year = mf.rma_mv("yi", "vi", mods="~ decade", random="~ 1 | studyid/sampleid", data=grade)
print(res_class)
print(res_year)

# 5. The second criterion: attendance and grade point average
gpa = dat.query("criterion == 'gpa'").reset_index(drop=True)
gpa = mf.escalc(measure="ZCOR", ri=gpa["ri"], ni=gpa["ni"], data=gpa).to_pandas()
res_gpa = mf.rma("yi", "vi", data=gpa)
res3_gpa = mf.rma_mv("yi", "vi", random="~ 1 | studyid/sampleid", data=gpa)
print(mf.predict(res3_gpa, transf=mf.transf_ztor))

# Figure: the 67 correlations in order, with their 95% intervals and the pooled value
s = grade.sort_values("ri", kind="stable").reset_index(drop=True)
half = norm.ppf(0.975) * np.sqrt(s["vi"])
lo, hi = np.tanh(s["yi"] - half), np.tanh(s["yi"] + half)
colour = s["class"].map({"science": "#d95f02", "nonscience": "#1b6ca8"})
pooled = mf.predict(res3, transf=mf.transf_ztor)
rows = np.arange(1, len(s) + 1)
fig, ax = plt.subplots(figsize=(7, 7.5))
ax.axvspan(float(pooled.ci_lb[0]), float(pooled.ci_ub[0]), color="0.85", lw=0)
ax.axvline(float(pooled.pred[0]), color="black", lw=2, label="three-level estimate")
ax.axvline(0, color="black", ls=":", lw=1)
ax.hlines(rows, lo, hi, colors=colour, lw=1)
for cls, lab in (("nonscience", "non-science class"), ("science", "science class")):
    m = s["class"] == cls
    ax.scatter(s.loc[m, "ri"], rows[m], s=18, color=colour[m], label=lab, zorder=3)
ax.set(xlim=(-0.45, 1), xlabel="Correlation between attendance and class grade", ylabel="Sample (ordered by correlation)")
ax.legend(loc="lower right", frameon=False)
fig.tight_layout()
fig.savefig("correlations_Python.png", dpi=200)
plt.close(fig)
```

## Results

Attendance and class grades are clearly related. With samples nested in studies the mean correlation is 0.446 (95% interval 0.393 to 0.496);
treating the samples as independent gives 0.426 (0.376 to 0.473), and the Hunter-Schmidt analysis of raw correlations gives 0.442 (0.372 to 0.511).
The studies disagree a great deal: the 95% prediction interval for the correlation in a new sample runs from 0.02 to 0.73.
For GPA the three-level mean correlation is 0.346 (0.250 to 0.435).

### Data check

| Data check | Python |
|---|---|
| Samples with a class grade | 67 |
| Studies they come from | 54 |
| Samples from science classes | 11 |
| Samples with a grade point average | 30 |
| Studies they come from (GPA) | 24 |
| Sum of the 67 z values | 30.203 |
| Sum of their sampling variances | 0.731315 |
| Sum of the raw-correlation variances | 0.453978 |

### Model 1: samples treated as independent (REML)

| Model 1: samples treated as independent (REML) | Python |
|---|---|
| Mean z | 0.454688 |
| Standard error | 0.0300436 |
| CI lower | 0.395804 |
| CI upper | 0.513572 |
| tau^2 | 0.0511159 |
| I^2 (percent) | 93.8306 |
| Q statistic (66 df) | 1068.72 |
| Mean correlation | 0.425745 |
| CI lower (r) | 0.376353 |
| CI upper (r) | 0.472724 |
| Prediction interval lower (r) | 0.00766775 |
| Prediction interval upper (r) | 0.717129 |

### Model 2: samples nested in studies (REML)

| Model 2: samples nested in studies (REML) | Python |
|---|---|
| Mean z | 0.479838 |
| Standard error | 0.0330541 |
| z value | 14.5167 |
| CI lower | 0.415053 |
| CI upper | 0.544623 |
| Variance between studies | 0.0375993 |
| Variance between samples within studies | 0.0158608 |
| Share of heterogeneity between studies | 0.703315 |
| Restricted log-likelihood | 1.30445 |
| Mean correlation | 0.446114 |
| CI lower (r) | 0.392755 |
| CI upper (r) | 0.49648 |
| Prediction interval lower (r) | 0.0220555 |
| Prediction interval upper (r) | 0.734126 |
| Test of the study level: likelihood ratio | 5.11485 |
| Test of the study level: p value | 0.0237219 |
| Model without the study level: log-likelihood | -1.25298 |
| Model without the study level: sample variance | 0.051116 |

### Model 3: Hunter-Schmidt (raw correlations, weights n)

| Model 3: Hunter-Schmidt (raw correlations, weights n) | Python |
|---|---|
| Mean correlation | 0.441903 |
| Standard error | 0.0355021 |
| CI lower | 0.37232 |
| CI upper | 0.511486 |
| tau^2 | 0.0207621 |
| I^2 (percent) | 90.5719 |
| Q statistic (66 df) | 741.152 |

### Moderators in the three-level model

| Moderators in the three-level model | Python |
|---|---|
| Intercept (non-science) | 0.473182 |
| Slope: science against non-science | 0.0347613 |
| Slope: standard error | 0.0843124 |
| Slope: CI lower | -0.130488 |
| Slope: CI upper | 0.200011 |
| Test of the moderator (QM, 1 df) | 0.169984 |
| Test of the moderator: p value | 0.680126 |
| Intercept (year 2000) | 0.491935 |
| Slope: per decade | 0.0439501 |
| Slope: standard error | 0.0329401 |
| Slope: CI lower | -0.0206112 |
| Slope: CI upper | 0.108511 |
| Test of the moderator (QM, 1 df) | 1.78021 |
| Test of the moderator: p value | 0.182123 |

### Grade point average as the criterion (30 samples)

| Grade point average as the criterion (30 samples) | Python |
|---|---|
| Two-level model: mean z | 0.372403 |
| Two-level model: tau^2 | 0.0555264 |
| Two-level model: mean correlation | 0.356092 |
| Three-level model: mean z | 0.361053 |
| Three-level model: standard error | 0.053806 |
| Three-level model: variance between studies | 0.0572197 |
| Three-level model: variance within studies | 0.00632888 |
| Three-level model: mean correlation | 0.346141 |
| CI lower (r) | 0.25017 |
| CI upper (r) | 0.435375 |
| Prediction interval lower (r) | -0.14317 |
| Prediction interval upper (r) | 0.699472 |

### Figure: The 67 correlations with class grade, in order

![The 67 correlations with class grade, in order, Python](crede2010_files/correlations_Python.png)

Each line is one sample: the correlation with its 95% interval (computed on the z scale and back-transformed). The vertical line and grey band are the three-level estimate and its interval. Orange marks samples from science classes.

The R version of this analysis, with its own figure, is at [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:crede2010).

## How to read this

A correlation near 0.45 is large for a predictor of college grades. It describes an association: students who attend more may differ in motivation and ability, so it does not say what would happen if a given student attended more. One study contributes 9 samples and five contribute 2 each. In the independent-samples model those 19 samples count as much as 19 separate studies. The three-level model recognises that they share a study, gives each less weight, and the mean moves from z = 0.4547 to z = 0.4798. The standard error also grows, from 0.0300 to 0.0331.

Wolfgang Viechtbauer's own explanation: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:crede2010).

## Not yet available

Nothing needed for this page is missing in Python. One difference in handling, tested while writing the page: the result of `escalc` converts to a pandas table with `.to_pandas()`.

## Credit

Inspired by the Crede et al. (2010) analysis page of the <code>metafor</code> project (https://www.metafor-project.org/doku.php/analyses:crede2010); see the original for the R version. Reference: Crede, M., Roch, S. G. and Kieszczynka, U. M. (2010). Class attendance in college: a meta-analytic review of the relationship of class attendance with grades and student characteristics. Review of Educational Research, 80, 272-295.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
