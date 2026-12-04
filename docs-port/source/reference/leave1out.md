```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `leave1out`

```{raw} html
<p class="rd-title sig-summary">Leave-One-Out Diagnostics for &#x27;rma&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.leave1out(</span><span class="sig-l">    x, cluster=None, digits=None, transf=None, targs=None, na_action=None,</span><span class="sig-l">    time=False, code1=None, code2=None</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/influence_diagnostics.py#L263-L424">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/leave1out.html"><code>leave1out</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<p class="small site-pointers">Worked example: <a href="../examples/leave1out-bcg.html">leave-one-out</a>.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><div class="note"><p><strong>In plain words.</strong> <code>leave1out</code> refits the model leaving out one study at a time, to show whether any single study drives the result. Worked example: <a href="../examples/leave1out-bcg.html">leave-one-out analysis</a>.</p></div><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">Leave-one-out analysis for a model without moderators.

The model is refitted repeatedly, leaving out one study (or one cluster level) at a time, so that one can
judge how strongly the pooled estimate and the heterogeneity statistics depend on each study.
R: ``leave1out()``.

Parameters
----------
x : RmaUni, RmaMh or RmaPeto
    A fitted model from :func:`rma_uni` (equal- or random-effects, no moderators), :func:`rma_mh` or
    :func:`rma_peto`. For the last two, each refit uses the 2x2 tables stored in the fitted object.
cluster : array_like, optional
    Clustering variable, with the same length as the data originally passed to the fitting function. If given,
    each level of the variable is left out in turn instead of each study. Subsetting and removal of missing
    values done in the original fit is applied to it automatically.
digits : int, optional
    Number of decimal places for printing. If None, the value stored in ``x`` is used.
transf : callable, optional
    Function applied to the estimates and the confidence interval bounds (e.g. ``np.exp``). The standard errors
    are then set to NaN. If None, no transformation is used.
targs : optional
    Extra arguments for ``transf``.
na_action : str, optional
    How to handle studies with missing values: &quot;na.omit&quot;, &quot;na.exclude&quot;, &quot;na.pass&quot; or &quot;na.fail&quot;. By default
    the value the model was fitted with (``na_action`` of the fitting function, &quot;na.omit&quot; unless given).
time : bool, default False
    Whether the elapsed time is printed when the function finishes, in R&#x27;s format.
code1, code2 : str, optional
    Python code (as a string) run once before the refitting loop (``code1``) and at the start of every pass of
    the loop (``code2``), for debugging and tracing, as in R. Both run in one shared namespace that holds
    ``x``, ``i`` (number of the current pass, counted from 1 as in R; 0 in ``code1``) and ``np``.

Returns
-------
ListRma
    Fields ``estimate``, ``se``, ``zval``, ``pval``, ``ci_lb``, ``ci_ub``, ``Q``, ``Qp``, ``tau2`` (random-effects
    models only), ``I2``, ``H2`` and ``slab`` (labels of the left-out studies, prefixed with &quot;-&quot;). When the model
    used ``test`` &quot;t&quot;, &quot;knha&quot; or &quot;adhoc&quot;, ``zval`` is called ``tval``.

Raises
------
ValueError
    If ``x`` has moderators, has only one study, or is of an unsupported type.

Notes
-----
A fit that is impossible after a deletion gives NaN for that row.

References
----------
Viechtbauer, W., &amp; Cheung, M. W.-L. (2010). Outlier and influence diagnostics for meta-analysis. *Research
Synthesis Methods*, 1(2), 112-125.

See Also
--------
cumul, influence, rstudent

Examples
--------
&gt;&gt;&gt; import numpy as np
&gt;&gt;&gt; import metafor as mf
&gt;&gt;&gt; yi = [0.12, 0.45, -0.20, 0.33, 0.61, 0.05, 0.28]
&gt;&gt;&gt; vi = [0.04, 0.06, 0.03, 0.05, 0.09, 0.02, 0.04]
&gt;&gt;&gt; res = mf.rma(yi, vi)
&gt;&gt;&gt; loo = mf.leave1out(res)
&gt;&gt;&gt; np.round(loo.estimate, 3)
array([0.197, 0.139, 0.229, 0.158, 0.132, 0.219, 0.166])
&gt;&gt;&gt; list(loo.slab[:3])
[np.str_(&#x27;-1&#x27;), np.str_(&#x27;-2&#x27;), np.str_(&#x27;-3&#x27;)]
&gt;&gt;&gt; np.round(mf.leave1out(res, transf=np.exp).estimate, 3)
array([1.218, 1.149, 1.257, 1.171, 1.141, 1.244, 1.181])
&gt;&gt;&gt; mf.leave1out(res, cluster=[&quot;a&quot;, &quot;a&quot;, &quot;b&quot;, &quot;b&quot;, &quot;c&quot;, &quot;c&quot;, &quot;c&quot;]).slab.tolist()
[&#x27;-a&#x27;, &#x27;-b&#x27;, &#x27;-c&#x27;]

A Mantel-Haenszel fit from 2x2 tables (log odds ratios):

&gt;&gt;&gt; mh = mf.rma_mh(ai=[4, 6, 3, 8, 5], bi=[16, 14, 17, 12, 15],
...                ci=[2, 5, 1, 6, 2], di=[18, 15, 19, 14, 18])
&gt;&gt;&gt; np.round(mf.leave1out(mh).estimate, 4)
array([0.6133, 0.7848, 0.579 , 0.7294, 0.5498])</pre></details><h4 class="py-notes-h">Value: the Python result</h4><p>A ListRma result object (R class &quot;list.rma&quot;); fields are attributes (x.ci_lb) and can also be read with R&#x27;s names (x[&quot;ci.lb&quot;]). It prints like R; use as_data_frame to turn it into a data frame. When the model was fitted with test=&quot;t&quot;, &quot;knha&quot;, &quot;hksj&quot; or &quot;adhoc&quot;, zval is called tval.</p><h4 class="py-notes-h">Examples</h4><p>The R examples of this help page, translated line by line.</p></div>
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
    time=False, code1=None, code2=None
)
# S3 method for class 'rma.uni'
leave1out(
    x, cluster=None, digits=None, transf=None, targs=None, na_action=None,
    time=False, code1=None, code2=None
)
# S3 method for class 'rma.mh'
leave1out(
    x, cluster=None, digits=None, transf=None, targs=None, na_action=None,
    time=False, code1=None, code2=None
)
# S3 method for class 'rma.peto'
leave1out(
    x, cluster=None, digits=None, transf=None, targs=None, na_action=None,
    time=False, code1=None, code2=None
)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>A fitted model: the result of rma_uni (equal- or random-effects model, no moderators), rma_mh or rma_peto.</td></tr><tr data-args="cluster" data-r="cluster"><td><code>cluster</code></td><td><code>cluster</code></td><td><code>None</code></td><td>Optional vector to specify a clustering variable.</td></tr><tr data-args="digits" data-r="digits"><td><code>digits</code></td><td><code>digits</code></td><td><code>None</code></td><td>Optional integer: number of decimal places to which the printed results are rounded. If unspecified, the value stored in the model is used.</td></tr><tr data-args="transf" data-r="transf"><td><code>transf</code></td><td><code>transf</code></td><td><code>None</code></td><td>Optional function to transform the estimates and interval bounds (e.g., transf=np.exp; see also the transf_* functions). If unspecified, no transformation is used.</td></tr><tr data-args="targs" data-r="targs"><td><code>targs</code></td><td><code>targs</code></td><td><code>None</code></td><td>Optional arguments needed by the function given to transf.</td></tr><tr data-args="" data-r="progbar"><td><em>not available</em></td><td><code>progbar</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> Logical: whether a progress bar should be shown.<br><span class="small">Python: Not available in Python yet: no progress bar is shown.</span></td></tr><tr data-args="" data-r="..."><td><em>not available</em></td><td><code>...</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> Other arguments.<br><span class="small">Python: No further arguments are accepted.</span></td></tr><tr data-args="na_action" data-r=""><td><code>na_action</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> How studies with missing values are handled (&quot;na.omit&quot;, &quot;na.exclude&quot;, &quot;na.pass&quot; or &quot;na.fail&quot;), replacing R&#x27;s global na.action option.</td></tr><tr data-args="time" data-r=""><td><code>time</code></td><td><em>not in R</em></td><td><code>False</code></td><td><strong>Python only.</strong> </td></tr><tr data-args="code1" data-r=""><td><code>code1</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> </td></tr><tr data-args="code2" data-r=""><td><code>code2</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> </td></tr></tbody></table>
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
<ul class="see-also"><li><a href="rma_uni.html"><code>rma_uni</code></a>: fit an equal-, fixed- or random-effects model, or a meta-regression with moderators</li><li><a href="rma_mh.html"><code>rma_mh</code></a>: pool 2x2 tables or person-time data with the Mantel-Haenszel method</li><li><a href="rma_peto.html"><code>rma_peto</code></a>: pool 2x2 tables with Peto&#x27;s one-step method for odds ratios</li></ul>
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
<p class="small ex-out">What this prints with <code>metafor</code> for Python (the first 60 lines):</p>
```

```{code-block} text
:class: rd-verbatim


    estimate     se    zval   pval   ci.lb   ci.ub        Q     Qp   tau2 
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
-13 92.3444 13.0623 


    estimate    zval   pval  ci.lb  ci.ub        Q     Qp   tau2      I2 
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
-13 13.0623 
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/leave1out.html#examples">the examples of the R help page <code>leave1out</code></a>.</p>
```

## Compared with R

```{raw} html
<div class="notice"><p><strong>Partly matches R.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not Measured: for the group &quot;influence family: hatvalues, weights, rstandard, rstudent, influence, cooks.distance, dfbetas, leave1out, cumul&quot;, matched: 409 of 446 recorded R cases and the record lists gaps (see the gap line); for the group &quot;printed output of the influence and bias results (leave1out, cumul, influence, rstandard, rstudent, dfbetas, trimfill, regtest, ranktest, fsn, tes, hc, hettest, vif)&quot;, matched: 47 of 47 recorded R cases.</p></div>
<dl class="ev">
<dt>Group</dt><dd>influence family: hatvalues, weights, rstandard, rstudent, influence, cooks.distance, dfbetas, leave1out, cumul</dd>
<dt>R reference cases</dt><dd>446</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>409 of the 446 R cases matched, 37 did not; 61 of the 446 are R errors, which Python also raised with the same text in 57; largest relative gap among passing value cases 7.3e-11 (re-run on 3 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job)</dd>
<dt>Unmatched, measured gap</dt><dd>rma_mv with reestimate=TRUE (20 cases): each refit is optimised by <code>metafor</code> for Python&#x27;s own optimiser, gaps up to 1.2e-5 absolute and 3.1e-3 relative. rma_uni with the uncentred year moderator (7 cases): differences up to 6.4e-9 absolute, consistent with a badly conditioned X&#x27;WX. rma_mv kon_mods with reestimate=FALSE (6 cases): up to 5.7e-11 absolute. na.fail error text with hatvalues and weights type=matrix (4 cases): R wraps the message, Python does not.</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">No per-case tolerance override (the 27 November suites had overrides up to 1e-4). </p>
<dl class="ev">
<dt>Group</dt><dd>printed output of the influence and bias results (leave1out, cumul, influence, rstandard, rstudent, dfbetas, trimfill, regtest, ranktest, fsn, tes, hc, hettest, vif)</dd>
<dt>R reference cases</dt><dd>47</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>47 of the 47 R cases matched, 0 did not; 1 of the 47 are R errors, which Python also raised with the same text in 1 (re-run on 3 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job)</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">3 to 5 cases per function on three data sets (bcg, hackshaw1998, egger2001). Counted apart from the influence and bias groups. </p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#influence">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.leave1out(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/leave1out.html"><code>leave1out</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/leave1out.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/leave1out.html"><code>leave1out</code></a></li></ul><p class="note-on-r"><strong>Note on R:</strong> leave1out(transf=&lt;not a function&gt;): the result cannot be printed</p></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/leave1out.html"><code>leave1out</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/leave1out.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>leave1out</code>, <code>leave1out.rma.mh</code>, <code>leave1out.rma.peto</code>, <code>leave1out.rma.uni</code>.</p>
<p>R help page: <a href="topics/leave1out.html"><code>leave1out</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#model-diagnostics">Model Diagnostics</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
