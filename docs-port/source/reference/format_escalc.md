```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `format_escalc`

## Signature

```text
def format_escalc(x, digits=None, row_names=True, right=True, max=None, width=80)
```

## Documentation

```{raw} html
<div class="docstring"><p>Text that R&#x27;s print.escalc() writes (leading/trailing blank lines included).</p><p><code>width</code> is R&#x27;s <code>getOption(&quot;width&quot;)</code>; <code>row_names</code>, <code>right</code> and <code>max</code> are the <code>print.data.frame</code> arguments passed on through <code>...</code>.</p></div>
```


## R <code>metafor</code>

```{raw} html
<p>R name(s): <code>format.escalc</code>.</p>
<p>Reference topic: <code>print.escalc</code> (R docs, external, not link-checked: <a href="https://wviechtb.github.io/<code>metafor</code>/reference/print.escalc.html">wviechtb.github.io/<code>metafor</code></a>). R <code>metafor</code> documentation text is not reproduced on this preview.</p>
<p>pkgdown section: <a href="index.html#print-methods">Print Methods</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e; the same assignment is used on the Julia site).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p>
```

## Measured against R

```{raw} html
<div class="notice"><p><strong>Recorded as matching R (details below).</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not plain Measured: the total number of R cases is not stated; no tolerance is recorded.</p></div>
<dl class="ev">
<dt>Group</dt><dd>escalc methods (escalc methods suite)</dd>
<dt>R reference cases</dt><dd>not stated in the reports read</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>240 pass, 0 fail (re-run when the comparison was recorded)</dd>
<dt>Unmatched, measured gap</dt><dd>none reported</dd>
<dt>Source</dt><dd><code>project notes (overall summary of the recorded R comparison)</code></dd>
</dl>
<p class="note">The report does not say which methods the 240 cases cover.</p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#escalc_methods">this group on the Verification page</a>.</p>
```

## Compared with Julia

```{raw} html
<p>Python: <code>import metafor</code>, then call functions as <code>metafor.name(...)</code>. Julia: <code>using Metafor</code>, then call <code>name(...)</code>.</p>
```

```{raw} html
<p>No export of the same R function in <code>metafor</code> for Julia at build time.</p>
```
