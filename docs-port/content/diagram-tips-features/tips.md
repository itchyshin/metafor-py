## Tips for Python and Julia users

15 short tips for people who know R metafor or are meeting meta-analysis for the first time. Each snippet was run in all three languages (R metafor 5.3-4, Python metafor, Julia Metafor) and the numbers under it are the real results. Each snippet runs as it stands, in a fresh session, and prints the values listed in its table.

### Tip 1. Name columns with strings in Python and symbols in Julia

In R you write bare column names, because the data argument is searched for them. Python and Julia have no such lookup, so you pass the name as a value: a string in Python and a symbol (a colon in front of the name) in Julia. You can also pass the vectors themselves, which is handy for results computed on the fly. The same rule holds for every argument that points at a column, such as `ai`, `slab`, `mods` terms in a formula string or `cluster`. The values below are the effect size and variance of the first BCG study, and they agree across the three languages.

```python
import metafor as mf
dat = mf.escalc("RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=mf.load_dataset("dat.bcg"))
out = [dat["yi"][0], dat["vi"][0]]
print(*out)
```

```julia
using Metafor
dat = escalc("RR", ai=:tpos, bi=:tneg, ci=:cpos, di=:cneg, data=load_dataset("dat.bcg"))
out = [dat.yi[1], dat.vi[1]]
println(out)
```

R, for comparison:

```r
library(metafor)
dat <- escalc(measure="RR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg)
c(dat$yi[1], dat$vi[1])
```

| Quantity | R | Python | Julia |
|---|---:|---:|---:|
| Effect size (log risk ratio), first study | -0.889311 | -0.889311 | -0.889311 |
| Sampling variance, first study | 0.325585 | 0.325585 | 0.325585 |

Largest absolute difference from R: 0.

### Tip 2. Pick the effect size measure before the model

The `measure` argument of `escalc` decides what every later number means, so choose it first and write it down. For two-group event counts the usual choices are the log risk ratio (`RR`), the log odds ratio (`OR`) and the risk difference (`RD`). Each one answers a slightly different question, and the pooled values below are on three different scales: the first two are log ratios, the third is a raw difference in proportions. Do not compare them directly; compare their direction and size relative to their own standard errors. Switching the measure is a one-word change, and `escalc` handles the zero-cell correction for you.

```python
import metafor as mf
bcg = mf.load_dataset("dat.bcg")
out = [float(mf.rma("yi", "vi", data=mf.escalc(m, ai="tpos", bi="tneg", ci="cpos", di="cneg", data=bcg)).beta[0])
       for m in ["RR", "OR", "RD"]]
print(*out)
```

```julia
using Metafor
bcg = load_dataset("dat.bcg")
out = [rma(:yi, :vi, data=escalc(m, ai=:tpos, bi=:tneg, ci=:cpos, di=:cneg, data=bcg)).beta[1]
       for m in ["RR", "OR", "RD"]]
println(out)
```

R, for comparison:

```r
library(metafor)
sapply(c("RR", "OR", "RD"), function(m)
  coef(rma(yi, vi, data=escalc(measure=m, ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg))))
```

| Quantity | R | Python | Julia |
|---|---:|---:|---:|
| Pooled log risk ratio (RR) | -0.714532 | -0.714532 | -0.714532 |
| Pooled log odds ratio (OR) | -0.745178 | -0.745178 | -0.745178 |
| Pooled risk difference (RD) | -0.0251735 | -0.0251735 | -0.0251735 |

Largest absolute difference from R: 0.

### Tip 3. Compare heterogeneity estimators, then keep one

The default estimator of the between-study variance is restricted maximum likelihood (`REML`), a sound general choice. Other estimators, such as DerSimonian-Laird (`DL`), Paule-Mandel (`PM`) or empirical Bayes (`EB`), give slightly different values of tau squared, and with few studies the differences can matter. A quick way to see how much your conclusion depends on the estimator is to refit with several and look at the spread. Decide on one estimator before you look at the results, report it, and treat the others as a sensitivity check. The values below are the tau squared estimates for the BCG data.

```python
import metafor as mf
dat = mf.escalc("RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=mf.load_dataset("dat.bcg"))
out = [mf.rma("yi", "vi", data=dat, method=m).tau2 for m in ["DL", "REML", "ML", "PM", "EB", "HE"]]
print(*out)
```

```julia
using Metafor
dat = escalc("RR", ai=:tpos, bi=:tneg, ci=:cpos, di=:cneg, data=load_dataset("dat.bcg"))
out = [rma(:yi, :vi, data=dat, method=m).tau2 for m in ["DL", "REML", "ML", "PM", "EB", "HE"]]
println(out)
```

R, for comparison:

```r
library(metafor)
dat <- escalc(measure="RR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg)
sapply(c("DL", "REML", "ML", "PM", "EB", "HE"), function(m) rma(yi, vi, data=dat, method=m)$tau2)
```

| Quantity | R | Python | Julia |
|---|---:|---:|---:|
| tau squared, DL | 0.30876 | 0.30876 | 0.30876 |
| tau squared, REML | 0.313243 | 0.313243 | 0.313243 |
| tau squared, ML | 0.280028 | 0.280028 | 0.280028 |
| tau squared, PM | 0.318094 | 0.318094 | 0.318094 |
| tau squared, EB | 0.318069 | 0.318069 | 0.318069 |
| tau squared, HE | 0.328564 | 0.328564 | 0.328564 |

Largest absolute difference from R: 0.

### Tip 4. Write moderators as a formula string

R takes a one-sided formula such as `~ ablat`. In Python and Julia you write the same formula inside quotation marks, and the package parses it, so `mods="~ ablat + year"` works as you would expect, including `factor()` and interactions. Keep the tilde. The coefficients come back in the order of the formula, with the intercept first, and the omnibus test of the moderators sits in `QMp`. The numbers below are the intercept, the slope for absolute latitude and the p-value of the moderator test; latitude clearly explains part of the heterogeneity in this data set.

```python
import metafor as mf
dat = mf.escalc("RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=mf.load_dataset("dat.bcg"))
res = mf.rma("yi", "vi", mods="~ ablat", data=dat)
out = list(res.beta) + [res.QMp]
print(*out)
```

```julia
using Metafor
dat = escalc("RR", ai=:tpos, bi=:tneg, ci=:cpos, di=:cneg, data=load_dataset("dat.bcg"))
res = rma(:yi, :vi, mods="~ ablat", data=dat)
out = [res.beta; res.QMp]
println(out)
```

R, for comparison:

```r
library(metafor)
dat <- escalc(measure="RR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg)
res <- rma(yi, vi, mods = ~ ablat, data=dat)
c(coef(res), res$QMp)
```

| Quantity | R | Python | Julia |
|---|---:|---:|---:|
| Intercept | 0.251464 | 0.251464 | 0.251464 |
| Slope for ablat | -0.0291017 | -0.0291017 | -0.0291017 |
| p-value of the moderator test | 5.24586e-05 | 5.24586e-05 | 5.24586e-05 |

Largest absolute difference from R: 0.

### Tip 5. Get one coefficient per group with factor() and no intercept

A categorical moderator is coded as a factor inside the formula string. By default the first level becomes the reference and the other coefficients are differences from it. If you would rather read the estimate for each group directly, remove the intercept with `- 1` (in R, `~ factor(alloc) - 1`). The three values below are then the pooled log risk ratios for the groups alternate, random and systematic allocation, in alphabetical order of the levels. Check the order of the levels before you label a table: it follows the sorted level names, not the order in which the groups first appear in your data.

```python
import metafor as mf
dat = mf.escalc("RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=mf.load_dataset("dat.bcg"))
out = list(mf.rma("yi", "vi", mods="~ factor(alloc) - 1", data=dat).beta)
print(*out)
```

```julia
using Metafor
dat = escalc("RR", ai=:tpos, bi=:tneg, ci=:cpos, di=:cneg, data=load_dataset("dat.bcg"))
out = rma(:yi, :vi, mods="~ factor(alloc) - 1", data=dat).beta
println(out)
```

R, for comparison:

```r
library(metafor)
dat <- escalc(measure="RR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg)
coef(rma(yi, vi, mods = ~ factor(alloc) - 1, data=dat))
```

| Quantity | R | Python | Julia |
|---|---:|---:|---:|
| Mean for alternate allocation | -0.517956 | -0.517956 | -0.517956 |
| Mean for random allocation | -0.965774 | -0.965774 | -0.965774 |
| Mean for systematic allocation | -0.428918 | -0.428918 | -0.428918 |

Largest absolute difference from R: 0.

### Tip 6. subset= counts from 1, like R

Positions given to `subset` follow R, so the first study is number 1, not 0. This is a common trap for Python users, whose own lists start at 0. The snippet below fits the first five studies only. The count of studies and the pooled estimate show that studies 1 to 5 were used. If you mix `subset` with your own slicing, keep one convention in mind: inside metafor calls the numbering is R's, outside it is the language's. When in doubt, print `res.k` or the study labels of the fit to confirm which studies were used.

```python
import metafor as mf
dat = mf.escalc("RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=mf.load_dataset("dat.bcg"))
res = mf.rma("yi", "vi", data=dat, subset=[1, 2, 3, 4, 5])
out = [res.k, res.beta[0]]
print(*out)
```

```julia
using Metafor
dat = escalc("RR", ai=:tpos, bi=:tneg, ci=:cpos, di=:cneg, data=load_dataset("dat.bcg"))
res = rma(:yi, :vi, data=dat, subset=1:5)
out = [res.k, res.beta[1]]
println(out)
```

R, for comparison:

```r
library(metafor)
dat <- escalc(measure="RR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg)
res <- rma(yi, vi, data=dat, subset=1:5)
c(res$k, coef(res))
```

| Quantity | R | Python | Julia |
|---|---:|---:|---:|
| Number of studies used | 5 | 5 | 5 |
| Pooled log risk ratio | -1.05859 | -1.05859 | -1.05859 |

Largest absolute difference from R: 0.

### Tip 7. Missing effect sizes are dropped, and you are told

When an effect size, a variance or a moderator is missing, the study is left out of the fit, as in R, and the number of studies that remain is reported in `k`. In Python use `NaN` (or `None` in a column), in Julia `NaN` or `missing`. A warning tells you that a study was omitted; read it, because silent loss of studies changes the weights. The snippet blanks the second study and refits. The count drops from 13 to 12 and the pooled estimate moves a little. If you need to see which studies were dropped, compare the study labels of the fit with those of your data.

```python
import metafor as mf
import numpy as np
dat = mf.escalc("RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=mf.load_dataset("dat.bcg"))
yi = np.array(dat["yi"], dtype=float); yi[1] = np.nan
res = mf.rma(yi, dat["vi"])
out = [res.k, res.beta[0]]
print(*out)
```

```julia
using Metafor
dat = escalc("RR", ai=:tpos, bi=:tneg, ci=:cpos, di=:cneg, data=load_dataset("dat.bcg"))
yi = copy(dat.yi); yi[2] = NaN
res = rma(yi, dat.vi)
out = [res.k, res.beta[1]]
println(out)
```

R, for comparison:

```r
library(metafor)
dat <- escalc(measure="RR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg)
yi <- dat$yi; yi[2] <- NA
res <- rma(yi, dat$vi)
c(res$k, coef(res))
```

| Quantity | R | Python | Julia |
|---|---:|---:|---:|
| Number of studies used | 12 | 12 | 12 |
| Pooled log risk ratio | -0.654031 | -0.654031 | -0.654031 |

Largest absolute difference from R: 0.

### Tip 8. Use `test="knha"` when the number of studies is small

The default Wald test treats the estimated tau squared as if it were known, which makes confidence intervals too narrow when there are few studies. The Knapp-Hartung adjustment, requested with `test="knha"`, uses a t distribution and a corrected standard error, and it is a good default for random-effects models with a modest number of studies. The interval below is wider than the default one. The argument is spelled the same in all three languages, so this is one of the easiest habits to carry over from R.

```python
import metafor as mf
dat = mf.escalc("RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=mf.load_dataset("dat.bcg"))
res = mf.rma("yi", "vi", data=dat, test="knha")
out = [res.ci_lb[0], res.ci_ub[0]]
print(*out)
```

```julia
using Metafor
dat = escalc("RR", ai=:tpos, bi=:tneg, ci=:cpos, di=:cneg, data=load_dataset("dat.bcg"))
res = rma(:yi, :vi, data=dat, test="knha")
out = [res.ci_lb[1], res.ci_ub[1]]
println(out)
```

R, for comparison:

```r
library(metafor)
dat <- escalc(measure="RR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg)
res <- rma(yi, vi, data=dat, test="knha")
c(res$ci.lb, res$ci.ub)
```

| Quantity | R | Python | Julia |
|---|---:|---:|---:|
| Lower confidence limit | -1.10844 | -1.10844 | -1.10844 |
| Upper confidence limit | -0.320621 | -0.320621 | -0.320621 |

Largest absolute difference from R: 0.

### Tip 9. Back-transform with transf and look at the prediction interval

Pooled log ratios are hard to read, so ask `predict` to transform the results back with `transf`. In R you pass the function `exp`; in Python pass `numpy.exp`, in Julia `exp`. The result holds the pooled estimate, its confidence interval and the prediction interval, which tells you where the effect of a new study might fall. The prediction interval is usually much wider than the confidence interval when studies are heterogeneous, and reporting both gives readers a fair picture. The values below are the risk ratio, its confidence limits and its prediction limits.

```python
import metafor as mf
import numpy as np
dat = mf.escalc("RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=mf.load_dataset("dat.bcg"))
res = mf.rma("yi", "vi", data=dat)
p = mf.predict(res, transf=np.exp)
out = [p.pred[0], p.ci_lb[0], p.ci_ub[0], p.pi_lb[0], p.pi_ub[0]]
print(*out)
```

```julia
using Metafor
dat = escalc("RR", ai=:tpos, bi=:tneg, ci=:cpos, di=:cneg, data=load_dataset("dat.bcg"))
res = rma(:yi, :vi, data=dat)
p = predict(res, transf=exp)
out = [p.pred[1], p.ci_lb[1], p.ci_ub[1], p.pi_lb[1], p.pi_ub[1]]
println(out)
```

R, for comparison:

```r
library(metafor)
dat <- escalc(measure="RR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg)
res <- rma(yi, vi, data=dat)
p <- predict(res, transf=exp)
c(p$pred, p$ci.lb, p$ci.ub, p$pi.lb, p$pi.ub)
```

| Quantity | R | Python | Julia |
|---|---:|---:|---:|
| Pooled risk ratio | 0.489421 | 0.489421 | 0.489421 |
| Lower confidence limit | 0.344074 | 0.344074 | 0.344074 |
| Upper confidence limit | 0.696166 | 0.696166 | 0.696166 |
| Lower prediction limit | 0.154634 | 0.154634 | 0.154634 |
| Upper prediction limit | 1.54903 | 1.54903 | 1.54903 |

Largest absolute difference from R: 0.

### Tip 10. Draw a forest plot with matplotlib or Makie and save it

Plot functions keep their R names and return the layout they used. In Python `forest` draws with matplotlib on the current figure, so you save it the usual way with `plt.savefig`; on a server without a display, select the `Agg` backend first. In Julia `forest` draws with CairoMakie, which is loaded when first needed, so run `using CairoMakie` once (install it first) and pass `file` to save the figure. Without CairoMakie, Julia warns and returns only the layout. The numbers below are that layout: the number of rows and the left and right limits of the x axis. They agree across the languages, and the plot itself is the part to inspect by eye. Note that the Julia figure was not drawn where these numbers were produced, because CairoMakie was not installed there.

```python
import matplotlib.pyplot as plt
import metafor as mf
dat = mf.escalc("RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=mf.load_dataset("dat.bcg"))
res = mf.rma("yi", "vi", data=dat)
lay = mf.forest(res)
plt.savefig("forest.png")
out = [len(lay["rows"]), lay["xlim"][0], lay["xlim"][1]]
print(*out)
```

```julia
using Metafor
dat = escalc("RR", ai=:tpos, bi=:tneg, ci=:cpos, di=:cneg, data=load_dataset("dat.bcg"))
res = rma(:yi, :vi, data=dat)
lay = forest(res, file="forest.png")   # run `using CairoMakie` first to draw
out = [length(lay.rows), lay.xlim[1], lay.xlim[2]]
println(out)
```

R, for comparison:

```r
library(metafor)
dat <- escalc(measure="RR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg)
res <- rma(yi, vi, data=dat)
png("forest.png"); lay <- forest(res); invisible(dev.off())
c(length(lay$rows), lay$xlim)
```

| Quantity | R | Python | Julia |
|---|---:|---:|---:|
| Number of rows drawn | 13 | 13 | 13 |
| Left limit of the x axis | -4.85 | -4.85 | -4.85 |
| Right limit of the x axis | 4.12 | 4.12 | 4.12 |

Largest absolute difference from R: 0.

### Tip 11. Switch the optimiser when a multilevel model does not converge

Multilevel models fitted with `rma_mv` maximise a likelihood with a numerical optimiser. If a fit warns about convergence, or you want a check on the answer, pass a different optimiser through `control`. In R this is a list, in Python a dictionary and in Julia a named tuple. A well-behaved model gives the same variance components with any sound optimiser, and the two pairs below agree to several digits. If two optimisers disagree, suspect an over-parameterised random-effects structure rather than the software, and simplify the model. For independent estimates with a single random effect, `rma_uni` is the simpler choice.

```python
import metafor as mf
d = mf.load_dataset("dat.konstantopoulos2011")
def m(**kw): return list(mf.rma_mv("yi", "vi", random="~ 1 | district/school", data=d, **kw).sigma2)
out = m(control=dict(optimizer="nlminb")) + m(control=dict(optimizer="optim", optmethod="BFGS"))
print(*out)
```

```julia
using Metafor
d = load_dataset("dat.konstantopoulos2011")
m(; kw...) = rma_mv(:yi, :vi, random="~ 1 | district/school", data=d; kw...).sigma2
out = [m(control=(optimizer="nlminb",)); m(control=(optimizer="optim", optmethod="BFGS"))]
println(out)
```

R, for comparison:

```r
library(metafor)
m <- function(...) rma.mv(yi, vi, random = ~ 1 | district/school, data=dat.konstantopoulos2011, ...)$sigma2
c(m(control=list(optimizer="nlminb")), m(control=list(optimizer="optim", optmethod="BFGS")))
```

| Quantity | R | Python | Julia |
|---|---:|---:|---:|
| District variance, nlminb | 0.0650619 | 0.0650619 | 0.0650619 |
| School variance, nlminb | 0.0327365 | 0.0327365 | 0.0327365 |
| District variance, BFGS | 0.0650619 | 0.0650619 | 0.0650605 |
| School variance, BFGS | 0.0327365 | 0.0327365 | 0.0327305 |

Largest absolute difference from R: 6e-06.

### Tip 12. Add cluster-robust standard errors to a multilevel model

When the same district or lab contributes several effect sizes, errors within a cluster are not independent. A multilevel model addresses this through its random effects, and `robust` adds a second safeguard: standard errors that stay valid even if the variance model is only roughly right. Pass the cluster identifier as a vector: the column of your data, such as `dat$district` in R, `d["district"]` in Python and `d.district` in Julia. The call returns a new object, so keep the original fit if you still need it. The value below is the robust standard error of the overall effect in the district-and-school model.

```python
import metafor as mf
d = mf.load_dataset("dat.konstantopoulos2011")
res = mf.rma_mv("yi", "vi", random="~ 1 | district/school", data=d)
out = list(mf.robust(res, cluster=d["district"]).se)
print(*out)
```

```julia
using Metafor
d = load_dataset("dat.konstantopoulos2011")
res = rma_mv(:yi, :vi, random="~ 1 | district/school", data=d)
out = robust(res, cluster=d.district).se
println(out)
```

R, for comparison:

```r
library(metafor)
dat <- dat.konstantopoulos2011
res <- rma.mv(yi, vi, random = ~ 1 | district/school, data=dat)
robust(res, cluster=dat$district)$se
```

| Quantity | R | Python | Julia |
|---|---:|---:|---:|
| Cluster-robust standard error of the intercept | 0.0845022 | 0.0845022 | 0.0845022 |

Largest absolute difference from R: 6e-11.

### Tip 13. Move an R script over line by line

Most of a typical R script translates with three rules: dots in names become underscores (`rma.uni` becomes `rma_uni`), `TRUE`, `FALSE` and `NULL` become the language's own values, and columns are named with a string or a symbol. The call below uses a method, a Knapp-Hartung test and a 90 percent confidence level, and each argument keeps its name. Fit the model in R and in your language, and compare tau squared, I squared and the interval before you trust the rest of the script. The numbers should agree to many digits. If a call fails or differs, check the cheat sheet in this section and then report the case.

```python
import metafor as mf
dat = mf.escalc("RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=mf.load_dataset("dat.bcg"))
res = mf.rma_uni("yi", "vi", data=dat, method="DL", test="knha", level=90)
out = [res.tau2, res.I2, res.ci_lb[0], res.ci_ub[0]]
print(*out)
```

```julia
using Metafor
dat = escalc("RR", ai=:tpos, bi=:tneg, ci=:cpos, di=:cneg, data=load_dataset("dat.bcg"))
res = rma_uni(:yi, :vi, data=dat, method="DL", test="knha", level=90)
out = [res.tau2, res.I2, res.ci_lb[1], res.ci_ub[1]]
println(out)
```

R, for comparison:

```r
library(metafor)
dat <- escalc(measure="RR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg)
res <- rma.uni(yi, vi, data=dat, method="DL", test="knha", level=90)
c(res$tau2, res$I2, res$ci.lb, res$ci.ub)
```

| Quantity | R | Python | Julia |
|---|---:|---:|---:|
| tau squared | 0.30876 | 0.30876 | 0.30876 |
| I squared (%) | 92.1173 | 92.1173 | 92.1173 |
| Lower 90% confidence limit | -1.03617 | -1.03617 | -1.03617 |
| Upper 90% confidence limit | -0.392064 | -0.392064 | -0.392064 |

Largest absolute difference from R: 0.

### Tip 14. Test funnel asymmetry and fill the funnel

Two quick checks for small-study effects need only a fitted model. `regtest` runs a regression test for funnel plot asymmetry, and `trimfill` estimates how many studies might be missing on one side and adds them. Neither proves publication bias: asymmetry has other causes, such as real differences between small and large studies. Treat the output as a prompt to look harder. The values below are the p-value of the regression test and the number of studies that trim-and-fill adds. For the BCG data the test shows no clear asymmetry.

```python
import metafor as mf
dat = mf.escalc("RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=mf.load_dataset("dat.bcg"))
res = mf.rma("yi", "vi", data=dat)
out = [mf.regtest(res).pval, mf.trimfill(res).k0]
print(*out)
```

```julia
using Metafor
dat = escalc("RR", ai=:tpos, bi=:tneg, ci=:cpos, di=:cneg, data=load_dataset("dat.bcg"))
res = rma(:yi, :vi, data=dat)
out = [regtest(res).pval, trimfill(res).k0]
println(out)
```

R, for comparison:

```r
library(metafor)
dat <- escalc(measure="RR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg)
res <- rma(yi, vi, data=dat)
c(regtest(res)$pval, trimfill(res)$k0)
```

| Quantity | R | Python | Julia |
|---|---:|---:|---:|
| p-value of the regression test | 0.421785 | 0.421785 | 0.421785 |
| Studies added by trim and fill | 1 | 1 | 1 |

Largest absolute difference from R: 0.

### Tip 15. Check that no single study drives the result

A leave-one-out analysis refits the model once for each study, leaving that study out, and shows how far the pooled estimate moves. If the range is narrow, no single study dominates. If one study shifts the estimate a lot, look at it closely before you decide how to report the result. The call needs only the fitted model. The two numbers below are the smallest and largest pooled log risk ratio across the thirteen refits. Combine this with `influence`, which returns standard diagnostics such as Cook's distance, when a study looks suspicious.

```python
import metafor as mf
dat = mf.escalc("RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=mf.load_dataset("dat.bcg"))
res = mf.rma("yi", "vi", data=dat)
est = list(mf.leave1out(res)["estimate"])
out = [min(est), max(est)]
print(*out)
```

```julia
using Metafor
dat = escalc("RR", ai=:tpos, bi=:tneg, ci=:cpos, di=:cneg, data=load_dataset("dat.bcg"))
res = rma(:yi, :vi, data=dat)
est = leave1out(res).estimate
out = [minimum(est), maximum(est)]
println(out)
```

R, for comparison:

```r
library(metafor)
dat <- escalc(measure="RR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg)
res <- rma(yi, vi, data=dat)
range(leave1out(res)$estimate)
```

| Quantity | R | Python | Julia |
|---|---:|---:|---:|
| Smallest leave-one-out estimate | -0.794768 | -0.794768 | -0.794768 |
| Largest leave-one-out estimate | -0.628409 | -0.628409 | -0.628409 |

Largest absolute difference from R: 0.
