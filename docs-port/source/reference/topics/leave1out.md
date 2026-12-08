---
orphan: true
---

```{raw} html
<p class="crumb"><a href="../index.html">Reference</a> / <a href="../index.html#r-help-topics">R help topics</a></p>
```

# `leave1out`

```{raw} html
<p class="rd-title">Leave-One-Out Diagnostics for &#x27;rma&#x27; Objects</p><p class="small">R help page <a href="leave1out.html"><code>leave1out</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/leave1out.html">wviechtb.github.io/metafor</a>).</p><p>R functions on this help page: <code>leave1out</code>, <code>leave1out.rma.uni</code>, <code>leave1out.rma.mh</code>, <code>leave1out.rma.peto</code>.</p><p>Python functions documented here (each has its own reference page with its status against R):</p><ul><li><a href="../leave1out.html"><code>leave1out</code></a> <span class="badge partly" title="Partly matches R">Partly matches R</span></li></ul>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><h4 class="py-notes-h">Value: the Python result</h4><p>A ListRma result object (R class &quot;list.rma&quot;); fields are attributes (x.ci_lb) and can also be read with R&#x27;s names (x[&quot;ci.lb&quot;]). It prints like R; use as_data_frame to turn it into a data frame. When the model was fitted with test=&quot;t&quot;, &quot;knha&quot;, &quot;hksj&quot; or &quot;adhoc&quot;, zval is called tval.</p><h4 class="py-notes-h">Examples</h4><p>The R examples of this help page, translated line by line.</p></div>
```

## Description

```{raw} html
<p>Functions to carry out a &#x27;leave-one-out analysis&#x27;, by repeatedly fitting the specified model leaving out one study (or cluster level) at a time.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

leave1out(
    x, cluster=None, digits=None, transf=None, targs=None, na_action=None,
    time=False, code1=None, code2=None, progbar=False, **ddd
)
# S3 method for class 'rma.uni'
leave1out(
    x, cluster=None, digits=None, transf=None, targs=None, na_action=None,
    time=False, code1=None, code2=None, progbar=False, **ddd
)
# S3 method for class 'rma.mh'
leave1out(
    x, cluster=None, digits=None, transf=None, targs=None, na_action=None,
    time=False, code1=None, code2=None, progbar=False, **ddd
)
# S3 method for class 'rma.peto'
leave1out(
    x, cluster=None, digits=None, transf=None, targs=None, na_action=None,
    time=False, code1=None, code2=None, progbar=False, **ddd
)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>A fitted model: the result of rma_uni (equal- or random-effects model, no moderators), rma_mh or rma_peto.</td></tr><tr data-args="cluster" data-r="cluster"><td><code>cluster</code></td><td><code>cluster</code></td><td><code>None</code></td><td>Optional vector to specify a clustering variable.</td></tr><tr data-args="digits" data-r="digits"><td><code>digits</code></td><td><code>digits</code></td><td><code>None</code></td><td>Optional integer: number of decimal places to which the printed results are rounded. If unspecified, the value stored in the model is used.</td></tr><tr data-args="transf" data-r="transf"><td><code>transf</code></td><td><code>transf</code></td><td><code>None</code></td><td>Optional function to transform the estimates and interval bounds (e.g., transf=np.exp; see also the transf_* functions). If unspecified, no transformation is used.</td></tr><tr data-args="targs" data-r="targs"><td><code>targs</code></td><td><code>targs</code></td><td><code>None</code></td><td>Optional arguments needed by the function given to transf.</td></tr><tr data-args="progbar" data-r="progbar"><td><code>progbar</code></td><td><code>progbar</code></td><td><code>False</code></td><td><strong>Not available yet.</strong> Logical: whether a progress bar should be shown.<br><span class="small">Python: Not available in Python yet: no progress bar is shown.</span></td></tr><tr data-args="ddd" data-r="..."><td><code>**ddd</code></td><td><code>...</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> Other arguments.<br><span class="small">Python: No further arguments are accepted.</span></td></tr><tr data-args="na_action" data-r=""><td><code>na_action</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> How studies with missing values are handled (&quot;na.omit&quot;, &quot;na.exclude&quot;, &quot;na.pass&quot; or &quot;na.fail&quot;), replacing R&#x27;s global na.action option.</td></tr><tr data-args="time" data-r=""><td><code>time</code></td><td><em>not in R</em></td><td><code>False</code></td><td><strong>Python only.</strong> </td></tr><tr data-args="code1" data-r=""><td><code>code1</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> </td></tr><tr data-args="code2" data-r=""><td><code>code2</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> </td></tr></tbody></table>
```

## Details

```{raw} html
<p>In a leave-one-out analysis, the same model is repeatedly fitted, leaving out one study at a time. By doing so, we can assess how much the results (e.g., the pooled estimate and the amount of heterogeneity) are influenced by each individual study. It is also possible to specify a cluster variable, in which case each cluster level is left out in turn.</p><p>Note that for rma_uni fits, the model given via x must be a model without moderators (i.e., either an equal- or a random-effects model).</p>
```

## Value

```{raw} html
<p>An object of class <code>&quot;list.rma&quot;</code>. The object is a list containing the following components:</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>estimate</code></td><td><code>estimate</code></td><td>Pooled estimates.</td></tr><tr><td><code>se</code></td><td><code>se</code></td><td>Corresponding standard errors.</td></tr><tr><td><code>zval</code></td><td><code>zval</code></td><td>Corresponding test statistics.</td></tr><tr><td><code>pval</code></td><td><code>pval</code></td><td>Corresponding p-values.</td></tr><tr><td><code>ci_lb</code></td><td><code>ci.lb</code></td><td>Lower bounds of the confidence intervals.</td></tr><tr><td><code>ci_ub</code></td><td><code>ci.ub</code></td><td>Upper bounds of the confidence intervals.</td></tr><tr><td><code>Q</code></td><td><code>Q</code></td><td>Test statistics for the test of heterogeneity.</td></tr><tr><td><code>Qp</code></td><td><code>Qp</code></td><td>Corresponding p-values.</td></tr><tr><td><code>tau2</code></td><td><code>tau2</code></td><td>Estimated amounts of heterogeneity (only for random-effects models).</td></tr><tr><td><code>I2</code></td><td><code>I2</code></td><td>Values of $I^2$.</td></tr><tr><td><code>H2</code></td><td><code>H2</code></td><td>Values of $H^2$.</td></tr></tbody></table><p>When the model was fitted with <code>test=&quot;t&quot;</code>, <code>test=&quot;knha&quot;</code>, <code>test=&quot;hksj&quot;</code>, or <code>test=&quot;adhoc&quot;</code>, then <code>zval</code> is called <code>tval</code> in the object that is returned by the function.</p><p>The object is formatted and printed with the <code>print</code> function. To format the results as a data frame, one can use the <code>as.data.frame</code> function.</p>
```

## Note

```{raw} html
<p>When using the transf option, the transformation is applied to the estimated coefficients and the corresponding interval bounds. The standard errors are then set to NaN (R: NA) and are omitted from the printed output.</p><p>The variable specified via cluster is assumed to be of the same length as the data originally passed to the model fitting function. Any subsetting and removal of studies with missing values that was applied during the model fitting is also automatically applied to the variable specified via the cluster argument.</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1--48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li><li>Viechtbauer, W. (2021). Model checking in meta-analysis. In C. H. Schmid, T. Stijnen, &amp; I. R. White (Eds.), Handbook of meta-analysis (pp. 219--254). Boca Raton, FL: CRC Press. <a href="https://doi.org/10.1201/9781315119403">https://doi.org/10.1201/9781315119403</a></li><li>Viechtbauer, W., &amp; Cheung, M. W.-L. (2010). Outlier and influence diagnostics for meta-analysis. Research Synthesis Methods, 1(2), 112--125. <a href="https://doi.org/10.1002/jrsm.11">https://doi.org/10.1002/jrsm.11</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="../rma_uni.html"><code>rma_uni</code></a>: fit an equal-, fixed- or random-effects model, or a meta-regression with moderators</li><li><a href="../rma_mh.html"><code>rma_mh</code></a>: pool 2x2 tables or person-time data with the Mantel-Haenszel method</li><li><a href="../rma_peto.html"><code>rma_peto</code></a>: pool 2x2 tables with Peto&#x27;s one-step method for odds ratios</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/leave1out.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
import metafor as mf
from metafor import *

### calculate log risk ratios and corresponding sampling variances
bcg = load_dataset("dat.bcg")
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=bcg)
### random-effects model
res = rma("yi", "vi", data=dat)
### leave-one-out analysis
print(leave1out(res))
print(leave1out(res, transf=np.exp))
### leave-one-out analysis with a cluster variable
print(leave1out(res, cluster=bcg["alloc"]))
### meta-analysis of the (log) risk ratios using the Mantel-Haenszel method
res = rma_mh(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=bcg)
### leave-one-out analysis
print(leave1out(res))
print(leave1out(res, transf=np.exp))
### meta-analysis of the (log) odds ratios using Peto's method
res = rma_peto(ai="tpos", bi="tneg", ci="cpos", di="cneg", data=bcg)
### leave-one-out analysis
print(leave1out(res))
print(leave1out(res, transf=np.exp))
```

```{raw} html
<details class="ex-output"><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (161 lines, click to show)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(leave1out(res))</code></p><pre class="out">    estimate     se    zval   pval   ci.lb   ci.ub        Q     Qp   tau2 
-1   -0.7071 0.1900 -3.7223 0.0002 -1.0794 -0.3348 151.5826 0.0000 0.3362 
-2   -0.6540 0.1807 -3.6195 0.0003 -1.0082 -0.2999 145.3176 0.0000 0.2926 
-3   -0.6856 0.1857 -3.6916 0.0002 -1.0495 -0.3216 150.1970 0.0000 0.3207 
-4   -0.6284 0.1766 -3.5580 0.0004 -0.9746 -0.2822  96.5626 0.0000 0.2628 
-5   -0.7642 0.1918 -3.9845 0.0001 -1.1401 -0.3883 151.3200 0.0000 0.3278 
-6   -0.7109 0.2003 -3.5499 0.0004 -1.1034 -0.3184 128.1867 0.0000 0.3596 
-7   -0.6552 0.1805 -3.6307 0.0003 -1.0090 -0.3015 145.8296 0.0000 0.2930 
-8   -0.7948 0.1799 -4.4184 0.0000 -1.1473 -0.4422  67.9858 0.0000 0.2732 
-9   -0.7412 0.1967 -3.7686 0.0002 -1.1267 -0.3557 152.2051 0.0000 0.3495 
-10  -0.6530 0.1843 -3.5439 0.0004 -1.0142 -0.2919 139.8271 0.0000 0.2987 
-11  -0.7579 0.1958 -3.8708 0.0001 -1.1416 -0.3741 151.4655 0.0000 0.3405 
-12  -0.7598 0.1821 -4.1727 0.0000 -1.1167 -0.4029 150.7868 0.0000 0.3082 
-13  -0.7775 0.1855 -4.1908 0.0000 -1.1412 -0.4139 149.7884 0.0000 0.3037 
         I2      H2 
-1  93.2259 14.7622 
-2  92.2540 12.9098 
-3  92.9354 14.1551 
-4  90.4125 10.4302 
-5  92.7634 13.8187 
-6  90.9118 11.0033 
-7  92.2777 12.9495 
-8  87.0314  7.7109 
-9  93.2133 14.7346 
-10 92.2322 12.8737 
-11 91.8110 12.2114 
-12 92.6782 13.6579 
-13 92.3444 13.0623 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(leave1out(res, transf=np.exp))</code></p><pre class="out">    estimate    zval   pval  ci.lb  ci.ub        Q     Qp   tau2      I2 
-1    0.4931 -3.7223 0.0002 0.3398 0.7155 151.5826 0.0000 0.3362 93.2259 
-2    0.5199 -3.6195 0.0003 0.3649 0.7409 145.3176 0.0000 0.2926 92.2540 
-3    0.5038 -3.6916 0.0002 0.3501 0.7250 150.1970 0.0000 0.3207 92.9354 
-4    0.5334 -3.5580 0.0004 0.3774 0.7541  96.5626 0.0000 0.2628 90.4125 
-5    0.4657 -3.9845 0.0001 0.3198 0.6782 151.3200 0.0000 0.3278 92.7634 
-6    0.4912 -3.5499 0.0004 0.3318 0.7273 128.1867 0.0000 0.3596 90.9118 
-7    0.5193 -3.6307 0.0003 0.3646 0.7397 145.8296 0.0000 0.2930 92.2777 
-8    0.4517 -4.4184 0.0000 0.3175 0.6426  67.9858 0.0000 0.2732 87.0314 
-9    0.4765 -3.7686 0.0002 0.3241 0.7007 152.2051 0.0000 0.3495 93.2133 
-10   0.5205 -3.5439 0.0004 0.3627 0.7469 139.8271 0.0000 0.2987 92.2322 
-11   0.4687 -3.8708 0.0001 0.3193 0.6879 151.4655 0.0000 0.3405 91.8110 
-12   0.4678 -4.1727 0.0000 0.3274 0.6684 150.7868 0.0000 0.3082 92.6782 
-13   0.4595 -4.1908 0.0000 0.3194 0.6611 149.7884 0.0000 0.3037 92.3444 
         H2 
-1  14.7622 
-2  12.9098 
-3  14.1551 
-4  10.4302 
-5  13.8187 
-6  11.0033 
-7  12.9495 
-8   7.7109 
-9  14.7346 
-10 12.8737 
-11 12.2114 
-12 13.6579 
-13 13.0623 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(leave1out(res, cluster=bcg[&quot;alloc&quot;]))</code></p><pre class="out">            estimate     se    zval   pval   ci.lb   ci.ub        Q     Qp 
-alternate   -0.7659 0.2159 -3.5482 0.0004 -1.1890 -0.3428 127.9750 0.0000 
-random      -0.4813 0.2170 -2.2180 0.0266 -0.9066 -0.0560  28.2980 0.0000 
-systematic  -0.8380 0.2169 -3.8635 0.0001 -1.2631 -0.4129 135.6025 0.0000 
              tau2      I2      H2 
-alternate  0.3817 91.4543 11.7018 
-random     0.2116 87.8973  8.2626 
-systematic 0.3177 92.7783 13.8471 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(leave1out(res))</code></p><pre class="out">    estimate     se     zval   pval   ci.lb   ci.ub        Q     Qp      I2 
-1   -0.4514 0.0394 -11.4462 0.0000 -0.5287 -0.3741 151.9153 0.0000 92.7591 
-2   -0.4410 0.0395 -11.1512 0.0000 -0.5185 -0.3635 145.5727 0.0000 92.4436 
-3   -0.4495 0.0394 -11.4001 0.0000 -0.5267 -0.3722 150.5130 0.0000 92.6917 
-4   -0.3392 0.0414  -8.1874 0.0000 -0.4205 -0.2580  96.5629 0.0000 88.6085 
-5   -0.4614 0.0400 -11.5474 0.0000 -0.5397 -0.3831 151.6611 0.0000 92.7470 
-6   -0.3666 0.0448  -8.1809 0.0000 -0.4544 -0.2788 129.2200 0.0000 91.4874 
-7   -0.4466 0.0395 -11.3046 0.0000 -0.5241 -0.3692 146.2134 0.0000 92.4767 
-8   -0.7758 0.0520 -14.9267 0.0000 -0.8777 -0.6739  68.3763 0.0000 83.9126 
-9   -0.4532 0.0399 -11.3633 0.0000 -0.5314 -0.3751 152.5497 0.0000 92.7892 
-10  -0.4278 0.0399 -10.7338 0.0000 -0.5059 -0.3497 140.0446 0.0000 92.1454 
-11  -0.4698 0.0421 -11.1706 0.0000 -0.5522 -0.3874 151.8140 0.0000 92.7543 
-12  -0.4566 0.0394 -11.5865 0.0000 -0.5338 -0.3794 151.1253 0.0000 92.7213 
-13  -0.4637 0.0398 -11.6542 0.0000 -0.5417 -0.3858 150.1246 0.0000 92.6728 
         H2 
-1  13.8105 
-2  13.2339 
-3  13.6830 
-4   8.7784 
-5  13.7874 
-6  11.7473 
-7  13.2921 
-8   6.2160 
-9  13.8682 
-10 12.7313 
-11 13.8013 
-12 13.7387 
-13 13.6477 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(leave1out(res, transf=np.exp))</code></p><pre class="out">    estimate     zval   pval  ci.lb  ci.ub        Q     Qp      I2      H2 
-1    0.6367 -11.4462 0.0000 0.5894 0.6879 151.9153 0.0000 92.7591 13.8105 
-2    0.6434 -11.1512 0.0000 0.5954 0.6952 145.5727 0.0000 92.4436 13.2339 
-3    0.6380 -11.4001 0.0000 0.5905 0.6892 150.5130 0.0000 92.6917 13.6830 
-4    0.7123  -8.1874 0.0000 0.6568 0.7726  96.5629 0.0000 88.6085  8.7784 
-5    0.6304 -11.5474 0.0000 0.5829 0.6818 151.6611 0.0000 92.7470 13.7874 
-6    0.6931  -8.1809 0.0000 0.6348 0.7567 129.2200 0.0000 91.4874 11.7473 
-7    0.6398 -11.3046 0.0000 0.5921 0.6913 146.2134 0.0000 92.4767 13.2921 
-8    0.4603 -14.9267 0.0000 0.4158 0.5097  68.3763 0.0000 83.9126  6.2160 
-9    0.6356 -11.3633 0.0000 0.5878 0.6872 152.5497 0.0000 92.7892 13.8682 
-10   0.6520 -10.7338 0.0000 0.6030 0.7049 140.0446 0.0000 92.1454 12.7313 
-11   0.6251 -11.1706 0.0000 0.5757 0.6788 151.8140 0.0000 92.7543 13.8013 
-12   0.6334 -11.5865 0.0000 0.5864 0.6843 151.1253 0.0000 92.7213 13.7387 
-13   0.6289 -11.6542 0.0000 0.5817 0.6799 150.1246 0.0000 92.6728 13.6477 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(leave1out(res))</code></p><pre class="out">    estimate     se     zval   pval   ci.lb   ci.ub        Q     Qp      I2 
-1   -0.4722 0.0408 -11.5791 0.0000 -0.5521 -0.3923 167.2005 0.0000 93.4211 
-2   -0.4616 0.0409 -11.2751 0.0000 -0.5418 -0.3814 160.5154 0.0000 93.1471 
-3   -0.4702 0.0408 -11.5317 0.0000 -0.5501 -0.3903 165.7913 0.0000 93.3652 
-4   -0.3591 0.0435  -8.2533 0.0000 -0.4443 -0.2738 112.1274 0.0000 90.1897 
-5   -0.4832 0.0413 -11.6873 0.0000 -0.5642 -0.4021 166.3727 0.0000 93.3883 
-6   -0.3710 0.0451  -8.2328 0.0000 -0.4593 -0.2827 139.3918 0.0000 92.1086 
-7   -0.4660 0.0408 -11.4343 0.0000 -0.5459 -0.3861 158.6048 0.0000 93.0645 
-8   -0.8161 0.0531 -15.3842 0.0000 -0.9201 -0.7122  67.1837 0.0000 83.6270 
-9   -0.4747 0.0413 -11.4973 0.0000 -0.5557 -0.3938 167.7284 0.0000 93.4418 
-10  -0.4486 0.0413 -10.8488 0.0000 -0.5296 -0.3675 155.8992 0.0000 92.9442 
-11  -0.4911 0.0434 -11.3135 0.0000 -0.5762 -0.4060 166.5326 0.0000 93.3947 
-12  -0.4775 0.0407 -11.7236 0.0000 -0.5573 -0.3976 166.0703 0.0000 93.3763 
-13  -0.4853 0.0411 -11.7960 0.0000 -0.5659 -0.4046 164.7427 0.0000 93.3229 
         H2 
-1  15.2000 
-2  14.5923 
-3  15.0719 
-4  10.1934 
-5  15.1248 
-6  12.6720 
-7  14.4186 
-8   6.1076 
-9  15.2480 
-10 14.1727 
-11 15.1393 
-12 15.0973 
-13 14.9766 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(leave1out(res, transf=np.exp))</code></p><pre class="out">    estimate     zval   pval  ci.lb  ci.ub        Q     Qp      I2      H2 
-1    0.6236 -11.5791 0.0000 0.5757 0.6755 167.2005 0.0000 93.4211 15.2000 
-2    0.6303 -11.2751 0.0000 0.5817 0.6829 160.5154 0.0000 93.1471 14.5923 
-3    0.6249 -11.5317 0.0000 0.5769 0.6769 165.7913 0.0000 93.3652 15.0719 
-4    0.6983  -8.2533 0.0000 0.6413 0.7605 112.1274 0.0000 90.1897 10.1934 
-5    0.6168 -11.6873 0.0000 0.5688 0.6689 166.3727 0.0000 93.3883 15.1248 
-6    0.6900  -8.2328 0.0000 0.6317 0.7538 139.3918 0.0000 92.1086 12.6720 
-7    0.6275 -11.4343 0.0000 0.5793 0.6797 158.6048 0.0000 93.0645 14.4186 
-8    0.4421 -15.3842 0.0000 0.3985 0.4906  67.1837 0.0000 83.6270  6.1076 
-9    0.6220 -11.4973 0.0000 0.5737 0.6745 167.7284 0.0000 93.4418 15.2480 
-10   0.6385 -10.8488 0.0000 0.5888 0.6924 155.8992 0.0000 92.9442 14.1727 
-11   0.6120 -11.3135 0.0000 0.5621 0.6663 166.5326 0.0000 93.3947 15.1393 
-12   0.6204 -11.7236 0.0000 0.5728 0.6719 166.0703 0.0000 93.3763 15.0973 
-13   0.6155 -11.7960 0.0000 0.5679 0.6672 164.7427 0.0000 93.3229 14.9766 </pre></details>
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/leave1out.html#examples">the examples of the R help page <code>leave1out</code></a>.</p>
```
