# Numbers checked against R: Tips

```{raw} html
<p class="crumb"><a href="index.html">R checks</a> / Tips</p>
```

This page is for readers who want to see how closely the numbers of the [Tips](../tips.md) match R `metafor` 5.3-4. The lesson itself shows only the Python code and output. Each snippet below is shown in Python and in R, with the values from both.

[Back to the lesson: Tips](../tips.md)

```{raw} html
<p class="count-line" data-n="44" data-big="0" data-bad="0"><strong>Values listed on this page: 44</strong> (Python beside R, in the tables below). Largest difference 0; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```


15 short tips for people who know R <code>metafor</code> or are meeting meta-analysis for the first time. Each snippet was run in R and Python (R <code>metafor</code> 5.3-4, Python <code>metafor</code>) and the numbers under it are the real results. Each snippet runs as it stands, in a fresh session, and prints the values listed in its table.

## Tip 1. Name columns with strings

In R you write bare column names, because the data argument is searched for them. Python has no such lookup, so you pass the name as a value: a string. You can also pass the vectors themselves, which is handy for results computed on the fly. The same rule holds for every argument that points at a column, such as `ai`, `slab`, `mods` terms in a formula string or `cluster`. The values below are the effect size and variance of the first BCG study, and they agree with R.


```{raw} html
<div class="tabs" role="group" aria-label="Code in Python and R"><input type="radio" class="t-py" name="tabs-tip-1" id="tabs-tip-1-py" checked><label for="tabs-tip-1-py">Python</label><input type="radio" class="t-r" name="tabs-tip-1" id="tabs-tip-1-r"><label for="tabs-tip-1-r">R</label><div class="tabpanel p-py"><pre><code>import metafor as mf
dat = mf.escalc(&quot;RR&quot;, ai=&quot;tpos&quot;, bi=&quot;tneg&quot;, ci=&quot;cpos&quot;, di=&quot;cneg&quot;, data=mf.load_dataset(&quot;dat.bcg&quot;))
out = [dat[&quot;yi&quot;][0], dat[&quot;vi&quot;][0]]
print(*out)</code></pre></div><div class="tabpanel p-r"><pre><code>library(metafor)
dat &lt;- escalc(measure=&quot;RR&quot;, ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg)
c(dat$yi[1], dat$vi[1])</code></pre></div></div>
```



| Quantity | Python | R |
|---|---|---|
| Effect size (log risk ratio), first study | -0.889311 | -0.889311 |
| Sampling variance, first study | 0.325585 | 0.325585 |

Largest absolute difference from R: 0.

## Tip 2. Pick the effect size measure before the model

The `measure` argument of `escalc` decides what every later number means, so choose it first and write it down. For two-group event counts the usual choices are the log risk ratio (`RR`), the log odds ratio (`OR`) and the risk difference (`RD`). Each one answers a slightly different question, and the pooled values below are on three different scales: the first two are log ratios, the third is a raw difference in proportions. Do not compare them directly; compare their direction and size relative to their own standard errors. Switching the measure is a one-word change, and `escalc` handles the zero-cell correction for you.


```{raw} html
<div class="tabs" role="group" aria-label="Code in Python and R"><input type="radio" class="t-py" name="tabs-tip-2" id="tabs-tip-2-py" checked><label for="tabs-tip-2-py">Python</label><input type="radio" class="t-r" name="tabs-tip-2" id="tabs-tip-2-r"><label for="tabs-tip-2-r">R</label><div class="tabpanel p-py"><pre><code>import metafor as mf
bcg = mf.load_dataset(&quot;dat.bcg&quot;)
out = [float(mf.rma(&quot;yi&quot;, &quot;vi&quot;, data=mf.escalc(m, ai=&quot;tpos&quot;, bi=&quot;tneg&quot;, ci=&quot;cpos&quot;, di=&quot;cneg&quot;, data=bcg)).beta[0])
       for m in [&quot;RR&quot;, &quot;OR&quot;, &quot;RD&quot;]]
print(*out)</code></pre></div><div class="tabpanel p-r"><pre><code>library(metafor)
sapply(c(&quot;RR&quot;, &quot;OR&quot;, &quot;RD&quot;), function(m)
  coef(rma(yi, vi, data=escalc(measure=m, ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg))))</code></pre></div></div>
```



| Quantity | Python | R |
|---|---|---|
| Pooled log risk ratio (RR) | -0.714532 | -0.714532 |
| Pooled log odds ratio (OR) | -0.745178 | -0.745178 |
| Pooled risk difference (RD) | -0.0251735 | -0.0251735 |

Largest absolute difference from R: 0.

## Tip 3. Compare heterogeneity estimators, then keep one

The default estimator of the between-study variance is restricted maximum likelihood (`REML`), a sound general choice. Other estimators, such as DerSimonian-Laird (`DL`), Paule-Mandel (`PM`) or empirical Bayes (`EB`), give slightly different values of tau squared, and with few studies the differences can matter. A quick way to see how much your conclusion depends on the estimator is to refit with several and look at the spread. Decide on one estimator before you look at the results, report it, and treat the others as a sensitivity check. The values below are the tau squared estimates for the BCG data.


```{raw} html
<div class="tabs" role="group" aria-label="Code in Python and R"><input type="radio" class="t-py" name="tabs-tip-3" id="tabs-tip-3-py" checked><label for="tabs-tip-3-py">Python</label><input type="radio" class="t-r" name="tabs-tip-3" id="tabs-tip-3-r"><label for="tabs-tip-3-r">R</label><div class="tabpanel p-py"><pre><code>import metafor as mf
dat = mf.escalc(&quot;RR&quot;, ai=&quot;tpos&quot;, bi=&quot;tneg&quot;, ci=&quot;cpos&quot;, di=&quot;cneg&quot;, data=mf.load_dataset(&quot;dat.bcg&quot;))
out = [mf.rma(&quot;yi&quot;, &quot;vi&quot;, data=dat, method=m).tau2 for m in [&quot;DL&quot;, &quot;REML&quot;, &quot;ML&quot;, &quot;PM&quot;, &quot;EB&quot;, &quot;HE&quot;]]
print(*out)</code></pre></div><div class="tabpanel p-r"><pre><code>library(metafor)
dat &lt;- escalc(measure=&quot;RR&quot;, ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg)
sapply(c(&quot;DL&quot;, &quot;REML&quot;, &quot;ML&quot;, &quot;PM&quot;, &quot;EB&quot;, &quot;HE&quot;), function(m) rma(yi, vi, data=dat, method=m)$tau2)</code></pre></div></div>
```



| Quantity | Python | R |
|---|---|---|
| tau squared, DL | 0.30876 | 0.30876 |
| tau squared, REML | 0.313243 | 0.313243 |
| tau squared, ML | 0.280028 | 0.280028 |
| tau squared, PM | 0.318094 | 0.318094 |
| tau squared, EB | 0.318069 | 0.318069 |
| tau squared, HE | 0.328564 | 0.328564 |

Largest absolute difference from R: 0.

## Tip 4. Write moderators as a formula string

R takes a one-sided formula such as `~ ablat`. In Python you write the same formula inside quotation marks, and the package parses it, so `mods="~ ablat + year"` works as you would expect, including `factor()` and interactions. Keep the tilde. The coefficients come back in the order of the formula, with the intercept first, and the omnibus test of the moderators sits in `QMp`. The numbers below are the intercept, the slope for absolute latitude and the p-value of the moderator test; latitude clearly explains part of the heterogeneity in this data set.


```{raw} html
<div class="tabs" role="group" aria-label="Code in Python and R"><input type="radio" class="t-py" name="tabs-tip-4" id="tabs-tip-4-py" checked><label for="tabs-tip-4-py">Python</label><input type="radio" class="t-r" name="tabs-tip-4" id="tabs-tip-4-r"><label for="tabs-tip-4-r">R</label><div class="tabpanel p-py"><pre><code>import metafor as mf
dat = mf.escalc(&quot;RR&quot;, ai=&quot;tpos&quot;, bi=&quot;tneg&quot;, ci=&quot;cpos&quot;, di=&quot;cneg&quot;, data=mf.load_dataset(&quot;dat.bcg&quot;))
res = mf.rma(&quot;yi&quot;, &quot;vi&quot;, mods=&quot;~ ablat&quot;, data=dat)
out = list(res.beta) + [res.QMp]
print(*out)</code></pre></div><div class="tabpanel p-r"><pre><code>library(metafor)
dat &lt;- escalc(measure=&quot;RR&quot;, ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg)
res &lt;- rma(yi, vi, mods = ~ ablat, data=dat)
c(coef(res), res$QMp)</code></pre></div></div>
```



| Quantity | Python | R |
|---|---|---|
| Intercept | 0.251464 | 0.251464 |
| Slope for ablat | -0.0291017 | -0.0291017 |
| p-value of the moderator test | 5.24586e-05 | 5.24586e-05 |

Largest absolute difference from R: 0.

## Tip 5. Get one coefficient per group with factor() and no intercept

A categorical moderator is coded as a factor inside the formula string. By default the first level becomes the reference and the other coefficients are differences from it. If you would rather read the estimate for each group directly, remove the intercept with `- 1` (in R, `~ factor(alloc) - 1`). The three values below are then the pooled log risk ratios for the groups alternate, random and systematic allocation, in alphabetical order of the levels. Check the order of the levels before you label a table: it follows the sorted level names, not the order in which the groups first appear in your data.


```{raw} html
<div class="tabs" role="group" aria-label="Code in Python and R"><input type="radio" class="t-py" name="tabs-tip-5" id="tabs-tip-5-py" checked><label for="tabs-tip-5-py">Python</label><input type="radio" class="t-r" name="tabs-tip-5" id="tabs-tip-5-r"><label for="tabs-tip-5-r">R</label><div class="tabpanel p-py"><pre><code>import metafor as mf
dat = mf.escalc(&quot;RR&quot;, ai=&quot;tpos&quot;, bi=&quot;tneg&quot;, ci=&quot;cpos&quot;, di=&quot;cneg&quot;, data=mf.load_dataset(&quot;dat.bcg&quot;))
out = list(mf.rma(&quot;yi&quot;, &quot;vi&quot;, mods=&quot;~ factor(alloc) - 1&quot;, data=dat).beta)
print(*out)</code></pre></div><div class="tabpanel p-r"><pre><code>library(metafor)
dat &lt;- escalc(measure=&quot;RR&quot;, ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg)
coef(rma(yi, vi, mods = ~ factor(alloc) - 1, data=dat))</code></pre></div></div>
```



| Quantity | Python | R |
|---|---|---|
| Mean for alternate allocation | -0.517956 | -0.517956 |
| Mean for random allocation | -0.965774 | -0.965774 |
| Mean for systematic allocation | -0.428918 | -0.428918 |

Largest absolute difference from R: 0.

## Tip 6. subset= counts from 1, like R

Positions given to `subset` follow R, so the first study is number 1, not 0. This is a common trap for Python users, whose own lists start at 0. The snippet below fits the first five studies only. The count of studies and the pooled estimate show that studies 1 to 5 were used. If you mix `subset` with your own slicing, keep one convention in mind: inside <code>metafor</code> calls the numbering is R's, outside it is the language's. When in doubt, print `res.k` or the study labels of the fit to confirm which studies were used.


```{raw} html
<div class="tabs" role="group" aria-label="Code in Python and R"><input type="radio" class="t-py" name="tabs-tip-6" id="tabs-tip-6-py" checked><label for="tabs-tip-6-py">Python</label><input type="radio" class="t-r" name="tabs-tip-6" id="tabs-tip-6-r"><label for="tabs-tip-6-r">R</label><div class="tabpanel p-py"><pre><code>import metafor as mf
dat = mf.escalc(&quot;RR&quot;, ai=&quot;tpos&quot;, bi=&quot;tneg&quot;, ci=&quot;cpos&quot;, di=&quot;cneg&quot;, data=mf.load_dataset(&quot;dat.bcg&quot;))
res = mf.rma(&quot;yi&quot;, &quot;vi&quot;, data=dat, subset=[1, 2, 3, 4, 5])
out = [res.k, res.beta[0]]
print(*out)</code></pre></div><div class="tabpanel p-r"><pre><code>library(metafor)
dat &lt;- escalc(measure=&quot;RR&quot;, ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg)
res &lt;- rma(yi, vi, data=dat, subset=1:5)
c(res$k, coef(res))</code></pre></div></div>
```



| Quantity | Python | R |
|---|---|---|
| Number of studies used | 5 | 5 |
| Pooled log risk ratio | -1.05859 | -1.05859 |

Largest absolute difference from R: 0.

## Tip 7. Missing effect sizes are dropped, and you are told

When an effect size, a variance or a moderator is missing, the study is left out of the fit, as in R, and the number of studies that remain is reported in `k`. In Python use `NaN` (or `None` in a column). A warning tells you that a study was omitted; read it, because silent loss of studies changes the weights. The snippet blanks the second study and refits. The count drops from 13 to 12 and the pooled estimate moves a little. If you need to see which studies were dropped, compare the study labels of the fit with those of your data.


```{raw} html
<div class="tabs" role="group" aria-label="Code in Python and R"><input type="radio" class="t-py" name="tabs-tip-7" id="tabs-tip-7-py" checked><label for="tabs-tip-7-py">Python</label><input type="radio" class="t-r" name="tabs-tip-7" id="tabs-tip-7-r"><label for="tabs-tip-7-r">R</label><div class="tabpanel p-py"><pre><code>import metafor as mf
import numpy as np
dat = mf.escalc(&quot;RR&quot;, ai=&quot;tpos&quot;, bi=&quot;tneg&quot;, ci=&quot;cpos&quot;, di=&quot;cneg&quot;, data=mf.load_dataset(&quot;dat.bcg&quot;))
yi = np.array(dat[&quot;yi&quot;], dtype=float); yi[1] = np.nan
res = mf.rma(yi, dat[&quot;vi&quot;])
out = [res.k, res.beta[0]]
print(*out)</code></pre></div><div class="tabpanel p-r"><pre><code>library(metafor)
dat &lt;- escalc(measure=&quot;RR&quot;, ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg)
yi &lt;- dat$yi; yi[2] &lt;- NA
res &lt;- rma(yi, dat$vi)
c(res$k, coef(res))</code></pre></div></div>
```



| Quantity | Python | R |
|---|---|---|
| Number of studies used | 12 | 12 |
| Pooled log risk ratio | -0.654031 | -0.654031 |

Largest absolute difference from R: 0.

## Tip 8. Use test="knha" when the number of studies is small

The default Wald test treats the estimated tau squared as if it were known, which makes confidence intervals too narrow when there are few studies. The Knapp-Hartung adjustment, requested with `test="knha"`, uses a t distribution and a corrected standard error, and it is a good default for random-effects models with a modest number of studies. The interval below is wider than the default one. The argument is spelled the same in R and Python, so this is one of the easiest habits to carry over from R.


```{raw} html
<div class="tabs" role="group" aria-label="Code in Python and R"><input type="radio" class="t-py" name="tabs-tip-8" id="tabs-tip-8-py" checked><label for="tabs-tip-8-py">Python</label><input type="radio" class="t-r" name="tabs-tip-8" id="tabs-tip-8-r"><label for="tabs-tip-8-r">R</label><div class="tabpanel p-py"><pre><code>import metafor as mf
dat = mf.escalc(&quot;RR&quot;, ai=&quot;tpos&quot;, bi=&quot;tneg&quot;, ci=&quot;cpos&quot;, di=&quot;cneg&quot;, data=mf.load_dataset(&quot;dat.bcg&quot;))
res = mf.rma(&quot;yi&quot;, &quot;vi&quot;, data=dat, test=&quot;knha&quot;)
out = [res.ci_lb[0], res.ci_ub[0]]
print(*out)</code></pre></div><div class="tabpanel p-r"><pre><code>library(metafor)
dat &lt;- escalc(measure=&quot;RR&quot;, ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg)
res &lt;- rma(yi, vi, data=dat, test=&quot;knha&quot;)
c(res$ci.lb, res$ci.ub)</code></pre></div></div>
```



| Quantity | Python | R |
|---|---|---|
| Lower confidence limit | -1.10844 | -1.10844 |
| Upper confidence limit | -0.320621 | -0.320621 |

Largest absolute difference from R: 0.

## Tip 9. Back-transform with transf and look at the prediction interval

Pooled log ratios are hard to read, so ask `predict` to transform the results back with `transf`. In R you pass the function `exp`; in Python pass `numpy.exp`. The result holds the pooled estimate, its confidence interval and the prediction interval, which tells you where the effect of a new study might fall. The prediction interval is usually much wider than the confidence interval when studies are heterogeneous, and reporting both gives readers a fair picture. The values below are the risk ratio, its confidence limits and its prediction limits.


```{raw} html
<div class="tabs" role="group" aria-label="Code in Python and R"><input type="radio" class="t-py" name="tabs-tip-9" id="tabs-tip-9-py" checked><label for="tabs-tip-9-py">Python</label><input type="radio" class="t-r" name="tabs-tip-9" id="tabs-tip-9-r"><label for="tabs-tip-9-r">R</label><div class="tabpanel p-py"><pre><code>import metafor as mf
import numpy as np
dat = mf.escalc(&quot;RR&quot;, ai=&quot;tpos&quot;, bi=&quot;tneg&quot;, ci=&quot;cpos&quot;, di=&quot;cneg&quot;, data=mf.load_dataset(&quot;dat.bcg&quot;))
res = mf.rma(&quot;yi&quot;, &quot;vi&quot;, data=dat)
p = mf.predict(res, transf=np.exp)
out = [p.pred[0], p.ci_lb[0], p.ci_ub[0], p.pi_lb[0], p.pi_ub[0]]
print(*out)</code></pre></div><div class="tabpanel p-r"><pre><code>library(metafor)
dat &lt;- escalc(measure=&quot;RR&quot;, ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg)
res &lt;- rma(yi, vi, data=dat)
p &lt;- predict(res, transf=exp)
c(p$pred, p$ci.lb, p$ci.ub, p$pi.lb, p$pi.ub)</code></pre></div></div>
```



| Quantity | Python | R |
|---|---|---|
| Pooled risk ratio | 0.489421 | 0.489421 |
| Lower confidence limit | 0.344074 | 0.344074 |
| Upper confidence limit | 0.696166 | 0.696166 |
| Lower prediction limit | 0.154634 | 0.154634 |
| Upper prediction limit | 1.54903 | 1.54903 |

Largest absolute difference from R: 0.

## Tip 10. Draw a forest plot with matplotlib and save it

Plot functions keep their R names and return the layout they used. In Python `forest` draws with matplotlib on the current figure, so you save it the usual way with `plt.savefig`; on a server without a display, select the `Agg` backend first. The numbers below are that layout: the number of rows and the left and right limits of the x axis. They agree with R, and the plot itself is the part to inspect by eye.


```{raw} html
<div class="tabs" role="group" aria-label="Code in Python and R"><input type="radio" class="t-py" name="tabs-tip-10" id="tabs-tip-10-py" checked><label for="tabs-tip-10-py">Python</label><input type="radio" class="t-r" name="tabs-tip-10" id="tabs-tip-10-r"><label for="tabs-tip-10-r">R</label><div class="tabpanel p-py"><pre><code>import matplotlib.pyplot as plt
import metafor as mf
dat = mf.escalc(&quot;RR&quot;, ai=&quot;tpos&quot;, bi=&quot;tneg&quot;, ci=&quot;cpos&quot;, di=&quot;cneg&quot;, data=mf.load_dataset(&quot;dat.bcg&quot;))
res = mf.rma(&quot;yi&quot;, &quot;vi&quot;, data=dat)
lay = mf.forest(res)
plt.savefig(&quot;forest.png&quot;)
out = [len(lay[&quot;rows&quot;]), lay[&quot;xlim&quot;][0], lay[&quot;xlim&quot;][1]]
print(*out)</code></pre></div><div class="tabpanel p-r"><pre><code>library(metafor)
dat &lt;- escalc(measure=&quot;RR&quot;, ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg)
res &lt;- rma(yi, vi, data=dat)
png(&quot;forest.png&quot;); lay &lt;- forest(res); invisible(dev.off())
c(length(lay$rows), lay$xlim)</code></pre></div></div>
```



| Quantity | Python | R |
|---|---|---|
| Number of rows drawn | 13 | 13 |
| Left limit of the x axis | -4.85 | -4.85 |
| Right limit of the x axis | 4.12 | 4.12 |

Largest absolute difference from R: 0.

## Tip 11. Switch the optimiser when a multilevel model does not converge

Multilevel models fitted with `rma_mv` maximise a likelihood with a numerical optimiser. If a fit warns about convergence, or you want a check on the answer, pass a different optimiser through `control`. In R this is a list and in Python a dictionary. A well-behaved model gives the same variance components with any sound optimiser, and the two pairs below agree to several digits. If two optimisers disagree, suspect an over-parameterised random-effects structure rather than the software, and simplify the model. For independent estimates with a single random effect, `rma_uni` is the simpler choice.


```{raw} html
<div class="tabs" role="group" aria-label="Code in Python and R"><input type="radio" class="t-py" name="tabs-tip-11" id="tabs-tip-11-py" checked><label for="tabs-tip-11-py">Python</label><input type="radio" class="t-r" name="tabs-tip-11" id="tabs-tip-11-r"><label for="tabs-tip-11-r">R</label><div class="tabpanel p-py"><pre><code>import metafor as mf
d = mf.load_dataset(&quot;dat.konstantopoulos2011&quot;)
def m(**kw): return list(mf.rma_mv(&quot;yi&quot;, &quot;vi&quot;, random=&quot;~ 1 | district/school&quot;, data=d, **kw).sigma2)
out = m(control=dict(optimizer=&quot;nlminb&quot;)) + m(control=dict(optimizer=&quot;optim&quot;, optmethod=&quot;BFGS&quot;))
print(*out)</code></pre></div><div class="tabpanel p-r"><pre><code>library(metafor)
m &lt;- function(...) rma.mv(yi, vi, random = ~ 1 | district/school, data=dat.konstantopoulos2011, ...)$sigma2
c(m(control=list(optimizer=&quot;nlminb&quot;)), m(control=list(optimizer=&quot;optim&quot;, optmethod=&quot;BFGS&quot;)))</code></pre></div></div>
```



| Quantity | Python | R |
|---|---|---|
| District variance, nlminb | 0.0650619 | 0.0650619 |
| School variance, nlminb | 0.0327365 | 0.0327365 |
| District variance, BFGS | 0.0650619 | 0.0650619 |
| School variance, BFGS | 0.0327365 | 0.0327365 |

Largest absolute difference from R: 6e-09.

## Tip 12. Add cluster-robust standard errors to a multilevel model

When the same district or lab contributes several effect sizes, errors within a cluster are not independent. A multilevel model addresses this through its random effects, and `robust` adds a second safeguard: standard errors that stay valid even if the variance model is only roughly right. Pass the cluster identifier as a vector: the column of your data, such as `dat$district` in R and `d["district"]` in Python. The call returns a new object, so keep the original fit if you still need it. The value below is the robust standard error of the overall effect in the district-and-school model.


```{raw} html
<div class="tabs" role="group" aria-label="Code in Python and R"><input type="radio" class="t-py" name="tabs-tip-12" id="tabs-tip-12-py" checked><label for="tabs-tip-12-py">Python</label><input type="radio" class="t-r" name="tabs-tip-12" id="tabs-tip-12-r"><label for="tabs-tip-12-r">R</label><div class="tabpanel p-py"><pre><code>import metafor as mf
d = mf.load_dataset(&quot;dat.konstantopoulos2011&quot;)
res = mf.rma_mv(&quot;yi&quot;, &quot;vi&quot;, random=&quot;~ 1 | district/school&quot;, data=d)
out = list(mf.robust(res, cluster=d[&quot;district&quot;]).se)
print(*out)</code></pre></div><div class="tabpanel p-r"><pre><code>library(metafor)
dat &lt;- dat.konstantopoulos2011
res &lt;- rma.mv(yi, vi, random = ~ 1 | district/school, data=dat)
robust(res, cluster=dat$district)$se</code></pre></div></div>
```



| Quantity | Python | R |
|---|---|---|
| Cluster-robust standard error of the intercept | 0.0845022 | 0.0845022 |

Largest absolute difference from R: 6e-11.

## Tip 13. Move an R script over line by line

Most of a typical R script translates with three rules: dots in names become underscores (`rma.uni` becomes `rma_uni`), `TRUE`, `FALSE` and `NULL` become the language's own values, and columns are named with a string. The call below uses a method, a Knapp-Hartung test and a 90 percent confidence level, and each argument keeps its name. Fit the model in R and in your language, and compare tau squared, I squared and the interval before you trust the rest of the script. The numbers should agree to many digits. If a call fails or differs, check the cheat sheet in this section and then report the case.


```{raw} html
<div class="tabs" role="group" aria-label="Code in Python and R"><input type="radio" class="t-py" name="tabs-tip-13" id="tabs-tip-13-py" checked><label for="tabs-tip-13-py">Python</label><input type="radio" class="t-r" name="tabs-tip-13" id="tabs-tip-13-r"><label for="tabs-tip-13-r">R</label><div class="tabpanel p-py"><pre><code>import metafor as mf
dat = mf.escalc(&quot;RR&quot;, ai=&quot;tpos&quot;, bi=&quot;tneg&quot;, ci=&quot;cpos&quot;, di=&quot;cneg&quot;, data=mf.load_dataset(&quot;dat.bcg&quot;))
res = mf.rma_uni(&quot;yi&quot;, &quot;vi&quot;, data=dat, method=&quot;DL&quot;, test=&quot;knha&quot;, level=90)
out = [res.tau2, res.I2, res.ci_lb[0], res.ci_ub[0]]
print(*out)</code></pre></div><div class="tabpanel p-r"><pre><code>library(metafor)
dat &lt;- escalc(measure=&quot;RR&quot;, ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg)
res &lt;- rma.uni(yi, vi, data=dat, method=&quot;DL&quot;, test=&quot;knha&quot;, level=90)
c(res$tau2, res$I2, res$ci.lb, res$ci.ub)</code></pre></div></div>
```



| Quantity | Python | R |
|---|---|---|
| tau squared | 0.30876 | 0.30876 |
| I squared (%) | 92.1173 | 92.1173 |
| Lower 90% confidence limit | -1.03617 | -1.03617 |
| Upper 90% confidence limit | -0.392064 | -0.392064 |

Largest absolute difference from R: 0.

## Tip 14. Test funnel asymmetry and fill the funnel

Two quick checks for small-study effects need only a fitted model. `regtest` runs a regression test for funnel plot asymmetry, and `trimfill` estimates how many studies might be missing on one side and adds them. Neither proves publication bias: asymmetry has other causes, such as real differences between small and large studies. Treat the output as a prompt to look harder. The values below are the p-value of the regression test and the number of studies that trim-and-fill adds. For the BCG data the test shows no clear asymmetry.


```{raw} html
<div class="tabs" role="group" aria-label="Code in Python and R"><input type="radio" class="t-py" name="tabs-tip-14" id="tabs-tip-14-py" checked><label for="tabs-tip-14-py">Python</label><input type="radio" class="t-r" name="tabs-tip-14" id="tabs-tip-14-r"><label for="tabs-tip-14-r">R</label><div class="tabpanel p-py"><pre><code>import metafor as mf
dat = mf.escalc(&quot;RR&quot;, ai=&quot;tpos&quot;, bi=&quot;tneg&quot;, ci=&quot;cpos&quot;, di=&quot;cneg&quot;, data=mf.load_dataset(&quot;dat.bcg&quot;))
res = mf.rma(&quot;yi&quot;, &quot;vi&quot;, data=dat)
out = [mf.regtest(res).pval, mf.trimfill(res).k0]
print(*out)</code></pre></div><div class="tabpanel p-r"><pre><code>library(metafor)
dat &lt;- escalc(measure=&quot;RR&quot;, ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg)
res &lt;- rma(yi, vi, data=dat)
c(regtest(res)$pval, trimfill(res)$k0)</code></pre></div></div>
```



| Quantity | Python | R |
|---|---|---|
| p-value of the regression test | 0.421785 | 0.421785 |
| Studies added by trim and fill | 1 | 1 |

Largest absolute difference from R: 0.

## Tip 15. Check that no single study drives the result

A leave-one-out analysis refits the model once for each study, leaving that study out, and shows how far the pooled estimate moves. If the range is narrow, no single study dominates. If one study shifts the estimate a lot, look at it closely before you decide how to report the result. The call needs only the fitted model. The two numbers below are the smallest and largest pooled log risk ratio across the thirteen refits. Combine this with `influence`, which returns standard diagnostics such as Cook's distance, when a study looks suspicious.


```{raw} html
<div class="tabs" role="group" aria-label="Code in Python and R"><input type="radio" class="t-py" name="tabs-tip-15" id="tabs-tip-15-py" checked><label for="tabs-tip-15-py">Python</label><input type="radio" class="t-r" name="tabs-tip-15" id="tabs-tip-15-r"><label for="tabs-tip-15-r">R</label><div class="tabpanel p-py"><pre><code>import metafor as mf
dat = mf.escalc(&quot;RR&quot;, ai=&quot;tpos&quot;, bi=&quot;tneg&quot;, ci=&quot;cpos&quot;, di=&quot;cneg&quot;, data=mf.load_dataset(&quot;dat.bcg&quot;))
res = mf.rma(&quot;yi&quot;, &quot;vi&quot;, data=dat)
est = list(mf.leave1out(res)[&quot;estimate&quot;])
out = [min(est), max(est)]
print(*out)</code></pre></div><div class="tabpanel p-r"><pre><code>library(metafor)
dat &lt;- escalc(measure=&quot;RR&quot;, ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg)
res &lt;- rma(yi, vi, data=dat)
range(leave1out(res)$estimate)</code></pre></div></div>
```



| Quantity | Python | R |
|---|---|---|
| Smallest leave-one-out estimate | -0.794768 | -0.794768 |
| Largest leave-one-out estimate | -0.628409 | -0.628409 |

Largest absolute difference from R: 0.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```

