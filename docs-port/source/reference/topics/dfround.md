---
orphan: true
---

```{raw} html
<p class="crumb"><a href="../index.html">Reference</a> / <a href="../index.html#r-help-topics">R help topics</a></p>
```

# `dfround`

```{raw} html
<p class="rd-title">Round Variables in a Data Frame</p><p class="small">R help page <a href="dfround.html"><code>dfround</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/dfround.html">wviechtb.github.io/metafor</a>).</p><p>R functions on this help page: <code>dfround</code>.</p><p>Python functions documented here (each has its own reference page with its status against R):</p><ul><li><a href="../dfround.html"><code>dfround</code></a> <span class="badge ok" title="Measured">Measured</span></li></ul>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><h4 class="py-notes-h">See also</h4><ul class="see-also"><li><a href="../fmtx.html"><code>fmtx</code></a>: format numbers with a fixed number of decimals</li></ul><h4 class="py-notes-h">Value: the Python result</h4><p>Returns the data frame with variables rounded as specified.</p><h4 class="py-notes-h">Examples</h4><p>Rounds the coefficient table of a BCG meta-regression (ablat and year) to different numbers of digits per column.</p></div>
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
