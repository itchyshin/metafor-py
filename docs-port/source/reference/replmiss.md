```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `replmiss`

```{raw} html
<p class="rd-title sig-summary">Replace Missing Values in a Vector</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.replmiss(x, y, data=None)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/helpers.py#L36-L171">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/replmiss.html"><code>replmiss</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">Replace missing values in a vector.

Replaces the missing values (NaN / None) in ``x`` with the corresponding
values of ``y`` (R: ``replmiss()``). Non-missing values of ``x`` are never
changed.

Parameters
----------
x : array_like, str or None
    Vector that may contain missing values. Matrices, data frames, lists
    and factors are also accepted (elementwise replacement). A string is
    taken as a column name in ``data``.
y : array_like, scalar or str
    Either a single value or a vector of the same length as ``x`` with
    the replacement values. A string is taken as a column name in
    ``data``. If ``y`` is empty, ``x`` is returned unchanged.
data : data frame, dict or None, optional
    Data containing the variables named in ``x`` and ``y``.

Returns
-------
array_like
    ``x`` with its missing values replaced by the values of ``y``
    (a named vector stays named). Raises ``ValueError`` if the lengths of
    ``x`` and ``y`` differ and ``y`` is not a single value.

See Also
--------
conv_delta, conv_wald : Functions that fill in missing effect sizes.

Examples
--------
&gt;&gt;&gt; import numpy as np
&gt;&gt;&gt; import metafor as mf
&gt;&gt;&gt; x = np.array([1.0, np.nan, 3.0])
&gt;&gt;&gt; mf.replmiss(x, 0.0).tolist()
[1.0, 0.0, 3.0]
&gt;&gt;&gt; mf.replmiss(x, np.array([9.0, 8.0, 7.0])).tolist()
[1.0, 8.0, 3.0]

With column names and ``data``:

&gt;&gt;&gt; dat = {&quot;a&quot;: [1.0, np.nan, 3.0], &quot;b&quot;: [4.0, 5.0, np.nan]}
&gt;&gt;&gt; mf.replmiss(&quot;a&quot;, &quot;b&quot;, data=dat).tolist()
[1.0, 5.0, 3.0]</pre></details><h4 class="py-notes-h">Value: the Python result</h4><p>Vector x with the missing values replaced based on the scalar or vector y. An error is raised if the lengths of x and y differ and y is not a single value.</p></div>
```

## Description

```{raw} html
<p>Function to replace missing (NaN or None) values in a vector.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

replmiss(x, y, data=None)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>vector that may include one or more missing values, or a column name of data. Matrices, data frames, lists and factors are also accepted (elementwise replacement).</td></tr><tr data-args="y" data-r="y"><td><code>y</code></td><td><code>y</code></td><td><code>required</code></td><td>either a scalar or a vector of the same length as x with the value(s) to replace missing values with. If y is empty, x is returned unchanged.</td></tr><tr data-args="data" data-r="data"><td><code>data</code></td><td><code>data</code></td><td><code>None</code></td><td>optional data frame containing the variables given to the arguments above.</td></tr></tbody></table>
```

## Value

```{raw} html
<p>Vector <code>x</code> with the missing values replaced based on the scalar or vector <code>y</code>.</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/replmiss.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

import numpy as np
from metafor import replmiss

x = np.array([4, 2, 7, np.nan, 1, np.nan, 5])
x = replmiss(x, 0)
print(x)

x = np.array([4, 2, 7, np.nan, 1, np.nan, 5])
y = np.array([2, 3, 6, 5, 8, 1, 2])
x = replmiss(x, y)
print(x)
```

```{raw} html
<details class="ex-output" open><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (2 lines)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(x)</code></p><pre class="out">[4. 2. 7. 0. 1. 0. 5.]</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(x)</code></p><pre class="out">[4. 2. 7. 5. 1. 1. 5.]</pre></details>
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/replmiss.html#examples">the examples of the R help page <code>replmiss</code></a>.</p>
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
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.replmiss(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/replmiss.html"><code>replmiss</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/replmiss.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/replmiss.html"><code>replmiss</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/replmiss.html"><code>replmiss</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/replmiss.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>replmiss</code>.</p>
<p>R help page: <a href="topics/replmiss.html"><code>replmiss</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#convenience-functions">Convenience Functions</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
