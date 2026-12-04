```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `get_digits`

```{raw} html
<p class="rd-title sig-summary">Miscellaneous Options and Features</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.get_digits(xdigits=None, digits=None)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/mf_options.py#L229-L275">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/misc-options.html"><code>misc-options</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">Resolve the number of digits to use for each part of the output.

Starts from 4 digits everywhere, then applies the digits stored in a fitted object (``xdigits``), then the
``digits`` package option (see :func:`setmfopt`), and finally an explicit ``digits`` argument, so later
sources override earlier ones. R: the internal ``.get.digits()``.

Parameters
----------
xdigits : int, dict or array_like, optional
    Digits stored in a model object.
digits : int, dict or array_like, optional
    Digits given explicitly, e.g. in a function call. A single number applies to all parts of the output;
    a dict can name the parts.

Returns
-------
dict
    Number of digits for ``est``, ``se``, ``test``, ``pval``, ``ci``, ``var``, ``sevar``, ``fit`` and ``het``.
    The value for ``pval`` is at least 2.

See Also
--------
setmfopt, getmfopt

Examples
--------
&gt;&gt;&gt; import metafor as mf
&gt;&gt;&gt; mf.get_digits()[&quot;est&quot;]
4
&gt;&gt;&gt; d = mf.get_digits(digits=2)
&gt;&gt;&gt; d[&quot;est&quot;], d[&quot;pval&quot;]
(2, 2)
&gt;&gt;&gt; mf.get_digits(digits={&quot;est&quot;: 3})[&quot;se&quot;]
4</pre></details><h4 class="py-notes-h">Return value</h4><p>setmfopt returns None; getmfopt returns the value of the chosen option, all options, or default.</p><h4 class="py-notes-h">Note</h4><p>Options set with setmfopt stay in effect for the session; set an option to None to remove it.</p><h4 class="py-notes-h">See also</h4><ul class="see-also"><li><a href="setmfopt.html"><code>setmfopt</code></a>: change the package options</li><li><a href="getmfopt.html"><code>getmfopt</code></a>: read the package options</li><li><a href="get_digits.html"><code>get_digits</code></a>: the number of decimals used for each kind of value</li><li><a href="space_on.html"><code>space_on</code></a>: whether printed output starts and ends with an empty line</li></ul><h4 class="py-notes-h">Usage</h4><pre class="py-sig">setmfopt(digits={&quot;est&quot;: 2, &quot;se&quot;: 3, &quot;test&quot;: 2, &quot;pval&quot;: 3, &quot;ci&quot;: 2, &quot;var&quot;: 3, &quot;sevar&quot;: 3, &quot;fit&quot;: 3, &quot;het&quot;: 3})
setmfopt(space=False)
setmfopt(theme=&quot;custom&quot;, fg=&quot;gray95&quot;, bg=&quot;gray10&quot;)
getmfopt(&quot;digits&quot;)</pre><h4 class="py-notes-h">Examples</h4><p>The R help page has no examples section; the code snippets in &#x27;Details&#x27; illustrate setmfopt. No example script exists for this topic.</p><h4 class="py-notes-h">Details: the Python version</h4><ul><li>The options are stored and returned by getmfopt (and read by get_digits and space_on), but the print methods in this version do not yet read the digits, space and style options, and the plotting functions do not yet read the theme options.</li><li>In Python, setmfopt accepts and stores a style option (a dict, or False to switch styling off), but colored output is not available yet: printed output is always plain text.</li><li>In Python, setmfopt checks and stores theme (one of &quot;default&quot;, &quot;light&quot;, &quot;dark&quot;, &quot;auto&quot;, &quot;custom&quot; and the variants ending in 2), fg and bg, but the plotting functions do not read them yet.</li><li>The Python package does not carry out such a check.</li><li>In Python, the time argument is accepted by the model fitting functions but the processing time is not recorded or printed yet.</li><li>In Python, outlist is accepted by the model fitting functions but has no effect yet: the full object is always returned.</li><li>This is specific to R&#x27;s parallel package and has no equivalent in Python.</li></ul><h4 class="py-notes-h">Arguments</h4><p class="small">R's help page has no Arguments section; these are the arguments of the Python function.</p><table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="xdigits" data-r=""><td><code>xdigits</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> </td></tr><tr data-args="digits" data-r=""><td><code>digits</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> A number, or a dict naming the parts of the output (est, se, test, pval, ci, var, sevar, fit, het).</td></tr><tr data-args="" data-r=""><td><code>x</code><br><em>not an argument of get_digits</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> Name of the option to return; if omitted, all options are returned.<br><span class="small">Python: taken by <a href="getmfopt.html"><code>getmfopt</code></a> (<code>x</code>, default <code>unset</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r=""><td><code>default</code><br><em>not an argument of get_digits</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> Value returned if the option is not set.<br><span class="small">Python: taken by <a href="getmfopt.html"><code>getmfopt</code></a> (<code>default</code>, default <code>None</code>), which this help page also documents.</span></td></tr></tbody></table></div>
```

## Description

```{raw} html
<p>This page documents some miscellaneous options and features that do not fit very well elsewhere. The R help page has no arguments of its own; the options listed below are those of setmfopt and getmfopt.</p>
```

## Details

```{raw} html
<h3 class="rd-sub">Specifying the Confidence Level</h3><p>Several functions in the package have a level argument for specifying the confidence level when calculating confidence (and prediction) intervals. The default is to use a 95% level throughout the package by convention. Note that values &gt;= 1 are treated as coverage percentages, values between 0.5 and 1 as coverage proportions, and values below 0.5 as (two-sided) alpha values, so level=95 is the same as level=0.95 and level=0.05 (but level=0 is always treated as a 0% confidence level).</p><h3 class="rd-sub">Controlling the Number of Digits in the Output</h3><p>Many functions in the package have a digits argument, which can be used to control the number of digits that are displayed in the output when printing numeric values. For more control over the displayed output, one can set this argument to a named dict of the form digits={&quot;est&quot;: 2, &quot;se&quot;: 3, &quot;test&quot;: 2, &quot;pval&quot;: 3, &quot;ci&quot;: 2, &quot;var&quot;: 3, &quot;sevar&quot;: 3, &quot;fit&quot;: 3, &quot;het&quot;: 3}, where the elements control the displayed number of digits for various aspects of the output, namely: est for estimates (e.g., effect size estimates, model coefficients, predicted values), se for standard errors, test for test statistics, pval for p-values, ci for confidence/prediction interval bounds, var for sampling variances and variance components, sevar for standard errors thereof, fit for fit statistics, het for heterogeneity statistics.</p><p>Instead of setting this argument in each function call, one can use setmfopt(digits=...) to set the desired number of digits for the various elements. For example, setmfopt(digits={&quot;est&quot;: 2, &quot;se&quot;: 3, &quot;test&quot;: 2, &quot;pval&quot;: 3, &quot;ci&quot;: 2, &quot;var&quot;: 3, &quot;sevar&quot;: 3, &quot;fit&quot;: 3, &quot;het&quot;: 3}) could be a sensible choice when analyzing various types of standardized effect size measures.</p><p>The options are stored and returned by getmfopt (and read by get_digits and space_on).</p><h3 class="rd-sub">Styled Output with the crayon Package</h3><p>The crayon package provides colored output, and metafor uses it automatically when it is installed and loaded (on terminals that support ANSI color/highlight codes). The color style can be modified with setmfopt(style=...), where the elements header, body1, body2, na, section, text, result, stop, warning, message, verbose and legend specify the styles for various parts of the output; setmfopt(style=False) switches styling off.</p><h3 class="rd-sub">Removing Empty Lines Before and After the Output</h3><p>When printing output, an empty line is usually added before and after the output. For more compact output, this can be suppressed with setmfopt(space=False).</p><h3 class="rd-sub">Dark Mode for Plots</h3><p>By default, plots have a white background and use black (and other darker colors) as the plotting color. All plotting functions in the package are designed so that switching to a dark background is easily possible, by setting the background to a dark color (e.g., &quot;black&quot; or &quot;gray10&quot;) and the foreground color to a bright color (e.g., &quot;gray90&quot;, &quot;gray95&quot;, or &quot;white&quot;), for example with setmfopt(theme=&quot;custom&quot;, fg=&quot;gray95&quot;, bg=&quot;gray10&quot;). Figures that use additional colors for various plot elements then by default use colors that are compatible with the chosen background. With setmfopt(theme=&quot;dark&quot;), all plots use a dark mode; in RStudio, theme=&quot;auto&quot; (or &quot;auto2&quot;) follows the RStudio theme.</p><h3 class="rd-sub">Version Check</h3><p>Loading the package in an interactive session compares the installed version with the one on CRAN (or, with METAFOR_VERSION_CHECK=&quot;devel&quot;, the development version on GitHub) and notifies the user if a newer version exists; the check can be suppressed with the environment variable METAFOR_VERSION_CHECK=FALSE or options(metafor=list(check=FALSE)).</p><h3 class="rd-sub">Model Fitting / Processing Time</h3><p>The model fitting functions (rma.uni, rma.mh, rma.peto, rma.glmm, rma.mv, selmodel) and various other functions (e.g., confint, cumul, leave1out, profile, rstudent) keep track of the processing time, stored as element time (in seconds), and the argument time=TRUE prints it.</p><h3 class="rd-sub">Model Object Sizes</h3><p>The objects returned by the model fitting functions contain information needed by method functions, which can make them large. The undocumented argument outlist can reduce the object size (outlist=&quot;minimal&quot; keeps only what is needed to print the object, or a string such as outlist=&quot;coef=beta, vcov=vb&quot; names the objects to keep). There is no guarantee that method functions still work with only a subset of the information.</p><h3 class="rd-sub">Load Balancing</h3><p>Several functions can use parallel processing (e.g., profile with parallel=&quot;snow&quot;), and load balancing can be enabled with pbapply::pboptions(use_lb=TRUE).</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1-48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li></ul>
```

## Compared with R

```{raw} html
<div class="status-nv"><p><strong>NOT VERIFIED against R.</strong> No comparison with R is on record for this name yet, so treat its results as unchecked (not as wrong).</p><p>The name does not appear in any of the recorded test reports against R <code>metafor</code> 5.3-4 (a worked example or cross-check noted on this page is separate from those reports).</p></div>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.get_digits(...)</code>.</p><div class="same-elsewhere"><ul><li>R <code>metafor</code> help page: <a href="https://wviechtb.github.io/metafor/reference/misc-options.html"><code>misc-options</code></a> (<a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/index.html">the reference index of the Julia version</a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/misc-options.html"><code>misc-options</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/misc-options.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R help page: <a href="topics/misc-options.html"><code>misc-options</code></a> (translated for Python on this page).</p>
<p>Reference index group: <a href="index.html#python-side-types-and-helpers">Python-side types and helpers</a> (a group of this site, not a section of R <code>metafor</code>'s <code>_pkgdown.yml</code>; R lists its help page <code>misc-options</code> under Miscellaneous Documentation).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
