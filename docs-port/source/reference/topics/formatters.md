---
orphan: true
---

```{raw} html
<p class="crumb"><a href="../index.html">Reference</a> / <a href="../index.html#r-help-topics">R help topics</a></p>
```

# `formatters`

```{raw} html
<p class="rd-title">Formatter Functions</p><p class="small">R help page <a href="formatters.html"><code>formatters</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/formatters.html">wviechtb.github.io/metafor</a>).</p><p>R functions on this help page: <code>fmtp</code>, <code>fmtp2</code>, <code>fmtx</code>, <code>fmtt</code>.</p><p>Python functions documented here (each has its own reference page with its status against R):</p><ul><li><a href="../fmtp.html"><code>fmtp</code></a> <span class="badge partly" title="Partly matches R">Partly matches R</span></li><li><a href="../fmtp2.html"><code>fmtp2</code></a> <span class="badge partly" title="Partly matches R">Partly matches R</span></li><li><a href="../fmtt.html"><code>fmtt</code></a> <span class="badge partly" title="Partly matches R">Partly matches R</span></li><li><a href="../fmtx.html"><code>fmtx</code></a> <span class="badge partly" title="Partly matches R">Partly matches R</span></li></ul>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><h4 class="py-notes-h">Value: the Python result</h4><p>A character vector with the formatted values (a string or list of strings). By default (i.e., when quote=False), formatted strings are not quoted when printed.</p></div>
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
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="p" data-r="p"><td><code>p</code></td><td><code>p</code></td><td><code>required</code></td><td>vector of p-values to be formatted (fmtp and fmtp2).</td></tr><tr data-args="digits" data-r="digits"><td><code>digits</code></td><td><code>digits</code></td><td><code>4</code></td><td>integer to specify the number of decimal places to which the values should be rounded. For fmtt, can be a vector of length 2, to specify the number of digits for the test statistic and the p-value, respectively.</td></tr><tr data-args="pname" data-r="pname"><td><code>pname</code></td><td><code>pname</code></td><td><code>&quot;&quot;</code></td><td>string to add as a prefix to the p-value (e.g., something like &quot;p-val&quot; or &quot;p&quot;).</td></tr><tr data-args="equal" data-r="equal"><td><code>equal</code></td><td><code>equal</code></td><td><code>False</code></td><td>logical to specify whether an equal symbol should be shown before the p-value (when it is larger than the rounding cutoff). For fmtp.</td></tr><tr data-args="sep" data-r="sep"><td><code>sep</code></td><td><code>sep</code></td><td><code>False</code></td><td>logical to specify whether a space should be added between pname, the equal/lesser symbol, and the p-value.</td></tr><tr data-args="add0" data-r="add0"><td><code>add0</code></td><td><code>add0</code></td><td><code>False</code></td><td>logical to specify whether a 0 should be shown before the decimal point (for fmtp, this only applies when the p-value is below the rounding cutoff).</td></tr><tr data-args="quote" data-r="quote"><td><code>quote</code></td><td><code>quote</code></td><td><code>False</code></td><td>logical to specify whether formatted strings should be quoted when printed.</td></tr><tr data-args="cutoff" data-r="cutoff"><td><code>cutoff</code></td><td><code>cutoff</code></td><td><code>(0.001, 0.06)</code></td><td>numeric vector giving the cutoff values (fmtp2).</td></tr><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>vector of numeric values to be formatted (fmtx).</td></tr><tr data-args="flag" data-r="flag"><td><code>flag</code></td><td><code>flag</code></td><td><code>&quot;&quot;</code></td><td>a string giving a format modifier as defined for R&#x27;s formatC (e.g., &quot; &quot; or &quot;+&quot;).</td></tr><tr data-args="val" data-r="val"><td><code>val</code></td><td><code>val</code></td><td><code>required</code></td><td>test statistic value to be formatted (fmtt).</td></tr><tr data-args="tname" data-r="tname"><td><code>tname</code></td><td><code>tname</code></td><td><code>None</code></td><td>string for the name of the test statistic (fmtt).</td></tr><tr data-args="df" data-r="df"><td><code>df</code></td><td><code>df</code></td><td><code>None</code></td><td>optional value for the degrees of freedom of the test statistic.</td></tr><tr data-args="df1" data-r="df1"><td><code>df1</code></td><td><code>df1</code></td><td><code>None</code></td><td>optional value for the numerator degrees of freedom of the test statistic.</td></tr><tr data-args="df2" data-r="df2"><td><code>df2</code></td><td><code>df2</code></td><td><code>None</code></td><td>optional value for the denominator degrees of freedom of the test statistic.</td></tr><tr data-args="pval" data-r="pval"><td><code>pval</code></td><td><code>pval</code></td><td><code>None</code></td><td>the p-value corresponding to the test statistic.</td></tr><tr data-args="format" data-r="format"><td><code>format</code></td><td><code>format</code></td><td><code>1</code></td><td>either 1 or 2 to denote whether the degrees of freedom should be given before the test statistic (in parentheses) or after the test statistic.</td></tr><tr data-args="call" data-r="call"><td><code>call</code></td><td><code>call</code></td><td><code>False</code></td><td>logical to specify whether the formatted test result should be returned as a call (an expression object) or not.</td></tr><tr data-args="ddd" data-r="..."><td><code>**ddd</code></td><td><code>...</code></td><td><code>n/a</code></td><td>other arguments. fmtx accepts addwidth, drop0ifint, add0, thresh and postfix here, as R&#x27;s hidden arguments.</td></tr></tbody></table>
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
