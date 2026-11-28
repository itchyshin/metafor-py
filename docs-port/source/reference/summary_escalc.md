```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `summary_escalc`

## Signature

```text
def summary_escalc(object, out_names=('sei', 'zi', 'pval', 'ci.lb', 'ci.ub'), var_names=None, H0=0, append=True, replace=True, level=95, olim=None, digits=<object object at 0x10aeb80e0>, transf=None, **transf_args)
```

## Documentation

```{raw} html
<div class="docstring"><p>R: summary.escalc(). <code>transf</code> is a callable applied elementwise (extra keyword arguments are passed on, as <code>...</code> is in R&#x27;s mapply); the result is a new Escalc object.</p></div>
```


## R <code>metafor</code>

```{raw} html
<p>R name(s): <code>summary.escalc</code>.</p>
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
