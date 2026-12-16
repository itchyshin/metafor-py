```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `format_real`

```{raw} html
<p class="rd-title sig-summary">R&#x27;s format() of a numeric vector (formatReal with R_print.digits = digits, scipen = 0): fixed notation with a common number of decimals unless scientific notation is narrower; NA as &quot;NA&quot;; common width.</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.format_real(vals, digits=7)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/tr_print_permutest_gosh_profile_selmodel.py#L134-L167">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small no-rd">No R help page: this is a Python-only helper: R <code>metafor</code> has no help page for this name, so this page shows the Python signature and docstring only.</p>
```

## Documentation

```{raw} html
<pre class="docstring">R&#x27;s format() of a numeric vector (formatReal with R_print.digits = digits, scipen = 0): fixed notation
with a common number of decimals unless scientific notation is narrower; NA as &quot;NA&quot;; common width.</pre>
```


## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="vals" data-r=""><td><code>vals</code></td><td><em>not in R</em></td><td><code>required</code></td><td><strong>Python only.</strong> There is no R help page for this name.</td></tr><tr data-args="digits" data-r=""><td><code>digits</code></td><td><em>not in R</em></td><td><code>7</code></td><td><strong>Python only.</strong> There is no R help page for this name.</td></tr></tbody></table>
```

## R <code>metafor</code>

```{raw} html
<p>No R <code>metafor</code> function of this name. This is a Python-side name (container type, constant or helper).</p>
```

## Compared with R

```{raw} html
<div class="notice"><p><strong>Partly matches R.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not Measured: matched: 65 of 67 recorded R cases; the record lists gaps (see the gap line).</p></div>
<dl class="ev">
<dt>Group</dt><dd>format(x, digits =) (compared with the base R function, not a <code>metafor</code> function)</dd>
<dt>R reference cases</dt><dd>67</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>65 of the 67 R cases matched, 2 did not; 0 of the 67 are R errors, which Python also raised with the same text in 0 (run on 5 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-printers-selperm-r14))</dd>
<dt>Unmatched, measured gap</dt><dd>2 case(s) did not match. fmt/nan, fmt/nan-mid: NaN: <code>metafor</code> for Python keeps one missing-value code, so NaN prints as &#x27;NA&#x27; where R prints &#x27;NaN&#x27; (a design choice of <code>metafor</code> for Python, not changed)</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Typed inputs (no data set); each case is counted for the R function its call ends in. Post-fix rerun, third: the first comparison gave 191 of 210 (printers); the package was then fixed (class-check texts, number formatting in format_real) and only the Python side was rerun, which gave 200 of 210, and again on 6 December 2026 and on 9 December 2026 with the same 200. On 9 December 2026 the comparison script was repaired after the results were seen (not blind): in the four format_real cases fmt/avogadro-d8, fmt/exp3-mixed, fmt/huge300, fmt/tiny300 the two sides had been given different input numbers, because R reads four typed constants a few ulps off, and the package is now given the numbers R used. Run again on 10 December 2026 on the package after further fixes, it gave 204 of 210: those 4 cases changed to matched and none changed from matched to not matched. Each rerun used the same stored R results and the same tolerances. The comparison is not blind to these results. Of the 204 matches in this comparison, 11 are cases where R stops with an error and <code>metafor</code> for Python stops with the same message. Script repair carried from the 9 December rerun, made after the results were seen (not blind): the format_real cases hand the package the doubles R used, because R&#x27;s parser reads four typed constants a few ulps off, so the two sides had different inputs; cases and tolerances unchanged. The record published on 9 December predates that repair; this one is regenerated. </p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#printers_selperm_format_real_fresh">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.format_real(...)</code>.</p><div class="same-elsewhere"><ul><li>R <code>metafor</code> has no function of this name: it is a Python-side helper. R <code>metafor</code>: <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>.</li><li>Julia: <a href="http://127.0.0.1:8766/reference/index.html">the reference index of the Julia version</a></li></ul></div>
```
