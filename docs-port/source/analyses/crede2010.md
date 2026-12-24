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

## Output

What the code above prints, once the data set has been exported from R as the comment at the top of the code says (it is not bundled with the Python package):

```text
criterion
grade    67
gpa      30
Name: count, dtype: int64
1    48
2     5
9     1
Name: count, dtype: int64

Random-Effects Model (k = 67; tau^2 estimator: REML)

tau^2 (estimated amount of total heterogeneity): 0.0511 (SE = 0.0104)
tau (square root of estimated tau^2 value):      0.2261
I^2 (total heterogeneity / total variability):   93.83%
H^2 (total variability / sampling variability):  16.21

Test for Heterogeneity:
Q(df = 66) = 1068.7213, p-val < .0001

Model Results:

estimate      se     zval    pval   ci.lb   ci.ub      
  0.4547  0.0300  15.1343  <.0001  0.3958  0.5136  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


   pred  ci.lb  ci.ub  pi.lb  pi.ub 
 0.4257 0.3764 0.4727 0.0077 0.7171 


Multivariate Meta-Analysis Model (k = 67; method: REML)

Variance Components:

            estim    sqrt  nlvls  fixed            factor 
sigma^2.1  0.0376  0.1939     54     no           studyid 
sigma^2.2  0.0159  0.1259     67     no  studyid/sampleid 

Test for Heterogeneity:
Q(df = 66) = 1068.7213, p-val < .0001

Model Results:

estimate      se     zval    pval   ci.lb   ci.ub      
  0.4798  0.0331  14.5167  <.0001  0.4151  0.5446  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


   pred  ci.lb  ci.ub  pi.lb  pi.ub 
 0.4461 0.3928 0.4965 0.0221 0.7341 


        df    AIC     BIC   AICc  logLik    LRT   pval        QE 
Full     3 3.3911  9.9601 3.7782  1.3044               1068.7213 
Reduced  2 6.5060 10.8853 6.6964 -1.2530 5.1149 0.0237 1068.7213 


Random-Effects Model (k = 67; tau^2 estimator: HS)

tau^2 (estimated amount of total heterogeneity): 0.0208 (SE = 0.0066)
tau (square root of estimated tau^2 value):      0.1441
I^2 (total heterogeneity / total variability):   90.57%
H^2 (total variability / sampling variability):  10.61

Test for Heterogeneity:
Q(df = 66) = 741.1519, p-val < .0001

Model Results:

estimate      se     zval    pval   ci.lb   ci.ub      
  0.4419  0.0355  12.4472  <.0001  0.3723  0.5115  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


Multivariate Meta-Analysis Model (k = 67; method: REML)

Variance Components:

            estim    sqrt  nlvls  fixed            factor 
sigma^2.1  0.0382  0.1954     54     no           studyid 
sigma^2.2  0.0161  0.1268     67     no  studyid/sampleid 

Test for Residual Heterogeneity:
QE(df = 65) = 1009.6949, p-val < .0001

Test of Moderators (coefficient 2):
QM(df = 1) = 0.1700, p-val = 0.6801

Model Results:

              estimate      se     zval    pval    ci.lb   ci.ub      
intrcpt         0.4732  0.0370  12.7761  <.0001   0.4006  0.5458  *** 
classscience    0.0348  0.0843   0.4123  0.6801  -0.1305  0.2000      

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


Multivariate Meta-Analysis Model (k = 67; method: REML)

Variance Components:

            estim    sqrt  nlvls  fixed            factor 
sigma^2.1  0.0369  0.1922     54     no           studyid 
sigma^2.2  0.0156  0.1247     67     no  studyid/sampleid 

Test for Residual Heterogeneity:
QE(df = 65) = 1050.5282, p-val < .0001

Test of Moderators (coefficient 2):
QM(df = 1) = 1.7802, p-val = 0.1821

Model Results:

         estimate      se     zval    pval    ci.lb   ci.ub      
intrcpt    0.4919  0.0340  14.4582  <.0001   0.4252  0.5586  *** 
decade     0.0440  0.0329   1.3342  0.1821  -0.0206  0.1085      

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


   pred  ci.lb  ci.ub   pi.lb  pi.ub 
 0.3461 0.2502 0.4354 -0.1432 0.6995 
```

## Results

Attendance and class grades are clearly related. With samples nested in studies the mean correlation is 0.446 (95% interval 0.393 to 0.496);
treating the samples as independent gives 0.426 (0.376 to 0.473), and the Hunter-Schmidt analysis of raw correlations gives 0.442 (0.372 to 0.511).
The studies disagree a great deal: the 95% prediction interval for the correlation in a new sample runs from 0.02 to 0.73.
For GPA the three-level mean correlation is 0.346 (0.250 to 0.435).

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
