# Crede et al. (2010): class attendance and grades

## Description

Do students who attend class more often get better grades? Crede, Roch and Kieszczynka (2010) collected correlations between class attendance
and two outcomes in college students: the grade in the class concerned, and the grade point average (GPA). The data set `dat.crede2010`
(in the metadat companion packages) has 97 correlations, one per sample: 67 with a class grade (54 studies) and 30 with GPA (24 studies).

Two things make this more than a one-line meta-analysis. First, the effect size is a correlation, so there is a choice of scale: Fisher's z
(variance stabilising, back-transformed at the end) or the raw correlation with sample-size weights, which is the Hunter and Schmidt tradition the
original authors worked in. Second, some studies report several samples, and samples from one study tend to resemble each other. A model with samples
nested in studies allows for that.

This page fits these models to the class-grade correlations in R metafor 5.3-4, metafor for Python and metafor for Julia, and repeats the main model for GPA.

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

1. Load the data and keep the samples with a class grade as the criterion. Compute Fisher's z and its sampling variance, `1 / (n - 3)`, with `escalc` (`ZCOR`).
2. Fit a random-effects model that treats all samples as independent, and express the result as a correlation with `predict` and the `transf.ztor` transformation
   (`transf_ztor` in Python and Julia).
3. Fit the three-level model with `rma.mv` (`rma_mv`): a random effect for studies and one for samples within studies. Test whether the study level is needed.
4. Fit the Hunter-Schmidt version: raw correlations (`COR`) whose variances use the average correlation (`vtype = "AV"`), weights equal to the sample sizes, and the `HS` estimator of the heterogeneity variance.
5. Add one moderator at a time to the three-level model: the type of class, and the year of the study.
6. Repeat the two- and three-level models for GPA.
7. Draw all 67 correlations in order with their intervals and the pooled value.

In Python the data are a pandas `DataFrame` (`query`, `groupby`, `assign`); in Julia they are a `DataFrame` from DataFrames.jl (`subset`, `groupby`, `combine`). The figure is drawn with base R graphics, matplotlib and Makie.

### R

```r
# Class attendance and grades in college: correlations from Crede, Roch and Kieszczynka (2010)
library(metafor)

dat <- dat.crede2010      # one row per sample: studyid, year, source, sampleid, criterion, class, ni, ri
table(dat$criterion)

# Correlations between attendance and the grade in that class, on Fisher's z scale
grade <- escalc(measure = "ZCOR", ri = ri, ni = ni, data = dat, subset = criterion == "grade")
table(table(grade$studyid))          # how many samples each study contributes

# 1. Random-effects model that treats the 67 samples as independent
res <- rma(yi, vi, data = grade)
res
predict(res, transf = transf.ztor)   # back to the correlation scale

# 2. Three-level model: samples nested in studies
res3 <- rma.mv(yi, vi, random = ~ 1 | studyid/sampleid, data = grade)
res3
predict(res3, transf = transf.ztor)
icc <- res3$sigma2[1] / sum(res3$sigma2)   # share of the heterogeneity that lies between studies

# Is the study level needed? Likelihood ratio test against a model without it
res3_nostudy <- rma.mv(yi, vi, random = ~ 1 | studyid/sampleid, sigma2 = c(0, NA), data = grade)
lrt <- anova(res3, res3_nostudy)
lrt

# 3. The Hunter-Schmidt way: raw correlations, sample-size weights
raw <- escalc(measure = "COR", ri = ri, ni = ni, data = dat, subset = criterion == "grade", vtype = "AV")
res_hs <- rma(yi, vi, weights = ni, data = raw, method = "HS")
res_hs

# 4. Moderators in the three-level model: type of class, and year of the study (in decades from 2000)
grade$decade <- (grade$year - 2000) / 10
res_class <- rma.mv(yi, vi, mods = ~ class, random = ~ 1 | studyid/sampleid, data = grade)
res_year  <- rma.mv(yi, vi, mods = ~ decade, random = ~ 1 | studyid/sampleid, data = grade)
res_class
res_year

# 5. The second criterion: attendance and grade point average
gpa <- escalc(measure = "ZCOR", ri = ri, ni = ni, data = dat, subset = criterion == "gpa")
res_gpa  <- rma(yi, vi, data = gpa)
res3_gpa <- rma.mv(yi, vi, random = ~ 1 | studyid/sampleid, data = gpa)
predict(res3_gpa, transf = transf.ztor)

# Figure: the 67 correlations in order, with their 95% intervals and the pooled value
ord <- order(grade$ri)
r   <- grade$ri[ord]
lo  <- tanh(grade$yi[ord] - qnorm(0.975) * sqrt(grade$vi[ord]))
hi  <- tanh(grade$yi[ord] + qnorm(0.975) * sqrt(grade$vi[ord]))
col <- ifelse(grade$class[ord] == "science", "#d95f02", "#1b6ca8")
pooled <- predict(res3, transf = transf.ztor)
png("correlations_R.png", width = 7, height = 7.5, units = "in", res = 200)
par(mar = c(4.5, 4.5, 1, 1))
plot(r, seq_along(r), xlim = c(-0.45, 1), pch = 19, col = col, cex = 0.8, las = 1,
     xlab = "Correlation between attendance and class grade", ylab = "Sample (ordered by correlation)")
rect(pooled$ci.lb, 0, pooled$ci.ub, 68, col = "grey85", border = NA)
abline(v = pooled$pred, lwd = 2); abline(v = 0, lty = 3)
segments(lo, seq_along(r), hi, seq_along(r), col = col)
points(r, seq_along(r), pch = 19, col = col, cex = 0.8)
legend("bottomright", c("non-science class", "science class", "three-level estimate"), col = c("#1b6ca8", "#d95f02", "black"),
       pch = c(19, 19, NA), lty = c(NA, NA, 1), lwd = c(NA, NA, 2), bty = "n")
dev.off()
```

### Python

```python
# Class attendance and grades in college: correlations from Crede, Roch and Kieszczynka (2010)
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.stats import norm
import metadat
import metafor as mf

dat = pd.DataFrame(metadat.load("dat.crede2010"))   # one row per sample: studyid, year, source, sampleid, criterion, class, ni, ri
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

### Julia

```julia
# Class attendance and grades in college: correlations from Crede, Roch and Kieszczynka (2010)
using Metafor, Metadat, DataFrames, CairoMakie
using DataFrames: nrow        # Metafor also exports a function of this name

dat = DataFrame(dat_crede2010())   # one row per sample: studyid, year, source, sampleid, criterion, class, ni, ri
combine(groupby(dat, :criterion), nrow)

# Correlations between attendance and the grade in that class, on Fisher's z scale
grade = subset(dat, :criterion => ByRow(==("grade")))
es = escalc("ZCOR"; ri = grade.ri, ni = grade.ni)
grade.yi, grade.vi = es.yi, es.vi
combine(groupby(combine(groupby(grade, :studyid), nrow => :samples), :samples), nrow => :studies)   # samples per study

# 1. Random-effects model that treats the 67 samples as independent
res = rma(grade.yi, grade.vi)
res
predict(res; transf = transf_ztor)   # back to the correlation scale

# 2. Three-level model: samples nested in studies
res3 = rma_mv(grade.yi, grade.vi; random = "~ 1 | studyid/sampleid", data = grade)
res3
predict(res3; transf = transf_ztor)
icc = res3.sigma2[1] / sum(res3.sigma2)   # share of the heterogeneity that lies between studies

# Is the study level needed? Likelihood ratio test against a model without it (NaN means "estimate this one")
res3_nostudy = rma_mv(grade.yi, grade.vi; random = "~ 1 | studyid/sampleid", sigma2 = [0.0, NaN], data = grade)
lrt = anova(res3, res3_nostudy)
lrt

# 3. The Hunter-Schmidt way: raw correlations, sample-size weights
raw = subset(dat, :criterion => ByRow(==("grade")))
es = escalc("COR"; ri = raw.ri, ni = raw.ni, vtype = "AV")
raw.yi, raw.vi = es.yi, es.vi
res_hs = rma(raw.yi, raw.vi; weights = raw.ni, method = "HS")
res_hs

# 4. Moderators in the three-level model: type of class, and year of the study (in decades from 2000)
grade.decade = (grade.year .- 2000) ./ 10
res_class = rma_mv(grade.yi, grade.vi; mods = "~ class", random = "~ 1 | studyid/sampleid", data = grade)
res_year  = rma_mv(grade.yi, grade.vi; mods = "~ decade", random = "~ 1 | studyid/sampleid", data = grade)
res_class
res_year

# 5. The second criterion: attendance and grade point average
gpa = subset(dat, :criterion => ByRow(==("gpa")))
es = escalc("ZCOR"; ri = gpa.ri, ni = gpa.ni)
gpa.yi, gpa.vi = es.yi, es.vi
res_gpa  = rma(gpa.yi, gpa.vi)
res3_gpa = rma_mv(gpa.yi, gpa.vi; random = "~ 1 | studyid/sampleid", data = gpa)
predict(res3_gpa; transf = transf_ztor)

# Figure: the 67 correlations in order, with their 95% intervals and the pooled value
s = sort(grade, :ri)
half = 1.959964 .* sqrt.(s.vi)     # 97.5th percentile of the standard normal
lo, hi = tanh.(s.yi .- half), tanh.(s.yi .+ half)
colour = [c == "science" ? "#d95f02" : "#1b6ca8" for c in s.class]
pooled = predict(res3; transf = transf_ztor)
rows = 1:nrow(s)
fig = Figure(size = (700, 750))
ax = Axis(fig[1, 1]; xlabel = "Correlation between attendance and class grade", ylabel = "Sample (ordered by correlation)",
          limits = (-0.45, 1, 0, 68))
vspan!(ax, pooled.ci_lb[1], pooled.ci_ub[1]; color = (:grey, 0.3))
vlines!(ax, pooled.pred[1]; color = :black, linewidth = 2, label = "three-level estimate")
vlines!(ax, 0; color = :black, linestyle = :dot)
rangebars!(ax, rows, lo, hi; direction = :x, color = colour)
for (cls, lab) in (("nonscience", "non-science class"), ("science", "science class"))
    m = s.class .== cls
    scatter!(ax, s.ri[m], rows[m]; color = first(colour[m]), markersize = 8, label = lab)
end
axislegend(ax; position = :rb, framevisible = false)
save("correlations_Julia.png", fig; px_per_unit = 2)
```

The scripts that produced the saved results (`crede2010.R`, `crede2010.py`, `crede2010.jl`) run these snippets and write the numbers to `results_R.json`, `results_Python.json` and `results_Julia.json`.

## Results

Attendance and class grades are clearly related. With samples nested in studies the mean correlation is 0.446 (95% interval 0.393 to 0.496);
treating the samples as independent gives 0.426 (0.376 to 0.473), and the Hunter-Schmidt analysis of raw correlations gives 0.442 (0.372 to 0.511).
The studies disagree a great deal: the 95% prediction interval for the correlation in a new sample runs from 0.02 to 0.73.
For GPA the three-level mean correlation is 0.346 (0.250 to 0.435).

### Data check

| Data check | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Samples with a class grade | 67 | 67 | 67 | 0 | ok |
| Studies they come from | 54 | 54 | 54 | 0 | ok |
| Samples from science classes | 11 | 11 | 11 | 0 | ok |
| Samples with a grade point average | 30 | 30 | 30 | 0 | ok |
| Studies they come from (GPA) | 24 | 24 | 24 | 0 | ok |
| Sum of the 67 z values | 30.203 | 30.203 | 30.203 | 4.6e-14 | ok |
| Sum of their sampling variances | 0.731315 | 0.731315 | 0.731315 | 2.2e-16 | ok |
| Sum of the raw-correlation variances | 0.453978 | 0.453978 | 0.453978 | 1.1e-16 | ok |

### Model 1: samples treated as independent (REML)

| Model 1: samples treated as independent (REML) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Mean z | 0.454688 | 0.454688 | 0.454688 | 6.7e-16 | ok |
| Standard error | 0.0300436 | 0.0300436 | 0.0300436 | 3.5e-18 | ok |
| CI lower | 0.395804 | 0.395804 | 0.395804 | 5.6e-17 | ok |
| CI upper | 0.513572 | 0.513572 | 0.513572 | 3.3e-16 | ok |
| tau^2 | 0.0511159 | 0.0511159 | 0.0511159 | 6.9e-18 | ok |
| I^2 (percent) | 93.8306 | 93.8306 | 93.8306 | 2.8e-14 | ok |
| Q statistic (66 df) | 1068.72 | 1068.72 | 1068.72 | 5.2e-12 | ok |
| Mean correlation | 0.425745 | 0.425745 | 0.425745 | 2.8e-16 | ok |
| CI lower (r) | 0.376353 | 0.376353 | 0.376353 | 5.6e-17 | ok |
| CI upper (r) | 0.472724 | 0.472724 | 0.472724 | 6.1e-16 | ok |
| Prediction interval lower (r) | 0.00766775 | 0.00766775 | 0.00766775 | 1.3e-15 | ok |
| Prediction interval upper (r) | 0.717129 | 0.717129 | 0.717129 | 1.0e-15 | ok |

### Model 2: samples nested in studies (REML)

| Model 2: samples nested in studies (REML) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Mean z | 0.479838 | 0.479838 | 0.479838 | 4.2e-11 | ok |
| Standard error | 0.0330541 | 0.0330541 | 0.0330541 | 5.8e-11 | ok |
| z value | 14.5167 | 14.5167 | 14.5167 | 2.4e-08 | ok |
| CI lower | 0.415053 | 0.415053 | 0.415053 | 7.2e-11 | ok |
| CI upper | 0.544623 | 0.544623 | 0.544623 | 1.6e-10 | ok |
| Variance between studies | 0.0375993 | 0.0375993 | 0.0375993 | 2.3e-10 | ok |
| Variance between samples within studies | 0.0158608 | 0.0158608 | 0.0158608 | 3.2e-11 | ok |
| Share of heterogeneity between studies | 0.703315 | 0.703315 | 0.703315 | 1.7e-09 | ok |
| Restricted log-likelihood | 1.30445 | 1.30445 | 1.30445 | 2.3e-14 | ok |
| Mean correlation | 0.446114 | 0.446114 | 0.446114 | 3.4e-11 | ok |
| CI lower (r) | 0.392755 | 0.392755 | 0.392755 | 6.1e-11 | ok |
| CI upper (r) | 0.49648 | 0.49648 | 0.49648 | 1.2e-10 | ok |
| Prediction interval lower (r) | 0.0220555 | 0.0220555 | 0.0220555 | 8.1e-10 | ok |
| Prediction interval upper (r) | 0.734126 | 0.734126 | 0.734126 | 4.1e-10 | ok |
| Test of the study level: likelihood ratio | 5.11485 | 5.11485 | 5.11485 | 1.2e-13 | ok |
| Test of the study level: p value | 0.0237219 | 0.0237219 | 0.0237219 | 1.7e-15 | ok |
| Model without the study level: log-likelihood | -1.25298 | -1.25298 | -1.25298 | 6.2e-14 | ok |
| Model without the study level: sample variance | 0.051116 | 0.051116 | 0.051116 | 2.4e-10 | ok |

### Model 3: Hunter-Schmidt (raw correlations, weights n)

| Model 3: Hunter-Schmidt (raw correlations, weights n) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Mean correlation | 0.441903 | 0.441903 | 0.441903 | 4.4e-16 | ok |
| Standard error | 0.0355021 | 0.0355021 | 0.0355021 | 1.4e-17 | ok |
| CI lower | 0.37232 | 0.37232 | 0.37232 | 2.8e-16 | ok |
| CI upper | 0.511486 | 0.511486 | 0.511486 | 2.2e-16 | ok |
| tau^2 | 0.0207621 | 0.0207621 | 0.0207621 | 2.8e-17 | ok |
| I^2 (percent) | 90.5719 | 90.5719 | 90.5719 | 4.3e-14 | ok |
| Q statistic (66 df) | 741.152 | 741.152 | 741.152 | 5.7e-13 | ok |

### Moderators in the three-level model

| Moderators in the three-level model | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Intercept (non-science) | 0.473182 | 0.473182 | 0.473182 | 3.9e-10 | ok |
| Slope: science against non-science | 0.0347613 | 0.0347613 | 0.0347613 | 4.1e-10 | ok |
| Slope: standard error | 0.0843124 | 0.0843124 | 0.0843124 | 3.4e-10 | ok |
| Slope: CI lower | -0.130488 | -0.130488 | -0.130488 | 1.1e-09 | ok |
| Slope: CI upper | 0.200011 | 0.200011 | 0.200011 | 2.7e-10 | ok |
| Test of the moderator (QM, 1 df) | 0.169984 | 0.169984 | 0.169984 | 5.3e-09 | ok |
| Test of the moderator: p value | 0.680126 | 0.680126 | 0.680126 | 4.8e-09 | ok |
| Intercept (year 2000) | 0.491935 | 0.491935 | 0.491935 | 4.1e-11 | ok |
| Slope: per decade | 0.0439501 | 0.0439501 | 0.0439501 | 2.0e-11 | ok |
| Slope: standard error | 0.0329401 | 0.0329401 | 0.0329401 | 1.4e-10 | ok |
| Slope: CI lower | -0.0206112 | -0.0206112 | -0.0206112 | 2.8e-10 | ok |
| Slope: CI upper | 0.108511 | 0.108511 | 0.108511 | 2.5e-10 | ok |
| Test of the moderator (QM, 1 df) | 1.78021 | 1.78021 | 1.78021 | 1.6e-08 | ok |
| Test of the moderator: p value | 0.182123 | 0.182123 | 0.182123 | 2.0e-09 | ok |

### Grade point average as the criterion (30 samples)

| Grade point average as the criterion (30 samples) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Two-level model: mean z | 0.372403 | 0.372403 | 0.372403 | 3.3e-16 | ok |
| Two-level model: tau^2 | 0.0555264 | 0.0555264 | 0.0555264 | 4.9e-17 | ok |
| Two-level model: mean correlation | 0.356092 | 0.356092 | 0.356092 | 3.3e-16 | ok |
| Three-level model: mean z | 0.361053 | 0.361053 | 0.361053 | 5.4e-12 | ok |
| Three-level model: standard error | 0.053806 | 0.053806 | 0.053806 | 1.5e-10 | ok |
| Three-level model: variance between studies | 0.0572197 | 0.0572197 | 0.0572197 | 4.5e-10 | ok |
| Three-level model: variance within studies | 0.00632888 | 0.00632888 | 0.00632888 | 7.2e-11 | ok |
| Three-level model: mean correlation | 0.346141 | 0.346141 | 0.346141 | 4.8e-12 | ok |
| CI lower (r) | 0.25017 | 0.25017 | 0.25017 | 2.7e-10 | ok |
| CI upper (r) | 0.435375 | 0.435375 | 0.435375 | 2.4e-10 | ok |
| Prediction interval lower (r) | -0.14317 | -0.14317 | -0.14317 | 1.5e-09 | ok |
| Prediction interval upper (r) | 0.699472 | 0.699472 | 0.699472 | 7.7e-10 | ok |

![The 67 correlations with class grade, in order, R](correlations_R.png)

![The 67 correlations with class grade, in order, Python](correlations_Python.png)

![The 67 correlations with class grade, in order, Julia](correlations_Julia.png)

Each line is one sample: the correlation with its 95% interval (computed on the z scale and back-transformed). The vertical line and grey band are the three-level estimate and its interval. Orange marks samples from science classes.

## Compared with R

The tables set the R 5.3-4 value beside the Python and Julia value for 71 quantities. The largest absolute difference from R in any of them is 2.4e-08;
no quantity differs by more than 1e-6. The tolerance for the check column is 1e-6.
The two-level and Hunter-Schmidt fits have closed-form or one-dimensional solutions and agree to about 1e-12. The three-level fits are found by a numerical optimiser in each language, so they agree to about 1e-8 in the estimates.

## How to read it

- **The size of the relationship.** A correlation near 0.45 is large for a predictor of college grades. It describes an association: students who attend more may differ in motivation and
  ability, so it does not say what would happen if a given student attended more.
- **Why the three-level estimate is higher.** One study contributes 9 samples and five contribute 2 each. In the independent-samples model those 19 samples count as much as 19 separate studies. The three-level model
  recognises that they share a study, gives each less weight, and the mean moves from z = 0.4547 to z = 0.4798. The standard error also grows, from 0.0300 to 0.0331.
- **Where the heterogeneity sits.** About 70 percent of the heterogeneity is between studies and the rest between samples of the same study. The likelihood ratio test of the study level
  gives 5.11 on 1 degree of freedom (p = 0.024). Because the null value of a variance lies on the edge of its range, this p value is conservative.
- **z or r.** The Hunter-Schmidt mean (0.442) is close to the back-transformed z means, as usual when correlations are moderate. Its heterogeneity variance (0.0208) is on the correlation
  scale and cannot be compared with the z-scale variances.
- **Moderators.** Neither the type of class (difference in z 0.035, p = 0.68; only 11 science samples) nor the year of the study (0.044 per decade, p = 0.18) explains the heterogeneity.
- **Not covered here.** The original authors also corrected correlations for unreliability of the measures. That step needs reliability estimates that are not in the data set.

## Not yet available

Nothing needed for this page is missing in either package. One difference in handling, tested while writing the page: in Python the result of `escalc` converts to a pandas table with `.to_pandas()`;
in Julia the result of `escalc` is not a Tables.jl table, so `DataFrame(escalc(...))` raises an error and the page assigns its `yi` and `vi` columns to the `DataFrame` instead.
In Julia, Metafor and DataFrames both export `nrow`, so the page imports the DataFrames one explicitly.

## Credit

Inspired by the Crede et al. (2010) analysis page of the metafor project (https://www.metafor-project.org/doku.php/analyses:crede2010); see the original for the R version. Reference: Crede, M., Roch, S. G. and Kieszczynka, U. M. (2010). Class attendance in college: a meta-analytic review of the relationship of class attendance with grades and student characteristics. Review of Educational Research, 80, 272-295.
