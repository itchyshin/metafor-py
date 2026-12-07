---
orphan: true
---

```{raw} html
<p class="crumb"><a href="../index.html">Reference</a> / <a href="../index.html#r-help-topics">R help topics</a></p>
```

# `mfopt`

```{raw} html
<p class="rd-title">Getting and Setting Package Options</p><p class="small">R help page <a href="mfopt.html"><code>mfopt</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/mfopt.html">wviechtb.github.io/metafor</a>).</p><p>R functions on this help page: <code>getmfopt</code>, <code>setmfopt</code>.</p><p>Python functions documented here (each has its own reference page with its status against R):</p><ul><li><a href="../getmfopt.html"><code>getmfopt</code></a> <span class="badge partly" title="Partly matches R">Partly matches R</span></li><li><a href="../setmfopt.html"><code>setmfopt</code></a> <span class="badge partly" title="Partly matches R">Partly matches R</span></li></ul>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><h4 class="py-notes-h">Details: the Python version</h4><ul><li>In Python, the options are kept in a module-level dict for the session.</li><li>Not available in Python: the package does no version check when it is loaded.</li><li>Not available in Python: the package prints no startup message.</li><li>In Python, a dict such as <code>{&quot;est&quot;: 2, &quot;se&quot;: 3}</code>.</li><li>In Python the value is checked and stored, but output is not styled yet.</li><li>In Python the value is checked and stored, but plots do not apply the theme yet.</li><li>In this version, only some of the printing functions read the <code>space</code> and <code>digits</code> options.</li></ul><h4 class="py-notes-h">Value: the Python result</h4><p>Either the value for the chosen option or a dict with all options (<code>default</code> if nothing is set).</p><h4 class="py-notes-h">Examples</h4><p>Each example of the R help page is run in Python, in the same order: all options, the <code>space</code> option, <code>setmfopt(space=False)</code>, all options again, <code>setmfopt(space=True)</code> and all options once more.</p></div>
```

## Description

```{raw} html
<p>Functions for getting and setting package options.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

getmfopt(x, default=None)
setmfopt(*unnamed, **newopts)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>unset</code></td><td>The name of an option. If unspecified, all options are returned.<br><span class="small">Python: A string, e.g. <code>getmfopt(&quot;space&quot;)</code>.</span></td></tr><tr data-args="default" data-r="default"><td><code>default</code></td><td><code>default</code></td><td><code>None</code></td><td>value to return if the option name does not exist.</td></tr><tr data-args="unnamed newopts" data-r="..."><td><code>*unnamed</code>, <code>**newopts</code></td><td><code>...</code></td><td><code>n/a</code></td><td>one or more option names and the corresponding values to which they should be set.<br><span class="small">Python: Keyword arguments, e.g. <code>setmfopt(space=False)</code>. Setting an option to <code>None</code> removes it. Positional arguments are ignored, as in R.</span></td></tr></tbody></table>
```

## Details

```{raw} html
<p>The R package stores some of its options as a list element called <code>&quot;metafor&quot;</code> in the system options. Hence, in R, <code>getmfopt()</code> is the same as <code>getOption(&quot;metafor&quot;)</code>. One can also set <code>x</code> to the name of an option to return. With <code>setmfopt()</code>, one can set one or more options to their desired values.</p><p><code>check</code>: logical to specify whether a version check should be carried out when loading the package (the default is <code>TRUE</code>).</p><p><code>silent</code>: logical to specify whether a startup message should be issued when loading the package (the default is <code>FALSE</code>).</p><p><code>space</code>: logical to specify whether an empty line should be added before and after the output (the default is <code>True</code>).</p><p><code>digits</code>: a named vector to specify how various aspects of the output should be rounded (unset by default). The names are <code>est</code>, <code>se</code>, <code>test</code>, <code>pval</code>, <code>ci</code>, <code>var</code>, <code>sevar</code>, <code>fit</code> and <code>het</code>.</p><p><code>style</code>: a list whose elements specify the styles for various parts of the output when a terminal is used that supports ANSI color/highlight codes (unset by default). Can also be a logical and set to <code>False</code> to switch off output styling.</p><p><code>theme</code>: character string to specify how plots created by the package should be themed. The default is <code>&quot;default&quot;</code>, which means that the default foreground and background colors of plotting devices are used. Alternative options are <code>&quot;light&quot;</code> and <code>&quot;dark&quot;</code>, which forces plots to be drawn with a light or dark background, respectively. RStudio users can also set this to <code>&quot;auto&quot;</code>, in which case plotting colors are chosen depending on the RStudio theme used (for some themes, using <code>&quot;auto2&quot;</code> might be visually more appealing). One can also use <code>setmfopt(theme=&quot;custom&quot;, fg=&lt;color&gt;, bg=&lt;color&gt;)</code> to set the foreground and background colors to custom choices (depending on the colors chosen, using <code>&quot;custom2&quot;</code> might be visually more appealing).</p>
```

## Value

```{raw} html
<p>Either a vector with the value for the chosen option or a list with all options.</p>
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
<p class="small">R's examples translated to Python (from <code>examples/rd/mfopt.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

import numpy as np
from metafor import getmfopt, setmfopt

print(getmfopt())
print(getmfopt("space"))
setmfopt(space=False)
print(getmfopt())
setmfopt(space=True)
print(getmfopt())
```

```{raw} html
<details class="ex-output" open><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (4 lines)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(getmfopt())</code></p><pre class="out">{&#x27;check&#x27;: True, &#x27;silent&#x27;: False, &#x27;space&#x27;: True, &#x27;theme&#x27;: &#x27;default&#x27;}</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(getmfopt(&quot;space&quot;))</code></p><pre class="out">True</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(getmfopt())</code></p><pre class="out">{&#x27;check&#x27;: True, &#x27;silent&#x27;: False, &#x27;space&#x27;: False, &#x27;theme&#x27;: &#x27;default&#x27;}</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(getmfopt())</code></p><pre class="out">{&#x27;check&#x27;: True, &#x27;silent&#x27;: False, &#x27;space&#x27;: True, &#x27;theme&#x27;: &#x27;default&#x27;}</pre></details>
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/mfopt.html#examples">the examples of the R help page <code>mfopt</code></a>.</p>
```
