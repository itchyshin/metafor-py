```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `fmtx`

```{raw} html
<p class="rd-title sig-summary">Formatter Functions</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.fmtx(x, digits=4.0, flag=&quot;&quot;, quote=False, **ddd)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/fmt.py#L100-L153">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/formatters.html"><code>formatters</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">R: ``fmtx(x, digits, flag, quote, ...)``; ``...`` accepts addwidth, drop0ifint, add0, thresh, postfix.

``digits`` follows the R type rule: only an ``int`` (R ``2L``) lets ``drop0ifint`` act.</pre></details><h4 class="py-notes-h">Value: the Python result</h4><p>A character vector with the formatted values (a string or list of strings). By default (i.e., when quote=False), formatted strings are not quoted when printed.</p></div>
```

## Description

```{raw} html
<p>Functions to format various types of outputs.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

fmtp(p, digits=4, pname="", equal=False, sep=False, add0=False, quote=False)
fmtp2(p, cutoff=(0.001, 0.06), pname="p", sep=True, add0=False, quote=False)
fmtx(x, digits=4.0, flag="", quote=False, **ddd)
fmtt(
    val, tname=None, df=None, df1=None, df2=None, pval=None, digits=4.0,
    pname="p-val", format=1, sep=True, quote=False, call=False, **ddd
)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="" data-r="p"><td><em>not an argument of fmtx</em></td><td><code>p</code></td><td><code>n/a</code></td><td>vector of p-values to be formatted (fmtp and fmtp2).<br><span class="small">Python: taken by <a href="fmtp.html"><code>fmtp</code></a> (<code>p</code>, default <code>required</code>), <a href="fmtp2.html"><code>fmtp2</code></a> (<code>p</code>, default <code>required</code>), which this help page also documents.</span></td></tr><tr data-args="digits" data-r="digits"><td><code>digits</code></td><td><code>digits</code></td><td><code>4.0</code></td><td>integer to specify the number of decimal places to which the values should be rounded. For fmtt, can be a vector of length 2, to specify the number of digits for the test statistic and the p-value, respectively.</td></tr><tr data-args="" data-r="pname"><td><em>not an argument of fmtx</em></td><td><code>pname</code></td><td><code>n/a</code></td><td>string to add as a prefix to the p-value (e.g., something like &quot;p-val&quot; or &quot;p&quot;).<br><span class="small">Python: taken by <a href="fmtp.html"><code>fmtp</code></a> (<code>pname</code>, default <code>&quot;&quot;</code>), <a href="fmtp2.html"><code>fmtp2</code></a> (<code>pname</code>, default <code>&quot;p&quot;</code>), <a href="fmtt.html"><code>fmtt</code></a> (<code>pname</code>, default <code>&quot;p-val&quot;</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="equal"><td><em>not an argument of fmtx</em></td><td><code>equal</code></td><td><code>n/a</code></td><td>logical to specify whether an equal symbol should be shown before the p-value (when it is larger than the rounding cutoff). For fmtp.<br><span class="small">Python: taken by <a href="fmtp.html"><code>fmtp</code></a> (<code>equal</code>, default <code>False</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="sep"><td><em>not an argument of fmtx</em></td><td><code>sep</code></td><td><code>n/a</code></td><td>logical to specify whether a space should be added between pname, the equal/lesser symbol, and the p-value.<br><span class="small">Python: taken by <a href="fmtp.html"><code>fmtp</code></a> (<code>sep</code>, default <code>False</code>), <a href="fmtp2.html"><code>fmtp2</code></a> (<code>sep</code>, default <code>True</code>), <a href="fmtt.html"><code>fmtt</code></a> (<code>sep</code>, default <code>True</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="add0"><td><em>not an argument of fmtx</em></td><td><code>add0</code></td><td><code>n/a</code></td><td>logical to specify whether a 0 should be shown before the decimal point (for fmtp, this only applies when the p-value is below the rounding cutoff).<br><span class="small">Python: taken by <a href="fmtp.html"><code>fmtp</code></a> (<code>add0</code>, default <code>False</code>), which this help page also documents.</span></td></tr><tr data-args="quote" data-r="quote"><td><code>quote</code></td><td><code>quote</code></td><td><code>False</code></td><td>logical to specify whether formatted strings should be quoted when printed.</td></tr><tr data-args="" data-r="cutoff"><td><em>not an argument of fmtx</em></td><td><code>cutoff</code></td><td><code>n/a</code></td><td>numeric vector giving the cutoff values (fmtp2).<br><span class="small">Python: taken by <a href="fmtp2.html"><code>fmtp2</code></a> (<code>cutoff</code>, default <code>(0.001, 0.06)</code>), which this help page also documents.</span></td></tr><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>vector of numeric values to be formatted (fmtx).</td></tr><tr data-args="flag" data-r="flag"><td><code>flag</code></td><td><code>flag</code></td><td><code>&quot;&quot;</code></td><td>a string giving a format modifier as defined for R&#x27;s formatC (e.g., &quot; &quot; or &quot;+&quot;).</td></tr><tr data-args="" data-r="val"><td><em>not an argument of fmtx</em></td><td><code>val</code></td><td><code>n/a</code></td><td>test statistic value to be formatted (fmtt).<br><span class="small">Python: taken by <a href="fmtt.html"><code>fmtt</code></a> (<code>val</code>, default <code>required</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="tname"><td><em>not an argument of fmtx</em></td><td><code>tname</code></td><td><code>n/a</code></td><td>string for the name of the test statistic (fmtt).<br><span class="small">Python: taken by <a href="fmtt.html"><code>fmtt</code></a> (<code>tname</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="df"><td><em>not an argument of fmtx</em></td><td><code>df</code></td><td><code>n/a</code></td><td>optional value for the degrees of freedom of the test statistic.<br><span class="small">Python: taken by <a href="fmtt.html"><code>fmtt</code></a> (<code>df</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="df1"><td><em>not an argument of fmtx</em></td><td><code>df1</code></td><td><code>n/a</code></td><td>optional value for the numerator degrees of freedom of the test statistic.<br><span class="small">Python: taken by <a href="fmtt.html"><code>fmtt</code></a> (<code>df1</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="df2"><td><em>not an argument of fmtx</em></td><td><code>df2</code></td><td><code>n/a</code></td><td>optional value for the denominator degrees of freedom of the test statistic.<br><span class="small">Python: taken by <a href="fmtt.html"><code>fmtt</code></a> (<code>df2</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="pval"><td><em>not an argument of fmtx</em></td><td><code>pval</code></td><td><code>n/a</code></td><td>the p-value corresponding to the test statistic.<br><span class="small">Python: taken by <a href="fmtt.html"><code>fmtt</code></a> (<code>pval</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="format"><td><em>not an argument of fmtx</em></td><td><code>format</code></td><td><code>n/a</code></td><td>either 1 or 2 to denote whether the degrees of freedom should be given before the test statistic (in parentheses) or after the test statistic.<br><span class="small">Python: taken by <a href="fmtt.html"><code>fmtt</code></a> (<code>format</code>, default <code>1</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="call"><td><em>not an argument of fmtx</em></td><td><code>call</code></td><td><code>n/a</code></td><td>logical to specify whether the formatted test result should be returned as a call (an expression object) or not.<br><span class="small">Python: taken by <a href="fmtt.html"><code>fmtt</code></a> (<code>call</code>, default <code>False</code>), which this help page also documents.</span></td></tr><tr data-args="ddd" data-r="..."><td><code>**ddd</code></td><td><code>...</code></td><td><code>n/a</code></td><td>other arguments. fmtx accepts addwidth, drop0ifint, add0, thresh and postfix here, as R&#x27;s hidden arguments.</td></tr></tbody></table>
```

## Details

```{raw} html
<p>The fmtp function takes one or multiple p-values as input and rounds them to the chosen number of digits. For p-values that are smaller than 10^(-digits) (e.g., 0.0001 for digits=4), the value is shown to fall below this bound (e.g., &lt;0.0001). One can further customize the way the output of the values is formatted via the pname, equal, sep, add0, and quote arguments.</p><p>The fmtp2 function is an alternative function to format p-values, which yields output that essentially matches APA style guidelines. Values that fall below the first cutoff are printed as such (e.g., a p-value of 0.00002 would be printed as p &lt; 0.001), values that fall in between the first and second cutoff are printed as exact p-values with the number of digits determined by the first cutoff (e.g., a p-value of 0.01723 would be printed as p = 0.017), and values falling above the second cutoff are printed as exact p-values with the number of digits determined by the second cutoff (e.g., a p-value of 0.08432 would be printed as p = 0.08). Note that the second cutoff is by default 0.06 to show that p-values in the range of 0.051 and 0.054 are above 0.05.</p><p>The fmtx function takes one or multiple numeric values as input and rounds them to the chosen number of digits, without using scientific notation and without dropping trailing zeros (as R&#x27;s formatC does).</p><p>The fmtt function takes a single test statistic value as input (and, if applicable, its degrees of freedom via argument df or its numerator and denominator degrees of freedom via arguments df1 and df2) and the corresponding p-value and formats it for printing. Two different formats are available (chosen via the format argument), one giving the degrees of freedom before the test statistic (in parentheses) and one after the test statistic.</p>
```

## Value

```{raw} html
<p>A character vector with the formatted values. By default (i.e., when <code>quote=FALSE</code>), formatted strings are not quoted when printed.</p>
```

## Note

```{raw} html
<p>The option in fmtt to return the formatted test result as a call can be useful in R when adding the output to a plot with text() and one would like to use plotmath formatting for tname.</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1-48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/formatters.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

import numpy as np
import metafor as mf
from metafor import *

# no numbers recorded by R (character output); the calls are executed to check that they run
print(fmtp([0.0002, 0.00008], quote=True, digits=4))
print(fmtp([0.0002, 0.00008], quote=True, digits=4, equal=True))
print(fmtp([0.0002, 0.00008], quote=True, digits=4, equal=True, sep=True))
print(fmtp([0.0002, 0.00008], quote=True, digits=4, equal=True, sep=True, add0=True))
print(fmtp2([0.0005, 0.001, 0.002, 0.0423, 0.0543, 0.0578, 0.0623, 0.5329], quote=True))
print(fmtx([1.0002, 2.00008, 3.00004], digits=4))
print(fmtx([-1, 1], digits=4))
print(fmtx([-1, 1], digits=4, flag=" "))
print(fmtt(2.45, "z", pval=0.01429, digits=2))
print(fmtt(3.45, "z", pval=0.00056, digits=2))
print(fmtt(2.45, "t", df=23, pval=0.02232, digits=2))
print(fmtt(3.45, "t", df=23, pval=0.00218, digits=2))
print(fmtt(3.45, "t", df=23, pval=0.00218, digits=2, format=2))
print(fmtt(46.23, "Q", df=29, pval=0.0226, digits=2))
print(fmtt(46.23, "Q", df=29, pval=0.0226, digits=2, format=2))
print(fmtt(8.75, "F", df1=2, df2=35, pval=0.00083, digits=[2, 3]))
print(fmtt(8.75, "F", df1=2, df2=35, pval=0.00083, digits=[2, 3], format=2, pname="p"))
print(fmtt(8.75, "F", df1=2, df2=35, pval=0.00083, digits=[2, 3], format=2, pname="p", sep=False))

# examples for fmtp()
# example for fmtp2()
# examples for fmtx()
# examples for fmtt()
```

```{raw} html
<details class="ex-output" open><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (18 lines)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(fmtp([0.0002, 0.00008], quote=True, digits=4))</code></p><pre class="out">[1] &quot;0.0002&quot; &quot;&lt;.0001&quot;</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(fmtp([0.0002, 0.00008], quote=True, digits=4, equal=True))</code></p><pre class="out">[1] &quot;=0.0002&quot; &quot;&lt;.0001&quot;</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(fmtp([0.0002, 0.00008], quote=True, digits=4, equal=True, sep=True))</code></p><pre class="out">[1] &quot;= 0.0002&quot; &quot;&lt; .0001&quot;</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(fmtp([0.0002, 0.00008], quote=True, digits=4, equal=True, sep=True, add0=True))</code></p><pre class="out">[1] &quot;= 0.0002&quot; &quot;&lt; 0.0001&quot;</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(fmtp2([0.0005, 0.001, 0.002, 0.0423, 0.0543, 0.0578, 0.0623, 0.5329], quote=True))</code></p><pre class="out">[1] &quot;p &lt; .001&quot; &quot;p = .001&quot; &quot;p = .002&quot; &quot;p = .042&quot; &quot;p = .054&quot; &quot;p = .058&quot; &quot;p = .06&quot; &quot;p = .53&quot;</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(fmtx([1.0002, 2.00008, 3.00004], digits=4))</code></p><pre class="out">[1] 1.0002 2.0001 3.0000</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(fmtx([-1, 1], digits=4))</code></p><pre class="out">[1] -1.0000 1.0000</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(fmtx([-1, 1], digits=4, flag=&quot; &quot;))</code></p><pre class="out">[1] -1.0000  1.0000</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(fmtt(2.45, &quot;z&quot;, pval=0.01429, digits=2))</code></p><pre class="out">[1] z = 2.45, p-val = 0.01</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(fmtt(3.45, &quot;z&quot;, pval=0.00056, digits=2))</code></p><pre class="out">[1] z = 3.45, p-val &lt; .01</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(fmtt(2.45, &quot;t&quot;, df=23, pval=0.02232, digits=2))</code></p><pre class="out">[1] t(df = 23) = 2.45, p-val = 0.02</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(fmtt(3.45, &quot;t&quot;, df=23, pval=0.00218, digits=2))</code></p><pre class="out">[1] t(df = 23) = 3.45, p-val &lt; .01</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(fmtt(3.45, &quot;t&quot;, df=23, pval=0.00218, digits=2, format=2))</code></p><pre class="out">[1] t = 3.45, df = 23, p-val &lt; .01</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(fmtt(46.23, &quot;Q&quot;, df=29, pval=0.0226, digits=2))</code></p><pre class="out">[1] Q(df = 29) = 46.23, p-val = 0.02</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(fmtt(46.23, &quot;Q&quot;, df=29, pval=0.0226, digits=2, format=2))</code></p><pre class="out">[1] Q = 46.23, df = 29, p-val = 0.02</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(fmtt(8.75, &quot;F&quot;, df1=2, df2=35, pval=0.00083, digits=[2, 3]))</code></p><pre class="out">[1] F(df1 = 2, df2 = 35) = 8.75, p-val &lt; .001</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(fmtt(8.75, &quot;F&quot;, df1=2, df2=35, pval=0.00083, digits=[2, 3], format=2, pname=&quot;p&quot;))</code></p><pre class="out">[1] F = 8.75, df1 = 2, df2 = 35, p &lt; .001</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(fmtt(8.75, &quot;F&quot;, df1=2, df2=35, pval=0.00083, digits=[2, 3], format=2, pname=&quot;p&quot;, sep=False))</code></p><pre class="out">[1] F=8.75, df1=2, df2=35, p&lt;.001</pre></details>
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/formatters.html#examples">the examples of the R help page <code>formatters</code></a>.</p>
```

## Compared with R

```{raw} html
<div class="notice"><p><strong>Partly matches R.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not Measured: for the group &quot;fmtp, fmtp2, fmtt, fmtx (formatted text compared exactly)&quot;, matched: 324 of 324 recorded R cases; for the group &quot;fmtx (R: fmtx)&quot;, matched: 9 of 9 recorded R cases; for the group &quot;printed output of 20 kinds of object under 14 option settings (digits, space, style and the others)&quot;, matched: 163 of 163 recorded R cases; the group &quot;getmfopt / setmfopt and option effects&quot;, which shares an exported name with it, records &quot;Partly matches R&quot;; the Compared with R entry for getmfopt records &quot;Partly matches R&quot;; the Compared with R entry for setmfopt records &quot;Partly matches R&quot;.</p></div>
<dl class="ev">
<dt>Group</dt><dd>fmtp, fmtp2, fmtt, fmtx (formatted text compared exactly)</dd>
<dt>R reference cases</dt><dd>324</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>324 of the 324 R cases matched, 0 did not; 11 of the 324 are R errors, which Python also raised with the same text in 11 (first run on 3 December 2026; re-run on 4 December 2026 on the source as it stood after the fixes, with R 4.6.0 and <code>metafor</code> 5.3.4 run again in the same job)</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<dl class="ev">
<dt>Group</dt><dd>fmtx (R: fmtx)</dd>
<dt>R reference cases</dt><dd>9</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>9 of the 9 compared R cases matched, 0 did not; 0 of the 9 are R errors, which Python also raised with the same text in 0; first comparison 9 of 9 (first comparison on 6 December 2026 (545 of 730); post-fix reruns of the Python side only on 6 December (592, then 600) and on 7 December 2026 (606, then 606 of 730) against the same stored R results, tolerances and comparison script; run again on 8 December 2026 (607 with the script unchanged, 609 after the script was repaired with the results already seen); post-fix rerun, not blind (R 4.6.0, <code>metafor</code> 5.3.4); post-fix rerun of 9 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-w2-options-emm-reporter-r12))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">getmfopt and setmfopt sequences, the digits, space and style options and their effect on printed output, emmprep and the emmeans functions, and the text of reporter. Nothing is rendered: html, pdf and Word output of reporter are not compared. Post-fix rerun, not blind: the first comparison matched 545 of 730 cases; after fixes to the package the Python side alone was run again against the same stored R results and tolerances, on 6 December (592, then 600), on 7 December (606, then 606) and on 8 December 2026, when it matched 607 with the comparison script unchanged. Comparison script repaired after the results were seen: where R received a list(), the script had passed a plain Python list or dictionary, which the package rightly reads as a vector; it now passes <code>metafor</code>.RList, and the repaired script matched 609 of 730 (121 do not match). So 609 is a repaired, not a blind count. Since the rerun of 7 December, 3 cases changed from not matched to matched and none from matched to not matched. Of the 121 that still differ, 42 are differences of the package, 73 are features the package lacks (the grid of emmprep cannot be inspected; pairs, contrast, joint_tests, test and regrid do not exist; at and cov.reduce are ignored) and 6 are faults of R. Printed output under the option settings: 166 of 166 cases match. Independently verified for the runs of 6 December only (first comparison, first rerun and second rerun); the reruns of 7 and 8 December have not been independently verified. Caveats: the verifier&#x27;s own recount agrees with every count (545, 592 and 600 of 730; 8 cases changed to matched since the first rerun and none the other way; 56 changed to matched and 1 to not matched since the first comparison) and found no loosening of a tolerance, no change of the stored R results and no change of the comparison script. Caveats: the state of the package during the second rerun is known only from the times its source files were last changed (six files were changed before the run began, one of them one second before), not from a saved copy, so it is inferred and not recorded; the package&#x27;s own unit tests were not run; the one regression of that day (space = an empty list) came from the script passing an R list as a plain list; it was repaired on 8 December. From the first comparison: do not call setmfopt, emmprep or the option-aware printers verified; the clean counts of getmfopt, get_digits, space_on, default_digits and fmtx are for stored and returned values only; of the 5 unmatched setmfopt cases of the first comparison 2 or 3 were real divergences and 2 or 3 had no faithful Python twin; emmprep matches only the slots, the verbose text, 4 error texts and 7 summaries with finite df; reporter and reporter_rmd cover the text of the .rmd only, and 52 of the 219 matches are both sides stopping; the option-effect grid is smaller than 20 objects by 14 settings (the settings for style, theme, check and silent have 1 case each, on one object, and show only &#x27;text unchanged&#x27;); the 2 reporter &#x27;package bugs&#x27; about the saved model file compare a stubbed R render with a non-rendering package call, which is more a design asymmetry than a defect. Post-fix rerun, not blind: the first comparison matched 9 of 9; the first rerun matched 9 of 9; the second rerun matched 9 of 9; the previous rerun matched 9 of 9; the rerun of 7 December matched 9 of 9; the post-fix rerun matched 9 of 9. The counts of changes that follow are against the last earlier run named. 0 cases changed from not matched to matched; no case changed from matched to not matched (regressions: none). Attached to this name as well: the record lists 163 printed-output cases under it, all matched, shown as the further group &#x27;printed output of 20 kinds of object under 14 option settings&#x27; (ids beginning eff/). They are not added to this name&#x27;s own 9 cases (9 of 9 matched). The attachment follows the record&#x27;s listing and is a wiring choice. State of the package at run time: Python 3.13.2 and NumPy 2.3.3, on the working copy of the package as it stood on 8 December 2026 (not a released version). Post-fix rerun, not blind. Script repair of 8 December 2026, made after the results were seen (not blind): arguments that R builds as lists are now passed to Python as R lists; cases and tolerances unchanged. </p>
<dl class="ev">
<dt>Group</dt><dd>printed output of 20 kinds of object under 14 option settings (digits, space, style and the others)</dd>
<dt>R reference cases</dt><dd>163</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>163 of the 163 compared R cases matched, 0 did not; 9 of the 163 are R errors, which Python also raised with the same text in 9; first comparison 104 of 163 (first comparison on 6 December 2026 (545 of 730); post-fix reruns of the Python side only on 6 December (592, then 600) and on 7 December 2026 (606, then 606 of 730) against the same stored R results, tolerances and comparison script; run again on 8 December 2026 (607 with the script unchanged, 609 after the script was repaired with the results already seen); post-fix rerun, not blind (R 4.6.0, <code>metafor</code> 5.3.4); post-fix rerun of 9 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-w2-options-emm-reporter-r12))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">getmfopt and setmfopt sequences, the digits, space and style options and their effect on printed output, emmprep and the emmeans functions, and the text of reporter. Nothing is rendered: html, pdf and Word output of reporter are not compared. Post-fix rerun, not blind: the first comparison matched 545 of 730 cases; after fixes to the package the Python side alone was run again against the same stored R results and tolerances, on 6 December (592, then 600), on 7 December (606, then 606) and on 8 December 2026, when it matched 607 with the comparison script unchanged. Comparison script repaired after the results were seen: where R received a list(), the script had passed a plain Python list or dictionary, which the package rightly reads as a vector; it now passes <code>metafor</code>.RList, and the repaired script matched 609 of 730 (121 do not match). So 609 is a repaired, not a blind count. Since the rerun of 7 December, 3 cases changed from not matched to matched and none from matched to not matched. Of the 121 that still differ, 42 are differences of the package, 73 are features the package lacks (the grid of emmprep cannot be inspected; pairs, contrast, joint_tests, test and regrid do not exist; at and cov.reduce are ignored) and 6 are faults of R. Printed output under the option settings: 166 of 166 cases match. Independently verified for the runs of 6 December only (first comparison, first rerun and second rerun); the reruns of 7 and 8 December have not been independently verified. Caveats: the verifier&#x27;s own recount agrees with every count (545, 592 and 600 of 730; 8 cases changed to matched since the first rerun and none the other way; 56 changed to matched and 1 to not matched since the first comparison) and found no loosening of a tolerance, no change of the stored R results and no change of the comparison script. Caveats: the state of the package during the second rerun is known only from the times its source files were last changed (six files were changed before the run began, one of them one second before), not from a saved copy, so it is inferred and not recorded; the package&#x27;s own unit tests were not run; the one regression of that day (space = an empty list) came from the script passing an R list as a plain list; it was repaired on 8 December. From the first comparison: do not call setmfopt, emmprep or the option-aware printers verified; the clean counts of getmfopt, get_digits, space_on, default_digits and fmtx are for stored and returned values only; of the 5 unmatched setmfopt cases of the first comparison 2 or 3 were real divergences and 2 or 3 had no faithful Python twin; emmprep matches only the slots, the verbose text, 4 error texts and 7 summaries with finite df; reporter and reporter_rmd cover the text of the .rmd only, and 52 of the 219 matches are both sides stopping; the option-effect grid is smaller than 20 objects by 14 settings (the settings for style, theme, check and silent have 1 case each, on one object, and show only &#x27;text unchanged&#x27;); the 2 reporter &#x27;package bugs&#x27; about the saved model file compare a stubbed R render with a non-rendering package call, which is more a design asymmetry than a defect. Post-fix rerun, not blind: the first comparison matched 104 of 163; the first rerun matched 149 of 163; the second rerun matched 157 of 163; the previous rerun matched 163 of 163; the rerun of 7 December matched 163 of 163; the post-fix rerun matched 163 of 163. The counts of changes that follow are against the last earlier run named. 0 cases changed from not matched to matched; no case changed from matched to not matched (regressions: none). These cases print fitted and derived objects under option settings, so they exercise setmfopt, getmfopt, get_digits, space_on, default_digits and fmtx through the printers; the record lists them under each of those names and does not add them to the name&#x27;s own cases, so they form one further group here. This group is attached to exactly these names: getmfopt, setmfopt, get_digits, space_on, default_digits, fmtx; the ids begin eff/, one per printed object and option setting. State of the package at run time: Python 3.13.2 and NumPy 2.3.3, on the working copy of the package as it stood on 8 December 2026 (not a released version). Post-fix rerun, not blind. Script repair of 8 December 2026, made after the results were seen (not blind): arguments that R builds as lists are now passed to Python as R lists; cases and tolerances unchanged. </p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#helpers_fmt">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.fmtx(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/formatters.html"><code>formatters</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/formatters.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/fmtx.html"><code>fmtx</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/formatters.html"><code>formatters</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/formatters.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>fmtx</code>.</p>
<p>R help page: <a href="topics/formatters.html"><code>formatters</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#convenience-functions">Convenience Functions</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
