---
orphan: true
---

```{raw} html
<p class="crumb"><a href="../index.html">Reference</a> / <a href="../index.html#r-help-topics">R help topics</a></p>
```

# `methods.list.rma`

```{raw} html
<p class="rd-title">Methods for &#x27;list.rma&#x27; Objects</p><p class="small">R help page <a href="methods.list.rma.html"><code>methods.list.rma</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/methods.list.rma.html">wviechtb.github.io/metafor</a>).</p><p>R functions on this help page: <code>as.data.frame.list.rma</code>, <code>as.matrix.list.rma</code>, <code>[.list.rma</code>, <code>head.list.rma</code>, <code>tail.list.rma</code>, <code>$&lt;-.list.rma</code>.</p><p>Python functions documented here (each has its own reference page with its status against R):</p><ul><li><a href="../subset_list_rma.html"><code>subset_list_rma</code></a> <span class="badge tr" title="Checked against R (translation test, 1 of 1)">Checked against R (translation test, 1 of 1)</span></li><li><a href="../set_list_rma.html"><code>set_list_rma</code></a> <span class="badge tr" title="Checked against R (translation test, 1 of 1)">Checked against R (translation test, 1 of 1)</span></li><li><a href="../head_list_rma.html"><code>head_list_rma</code></a> <span class="badge tr" title="Checked against R (translation test, 1 of 1)">Checked against R (translation test, 1 of 1)</span></li><li><a href="../tail_list_rma.html"><code>tail_list_rma</code></a> <span class="badge tr" title="Checked against R (translation test, 1 of 1)">Checked against R (translation test, 1 of 1)</span></li><li><a href="../as_data_frame_list_rma.html"><code>as_data_frame_list_rma</code></a> <span class="badge tr" title="Checked against R (translation test, 1 of 1)">Checked against R (translation test, 1 of 1)</span></li><li><a href="../as_matrix_list_rma.html"><code>as_matrix_list_rma</code></a> <span class="badge tr" title="Checked against R (translation test, 1 of 1)">Checked against R (translation test, 1 of 1)</span></li><li><a href="../as_matrix.html"><code>as_matrix</code></a> <span class="badge tr" title="Checked against R (translation test, 1 of 1)">Checked against R (translation test, 1 of 1)</span></li><li><a href="../head.html"><code>head</code></a> <span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></li><li><a href="../tail.html"><code>tail</code></a> <span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></li></ul>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><h4 class="py-notes-h">Details</h4><p>In Python, the methods are plain functions that take a <code>ListRma</code> object as their first argument. The object can also be indexed by element name (<code>sav[&quot;z&quot;]</code> or <code>sav.z</code>) and the elements before <code>slab</code> form the columns of the table.</p><p><code>as_data_frame_list_rma</code> returns the columns as an <code>RFrame</code> with the study labels as row names (elements <code>cr.lb</code> and <code>cr.ub</code> are dropped, as is <code>se</code> when the values were transformed); <code>as_matrix_list_rma</code> returns them as a matrix with the study labels as row names. <code>subset_list_rma</code>, <code>head_list_rma</code> and <code>tail_list_rma</code> return a new <code>ListRma</code>, or <code>None</code> when the selection is empty or outside the object.</p><h4 class="py-notes-h">See also</h4><ul class="see-also"><li><a href="../rstudent.html"><code>rstudent</code></a>: externally standardized (leave-one-out) residuals</li><li><a href="../rstandard.html"><code>rstandard</code></a>: internally standardized residuals</li><li><a href="../influence.html"><code>influence</code></a>: case diagnostics that flag outliers and influential studies</li><li><a href="../predict.html"><code>predict</code></a>: predicted values with confidence and prediction intervals, also for chosen moderator values</li></ul><h4 class="py-notes-h">Description: the Python version</h4><ul><li>Methods for objects of class <code>&quot;list.rma&quot;</code> (<code>ListRma</code> in Python).</li></ul><h4 class="py-notes-h">Note: the Python version</h4><ul><li>Python evaluates arguments before the call, so the same effect is obtained by passing a function, e.g. <code>subset_list_rma(sav, lambda s: np.abs(s[&quot;z&quot;]) &gt; 1.96)</code>.</li></ul><h4 class="py-notes-h">Examples</h4><p>Each example of the R help page is run in Python, in the same order: log odds ratios for dat.viechtbauer2021, a mixed-effects meta-regression on dose, the studentized residuals, and the rows with $|z| &gt; 1.96$ selected with a boolean mask.</p></div>
```

## Description

```{raw} html
<p>Methods for objects of class <code>&quot;list.rma&quot;</code>.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'list.rma'
as_data_frame_list_rma(x)
# S3 method for class 'list.rma'
as_matrix_list_rma(x)
# S3 method for class 'list.rma'
subset_list_rma(x, i=None)
# S3 method for class 'list.rma'
head_list_rma(x, n=6)
# S3 method for class 'list.rma'
tail_list_rma(x, n=6)
# S3 method for class 'list.rma'
set_list_rma(x, name, value)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>required</code></td><td>an object of class <code>&quot;list.rma&quot;</code>.<br><span class="small">Python: A <code>ListRma</code> object, as returned for example by <code>rstudent</code>, <code>rstandard</code>, <code>influence</code> or <code>predict</code>.</span></td></tr><tr data-args="" data-r="..."><td><em>not available</em></td><td><code>...</code></td><td><code>n/a</code></td><td>other arguments.<br><span class="small">Python: These functions take no further arguments.</span></td></tr><tr data-args="i" data-r=""><td><code>i</code></td><td><em>not in R</em></td><td><code>None</code></td><td><strong>Python only.</strong> The rows to select (for the <code>[</code> method). <span class="small">A boolean mask, 0-based integer positions, a slice, or a function that takes <code>x</code> and returns one of these (the counterpart of R&#x27;s lookup of variables inside <code>x</code>).</span></td></tr><tr data-args="name" data-r=""><td><code>name</code></td><td><em>not in R</em></td><td><code>required</code></td><td><strong>Python only.</strong> The name of the element to replace or add (for the <code>$&lt;-</code> method). <span class="small">A string; dots are converted to underscores.</span></td></tr><tr data-args="value" data-r=""><td><code>value</code></td><td><em>not in R</em></td><td><code>required</code></td><td><strong>Python only.</strong> The new values of the element (for the <code>$&lt;-</code> method). <span class="small">The function returns a new object rather than changing <code>x</code> in place.</span></td></tr><tr data-args="n" data-r=""><td><code>n</code></td><td><em>not in R</em></td><td><code>6</code></td><td><strong>Python only.</strong> The number of rows to return (for the <code>head</code> and <code>tail</code> methods); a negative value returns all but the last (or first) $|n|$ rows.</td></tr></tbody></table>
```

## Note

```{raw} html
<p>For the <code>[</code> method, any variables specified as part of the <code>i</code> argument will be searched for within object <code>x</code> first (see &#x27;Examples&#x27;).</p>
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
<p class="small">R's examples translated to Python (from <code>examples/rd/methods.list.rma.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
from metafor import escalc, rma, rstudent
from metafor import subset_list_rma

### copy data into 'dat' and examine data
dat = load_dataset("dat.viechtbauer2021")
### calculate log odds ratios and corresponding sampling variances
dat = escalc(measure="OR", ai="xTi", n1i="nTi", ci="xCi", n2i="nCi", add=1/2, to="all", data=dat)
### fit mixed-effects meta-regression model
res = rma("yi", "vi", mods="~ dose", data=dat)

### get studentized residuals
sav = rstudent(res)
print(sav)
### studies with studentized residuals larger than +-1.96

sel = np.abs(np.asarray(sav["z"], dtype=float)) > 1.96
print(subset_list_rma(sav, sel))
### 'z' is searched for within the object itself in R; the package has no such evaluation, same call again
### variables specified are automatically searched for within the object itself
print(subset_list_rma(sav, sel))
### note: this behavior is specific to 'rma.list' objects; this doesn't work for regular data frames
```

```{raw} html
<p class="small ex-out">What this prints with <code>metafor</code> for Python:</p>
```

```{code-block} text
:class: rd-verbatim


     resid     se       z 
1   0.5344 0.4849  1.1021 
2  -0.3653 0.5163 -0.7076 
3  -0.0468 0.4815 -0.0972 
4  -0.3142 0.4177 -0.7522 
5   0.1743 0.4262  0.4089 
6  -0.9963 0.3195 -3.1187 
7   0.0250 0.3723  0.0672 
8   0.9197 0.7572  1.2147 
9   0.7779 0.3678  2.1149 
10  0.3078 0.4548  0.6768 
11 -0.2261 0.3995 -0.5661 
12 -0.2763 0.4113 -0.6718 
13 -0.6072 0.4468 -1.3590 
14  0.9350 0.7213  1.2964 
15  0.2894 0.4754  0.6087 
16 -0.1011 0.5738 -0.1762 
17  0.2310 0.6001  0.3849 
18  0.0103 0.4944  0.0207 
19  0.3425 0.3941  0.8690 
20 -0.3079 0.4618 -0.6667 


    resid     se       z 
6 -0.9963 0.3195 -3.1187 
9  0.7779 0.3678  2.1149 


    resid     se       z 
6 -0.9963 0.3195 -3.1187 
9  0.7779 0.3678  2.1149
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/methods.list.rma.html#examples">the examples of the R help page <code>methods.list.rma</code></a>.</p>
```
