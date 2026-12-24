# Tips

Checked against R <code>metafor</code> 5.3-4: 44 values, largest difference 0. [Details](r-check/tips.md)

Fifteen short tips for using <code>metafor</code> in Python. Each tip has a snippet that runs on a data set that ships with the package (mostly the 13 BCG vaccine trials, `dat.bcg`), the output the snippet prints, and a note on how to read that output. The snippets are short on purpose: copy one, change the data, and look at the printed numbers.

## Tip 1. Name columns with strings

Pass the name of a column as a string, for example `ai="tpos"`, and give the table with `data=`. You can also pass the vectors themselves, which is handy for values computed on the fly. The same holds for every argument that points at a column, such as `ai`, `slab`, the terms of a `mods` formula or `cluster`.

```python
import metafor as mf
dat = mf.escalc("RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=mf.load_dataset("dat.bcg"))
out = [dat["yi"][0], dat["vi"][0]]
print(*out)
```

What it prints:

```text
-0.8893113339202054 0.32558476500396133
```

*How to read this.* The two numbers are the log risk ratio (-0.8893) and its sampling variance (0.3256) of the first BCG trial.

## Tip 2. Pick the effect size measure before the model

The `measure` argument of `escalc` decides what every later number means, so choose it first and write it down. For two-group event counts the usual choices are the log risk ratio (`RR`), the log odds ratio (`OR`) and the risk difference (`RD`). Switching is a one-word change, and `escalc` handles zero cells for you.

```python
import metafor as mf
bcg = mf.load_dataset("dat.bcg")
out = [float(mf.rma("yi", "vi", data=mf.escalc(m, ai="tpos", bi="tneg", ci="cpos", di="cneg", data=bcg)).beta[0])
       for m in ["RR", "OR", "RD"]]
print(*out)
```

What it prints:

```text
-0.7145323483651012 -0.7451777718370627 -0.025173500036728885
```

*How to read this.* The pooled values are -0.7145 (log risk ratio), -0.7452 (log odds ratio) and -0.0252 (risk difference). The first two are logs of ratios and the third is a difference of proportions, so compare their direction and precision, not their size.

## Tip 3. Compare heterogeneity estimators, then keep one

The default estimator of the between-study variance is restricted maximum likelihood (`REML`). DerSimonian-Laird (`DL`), maximum likelihood (`ML`), Paule-Mandel (`PM`), empirical Bayes (`EB`) and Hedges (`HE`) give slightly different values of tau squared. Refit with several to see how much the conclusion depends on the choice, decide on one before you look at the results, and treat the others as a sensitivity check.

```python
import metafor as mf
dat = mf.escalc("RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=mf.load_dataset("dat.bcg"))
out = [mf.rma("yi", "vi", data=dat, method=m).tau2 for m in ["DL", "REML", "ML", "PM", "EB", "HE"]]
print(*out)
```

What it prints:

```text
0.3087602628623761 0.3132433259808948 0.280028171049595 0.31809371186301505 0.31806851577130507 0.32856385799576876
```

*How to read this.* tau squared is 0.3088 (DL), 0.3132 (REML), 0.2800 (ML), 0.3181 (PM), 0.3181 (EB) and 0.3286 (HE). The values lie between 0.28 and 0.33, so for these 13 trials the estimator changes tau squared a little.

## Tip 4. Write moderators as a formula string

Give the moderators as a formula inside quotation marks: `mods="~ ablat + year"` works as you would expect, including `factor()` and interactions. Keep the tilde. The coefficients come back in the order of the formula, with the intercept first, and the omnibus test of the moderators is `QMp`.

```python
import metafor as mf
dat = mf.escalc("RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=mf.load_dataset("dat.bcg"))
res = mf.rma("yi", "vi", mods="~ ablat", data=dat)
out = list(res.beta) + [res.QMp]
print(*out)
```

What it prints:

```text
0.25146429437428525 -0.029101660928014833 5.245855974306111e-05
```

*How to read this.* The intercept is 0.2515, the slope for absolute latitude is -0.0291 per degree (the farther from the equator, the lower the log risk ratio), and the p value of the moderator test is 5.2e-05.

## Tip 5. Get one coefficient per group with factor() and no intercept

A categorical moderator goes into the formula as `factor(...)`. By default the first level is the reference and the other coefficients are differences from it. To read the estimate of each group directly, remove the intercept with `- 1`. Levels are sorted by name, not by their order of first appearance, so check the order before you label a table.

```python
import metafor as mf
dat = mf.escalc("RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=mf.load_dataset("dat.bcg"))
out = list(mf.rma("yi", "vi", mods="~ factor(alloc) - 1", data=dat).beta)
print(*out)
```

What it prints:

```text
-0.517955810531561 -0.9657740341734209 -0.42891766287664423
```

*How to read this.* The three values are the pooled log risk ratios for alternate (-0.5180), random (-0.9658) and systematic (-0.4289) allocation, in that order.

## Tip 6. subset= counts from 1

Positions given to `subset` start at 1, so the first study is number 1, not 0. Inside a <code>metafor</code> call the numbering starts at 1; outside it, your own lists and slices start at 0. When in doubt, print `res.k` or the study labels of the fit to confirm which studies were used.

```python
import metafor as mf
dat = mf.escalc("RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=mf.load_dataset("dat.bcg"))
res = mf.rma("yi", "vi", data=dat, subset=[1, 2, 3, 4, 5])
out = [res.k, res.beta[0]]
print(*out)
```

What it prints:

```text
5 -1.0585852430799787
```

*How to read this.* The fit used 5 studies, numbers 1 to 5, and the pooled estimate is -1.0586.

## Tip 7. Missing effect sizes are dropped, and you are told

When an effect size, a variance or a moderator is missing, the study is left out of the fit and the number of studies that remain is reported in `k`. Use `NaN` (or `None` in a column). A warning says that a study was omitted; read it, because a silent loss of studies changes the weights. The snippet blanks the second study and refits.

```python
import metafor as mf
import numpy as np
dat = mf.escalc("RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=mf.load_dataset("dat.bcg"))
yi = np.array(dat["yi"], dtype=float); yi[1] = np.nan
res = mf.rma(yi, dat["vi"])
out = [res.k, res.beta[0]]
print(*out)
```

What it prints:

```text
12 -0.6540312003978143
```

*How to read this.* The count drops from 13 to 12 and the pooled estimate becomes -0.6540. The warning is printed to the screen, not shown in the output block.

## Tip 8. Use test="knha" when the number of studies is small

The default Wald test treats the estimated tau squared as if it were known, which makes confidence intervals too narrow when there are few studies. The Knapp-Hartung adjustment, `test="knha"`, uses a t distribution and a corrected standard error, and is a good default for random-effects models with a modest number of studies.

```python
import metafor as mf
dat = mf.escalc("RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=mf.load_dataset("dat.bcg"))
res = mf.rma("yi", "vi", data=dat, test="knha")
out = [res.ci_lb[0], res.ci_ub[0]]
print(*out)
```

What it prints:

```text
-1.10844372300005 -0.32062097373015236
```

*How to read this.* The 95% confidence interval runs from -1.1084 to -0.3206. It is wider than the default interval of the same model.

## Tip 9. Back-transform with transf and look at the prediction interval

Pooled log ratios are hard to read, so ask `predict` to transform the results back with `transf=numpy.exp`. The result holds the pooled estimate, its confidence interval and the prediction interval, which tells you where the effect of a new study might fall. Report both: with heterogeneous studies the prediction interval is much wider.

```python
import metafor as mf
import numpy as np
dat = mf.escalc("RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=mf.load_dataset("dat.bcg"))
res = mf.rma("yi", "vi", data=dat)
p = mf.predict(res, transf=np.exp)
out = [p.pred[0], p.ci_lb[0], p.ci_ub[0], p.pi_lb[0], p.pi_ub[0]]
print(*out)
```

What it prints:

```text
0.4894209367882132 0.34407429340021567 0.69616608378248 0.15463429349882568 1.5490280192502786
```

*How to read this.* The pooled risk ratio is 0.4894 (95% confidence interval 0.3441 to 0.6962). The prediction interval, 0.1546 to 1.5490, includes 1: a new trial could show no benefit.

## Tip 10. Draw a forest plot with matplotlib and save it

`forest` draws on the current matplotlib figure and returns the layout it used, so you save the figure the usual way with `plt.savefig`. On a computer without a display, select the `Agg` backend first.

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

What it prints:

```text
13 -4.85 4.12
```

*How to read this.* The snippet saves the figure to forest.png and prints the layout: 13 rows (one per study) and an x axis that runs from -4.85 to 4.12. Look at the picture itself to judge the plot.

## Tip 11. Switch the optimiser when a multilevel model does not converge

Multilevel models fitted with `rma_mv` maximise a likelihood with a numerical optimiser. If a fit warns about convergence, or you want a check on the answer, pass a different optimiser through `control`, a dictionary. A well-behaved model gives the same variance components with any sound optimiser. If two optimisers disagree, suspect an over-parameterised random-effects structure and simplify the model.

```python
import metafor as mf
d = mf.load_dataset("dat.konstantopoulos2011")
def m(**kw): return list(mf.rma_mv("yi", "vi", random="~ 1 | district/school", data=d, **kw).sigma2)
out = m(control=dict(optimizer="nlminb")) + m(control=dict(optimizer="optim", optmethod="BFGS"))
print(*out)
```

What it prints:

```text
0.06506194430683694 0.03273651702137972 0.06506194696460937 0.03273651755739275
```

*How to read this.* Both optimisers give the same two variance components: 0.0651 (districts) and 0.0327 (schools), shown as the first pair for `nlminb` and the second for `optim` with BFGS.

## Tip 12. Add cluster-robust standard errors to a multilevel model

When the same district or lab contributes several effect sizes, errors within a cluster are not independent. A multilevel model deals with this through its random effects, and `robust` adds a second safeguard: standard errors that stay valid even if the variance model is only roughly right. Pass the cluster identifier as a vector, here the district column. The call returns a new object, so keep the original fit if you still need it.

```python
import metafor as mf
d = mf.load_dataset("dat.konstantopoulos2011")
res = mf.rma_mv("yi", "vi", random="~ 1 | district/school", data=d)
out = list(mf.robust(res, cluster=d["district"]).se)
print(*out)
```

What it prints:

```text
0.08450221715322637
```

*How to read this.* The cluster-robust standard error of the overall effect is 0.0845.

## Tip 13. Arguments keep their names

Calls keep the argument names of the function: `method`, `test`, `level`, `mods`, `transf`. A dot in a name becomes an underscore (`rma_uni`, `transf_ilogit`), and `True`, `False` and `None` are Python's own. Columns are named with a string. The [cheat sheet](cheat-sheet.md) lists the arguments that are written differently.

```python
import metafor as mf
dat = mf.escalc("RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=mf.load_dataset("dat.bcg"))
res = mf.rma_uni("yi", "vi", data=dat, method="DL", test="knha", level=90)
out = [res.tau2, res.I2, res.ci_lb[0], res.ci_ub[0]]
print(*out)
```

What it prints:

```text
0.3087602628623761 92.11734685456204 -1.036170574103463 -0.39206387004299054
```

*How to read this.* The call uses the DerSimonian-Laird estimator, the Knapp-Hartung test and a 90 percent level. It prints tau squared (0.3088), I squared (92.12 percent) and the interval -1.0362 to -0.3921.

## Tip 14. Test funnel asymmetry and fill the funnel

Two quick checks for small-study effects need only a fitted model. `regtest` runs a regression test for funnel plot asymmetry, and `trimfill` estimates how many studies might be missing on one side and adds them. Neither proves publication bias: asymmetry has other causes, such as real differences between small and large studies. Treat the output as a prompt to look harder.

```python
import metafor as mf
dat = mf.escalc("RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=mf.load_dataset("dat.bcg"))
res = mf.rma("yi", "vi", data=dat)
out = [mf.regtest(res).pval, mf.trimfill(res).k0]
print(*out)
```

What it prints:

```text
0.42178453567222884 1
```

*How to read this.* The p value of the regression test is 0.4218 and trim-and-fill adds 1 study. For the BCG data there is no clear asymmetry.

## Tip 15. Check that no single study drives the result

A leave-one-out analysis refits the model once for each study, leaving that study out, and shows how far the pooled estimate moves. If the range is narrow, no single study dominates. If one study shifts the estimate a lot, look at it closely before you decide how to report the result. `influence` gives further diagnostics, such as Cook's distance.

```python
import metafor as mf
dat = mf.escalc("RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=mf.load_dataset("dat.bcg"))
res = mf.rma("yi", "vi", data=dat)
est = list(mf.leave1out(res)["estimate"])
out = [min(est), max(est)]
print(*out)
```

What it prints:

```text
-0.7947676109482869 -0.6284094078625053
```

*How to read this.* Across the thirteen refits the pooled log risk ratio stays between -0.7948 and -0.6284.

## How to read this

Each output line lists the numbers the snippet prints, in the order of its `out` list or `print` call. They are shown as Python prints them, with many digits; round them sensibly before you report them. The notes under each snippet say which number is which.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```

