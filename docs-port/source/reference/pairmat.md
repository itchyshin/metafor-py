```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `pairmat`

```{raw} html
<p class="rd-title sig-summary">Construct a Pairwise Contrast Matrix for &#x27;rma&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.pairmat(x=None, btt=None, btt2=None, **kwargs)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/tr_contrast_pair_vector_matrix_helpers.py#L191-L248">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/pairmat.html"><code>pairmat</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">Pairwise-comparison matrix for the coefficients of a fitted model (R: pairmat()).

``btt`` selects the coefficients (1-based indices, negative to exclude, or a regular expression matched
against the coefficient names; ``fixed=True`` matches the string literally). Each row of the result contrasts
two of them (``-1`` / ``+1``), named ``&quot;&lt;name_i&gt;-&lt;name_j&gt;&quot;``. ``btt2`` prepends rows selecting single
coefficients. If ``x`` is an index vector (or missing), it is taken as ``btt`` and the model comes from
``_ENV[&quot;pairmat&quot;]``. Returns an ``RArray`` with row names.</pre></details><h4 class="py-notes-h">Details</h4><p>When a meta-regression model includes a categorical moderator variable (i.e., a factor), there is often interest in testing whether the coefficients representing the various levels of the factor differ significantly from each other. The present function constructs the pairwise contrast matrix between all factor levels for a particular factor, which can be used together with the anova() function to carry out such tests and the predict() function to obtain corresponding confidence intervals.</p><p>The x argument is used to specify a meta-regression model and the btt argument the indices of the coefficients for which pairwise contrasts should be constructed. For example, with btt=[2, 3, 4], contrasts are formed based on the second, third, and fourth coefficient of the model. Instead of specifying the coefficient numbers, one can specify a string for btt. In that case, a regular-expression search is used to find all coefficient names that match the string.</p><p>At times, it may be useful to include a second set of coefficients in the contrast matrix (not as pairwise contrasts, but as &#x27;main effects&#x27;). This can be done via the btt2 argument.</p><p>In R, when the function is used in a call to anova() or predict(), argument x does not need to be specified, as the contrast matrix is then constructed based on the model object passed to anova() or predict(). In Python, pass the model explicitly. See below for examples.</p><h4 class="py-notes-h">Value: the Python result</h4><p>A contrast matrix (RArray) with one row per contrast, holding -1 and +1 entries, with rows named &quot;&lt;name_i&gt;-&lt;name_j&gt;&quot; (rows for btt2 come first).</p><h4 class="py-notes-h">Examples</h4><p>Translation of the examples of the R help page.</p></div>
```

## Description

```{raw} html
<p>Functions to construct a matrix of pairwise contrasts for fitted models (R class &quot;rma&quot;).</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

pairmat(x=None, btt=None, btt2=None, **kwargs)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>None</code></td><td>a fitted model (R class &quot;rma&quot;, e.g., from rma_uni(), rma_mv() or rma_glmm()).<br><span class="small">Python: In R, x can be left out inside a call to anova() or predict(). In Python the model is not passed on automatically, so x should always be given (e.g., anova(res, X=pairmat(res, btt=&quot;alloc&quot;))). An index vector or string given as the first argument is taken as btt.</span></td></tr><tr data-args="btt" data-r="btt"><td><code>btt</code></td><td><code>btt</code></td><td><code>None</code></td><td>vector of indices (1-based, as in R; negative values exclude) to specify for which coefficients pairwise contrasts should be constructed. Can also be a string to search for (as a regular expression) in the coefficient names. See &#x27;Details&#x27;.<br><span class="small">Python: Required.</span></td></tr><tr data-args="btt2" data-r="btt2"><td><code>btt2</code></td><td><code>btt2</code></td><td><code>None</code></td><td>optional argument to specify a second set of coefficients that should also be included in the contrast matrix.</td></tr><tr data-args="kwargs" data-r="..."><td><code>**kwargs</code></td><td><code>...</code></td><td><code>n/a</code></td><td>other arguments. fixed=True matches a btt string literally instead of as a regular expression; other names are disregarded with a warning.</td></tr></tbody></table>
```

## Value

```{raw} html
<p>When a meta-regression model includes a categorical moderator variable (i.e., a factor), there is often interest in testing whether the coefficients representing the various levels of the factor differ significantly from each other. The present function constructs the pairwise contrast matrix between all factor levels for a particular factor, which can be used together with the <code>anova</code> function to carry out such tests and the <code>predict</code> function to obtain corresponding confidence intervals.</p><p>The <code>x</code> argument is used to specify a meta-regression model and the <code>btt</code> argument the indices of the coefficients for which pairwise contrasts should be constructed. For example, with <code>btt=2:4</code>, contrasts are formed based on the second, third, and fourth coefficient of the model. Instead of specifying the coefficient numbers, one can specify a string for <code>btt</code>. In that case, <code>grep</code> will be used to search for all coefficient names that match the string.</p><p>At times, it may be useful to include a second set of coefficients in the contrast matrix (not as pairwise contrasts, but as &#x27;main effects&#x27;). This can be done via the <code>btt2</code> argument.</p><p>When using the present function in a call to the <code>anova</code> or <code>predict</code> functions, argument <code>x</code> does not need to specified, as the function will then automatically construct the contrast matrix based on the model object passed to the <code>anova</code> or <code>predict</code> function. See below for examples.</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1-48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="rma_uni.html"><code>rma_uni</code></a>: fit an equal-, fixed- or random-effects model, or a meta-regression with moderators</li><li><a href="rma_glmm.html"><code>rma_glmm</code></a>: fit a generalized linear mixed model directly to counts</li><li><a href="rma_mv.html"><code>rma_mv</code></a>: fit multilevel and multivariate models with several random effects</li><li><a href="anova.html"><code>anova</code></a>: Wald tests of coefficients and likelihood ratio tests between models</li><li><a href="predict.html"><code>predict</code></a>: predicted values with confidence and prediction intervals, also for chosen moderator values</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/pairmat.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
from metafor import escalc, rma, anova, predict
from metafor import pairmat

### calculate log risk ratios and corresponding sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=load_dataset("dat.bcg"))

### mixed-effects meta-regression model with the allocation method as a moderator;
### by removing the intercept term, we obtain the estimated average effect for each
### factor level from the model
res = rma("yi", "vi", mods="~ 0 + alloc", data=dat)
print(res)

### construct the contrast matrix for the 'alloc' factor
print(pairmat(res, btt=[1, 2, 3]))
print(pairmat(res, btt="alloc"))

### test all pairwise contrasts
# Python: pairmat() needs the model as first argument here (R without a model uses the last one)
print(anova(res, X=pairmat(res, btt=[1, 2, 3])))
print(anova(res, X=pairmat(res, btt="alloc")))

### obtain the corresponding confidence intervals
print(predict(res, newmods=pairmat(res, btt="alloc")))

### test all pairwise contrasts adjusting for multiple testing
print(anova(res, X=pairmat(res, btt="alloc"), adjust="bonf"))

### fit the same model, but including the intercept term; then 'alternate' is the
### reference level and the coefficients for 'random' and 'systematic' already
### represent pairwise contrasts with this reference level
res = rma("yi", "vi", mods="~ alloc", data=dat)
print(res)

### in this case, we want to include these coefficients directly in the contrast
### matrix (btt2=2:3) but also include the pairwise contrast between them (btt=2:3)
print(pairmat(res, btt=[2, 3], btt2=[2, 3]))
print(pairmat(res, btt="alloc", btt2="alloc"))

### test all pairwise contrasts
print(anova(res, X=pairmat(res, btt=[2, 3], btt2=[2, 3])))
print(anova(res, X=pairmat(res, btt="alloc", btt2="alloc")))

### obtain the corresponding confidence intervals
print(predict(res, newmods=pairmat(res, btt="alloc", btt2="alloc")))

### meta-regression model with 'ablat' and 'alloc' as moderators
res = rma("yi", "vi", mods="~ ablat + alloc", data=dat)
print(res)

### test all pairwise contrasts between the 'alloc' levels (while controlling for 'ablat')
print(anova(res, X=pairmat(res, btt="alloc", btt2="alloc")))
print(anova(res, X=pairmat(res, btt="alloc", btt2="alloc")))

### obtain the corresponding confidence intervals
print(predict(res, newmods=pairmat(res, btt="alloc", btt2="alloc")))

### an example of a meta-regression model with more factors levels
dat = load_dataset("dat.bangertdrowns2004")
res = rma("yi", "vi", mods="~ 0 + factor(grade)", data=dat)
print(res)

### test all pairwise contrasts between the 'grade' levels
print(anova(res, X=pairmat(res, btt="grade")))

### obtain the corresponding confidence intervals
print(predict(res, newmods=pairmat(res, btt="grade")))

### test all pairwise contrasts adjusting for multiple testing
print(anova(res, X=pairmat(res, btt="grade"), adjust="bonf"))
```

```{raw} html
<details class="ex-output"><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (260 lines, click to show)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(res)</code></p><pre class="out">Mixed-Effects Model (k = 13; tau^2 estimator: REML)

tau^2 (estimated amount of residual heterogeneity):     0.3615 (SE = 0.2111)
tau (square root of estimated tau^2 value):             0.6013
I^2 (residual heterogeneity / unaccounted variability): 88.77%
H^2 (unaccounted variability / sampling variability):   8.91
R^2 (amount of heterogeneity accounted for):            0.00%

Test for Residual Heterogeneity:
QE(df = 10) = 132.3676, p-val &lt; .0001

Test of Moderators (coefficients 1:3):
QM(df = 3) = 15.9842, p-val = 0.0011

Model Results:

                 estimate      se     zval    pval    ci.lb    ci.ub      
allocalternate    -0.5180  0.4412  -1.1740  0.2404  -1.3827   0.3468      
allocrandom       -0.9658  0.2672  -3.6138  0.0003  -1.4896  -0.4420  *** 
allocsystematic   -0.4289  0.3449  -1.2434  0.2137  -1.1050   0.2472      

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(pairmat(res, btt=[1, 2, 3]))</code></p><pre class="out">[[-1.  1.  0.]
 [-1.  0.  1.]
 [ 0. -1.  1.]]</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(pairmat(res, btt=&quot;alloc&quot;))</code></p><pre class="out">[[-1.  1.  0.]
 [-1.  0.  1.]
 [ 0. -1.  1.]]</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(anova(res, X=pairmat(res, btt=[1, 2, 3])))</code></p><pre class="out">Hypotheses:                                         
1:     -allocalternate + allocrandom = 0 
2: -allocalternate + allocsystematic = 0 
3:    -allocrandom + allocsystematic = 0 

Results:
   estimate     se    zval   pval   
1:  -0.4478 0.5158 -0.8682 0.3853   
2:   0.0890 0.5600  0.1590 0.8737   
3:   0.5369 0.4364  1.2303 0.2186   </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(anova(res, X=pairmat(res, btt=&quot;alloc&quot;)))</code></p><pre class="out">Hypotheses:                                         
1:     -allocalternate + allocrandom = 0 
2: -allocalternate + allocsystematic = 0 
3:    -allocrandom + allocsystematic = 0 

Results:
   estimate     se    zval   pval   
1:  -0.4478 0.5158 -0.8682 0.3853   
2:   0.0890 0.5600  0.1590 0.8737   
3:   0.5369 0.4364  1.2303 0.2186   </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(predict(res, newmods=pairmat(res, btt=&quot;alloc&quot;)))</code></p><pre class="out">     pred     se   ci.lb  ci.ub   pi.lb  pi.ub 
1 -0.4478 0.5158 -1.4588 0.5632 -2.0005 1.1049 
2  0.0890 0.5600 -1.0086 1.1867 -1.5214 1.6995 
3  0.5369 0.4364 -0.3184 1.3921 -0.9192 1.9929 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(anova(res, X=pairmat(res, btt=&quot;alloc&quot;), adjust=&quot;bonf&quot;))</code></p><pre class="out">Hypotheses:                                         
1:     -allocalternate + allocrandom = 0 
2: -allocalternate + allocsystematic = 0 
3:    -allocrandom + allocsystematic = 0 

Results:
   estimate     se    zval   pval   
1:  -0.4478 0.5158 -0.8682 1.0000   
2:   0.0890 0.5600  0.1590 1.0000   
3:   0.5369 0.4364  1.2303 0.6557   </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(res)</code></p><pre class="out">Mixed-Effects Model (k = 13; tau^2 estimator: REML)

tau^2 (estimated amount of residual heterogeneity):     0.3615 (SE = 0.2111)
tau (square root of estimated tau^2 value):             0.6013
I^2 (residual heterogeneity / unaccounted variability): 88.77%
H^2 (unaccounted variability / sampling variability):   8.91
R^2 (amount of heterogeneity accounted for):            0.00%

Test for Residual Heterogeneity:
QE(df = 10) = 132.3676, p-val &lt; .0001

Test of Moderators (coefficients 2:3):
QM(df = 2) = 1.7675, p-val = 0.4132

Model Results:

                 estimate      se     zval    pval    ci.lb   ci.ub    
intrcpt           -0.5180  0.4412  -1.1740  0.2404  -1.3827  0.3468    
allocrandom       -0.4478  0.5158  -0.8682  0.3853  -1.4588  0.5632    
allocsystematic    0.0890  0.5600   0.1590  0.8737  -1.0086  1.1867    

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(pairmat(res, btt=[2, 3], btt2=[2, 3]))</code></p><pre class="out">[[ 0.  1.  0.]
 [ 0.  0.  1.]
 [ 0. -1.  1.]]</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(pairmat(res, btt=&quot;alloc&quot;, btt2=&quot;alloc&quot;))</code></p><pre class="out">[[ 0.  1.  0.]
 [ 0.  0.  1.]
 [ 0. -1.  1.]]</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(anova(res, X=pairmat(res, btt=[2, 3], btt2=[2, 3])))</code></p><pre class="out">Hypotheses:                                      
1:                    allocrandom = 0 
2:                allocsystematic = 0 
3: -allocrandom + allocsystematic = 0 

Results:
   estimate     se    zval   pval   
1:  -0.4478 0.5158 -0.8682 0.3853   
2:   0.0890 0.5600  0.1590 0.8737   
3:   0.5369 0.4364  1.2303 0.2186   </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(anova(res, X=pairmat(res, btt=&quot;alloc&quot;, btt2=&quot;alloc&quot;)))</code></p><pre class="out">Hypotheses:                                      
1:                    allocrandom = 0 
2:                allocsystematic = 0 
3: -allocrandom + allocsystematic = 0 

Results:
   estimate     se    zval   pval   
1:  -0.4478 0.5158 -0.8682 0.3853   
2:   0.0890 0.5600  0.1590 0.8737   
3:   0.5369 0.4364  1.2303 0.2186   </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(predict(res, newmods=pairmat(res, btt=&quot;alloc&quot;, btt2=&quot;alloc&quot;)))</code></p><pre class="out">     pred     se   ci.lb  ci.ub   pi.lb  pi.ub 
1 -0.4478 0.5158 -1.4588 0.5632 -2.0005 1.1049 
2  0.0890 0.5600 -1.0086 1.1867 -1.5214 1.6995 
3  0.5369 0.4364 -0.3184 1.3921 -0.9192 1.9929 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(res)</code></p><pre class="out">Mixed-Effects Model (k = 13; tau^2 estimator: REML)

tau^2 (estimated amount of residual heterogeneity):     0.1446 (SE = 0.1124)
tau (square root of estimated tau^2 value):             0.3803
I^2 (residual heterogeneity / unaccounted variability): 70.11%
H^2 (unaccounted variability / sampling variability):   3.35
R^2 (amount of heterogeneity accounted for):            53.84%

Test for Residual Heterogeneity:
QE(df = 9) = 26.2034, p-val = 0.0019

Test of Moderators (coefficients 2:4):
QM(df = 3) = 11.0605, p-val = 0.0114

Model Results:

                 estimate      se     zval    pval    ci.lb    ci.ub     
intrcpt            0.2932  0.4050   0.7239  0.4691  -0.5006   1.0870     
ablat             -0.0273  0.0092  -2.9650  0.0030  -0.0453  -0.0092  ** 
allocrandom       -0.2675  0.3504  -0.7633  0.4453  -0.9543   0.4193     
allocsystematic    0.0585  0.3795   0.1540  0.8776  -0.6854   0.8023     

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(anova(res, X=pairmat(res, btt=&quot;alloc&quot;, btt2=&quot;alloc&quot;)))</code></p><pre class="out">Hypotheses:                                      
1:                    allocrandom = 0 
2:                allocsystematic = 0 
3: -allocrandom + allocsystematic = 0 

Results:
   estimate     se    zval   pval   
1:  -0.2675 0.3504 -0.7633 0.4453   
2:   0.0585 0.3795  0.1540 0.8776   
3:   0.3260 0.3104  1.0501 0.2937   </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(anova(res, X=pairmat(res, btt=&quot;alloc&quot;, btt2=&quot;alloc&quot;)))</code></p><pre class="out">Hypotheses:                                      
1:                    allocrandom = 0 
2:                allocsystematic = 0 
3: -allocrandom + allocsystematic = 0 

Results:
   estimate     se    zval   pval   
1:  -0.2675 0.3504 -0.7633 0.4453   
2:   0.0585 0.3795  0.1540 0.8776   
3:   0.3260 0.3104  1.0501 0.2937   </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(predict(res, newmods=pairmat(res, btt=&quot;alloc&quot;, btt2=&quot;alloc&quot;)))</code></p><pre class="out">     pred     se   ci.lb  ci.ub   pi.lb  pi.ub 
1 -0.2675 0.3504 -0.9543 0.4193 -1.2810 0.7460 
2  0.0585 0.3795 -0.6854 0.8023 -0.9945 1.1114 
3  0.3260 0.3104 -0.2824 0.9343 -0.6361 1.2880 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(res)</code></p><pre class="out">Mixed-Effects Model (k = 48; tau^2 estimator: REML)

tau^2 (estimated amount of residual heterogeneity):     0.0539 (SE = 0.0216)
tau (square root of estimated tau^2 value):             0.2322
I^2 (residual heterogeneity / unaccounted variability): 59.15%
H^2 (unaccounted variability / sampling variability):   2.45
R^2 (amount of heterogeneity accounted for):            0.00%

Test for Residual Heterogeneity:
QE(df = 44) = 102.0036, p-val &lt; .0001

Test of Moderators (coefficients 1:4):
QM(df = 4) = 28.5360, p-val &lt; .0001

Model Results:

                estimate      se     zval    pval    ci.lb   ci.ub      
factor(grade)1    0.2639  0.0898   2.9393  0.0033   0.0879  0.4399   ** 
factor(grade)2   -0.1088  0.1450  -0.7504  0.4530  -0.3929  0.1753      
factor(grade)3    0.2888  0.1027   2.8111  0.0049   0.0874  0.4901   ** 
factor(grade)4    0.2484  0.0735   3.3810  0.0007   0.1044  0.3924  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(anova(res, X=pairmat(res, btt=&quot;grade&quot;)))</code></p><pre class="out">Hypotheses:                                        
1: -factor(grade)1 + factor(grade)2 = 0 
2: -factor(grade)1 + factor(grade)3 = 0 
3: -factor(grade)1 + factor(grade)4 = 0 
4: -factor(grade)2 + factor(grade)3 = 0 
5: -factor(grade)2 + factor(grade)4 = 0 
6: -factor(grade)3 + factor(grade)4 = 0 

Results:
   estimate     se    zval   pval   
1:  -0.3727 0.1705 -2.1856 0.0288 * 
2:   0.0248 0.1364  0.1821 0.8555   
3:  -0.0155 0.1160 -0.1338 0.8935   
4:   0.3975 0.1777  2.2375 0.0253 * 
5:   0.3572 0.1625  2.1977 0.0280 * 
6:  -0.0404 0.1263 -0.3197 0.7492   </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(predict(res, newmods=pairmat(res, btt=&quot;grade&quot;)))</code></p><pre class="out">     pred     se   ci.lb   ci.ub   pi.lb  pi.ub 
1 -0.3727 0.1705 -0.7069 -0.0385 -0.9374 0.1920 
2  0.0248 0.1364 -0.2425  0.2922 -0.5031 0.5528 
3 -0.0155 0.1160 -0.2429  0.2118 -0.5244 0.4933 
4  0.3975 0.1777  0.0493  0.7458 -0.1756 0.9707 
5  0.3572 0.1625  0.0386  0.6757 -0.1984 0.9127 
6 -0.0404 0.1263 -0.2879  0.2071 -0.5585 0.4778 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(anova(res, X=pairmat(res, btt=&quot;grade&quot;), adjust=&quot;bonf&quot;))</code></p><pre class="out">Hypotheses:                                        
1: -factor(grade)1 + factor(grade)2 = 0 
2: -factor(grade)1 + factor(grade)3 = 0 
3: -factor(grade)1 + factor(grade)4 = 0 
4: -factor(grade)2 + factor(grade)3 = 0 
5: -factor(grade)2 + factor(grade)4 = 0 
6: -factor(grade)3 + factor(grade)4 = 0 

Results:
   estimate     se    zval   pval   
1:  -0.3727 0.1705 -2.1856 0.1731   
2:   0.0248 0.1364  0.1821 1.0000   
3:  -0.0155 0.1160 -0.1338 1.0000   
4:   0.3975 0.1777  2.2375 0.1515   
5:   0.3572 0.1625  2.1977 0.1678   
6:  -0.0404 0.1263 -0.3197 1.0000   </pre></details>
```

## Compared with R

```{raw} html
<div class="status-ok"><p><strong>Measured.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Some related entries on the Compared with R page have no comparison on record.</p></div>
<dl class="ev">
<dt>Group</dt><dd>pairmat</dd>
<dt>R reference cases</dt><dd>13</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>13 of the 13 R cases matched, 0 did not; 6 of the 13 are R errors, which Python also raised with the same text in 6 (run on 5 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; rerun of the Python side only on 8 December 2026 after the comparison script was repaired with the results already seen, not blind; post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-wp5-r14); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/wp5); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 4465222c, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun/wp5))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Typed inputs (no data set); each case is counted for the R function its call ends in. Post-fix rerun with two repairs of the comparison script, 6 December 2026, not blind: the first comparison gave 516 of 549 and the 5 December record 530 of 549; after the fixes, a rerun of the Python side against the same stored R results and tolerances, with the comparison script unchanged, gave 536 of 549; after two repairs of the script&#x27;s adapter (a named vector is read without a dictionary method; a matrix is written the way R&#x27;s serialiser wrote R&#x27;s) it gave 547 of 549. So 547 is a repaired, not a blind count and 536 is the count with the script unchanged. The four as.data.frame(confint) cases no longer compare column names; a side check found them equal (estimate, ci.lb, ci.ub). The values of the ten repaired cases had been seen to agree in that earlier rerun. The two se cases of a location-scale fit on the flat boundary are unresolved (an ill-conditioned fit; R&#x27;s own result is unstable) and are not set aside. On 8 December 2026 a rerun on the current source gave 540 of 549, because the script stopped while reading the result of cooks_distance_mv. The script was then repaired after the results were seen (not blind), and 7 cases of cooks_distance_mv are read again: 547 of 549, with the same stored R results and tolerances. Script repair of 8 December 2026, made after the results were seen (not blind): the adapter no longer stops on a result vector that gained a to_dict method; the package did not stop. On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 2 cases changed to matched (se/rma/ls, se/rma/ls-type-alpha) and none to not matched; the comparison as a whole now matches 549 of its 549 compared cases (547 of 549 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 4465222c (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 0 cases changed to matched and none to not matched; the comparison as a whole now matches 549 of its 549 compared cases (549 of 549 before; skipped cases and rows not run are not counted). The field by_function[&#x27;summary.rma&#x27;].export is carried from the superseded record (record-e2-wp5.json): the suite&#x27;s make_record.py writes &#x27;summary&#x27;, the record read before this rerun names the export summary_rma (harness copy of 16 December 2026 in which these cases call summary_rma); counts and outcomes are the rerun&#x27;s. </p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#wp5_pairmat">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.pairmat(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/pairmat.html"><code>pairmat</code></a> (<a href="https://wviechtb.github.io/metafor/reference/pairmat.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/pairmat.html"><code>pairmat</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/pairmat.html"><code>pairmat</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/pairmat.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>pairmat</code>.</p>
<p>R help page: <a href="topics/pairmat.html"><code>pairmat</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#convenience-functions">Convenience Functions</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
