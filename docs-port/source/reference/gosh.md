```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `gosh`

```{raw} html
<p class="rd-title sig-summary">GOSH Plots for &#x27;rma&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.gosh(</span><span class="sig-l">    x, subsets=None, progbar=True, parallel=&quot;no&quot;, ncpus=1, cl=None, seed=None,</span><span class="sig-l">    fast=True, _prob=None</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/gosh_plot.py#L154-L282">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/gosh.html"><code>gosh</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<p class="small site-pointers">Drawn on the <a href="../plots/gosh.html">plot page <code>gosh</code></a>.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">R: gosh() for rma.uni, rma.mh and rma.peto objects: the model fitted to all (or to random) subsets.

Parameters
----------
x : fitted model (rma.uni, rma.mh or rma.peto).
subsets : int, optional
    Number of subsets.  With at most 10^6 possible subsets (or at most ``subsets``) every subset of at
    least p studies is fitted; otherwise ``subsets`` (default 10^6) random subsets are fitted.
progbar : bool
    As in R, the message &quot;Fitting &lt;n&gt; models (based on all possible / random subsets).&quot; is written to
    standard error when True (the default).  No progress bar is drawn.
parallel : {&quot;no&quot;, &quot;snow&quot;, &quot;multicore&quot;}
    &quot;multicore&quot; fits the subsets in ``ncpus`` forked worker processes (not on Windows), &quot;snow&quot; in ``ncpus``
    newly started ones (a script that uses &quot;snow&quot; needs the usual ``if __name__ == &quot;__main__&quot;:`` guard).
    As in R, ``ncpus`` &gt; 1 with ``parallel=&quot;no&quot;`` selects &quot;snow&quot;, and &quot;snow&quot; with one process runs serially.
    The result is the same as without parallel processing.
ncpus : int
    Number of worker processes.
cl : concurrent.futures.Executor, optional
    An executor to run the fits on (takes the place of R&#x27;s cluster object; selects &quot;snow&quot;).
seed : int, optional
    Seed of the random subsets (R: ``seed=`` passed through ``...``, that is ``set.seed(seed)``).  The
    subsets are drawn with a translation of R&#x27;s generator and of R&#x27;s ``sample()`` and ``dbinom()``, so the
    same seed selects the subsets R selects, in the same order.  Without ``seed`` the current stream of the
    generator continues (as in R).
fast : bool
    True uses the closed forms R uses for weighted intercept-only FE and DL models; False refits every
    subset with rma_uni (an independent check of the closed forms).

Returns
-------
Gosh
    R&#x27;s &#x27;gosh.rma&#x27; list: ``res`` (columns k, QE, I2, H2, tau2, tau and the coefficient(s)), ``incl``
    (boolean matrix, one row per subset, ordered by subset size), ``fit``, ``k``, ``int.only``, ``method``,
    ``measure``, ``digits``.</pre></details><h4 class="py-notes-h">Details: the Python version</h4><ul><li>In Python, random subsets are not available yet, so in those cases an error is raised.</li></ul><h4 class="py-notes-h">Note: the Python version</h4><ul><li>Parallel processing is not available in Python yet.</li></ul><h4 class="py-notes-h">Value: the Python result</h4><p>An object of class Gosh (R class &quot;gosh.rma&quot;), a dict-like object with the components below. The results can be printed with print and plotted with plot_gosh.</p></div>
```

## Description

```{raw} html
<p>Function to create GOSH plots for fitted models from rma_uni, rma_mh and rma_peto.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

gosh(
    x, subsets=None, progbar=True, parallel="no", ncpus=1, cl=None, seed=None,
    fast=True, _prob=None
)
# S3 method for class 'rma'
gosh(
    x, subsets=None, progbar=True, parallel="no", ncpus=1, cl=None, seed=None,
    fast=True, _prob=None
)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>a fitted model from rma_uni, rma_mh or rma_peto.</td></tr><tr data-args="subsets" data-r="subsets"><td><code>subsets</code></td><td><code>subsets</code></td><td><code>None</code></td><td>optional integer to specify the number of subsets.<br><span class="small">Python: Only all possible subsets can be used in Python so far: an error is raised when random subsets would be needed (more than 10^6 possible subsets, or subsets smaller than that number).</span></td></tr><tr data-args="progbar" data-r="progbar"><td><code>progbar</code></td><td><code>progbar</code></td><td><code>True</code></td><td><strong>Not available yet.</strong> logical to specify whether a progress bar should be shown.<br><span class="small">Python: No progress bar is shown in Python yet, and gosh() does not accept this argument.</span></td></tr><tr data-args="parallel" data-r="parallel"><td><code>parallel</code></td><td><code>parallel</code></td><td><code>&quot;no&quot;</code></td><td><strong>Not available yet.</strong> character string to specify whether parallel processing should be used (&quot;no&quot;, &quot;snow&quot; or &quot;multicore&quot;).<br><span class="small">Python: Parallel processing is not available in Python yet, and gosh() does not accept this argument.</span></td></tr><tr data-args="ncpus" data-r="ncpus"><td><code>ncpus</code></td><td><code>ncpus</code></td><td><code>1</code></td><td><strong>Not available yet.</strong> integer to specify the number of processes to use in the parallel processing.<br><span class="small">Python: Parallel processing is not available in Python yet.</span></td></tr><tr data-args="cl" data-r="cl"><td><code>cl</code></td><td><code>cl</code></td><td><code>None</code></td><td><strong>Not available yet.</strong> optional cluster to use if parallel=&quot;snow&quot;.<br><span class="small">Python: Parallel processing is not available in Python yet.</span></td></tr><tr data-args="" data-r="..."><td><em>not available</em></td><td><code>...</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> other arguments.<br><span class="small">Python: Extra arguments are not accepted in Python.</span></td></tr><tr data-args="seed" data-r=""><td><code>seed</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> </td></tr><tr data-args="fast" data-r=""><td><code>fast</code></td><td><em>not in R</em></td><td><code>True</code></td><td><strong>Python only.</strong> Use the closed-form solutions for weighted intercept-only equal-effects and DL models (as R does); fast=False refits every subset with rma_uni, which is slower but gives an independent check.</td></tr><tr data-args="_prob" data-r=""><td><code>_prob</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> </td></tr></tbody></table>
```

## Details

```{raw} html
<p>The model specified via x must be a model fitted with either the rma_uni, rma_mh, or rma_peto functions.</p><p>Olkin et al. (2012) proposed the GOSH (graphical display of study heterogeneity) plot, which is based on examining the results of an equal-effects model in all possible subsets of size 1, ..., k of the k studies included in a meta-analysis. In a homogeneous set of studies, the pooled estimates obtained this way should form a roughly symmetric, contiguous, and unimodal distribution. On the other hand, when the distribution is multimodal, then this suggests the presence of heterogeneity, possibly due to outliers and/or distinct subgroups of studies. Plotting the pooled estimates against some measure of heterogeneity (e.g., I², H², or the Q-statistic) can also help to reveal subclusters, which are indicative of heterogeneity. The same type of plot can be produced by first fitting an equal-effects model with either the rma_uni (using method=&quot;EE&quot;), rma_mh, or rma_peto functions and then passing the fitted model object to the gosh function and then plotting the results.</p><p>For models fitted with the rma_uni function (which may be random-effects or mixed-effects meta-regressions models), the idea underlying this type of plot can be generalized (Viechtbauer, 2021) by examining the distribution of all model coefficients, plotting them against each other, and against some measure of (residual) heterogeneity (including the estimate of τ² or its square root).</p><p>Note that for models without moderators, application of the method requires fitting a total of $2^k - 1$ models, which could be an excessively large number when k is large. For example, for k = 10, there are only 1023 possible subsets, but for k = 20, this number already grows to 1,048,575. For even larger k, it may become computationally infeasible to consider all possible subsets. Instead, we can then examine (a sufficiently large number of) random subsets.</p><p>By default, if the number of possible subsets is ≤ 10^6, the function will consider all possible subsets and otherwise 10^6 random subsets. One can use the subsets argument to specify a different number of subsets to consider. If subsets is specified and it is actually larger than the number of possible subsets, then the function automatically only considers the possible subsets and does not use random subsets.</p><p>When x is an equal-effects model or a random-effects model fitted using method=&quot;DL&quot;, provisions have been made to speed up the model fitting to the various subsets. For random-effects models using some other estimator of τ² (especially an iterative one like method=&quot;REML&quot;), the computations will be considerably slower.</p>
```

## Value

```{raw} html
<p>An object of class <code>&quot;gosh.rma&quot;</code>. The object is a list containing the following components:</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>res</code></td><td><code>res</code></td><td>the results for each subset (columns k, QE, I2, H2, tau2, tau and the model coefficient(s)).</td></tr><tr><td><code>incl</code></td><td><code>incl</code></td><td>a matrix indicating which studies were included in which subset.</td></tr><tr><td><code>fit, k, int.only, method, measure</code></td><td><code>...</code></td><td>some additional elements/values.</td></tr></tbody></table><p>The results can be printed with the <code>print</code> function and plotted with the <code>plot</code> function.</p>
```

## Note

```{raw} html
<p>On machines with multiple cores, one can try to speed things up by delegating the model fitting to separate worker processes (parallel=&quot;snow&quot; or parallel=&quot;multicore&quot; and ncpus larger than 1).</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Olkin, I., Dahabreh, I. J., &amp; Trikalinos, T. A. (2012). GOSH - a graphical display of study heterogeneity. Research Synthesis Methods, 3(3), 214–223. <a href="https://doi.org/10.1002/jrsm.1053">https://doi.org/10.1002/jrsm.1053</a></li><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1–48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li><li>Viechtbauer, W. (2021). Model checking in meta-analysis. In C. H. Schmid, T. Stijnen, &amp; I. R. White (Eds.), Handbook of meta-analysis (pp. 219–254). Boca Raton, FL: CRC Press. <a href="https://doi.org/10.1201/9781315119403">https://doi.org/10.1201/9781315119403</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="rma_uni.html"><code>rma_uni</code></a>: fit an equal-, fixed- or random-effects model, or a meta-regression with moderators</li><li><a href="rma_mh.html"><code>rma_mh</code></a>: pool 2x2 tables or person-time data with the Mantel-Haenszel method</li><li><a href="rma_peto.html"><code>rma_peto</code></a>: pool 2x2 tables with Peto&#x27;s one-step method for odds ratios</li><li><a href="influence.html"><code>influence</code></a>: case diagnostics that flag outliers and influential studies</li><li><a href="plot_gosh.html"><code>plot_gosh</code></a>: plot the results of the subset fits</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/gosh.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python. 1 part that R wraps in <code>\dontrun{}</code> is marked <em>not run by default (as in R)</em>.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
import metafor as mf
from metafor import *

dat = escalc(measure="OR", ai="ai", n1i="n1i", ci="ci", n2i="n2i", data=load_dataset("dat.egger2001"))
res = rma("yi", "vi", data=dat, method="EE")

### calculate log odds ratios and corresponding sampling variances
### meta-analysis of all trials including ISIS-4 using an equal-effects model
### fit FE model to all possible subsets (65535 models)
# ---- not run by default (as in R): R wraps this part in \dontrun{} ----
sav = gosh(res, progbar=False)
print(sav)

### create GOSH plot
### red points for subsets that include and blue points
### for subsets that exclude study 16 (the ISIS-4 trial)
plot(sav, out=16, breaks=100)
# ---- end of the part not run by default ----
```

```{raw} html
<p class="small ex-out">What this prints with <code>metafor</code> for Python:</p>
```

```{code-block} text
:class: rd-verbatim


Model fits attempted: 65535
Model fits succeeded: 65535

            mean     min      q1  median      q3     max 
k         8.0001  1.0000  7.0000  8.0000  9.0000 16.0000 
QE       16.2141  0.0000  8.6068 14.1750 23.9552 47.0593 
I2       45.1552  0.0000 24.8066 52.5244 68.6902 87.5350 
H2        2.2396  0.0000  1.3299  2.1063  3.1939  8.0225 
                                                         
tau       0.0000  0.0000  0.0000  0.0000  0.0000  0.0000 
estimate -0.3424 -2.4075 -0.5535  0.0148  0.0354  0.2231
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/gosh.html#examples">the examples of the R help page <code>gosh</code></a>.</p>
```

## Compared with R

```{raw} html
<div class="notice"><p><strong>Partly matches R.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not Measured: the record lists gaps (see the gap line); no tolerance is recorded. Counts not reconciled: 7 of 7 cases are recorded as matching, yet the same record lists a difference from R in 36 of 511 DL subsets. These numbers are not a match count.</p></div>
<dl class="ev">
<dt>Group</dt><dd>gosh + plot.gosh</dd>
<dt>R reference cases</dt><dd>7</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>Recorded in the report (not a match count): 7 (recorded test report only (the plot suite re-ran its own suites; the authors did not))</dd>
<dt>Unmatched, measured gap</dt><dd>Python refit H2 differs from R for 36 of 511 DL subsets (R uses Q/(k-1)); random subsets and the mods pairs layout were not implemented when this was recorded; random subsets are now identical to R&#x27;s (second check, 1 December). The 7 of 7 count and this recorded difference are not reconciled in the reports.</dd>
<dt>Source</dt><dd><code>project notes (plot comparison record)</code></dd>
</dl>
<p class="notice"><strong>Counts not reconciled: 7 of 7 cases are recorded as matching, yet the same record lists a difference from R in 36 of 511 DL subsets. These numbers are not a match count.</strong></p>
<p class="note">Rendering is a re-draw, not a pixel copy (plot record): the figure data and shapes were compared as recorded graphics primitives, not as pixels.</p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#p_gosh">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.gosh(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/gosh.html"><code>gosh</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/gosh.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/gosh.html"><code>gosh</code></a></li></ul><p class="note-on-r"><strong>Note on R:</strong> gosh(): random subset sizes depend on last-bit ties of dbinom()</p><p class="note-on-r"><strong>Note on R:</strong> gosh(): the random subsets for a given seed differ between arm64 and x86-64 builds of R</p></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/gosh.html"><code>gosh</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/gosh.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>gosh</code>, <code>gosh.rma</code>.</p>
<p>R help page: <a href="topics/gosh.html"><code>gosh</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#plots-figures">Plots / Figures</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
