```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `transf_exp_int`

```{raw} html
<p class="rd-title sig-summary">Transformation Functions</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.transf_exp_int(xi, targs=None)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/transf.py#L488-L531">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/transf.html"><code>transf</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<p class="note short-ref">All transformation functions share one help page. Its description, usage, details and references are on <a href="topics/transf.html#transf_exp_int">Transformation functions</a>, where this function has its own entry; this page keeps what is specific to <code>transf_exp_int</code>: its notes, arguments, example and status.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">Integral back-transformation for the exponential (log) transformation.

Gives the mean of a log-normal variable with log-scale mean ``xi`` and
variance ``tau2``, i.e. ``exp(xi + tau2 / 2)``. Plain ``exp(xi)`` is the
median.

Parameters
----------
xi : array_like or float
    Values to be back-transformed (typically the model estimate or the
    confidence interval bounds on the transformed scale).
targs : dict, optional
    Dictionary with element ``tau2`` (the between-study variance, required)
    and optionally ``lower`` and ``upper`` (the limits of integration; see
    Notes). A bare number is read as ``tau2``.

Returns
-------
float or numpy.ndarray
    The transformed values (a float for scalar input, an array otherwise).

Notes
-----
The integral transformation averages the back-transformation over a normal distribution with mean ``xi`` and variance ``targs[&#x27;tau2&#x27;]``; see :func:`transf_ztor_int` for the general method.

For the exponential transformation the integral has a closed form, so ``lower`` and ``upper`` are not used and the result is exactly ``exp(xi + tau2 / 2)``.

See Also
--------
transf_exp_mode
transf_ilogit_int

Examples
--------
&gt;&gt;&gt; import metafor as mf
&gt;&gt;&gt; import numpy as np
&gt;&gt;&gt; round(mf.transf_exp_int(0.2, targs={&#x27;tau2&#x27;: 0.1}), 4)
1.284</pre></details><h4 class="py-notes-h">See also</h4><ul class="see-also"><li><a href="predict.html"><code>predict</code></a>: predicted values with confidence and prediction intervals, also for chosen moderator values</li><li><a href="escalc.html"><code>escalc</code></a>: compute effect sizes and their sampling variances</li></ul><h4 class="py-notes-h">Value: the Python result</h4><p>A numpy array (or a number for scalar input) with the transformed values.</p><h4 class="py-notes-h">Examples</h4><p>Back-transforms the pooled log risk ratio of the BCG data with exp and with the integral transformation transf_exp_int.</p></div>
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="xi" data-r="xi"><td><code>xi</code></td><td><code>xi</code></td><td><code>required</code></td><td>vector of values to be transformed (a number, list or numpy array).</td></tr><tr data-args="" data-r="ni"><td><em>not an argument of transf_exp_int</em></td><td><code>ni</code></td><td><code>n/a</code></td><td>vector of sample sizes (for transf_pft and transf_ipft).<br><span class="small">Python: taken by <a href="transf_ipft.html"><code>transf_ipft</code></a> (<code>ni</code>, default <code>None</code>), <a href="transf_pft.html"><code>transf_pft</code></a> (<code>ni</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="n1i"><td><em>not an argument of transf_exp_int</em></td><td><code>n1i</code></td><td><code>n/a</code></td><td>vector of sample sizes for the first group.<br><span class="small">Python: taken by <a href="transf_dtorbis.html"><code>transf_dtorbis</code></a> (<code>n1i</code>, default <code>None</code>), <a href="transf_dtorpb.html"><code>transf_dtorpb</code></a> (<code>n1i</code>, default <code>None</code>), <a href="transf_rpbtod.html"><code>transf_rpbtod</code></a> (<code>n1i</code>, default <code>None</code>), <a href="transf_rtod.html"><code>transf_rtod</code></a> (<code>n1i</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="n2i"><td><em>not an argument of transf_exp_int</em></td><td><code>n2i</code></td><td><code>n/a</code></td><td>vector of sample sizes for the second group.<br><span class="small">Python: taken by <a href="transf_dtorbis.html"><code>transf_dtorbis</code></a> (<code>n2i</code>, default <code>None</code>), <a href="transf_dtorpb.html"><code>transf_dtorpb</code></a> (<code>n2i</code>, default <code>None</code>), <a href="transf_rpbtod.html"><code>transf_rpbtod</code></a> (<code>n2i</code>, default <code>None</code>), <a href="transf_rtod.html"><code>transf_rtod</code></a> (<code>n2i</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="ti"><td><em>not an argument of transf_exp_int</em></td><td><code>ti</code></td><td><code>n/a</code></td><td>vector of person-times at risk (for transf_irft and transf_iirft).<br><span class="small">Python: taken by <a href="transf_iirft.html"><code>transf_iirft</code></a> (<code>ti</code>, default <code>None</code>), <a href="transf_irft.html"><code>transf_irft</code></a> (<code>ti</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="pc"><td><em>not an argument of transf_exp_int</em></td><td><code>pc</code></td><td><code>n/a</code></td><td>control group risk (either a single value or a vector).<br><span class="small">Python: taken by <a href="transf_lnortord.html"><code>transf_lnortord</code></a> (<code>pc</code>, default <code>None</code>), <a href="transf_lnortorr.html"><code>transf_lnortorr</code></a> (<code>pc</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="pi"><td><em>not an argument of transf_exp_int</em></td><td><code>pi</code></td><td><code>n/a</code></td><td>proportion of individuals falling into the first of the two groups that is created by the dichotomization. If not given, 0.5 is used.<br><span class="small">Python: taken by <a href="transf_rpbtorbis.html"><code>transf_rpbtorbis</code></a> (<code>pi</code>, default <code>None</code>), <a href="transf_rtorpb.html"><code>transf_rtorpb</code></a> (<code>pi</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="targs" data-r="targs"><td><code>targs</code></td><td><code>targs</code></td><td><code>None</code></td><td>dict with additional arguments for the transformation function (for example {&quot;tau2&quot;: 0.1, &quot;lower&quot;: -4, &quot;upper&quot;: 4}, or {&quot;ni&quot;: [...]} for transf_ipft_hm). For transf_dtomd a single number (the standard deviation) can be given. See &#x27;Details&#x27;.</td></tr></tbody></table>
```

## Examples

```{raw} html
<p class="small own-example">A short example that calls <code>transf_exp_int</code>, written for this site (it is not part of R's help page).</p>
```

```{code-block} python
:class: rd-verbatim

import numpy as np
from metafor import transf_exp_int

# average on the original scale when the true log values vary between studies (tau^2 is their variance)
x = np.array([-0.5, 0.2, 0.7])           # log risk ratios, for example
print(transf_exp_int(x, targs={"tau2": 0.1}))
```

```{raw} html
<details class="ex-output" open><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (1 line)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(transf_exp_int(x, targs={&quot;tau2&quot;: 0.1}))</code></p><pre class="out">[0.63762815 1.28402542 2.11700002]</pre></details>
```

## Compared with R

```{raw} html
<div class="status-ok"><p><strong>Measured.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found.</p></div>
<dl class="ev">
<dt>Group</dt><dd>the 58 transf_* functions</dd>
<dt>R reference cases</dt><dd>849</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>849 of the 849 R cases matched, 0 did not; 135 of the 849 are R errors, which Python also raised with the same text in 135; largest relative gap among passing value cases 8.5e-13 (first run on 3 December 2026; re-run on 4 December 2026 on the source as it stood after the fixes, with R 4.6.0 and <code>metafor</code> 5.3.4 run again in the same job)</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#helpers_transf">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.transf_exp_int(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/transf.html"><code>transf</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/transf.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/transf_exp_int.html"><code>transf_exp_int</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/transf.html"><code>transf</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/transf.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>transf.exp.int</code>.</p>
<p>R help page: <a href="topics/transf.html"><code>transf</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#convenience-functions">Convenience Functions</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
