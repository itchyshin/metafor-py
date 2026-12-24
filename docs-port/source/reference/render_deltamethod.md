```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `render_deltamethod`

```{raw} html
<p class="rd-title sig-summary">Print Method for &#x27;deltamethod&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.render_deltamethod(</span><span class="sig-l">    x, digits=None, signif_stars=True, signif_legend=None</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/tr_deltamethod_and_se_generics.py#L562-L588">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/print.deltamethod.html"><code>print.deltamethod</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">Text that R&#x27;s print.deltamethod() writes (with the blank lines of .space()).</pre></details><h4 class="py-notes-h">Examples</h4><p>The R help page has no example section; see deltamethod for examples.</p><h4 class="py-notes-h">Value: the Python result</h4><p>The function does not return an object (it writes the table).</p></div>
```

## Description

```{raw} html
<p>Function to print the results of deltamethod (R class &quot;deltamethod&quot;).</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'deltamethod'
print_deltamethod(
    x, digits=None, signif_stars=True, signif_legend=None, file=None
)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>the result of deltamethod (R class &quot;deltamethod&quot;).</td></tr><tr data-args="digits" data-r="digits"><td><code>digits</code></td><td><code>digits</code></td><td><code>None</code></td><td>integer to specify the number of decimal places to which the printed results should be rounded. If unspecified, the default is to take the value from the object.</td></tr><tr data-args="signif_stars" data-r="signif.stars"><td><code>signif_stars</code></td><td><code>signif.stars</code></td><td><code>True</code></td><td>logical to specify whether p-values should be encoded visually with &#x27;significance stars&#x27;.<br><span class="small">Python: R takes the default from options(&quot;show.signif.stars&quot;), which is TRUE unless changed; there is no such global option here.</span></td></tr><tr data-args="signif_legend" data-r="signif.legend"><td><code>signif_legend</code></td><td><code>signif.legend</code></td><td><code>None</code></td><td>logical to specify whether the legend for the &#x27;significance stars&#x27; should be printed. Defaults to the value for signif_stars.</td></tr><tr data-args="" data-r="..."><td><em>not available</em></td><td><code>...</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> other arguments.<br><span class="small">Python: Extra arguments are not accepted in Python.</span></td></tr></tbody></table>
```

## Details

```{raw} html
<p>The output is a table with the estimated coefficients, corresponding standard errors, test statistics, p-values, and confidence interval bounds.</p>
```

## Value

```{raw} html
<p>The function does not return an object.</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="deltamethod.html"><code>deltamethod</code></a>: standard errors and intervals for functions of the coefficients</li></ul>
```

## Compared with R

```{raw} html
<div class="status-ok"><p><strong>Measured.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found.</p></div>
<dl class="ev">
<dt>Group</dt><dd>print.deltamethod (printed text; render_deltamethod returns it, print_deltamethod writes it)</dd>
<dt>R reference cases</dt><dd>45</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>45 of the 45 R cases matched, 0 did not; 1 of the 45 are R errors, which Python also raised with the same text in 1 (run on 5 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-deltamethod-r14))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Typed inputs (no data set); each case is counted for the R function its call ends in. Each case was run through every exported name of the group that the case can reach, and matches only if all of them do. Post-fix rerun, 6 December 2026: the first comparison gave 817 of 821 and the 5 December record 820 of 821; one fix was made (a call without fun now stops with R&#x27;s own message, &#x27;argument &quot;fun&quot; is missing, with no default&#x27;) and only the Python side was rerun against the same stored R results and the same tolerances: 821 of 821. Not blind: the failing case and R&#x27;s text were known before the fix. It shows that Python now gives R&#x27;s result for these cases, not an independent test. </p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#dm_print_deltamethod_fresh">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.render_deltamethod(...)</code>.</p><div class="same-elsewhere"><ul><li>R <code>metafor</code> help page: <a href="https://wviechtb.github.io/metafor/reference/print.deltamethod.html"><code>print.deltamethod</code></a> (<a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/index.html">the reference index of the Julia version</a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/print.deltamethod.html"><code>print.deltamethod</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/print.deltamethod.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>print.deltamethod</code>.</p>
<p>R help page: <a href="topics/print.deltamethod.html"><code>print.deltamethod</code></a> (translated for Python on this page).</p>
<p>Reference index group: <a href="index.html#python-side-types-and-helpers">Python-side types and helpers</a> (a group of this site, not a section of R <code>metafor</code>'s <code>_pkgdown.yml</code>; R lists its help page <code>print.deltamethod</code> under Print Methods).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
