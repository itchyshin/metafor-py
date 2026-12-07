```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `dfround`

```{raw} html
<p class="rd-title sig-summary">Round Variables in a Data Frame</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.dfround(x, digits=None, drop0=True)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/helpers.py#L174-L264">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/dfround.html"><code>dfround</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">Round the numeric variables in a data frame.

A convenience function to round the numeric variables of a data frame,
possibly to different numbers of digits (R: ``dfround()``). Non-numeric
variables are left as they are.

Parameters
----------
x : data frame
    A data frame (``RDataFrame`` or a pandas ``DataFrame``). A matrix is
    also accepted and treated as a data frame.
digits : int or array_like, optional
    Either a single integer (used for all numeric variables) or a vector
    with one value per column of ``x``. For non-numeric columns any
    value (or missing) can be given. Defaults to 0.
drop0 : bool or array_like of bool, default True
    Whether trailing zeros after the decimal mark are removed. May be a
    vector with one value per column.

Returns
-------
data frame
    A copy of ``x`` with the numeric variables rounded. Variables for
    which ``drop0=False`` are formatted to exactly ``digits`` decimals
    and are returned as character (string) variables.

Raises
------
ValueError
    If ``x`` is not a data frame, or if ``digits`` or ``drop0`` have a
    length that does not match the number of columns.

See Also
--------
replmiss : Replace missing values.

Examples
--------
&gt;&gt;&gt; import numpy as np
&gt;&gt;&gt; import metafor as mf
&gt;&gt;&gt; dat = mf.RDataFrame({&quot;yi&quot;: np.array([0.12345, -0.5]),
...                      &quot;vi&quot;: np.array([0.0123, 0.2])})
&gt;&gt;&gt; out = mf.dfround(dat, 2)
&gt;&gt;&gt; out[&quot;yi&quot;].tolist(), out[&quot;vi&quot;].tolist()
([0.12, -0.5], [0.01, 0.2])

Different digits per column, keeping trailing zeros (gives text):

&gt;&gt;&gt; out = mf.dfround(dat, [2, 3], drop0=False)
&gt;&gt;&gt; out[&quot;yi&quot;].tolist(), out[&quot;vi&quot;].tolist()
([&#x27;0.12&#x27;, &#x27;-0.50&#x27;], [&#x27;0.012&#x27;, &#x27;0.200&#x27;])</pre></details><h4 class="py-notes-h">See also</h4><ul class="see-also"><li><a href="fmtx.html"><code>fmtx</code></a>: format numbers with a fixed number of decimals</li></ul><h4 class="py-notes-h">Value: the Python result</h4><p>Returns the data frame with variables rounded as specified.</p><h4 class="py-notes-h">Examples</h4><p>Rounds the coefficient table of a BCG meta-regression (ablat and year) to different numbers of digits per column.</p></div>
```

## Description

```{raw} html
<p>Function to round the numeric variables in a data frame.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

dfround(x, digits=None, drop0=True)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>a data frame (an RDataFrame or a pandas DataFrame; a matrix is also accepted and treated as a data frame).</td></tr><tr data-args="digits" data-r="digits"><td><code>digits</code></td><td><code>digits</code></td><td><code>None</code></td><td>either a single integer or a numeric vector of the same length as there are columns in x.<br><span class="small">Python: R has no default for digits.</span></td></tr><tr data-args="drop0" data-r="drop0"><td><code>drop0</code></td><td><code>drop0</code></td><td><code>True</code></td><td>logical (or a vector thereof) to specify whether trailing zeros after the decimal mark should be removed.</td></tr></tbody></table>
```

## Details

```{raw} html
<p>A simple convenience function to round the numeric variables in a data frame, possibly to different numbers of digits. Hence, digits can either be a single integer (which will then be used to round all numeric variables to the specified number of digits) or a numeric vector (of the same length as there are columns in x) to specify the number of digits to which each variable should be rounded.</p><p>Non-numeric variables are skipped. If digits is a vector, some arbitrary value (or None) can be specified for those variables.</p><p>Note: When drop0=False, the numbers are formatted to exactly digits decimals (as R&#x27;s formatC does), which turns them into character (string) variables.</p>
```

## Value

```{raw} html
<p>Returns the data frame with variables rounded as specified.</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/dfround.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
import metafor as mf
from metafor import *

dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=load_dataset("dat.bcg"))
res = rma("yi", "vi", mods="~ ablat + year", data=dat)
# coef(summary(res)) in R is the coefficient table; the package has no such accessor, so build it from the fit's components
tab = RDataFrame({"estimate": np.ravel(res.beta), "se": np.asarray(res.se), "zval": np.asarray(res.zval), "pval": np.asarray(res.pval),
                  "ci.lb": np.asarray(res.ci_lb), "ci.ub": np.asarray(res.ci_ub)}, row_names=["intrcpt", "ablat", "year"])
print(tab.to_pandas())
print(dfround(tab, digits=[2, 3, 2, 3, 2, 2]).to_pandas())
```

```{raw} html
<details class="ex-output" open><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (8 lines)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(tab.to_pandas())</code></p><pre class="out">         estimate         se      zval      pval      ci.lb      ci.ub
intrcpt -3.545505  29.095880 -0.121856  0.903013 -60.572382  53.481371
ablat   -0.028011   0.010234 -2.737069  0.006199  -0.048070  -0.007953
year     0.001908   0.014684  0.129909  0.896639  -0.026872   0.030687</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(dfround(tab, digits=[2, 3, 2, 3, 2, 2]).to_pandas())</code></p><pre class="out">         estimate      se  zval   pval  ci.lb  ci.ub
intrcpt     -3.55  29.096 -0.12  0.903 -60.57  53.48
ablat       -0.03   0.010 -2.74  0.006  -0.05  -0.01
year         0.00   0.015  0.13  0.897  -0.03   0.03</pre></details>
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/dfround.html#examples">the examples of the R help page <code>dfround</code></a>.</p>
```

## Compared with R

```{raw} html
<div class="status-ok"><p><strong>Measured.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found.</p></div>
<dl class="ev">
<dt>Group</dt><dd>replmiss, dfround</dd>
<dt>R reference cases</dt><dd>88</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>88 of the 88 R cases matched, 0 did not; 8 of the 88 are R errors, which Python also raised with the same text in 8; largest relative gap among passing value cases 3.5e-15 (first run on 3 December 2026; re-run on 4 December 2026 on the source as it stood after the fixes, with R 4.6.0 and <code>metafor</code> 5.3.4 run again in the same job)</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#helpers_utils">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.dfround(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/dfround.html"><code>dfround</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/dfround.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/dfround.html"><code>dfround</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/dfround.html"><code>dfround</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/dfround.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>dfround</code>.</p>
<p>R help page: <a href="topics/dfround.html"><code>dfround</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#convenience-functions">Convenience Functions</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
