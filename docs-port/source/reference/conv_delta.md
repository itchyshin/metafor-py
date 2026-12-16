```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `conv_delta`

```{raw} html
<p class="rd-title sig-summary">Transform Estimates and their Sampling Variances using the Delta Method</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.conv_delta(</span><span class="sig-l">    yi=None, vi=None, ni=None, data=None, include=None, transf=None,</span><span class="sig-l">    var_names=None, append=True, replace=&quot;ifna&quot;, **dots</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/conv.py#L245-L440">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/conv.delta.html"><code>conv.delta</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">Transform estimates and their sampling variances with the delta method.

Transforms effect size estimates ``yi`` and their sampling variances
``vi`` through a function ``transf`` using the delta method (R:
``conv.delta()``). The transformed estimate is ``f(yi)`` and the
transformed sampling variance is ``vi * f&#x27;(yi)**2``, where ``f&#x27;`` is the
derivative of ``f`` evaluated at ``yi``. The derivative is computed
numerically (Richardson extrapolation, as in R&#x27;s ``numDeriv::grad``).

This is useful in data preparation when one type of effect size has to
be converted to another, for example when some studies report a
standardized mean difference and others a correlation.

Parameters
----------
yi : array_like or str
    Effect size estimates. A string is taken as a column name in ``data``.
vi : array_like or str
    Corresponding sampling variances (or a column name in ``data``).
ni : array_like or str, optional
    Total sample sizes of the studies. They play no role in the
    calculations, but are stored with the estimates and can be used by
    other functions (for example to put sample sizes on the y-axis of a
    funnel plot). If ``ni`` is also an argument of ``transf``, it is passed
    on to ``transf`` as well.
data : data frame, dict or None, optional
    Data containing the variables named in the other arguments.
include : array_like or str, optional
    Logical or 1-based numeric vector selecting the studies for which the
    transformation is carried out. Other studies get missing values.
transf : callable
    Function used for the transformation. Its first argument must be the
    effect size estimates. Additional arguments are given via ``**dots``.
    Their names must not clash with the argument names of
    ``numDeriv::grad()`` (``func``, ``method``, ``side``).
var_names : sequence of str, optional
    Two names for the transformed estimates and their sampling variances.
    If ``data`` is an ``escalc`` object, the names are taken from it;
    otherwise the defaults are ``&quot;yi&quot;`` and ``&quot;vi&quot;``.
append : bool, default True
    If True and ``data`` is given, return ``data`` together with the new
    values. If False, return only the two new variables.
replace : {&quot;ifna&quot;, &quot;all&quot;, &quot;complete&quot;} or bool, default &quot;ifna&quot;
    How existing values in ``var_names`` are handled (only relevant when
    ``data`` is given and the variables already exist). ``&quot;ifna&quot;`` (or
    False) replaces only missing values. ``&quot;all&quot;`` (or True) replaces all
    values for which a transformed value can be computed, but never
    overwrites a non-missing value with a missing one. ``&quot;complete&quot;``
    replaces everything, including with missing values.
**dots
    Further arguments for ``transf`` (for example ``n1i`` and ``n2i`` for
    ``transf_dtorpb``). Each may be a scalar, a vector or a column name
    in ``data``.

Returns
-------
data frame
    If ``data`` is None or ``append=False``: an escalc-type data frame
    with two variables (``var_names[0]``, ``var_names[1]``) holding the
    transformed estimates and sampling variances. Otherwise ``data``
    with these variables added or filled in, following ``replace``.

Notes
-----
The delta method gives approximately the same results as the analytic
formulas used by ``escalc`` (for instance, logit-transforming raw
proportions reproduces the ``&quot;PLO&quot;`` measure).

See Also
--------
escalc : Compute effect sizes and sampling variances.
conv_wald : Back-calculate sampling variances from CIs and tests.
conv_2x2 : Reconstruct 2x2 table cell frequencies.
conv_fivenum : Estimate means and SDs from five-number summaries.

References
----------
van der Vaart, A. W. (1998). *Asymptotic statistics*. Cambridge
University Press.

Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor
package. *Journal of Statistical Software*, 36(3), 1-48.

Examples
--------
&gt;&gt;&gt; import numpy as np
&gt;&gt;&gt; import metafor as mf
&gt;&gt;&gt; dat = mf.escalc(measure=&quot;PR&quot;, xi=[5, 12], ni=[40, 80])
&gt;&gt;&gt; out = mf.conv_delta(dat[&quot;yi&quot;], dat[&quot;vi&quot;], transf=mf.transf_logit)
&gt;&gt;&gt; np.round(out[&quot;yi&quot;], 4).tolist()
[-1.9459, -1.7346]
&gt;&gt;&gt; np.round(out[&quot;vi&quot;], 4).tolist()
[0.2286, 0.098]

Using ``data`` with new variable names; the original columns are kept:

&gt;&gt;&gt; out = mf.conv_delta(&quot;yi&quot;, &quot;vi&quot;, data=dat, transf=mf.transf_logit,
...                     var_names=(&quot;yi_t&quot;, &quot;vi_t&quot;))
&gt;&gt;&gt; list(out.to_dict())
[&#x27;yi&#x27;, &#x27;vi&#x27;, &#x27;yi_t&#x27;, &#x27;vi_t&#x27;]
&gt;&gt;&gt; np.round(out[&quot;yi_t&quot;], 4).tolist()
[-1.9459, -1.7346]</pre></details><h4 class="py-notes-h">Value: the Python result</h4><p>If data was not specified or append=False, an escalc data frame with two variables called var_names[0] (by default &quot;yi&quot;) and var_names[1] (by default &quot;vi&quot;) with the transformed estimates and the corresponding sampling variances (computed as described above).</p><p>If data was specified and append=True, then the original data are returned. If var_names[0] is a variable in data and replace=&quot;ifna&quot; (or replace=False), then only missing values in this variable are replaced with the transformed estimates (where possible) and otherwise a new variable called var_names[0] is added. Similarly, if var_names[1] is a variable in data and replace=&quot;ifna&quot; (or replace=False), then only missing values in this variable are replaced with the sampling variances calculated as described above (where possible) and otherwise a new variable called var_names[1] is added.</p><p>If replace=&quot;all&quot; (or replace=True), then all values in var_names[0] and var_names[1] are replaced, even for cases where the value is not missing. However, non-missing values are never replaced with missing values. To also allow this (i.e., to completely replace all values), use replace=&quot;complete&quot;.</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>yi</code></td><td><code>yi</code></td><td>The transformed estimates (named by var_names[0]).</td></tr><tr><td><code>vi</code></td><td><code>vi</code></td><td>Their sampling variances (named by var_names[1]).</td></tr></tbody></table><h4 class="py-notes-h">Examples</h4><p>The R examples of this help page, translated line by line.</p></div>
```

## Description

```{raw} html
<p>Function to transform estimates and their sampling variances using the delta method.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

conv_delta(
    yi=None, vi=None, ni=None, data=None, include=None, transf=None,
    var_names=None, append=True, replace="ifna", **dots
)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="yi" data-r="yi"><td><code>yi</code></td><td><code>yi</code></td><td><code>None</code></td><td>Vector with the effect size estimates; a vector, or a column name (str) in data.</td></tr><tr data-args="vi" data-r="vi"><td><code>vi</code></td><td><code>vi</code></td><td><code>None</code></td><td>Vector with the corresponding sampling variances.</td></tr><tr data-args="ni" data-r="ni"><td><code>ni</code></td><td><code>ni</code></td><td><code>None</code></td><td>Vector with the total sample sizes of the studies.</td></tr><tr data-args="data" data-r="data"><td><code>data</code></td><td><code>data</code></td><td><code>None</code></td><td>Optional data containing the variables given to the arguments above: a dict of columns, a pandas DataFrame or an escalc data frame.</td></tr><tr data-args="include" data-r="include"><td><code>include</code></td><td><code>include</code></td><td><code>None</code></td><td>Optional (logical or numeric) vector to specify the subset of studies for which the transformation should be carried out.</td></tr><tr data-args="transf" data-r="transf"><td><code>transf</code></td><td><code>transf</code></td><td><code>None</code></td><td>A function which should be used for the transformation (e.g., transf_logit).</td></tr><tr data-args="var_names" data-r="var.names"><td><code>var_names</code></td><td><code>var.names</code></td><td><code>None</code></td><td>Vector with two names: the name of the variable for the transformed estimates and the name of the variable for the corresponding sampling variances (if data is an escalc object, the names are taken from the object; otherwise the defaults are &quot;yi&quot; and &quot;vi&quot;).</td></tr><tr data-args="append" data-r="append"><td><code>append</code></td><td><code>append</code></td><td><code>True</code></td><td>Logical: whether the data given via data should be returned together with the estimated values.</td></tr><tr data-args="replace" data-r="replace"><td><code>replace</code></td><td><code>replace</code></td><td><code>&quot;ifna&quot;</code></td><td>Character string or logical to specify how values in var_names should be replaced (only relevant when using data and if variables in var_names already exist in the data). See Value.</td></tr><tr data-args="dots" data-r="..."><td><code>**dots</code></td><td><code>...</code></td><td><code>n/a</code></td><td>Other arguments for the transformation function (e.g., n1i and n2i for transf_dtorpb). Each may be a scalar, a vector or a column name in data.</td></tr></tbody></table>
```

## Details

```{raw} html
<p>The escalc function can be used to compute a wide variety of effect size measures. In some cases, it may be necessary to transform one type of measure to another. The present function provides a general method for doing so via the delta method (e.g., van der Vaart, 1998), which briefly works as follows.</p><p>Let $y_i$ denote the effect size estimate for a particular study and $v_i$ the corresponding sampling variance. Then $f(y_i)$ will be the transformed estimate, where $f(\cdot)$ is the function specified via the transf argument. The sampling variance of the transformed estimate is then computed with $v_i \times f&#x27;(y_i)^2$, where $f&#x27;(y_i)$ denotes the derivative of $f(\cdot)$ evaluated at $y_i$. The function computes the derivative numerically (Richardson extrapolation, as done by the grad function of the R package numDeriv).</p><p>The first argument of the function specified via transf should be for the effect size estimates. The function can have additional arguments, which can be specified via **dots. However, these additional arguments cannot have names that match one of the arguments of the numerical derivative routine (func, method, side; an error is issued if such a naming clash is detected).</p><p>Optionally, one can use the ni argument to supply the total sample sizes of the studies. This has no relevance for the calculations done by the present function, but some other functions may use this information (e.g., when drawing a funnel plot with the funnel function and one adjusts the yaxis argument to one of the options that puts the sample sizes or some transformation thereof on the y-axis).</p>
```

## Value

```{raw} html
<p>If the <code>data</code> argument was not specified or <code>append=FALSE</code>, a data frame of class <code>c(&quot;escalc&quot;,&quot;data.frame&quot;)</code> with two variables called <code>var.names[1]</code> (by default <code>&quot;yi&quot;</code>) and <code>var.names[2]</code> (by default <code>&quot;vi&quot;</code>) with the transformed estimates and the corresponding sampling variances (computed as described above).</p><p>If <code>data</code> was specified and <code>append=TRUE</code>, then the original data frame is returned. If <code>var.names[1]</code> is a variable in <code>data</code> and <code>replace=&quot;ifna&quot;</code> (or <code>replace=FALSE</code>), then only missing values in this variable are replaced with the transformed estimates (where possible) and otherwise a new variable called <code>var.names[1]</code> is added to the data frame. Similarly, if <code>var.names[2]</code> is a variable in <code>data</code> and <code>replace=&quot;ifna&quot;</code> (or <code>replace=FALSE</code>), then only missing values in this variable are replaced with the sampling variances calculated as described above (where possible) and otherwise a new variable called <code>var.names[2]</code> is added to the data frame.</p><p>If <code>replace=&quot;all&quot;</code> (or <code>replace=TRUE</code>), then all values in <code>var.names[1]</code> and <code>var.names[2]</code> are replaced, even for cases where the value in <code>var.names[1]</code> and <code>var.names[2]</code> is not missing. However, non-missing values are never replaced with missing values. To also allow this (i.e., to completely replace all values), use <code>replace=&quot;complete&quot;</code>.</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>van der Vaart, A. W. (1998). Asymptotic statistics. Cambridge, UK: Cambridge University Press.</li><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1--48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="escalc.html"><code>escalc</code></a>: compute effect sizes and their sampling variances</li><li><a href="deltamethod.html"><code>deltamethod</code></a>: standard errors and intervals for functions of the coefficients</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/conv.delta.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset, transf_lnortod_norm, transf_lnortortet_pearson, transf_rtod
import numpy as np
from metafor import (escalc, rma, conv_delta, conv_wald, conv_2x2, transf_logit, transf_dtolnor_norm, transf_dtorpb,
                     transf_lnortod_norm, transf_rtod, transf_lnortortet_pearson)
from metafor._rhelp import R_NA

def na(*v):
    return np.array([R_NA if x is None else float(x) for x in v], dtype=float)

def drop(d, *names):
    # R: dat$name <- NULL
    for nm in names:
        try:
            del d[nm]
        except Exception:
            d._cols.pop(nm, None)
    return d

############################################################################

### the following examples illustrate that the use of the delta method (with numeric derivatives)
### yields essentially identical results as the analytic calculations that are done by escalc()

### compute logit transformed proportions and corresponding sampling variances for two studies
print(escalc(measure="PLO", xi=[5, 12], ni=[40, 80]))

### compute raw proportions and corresponding sampling variances for the two studies
dat = escalc(measure="PR", xi=[5, 12], ni=[40, 80])
print(dat)

### apply the logit transformation (note: this yields the same values as above with measure="PLO")
print(conv_delta(dat["yi"], dat["vi"], transf=transf_logit).to_pandas())

### using the 'data' argument
print(conv_delta("yi", "vi", data=dat, transf=transf_logit, var_names=("yi.t", "vi.t")).to_pandas())

### or replace the existing 'yi' and 'vi' values
print(conv_delta("yi", "vi", data=dat, transf=transf_logit, replace="all").to_pandas())

######################################

### use escalc() with measure D2ORN which transforms standardized mean differences (computed
### from means and standard deviations) into the corresponding log odds ratios
dn = load_dataset("dat.normand1999")
print(escalc(measure="D2ORN", m1i="m1i", sd1i="sd1i", n1i="n1i", m2i="m2i", sd2i="sd2i", n2i="n2i", data=dn))

### use escalc() to compute standardized mean differences (without the usual bias correction) and
### then apply the same transformation to the standardized mean differences
dat = escalc(measure="SMD", m1i="m1i", sd1i="sd1i", n1i="n1i", m2i="m2i", sd2i="sd2i", n2i="n2i", data=dn, correct=False)
print(conv_delta("yi", "vi", data=dat, transf=transf_dtolnor_norm, replace="all").to_pandas())

######################################

### an example where the transformation function takes additional arguments

### use escalc() with measure RPB which transforms standardized mean differences (computed
### from means and standard deviations) into the corresponding point-biserial correlations
print(escalc(measure="RPB", m1i="m1i", sd1i="sd1i", n1i="n1i", m2i="m2i", sd2i="sd2i", n2i="n2i", data=dn))

### use escalc() to compute standardized mean differences (without the usual bias correction) and
### then apply the same transformation to the standardized mean differences
dat = escalc(measure="SMD", m1i="m1i", sd1i="sd1i", n1i="n1i", m2i="m2i", sd2i="sd2i", n2i="n2i", data=dn, correct=False)
print(conv_delta("yi", "vi", data=dat, transf=transf_dtorpb, n1i="n1i", n2i="n2i", replace="all").to_pandas())

############################################################################

### a more elaborate example showing how this function could be used in the data
### preparation steps for a meta-analysis of standardized mean differences (SMDs)

# Python: a dict of columns stands in for data.frame(); na() builds the NA entries
dat = dict(study=np.arange(1.0, 7),
           m1i=na(2.03, None, None, None, None, None), sd1i=na(0.95, None, None, None, None, None),
           n1i=na(32, 95, 145, None, None, None),
           m2i=na(1.25, None, None, None, None, None), sd2i=na(1.04, None, None, None, None, None),
           n2i=na(30, 99, 155, None, None, None),
           tval=na(None, 2.12, None, None, None, None), dval=na(None, None, 0.37, None, None, None),
           ai=na(None, None, None, 26, None, None), bi=na(None, None, None, 58, None, None),
           ci=na(None, None, None, 11, None, None), di=na(None, None, None, 74, None, None),
           **{"or": na(None, None, None, None, 2.56, None)}, lower=na(None, None, None, None, 1.23, None),
           upper=na(None, None, None, None, 5.30, None),
           corr=na(None, None, None, None, None, 0.32), ntot=na(None, None, None, None, None, 86))
print(dat)

### study types:
### 1) reports means and SDs so that the SMD can be directly calculated
### 2) reports the t-statistic from an independent samples t-test (and group sizes)
### 3) reports the standardized mean difference directly (and group sizes)
### 4) dichotomized the continuous dependent variable and reports the resulting 2x2 table
### 5) dichotomized the continuous dependent variable and reports an odds ratio with 95% CI
### 6) treated the group variable continuously and reports a Pearson product-moment correlation

### use escalc() to directly compute the SMD and its variance for studies 1, 2, and 3
dat = escalc(measure="SMD", m1i="m1i", sd1i="sd1i", n1i="n1i", m2i="m2i", sd2i="sd2i", n2i="n2i",
             ti="tval", di="dval", data=dat)
print(dat)

### use escalc() with measure OR2DN to compute the SMD value for study 4
dat = escalc(measure="OR2DN", ai="ai", bi="bi", ci="ci", di="di", data=dat, replace=False)
print(dat)

### use conv.wald() to convert the OR and CI into the log odds ratio and its variance for study 5
dat = conv_wald(out="or", ci_lb="lower", ci_ub="upper", data=dat, transf=np.log, var_names=("lnor", "vlnor"))
print(dat.to_pandas())

### use conv.delta() to transform the log odds ratio into the SMD value for study 5
dat = conv_delta("lnor", "vlnor", data=dat, transf=transf_lnortod_norm, var_names=("yi", "vi"))
print(dat.to_pandas())

### remove the lnor and vlnor variables (no longer needed)
drop(dat, "lnor", "vlnor")

### use escalc() with measure COR to compute the sampling variance of ri for study 6
dat = escalc(measure="COR", ri="corr", ni="ntot", data=dat, var_names=("ri", "vri"))
print(dat)

### use conv.delta() to transform the correlation into the SMD value for study 6
dat = conv_delta("ri", "vri", data=dat, transf=transf_rtod, var_names=("yi", "vi"))
print(dat.to_pandas())

### remove the ri and vri variables (no longer needed)
drop(dat, "ri", "vri")

### now variable 'yi' is complete with the SMD values for all studies
print(dat.to_pandas())

### fit an equal-effects model to the SMD values
print(rma("yi", "vi", data=dat, method="EE"))

############################################################################

### a more elaborate example showing how this function could be used in the data
### preparation steps for a meta-analysis of correlation coefficients

dat = dict(study=np.arange(1.0, 7),
           ri=na(0.42, None, None, None, None, None), tval=na(None, 2.85, None, None, None, None),
           phi=na(None, None, None, 0.27, None, None), ni=na(93, 182, None, 112, None, None),
           ai=na(None, None, None, None, 61, None), bi=na(None, None, None, None, 36, None),
           ci=na(None, None, None, None, 39, None), di=na(None, None, None, None, 57, None),
           **{"or": na(None, None, None, None, None, 1.86)}, lower=na(None, None, None, None, None, 1.12),
           upper=na(None, None, None, None, None, 3.10),
           m1i=na(None, None, 54.1, None, None, None), sd1i=na(None, None, 5.79, None, None, None),
           n1i=na(None, None, 66, 75, None, None),
           m2i=na(None, None, 51.7, None, None, None), sd2i=na(None, None, 6.23, None, None, None),
           n2i=na(None, None, 65, 88, None, None))
print(dat)

### study types:
### 1) reports the correlation coefficient directly
### 2) reports the t-statistic from a t-test of H0: rho = 0
### 3) dichotomized one variable and reports means and SDs for the two corresponding groups
### 4) reports the phi coefficient, marginal counts, and total sample size
### 5) dichotomized both variables and reports the resulting 2x2 table
### 6) dichotomized both variables and reports an odds ratio with 95% CI

### use escalc() to directly compute the correlation and its variance for studies 1 and 2
dat = escalc(measure="COR", ri="ri", ni="ni", ti="tval", data=dat)
print(dat)

### use escalc() with measure RBIS to compute the biserial correlation for study 3
dat = escalc(measure="RBIS", m1i="m1i", sd1i="sd1i", n1i="n1i", m2i="m2i", sd2i="sd2i", n2i="n2i", data=dat,
             replace=False)
print(dat)

### use conv.2x2() to reconstruct the 2x2 table for study 4
dat = conv_2x2(ri="phi", ni="ni", n1i="n1i", n2i="n2i", data=dat)
print(dat.to_pandas())

### use escalc() with measure RTET to compute the tetrachoric correlation for studies 4 and 5
dat = escalc(measure="RTET", ai="ai", bi="bi", ci="ci", di="di", data=dat, replace=False)
print(dat)

### use conv.wald() to convert the OR and CI into the log odds ratio and its variance for study 6
dat = conv_wald(out="or", ci_lb="lower", ci_ub="upper", data=dat, transf=np.log, var_names=("lnor", "vlnor"))
print(dat.to_pandas())

### use conv.delta() to estimate the tetrachoric correlation from the log odds ratio for study 6
dat = conv_delta("lnor", "vlnor", data=dat, transf=transf_lnortortet_pearson, var_names=("yi", "vi"))
print(dat.to_pandas())

### remove the lnor and vlnor variables (no longer needed)
drop(dat, "lnor", "vlnor")

### now variable 'yi' is complete with the correlations for all studies
print(dat.to_pandas())

### fit an equal-effects model to the correlations
print(rma("yi", "vi", data=dat, method="EE"))
```

```{raw} html
<details class="ex-output"><summary class="ex-out">What this prints with <code>metafor</code> for Python (270 lines, click to show)</summary><pre class="out">
       yi     vi 
1 -1.9459 0.2286 
2 -1.7346 0.0980 


      yi     vi 
1 0.1250 0.0027 
2 0.1500 0.0016 

         yi        vi
0 -1.945910  0.228571
1 -1.734601  0.098039
      yi        vi      yi.t      vi.t
0  0.125  0.002734 -1.945910  0.228571
1  0.150  0.001594 -1.734601  0.098039
         yi        vi
0 -1.945910  0.228571
1 -1.734601  0.098039

  study             source n1i m1i sd1i n2i m2i sd2i      yi     vi 
1     1          Edinburgh 155  55   47 156  75   64 -0.5875 0.0356 
2     2     Orpington-Mild  31  27    7  32  29    4 -0.5813 0.1756 
3     3 Orpington-Moderate  75  64   17  71 119   29 -3.8441 0.1253 
4     4   Orpington-Severe  18  66   20  18 137   48 -3.1861 0.4435 
5     5      Montreal-Home   8  14    8  13  18   11 -0.6600 0.5601 
6     6  Montreal-Transfer  57  19    7  52  18    4  0.2861 0.1005 
7     7          Newcastle  34  52   45  33  41   34  0.4541 0.1641 
8     8               Umea 110  21   16 183  31   27 -0.7024 0.0405 
9     9            Uppsala  60  30   27  52  23   20  0.4811 0.0988 

   study              source  n1i  m1i  ...  m2i  sd2i        yi        vi
0      1           Edinburgh  155   55  ...   75    64 -0.587457  0.035571
1      2      Orpington-Mild   31   27  ...   29     4 -0.581282  0.175582
2      3  Orpington-Moderate   75   64  ...  119    29 -3.844051  0.125250
3      4    Orpington-Severe   18   66  ...  137    48 -3.186060  0.443486
4      5       Montreal-Home    8   14  ...   18    11 -0.660000  0.560107
5      6   Montreal-Transfer   57   19  ...   18     4  0.286056  0.100494
6      7           Newcastle   34   52  ...   41    34  0.454150  0.164113
7      8                Umea  110   21  ...   31    27 -0.702396  0.040469
8      9             Uppsala   60   30  ...   23    20  0.481056  0.098764

[9 rows x 10 columns]

  study             source n1i m1i sd1i n2i m2i sd2i      yi     vi 
1     1          Edinburgh 155  55   47 156  75   64 -0.1758 0.0030 
2     2     Orpington-Mild  31  27    7  32  29    4 -0.1762 0.0151 
3     3 Orpington-Moderate  75  64   17  71 119   29 -0.7609 0.0009 
4     4   Orpington-Severe  18  66   20  18 137   48 -0.7048 0.0055 
5     5      Montreal-Home   8  14    8  13  18   11 -0.2001 0.0474 
6     6  Montreal-Transfer  57  19    7  52  18    4  0.0871 0.0092 
7     7          Newcastle  34  52   45  33  41   34  0.1384 0.0147 
8     8               Umea 110  21   16 183  31   27 -0.2026 0.0031 
9     9            Uppsala  60  30   27  52  23   20  0.1452 0.0086 

   study              source  n1i  m1i  ...  m2i  sd2i        yi        vi
0      1           Edinburgh  155   55  ...   75    64 -0.175810  0.002992
1      2      Orpington-Mild   31   27  ...   29     4 -0.176188  0.015145
2      3  Orpington-Moderate   75   64  ...  119    29 -0.760853  0.000870
3      4    Orpington-Severe   18   66  ...  137    48 -0.704784  0.005497
4      5       Montreal-Home    8   14  ...   18    11 -0.200087  0.047438
5      6   Montreal-Transfer   57   19  ...   18     4  0.087066  0.009169
6      7           Newcastle   34   52  ...   41    34  0.138363  0.014655
7      8                Umea  110   21  ...   31    27 -0.202555  0.003095
8      9             Uppsala   60   30  ...   23    20  0.145164  0.008618

[9 rows x 10 columns]
{&#x27;study&#x27;: array([1., 2., 3., 4., 5., 6.]), &#x27;m1i&#x27;: array([2.03,  nan,  nan,  nan,  nan,  nan]), &#x27;sd1i&#x27;: array([0.95,  nan,  nan,  nan,  nan,  nan]), &#x27;n1i&#x27;: array([ 32.,  95., 145.,  nan,  nan,  nan]), &#x27;m2i&#x27;: array([1.25,  nan,  nan,  nan,  nan,  nan]), &#x27;sd2i&#x27;: array([1.04,  nan,  nan,  nan,  nan,  nan]), &#x27;n2i&#x27;: array([ 30.,  99., 155.,  nan,  nan,  nan]), &#x27;tval&#x27;: array([ nan, 2.12,  nan,  nan,  nan,  nan]), &#x27;dval&#x27;: array([ nan,  nan, 0.37,  nan,  nan,  nan]), &#x27;ai&#x27;: array([nan, nan, nan, 26., nan, nan]), &#x27;bi&#x27;: array([nan, nan, nan, 58., nan, nan]), &#x27;ci&#x27;: array([nan, nan, nan, 11., nan, nan]), &#x27;di&#x27;: array([nan, nan, nan, 74., nan, nan]), &#x27;or&#x27;: array([ nan,  nan,  nan,  nan, 2.56,  nan]), &#x27;lower&#x27;: array([ nan,  nan,  nan,  nan, 1.23,  nan]), &#x27;upper&#x27;: array([nan, nan, nan, nan, 5.3, nan]), &#x27;corr&#x27;: array([ nan,  nan,  nan,  nan,  nan, 0.32]), &#x27;ntot&#x27;: array([nan, nan, nan, nan, nan, 86.])}

  study  m1i sd1i n1i  m2i sd2i n2i tval dval ai bi ci di   or lower upper corr 
1     1 2.03 0.95  32 1.25 1.04  30   NA   NA NA NA NA NA   NA    NA    NA   NA 
2     2   NA   NA  95   NA   NA  99 2.12   NA NA NA NA NA   NA    NA    NA   NA 
3     3   NA   NA 145   NA   NA 155   NA 0.37 NA NA NA NA   NA    NA    NA   NA 
4     4   NA   NA  NA   NA   NA  NA   NA   NA 26 58 11 74   NA    NA    NA   NA 
5     5   NA   NA  NA   NA   NA  NA   NA   NA NA NA NA NA 2.56  1.23   5.3   NA 
6     6   NA   NA  NA   NA   NA  NA   NA   NA NA NA NA NA   NA    NA    NA 0.32 
  ntot     yi     vi 
1   NA 0.7744 0.0694 
2   NA 0.3033 0.0209 
3   NA 0.3691 0.0136 
4   NA     NA     NA 
5   NA     NA     NA 
6   86     NA     NA 


  study  m1i sd1i n1i  m2i sd2i n2i tval dval ai bi ci di   or lower upper corr 
1     1 2.03 0.95  32 1.25 1.04  30   NA   NA NA NA NA NA   NA    NA    NA   NA 
2     2   NA   NA  95   NA   NA  99 2.12   NA NA NA NA NA   NA    NA    NA   NA 
3     3   NA   NA 145   NA   NA 155   NA 0.37 NA NA NA NA   NA    NA    NA   NA 
4     4   NA   NA  NA   NA   NA  NA   NA   NA 26 58 11 74   NA    NA    NA   NA 
5     5   NA   NA  NA   NA   NA  NA   NA   NA NA NA NA NA 2.56  1.23   5.3   NA 
6     6   NA   NA  NA   NA   NA  NA   NA   NA NA NA NA NA   NA    NA    NA 0.32 
  ntot     yi     vi 
1   NA 0.7744 0.0694 
2   NA 0.3033 0.0209 
3   NA 0.3691 0.0136 
4   NA 0.6690 0.0588 
5   NA     NA     NA 
6   86     NA     NA 

   study   m1i  sd1i    n1i  ...        yi        vi      lnor     vlnor
0    1.0  2.03  0.95   32.0  ...  0.774448  0.069420       NaN       NaN
1    2.0   NaN   NaN   95.0  ...  0.303288  0.020864       NaN       NaN
2    3.0   NaN   NaN  145.0  ...  0.369068  0.013575       NaN       NaN
3    4.0   NaN   NaN    NaN  ...  0.668984  0.058816       NaN       NaN
4    5.0   NaN   NaN    NaN  ...       NaN       NaN  0.940007  0.138855
5    6.0   NaN   NaN    NaN  ...       NaN       NaN       NaN       NaN

[6 rows x 22 columns]
   study   m1i  sd1i    n1i  ...        yi        vi      lnor     vlnor
0    1.0  2.03  0.95   32.0  ...  0.774448  0.069420       NaN       NaN
1    2.0   NaN   NaN   95.0  ...  0.303288  0.020864       NaN       NaN
2    3.0   NaN   NaN  145.0  ...  0.369068  0.013575       NaN       NaN
3    4.0   NaN   NaN    NaN  ...  0.668984  0.058816       NaN       NaN
4    5.0   NaN   NaN    NaN  ...  0.569701  0.051003  0.940007  0.138855
5    6.0   NaN   NaN    NaN  ...       NaN       NaN       NaN       NaN

[6 rows x 22 columns]

  study  m1i sd1i n1i  m2i sd2i n2i tval dval ai bi ci di   or lower upper corr 
1     1 2.03 0.95  32 1.25 1.04  30   NA   NA NA NA NA NA   NA    NA    NA   NA 
2     2   NA   NA  95   NA   NA  99 2.12   NA NA NA NA NA   NA    NA    NA   NA 
3     3   NA   NA 145   NA   NA 155   NA 0.37 NA NA NA NA   NA    NA    NA   NA 
4     4   NA   NA  NA   NA   NA  NA   NA   NA 26 58 11 74   NA    NA    NA   NA 
5     5   NA   NA  NA   NA   NA  NA   NA   NA NA NA NA NA 2.56  1.23   5.3   NA 
6     6   NA   NA  NA   NA   NA  NA   NA   NA NA NA NA NA   NA    NA    NA 0.32 
  ntot        yi         vi     ri    vri 
1   NA 0.7744483 0.06942019     NA     NA 
2   NA 0.3032878 0.02086440     NA     NA 
3   NA 0.3690679 0.01357518     NA     NA 
4   NA 0.6689838 0.05881562     NA     NA 
5   NA 0.5697014 0.05100275     NA     NA 
6   86        NA         NA 0.3200 0.0095 

   study   m1i  sd1i    n1i  ...        yi        vi    ri       vri
0    1.0  2.03  0.95   32.0  ...  0.774448  0.069420   NaN       NaN
1    2.0   NaN   NaN   95.0  ...  0.303288  0.020864   NaN       NaN
2    3.0   NaN   NaN  145.0  ...  0.369068  0.013575   NaN       NaN
3    4.0   NaN   NaN    NaN  ...  0.668984  0.058816   NaN       NaN
4    5.0   NaN   NaN    NaN  ...  0.569701  0.051003   NaN       NaN
5    6.0   NaN   NaN    NaN  ...  0.528151  0.029547  0.32  0.009479

[6 rows x 22 columns]
   study   m1i  sd1i    n1i   m2i  ...  upper  corr  ntot        yi        vi
0    1.0  2.03  0.95   32.0  1.25  ...    NaN   NaN   NaN  0.774448  0.069420
1    2.0   NaN   NaN   95.0   NaN  ...    NaN   NaN   NaN  0.303288  0.020864
2    3.0   NaN   NaN  145.0   NaN  ...    NaN   NaN   NaN  0.369068  0.013575
3    4.0   NaN   NaN    NaN   NaN  ...    NaN   NaN   NaN  0.668984  0.058816
4    5.0   NaN   NaN    NaN   NaN  ...    5.3   NaN   NaN  0.569701  0.051003
5    6.0   NaN   NaN    NaN   NaN  ...    NaN  0.32  86.0  0.528151  0.029547

[6 rows x 20 columns]

Equal-Effects Model (k = 6)

I^2 (total heterogeneity / total variability):   0.00%
H^2 (total variability / sampling variability):  0.87

Test for Heterogeneity:
Q(df = 5) = 4.3327, p-val = 0.5026

Model Results:

estimate      se    zval    pval   ci.lb   ci.ub      
  0.4519  0.0696  6.4933  &lt;.0001  0.3155  0.5883  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1

{&#x27;study&#x27;: array([1., 2., 3., 4., 5., 6.]), &#x27;ri&#x27;: array([0.42,  nan,  nan,  nan,  nan,  nan]), &#x27;tval&#x27;: array([ nan, 2.85,  nan,  nan,  nan,  nan]), &#x27;phi&#x27;: array([ nan,  nan,  nan, 0.27,  nan,  nan]), &#x27;ni&#x27;: array([ 93., 182.,  nan, 112.,  nan,  nan]), &#x27;ai&#x27;: array([nan, nan, nan, nan, 61., nan]), &#x27;bi&#x27;: array([nan, nan, nan, nan, 36., nan]), &#x27;ci&#x27;: array([nan, nan, nan, nan, 39., nan]), &#x27;di&#x27;: array([nan, nan, nan, nan, 57., nan]), &#x27;or&#x27;: array([ nan,  nan,  nan,  nan,  nan, 1.86]), &#x27;lower&#x27;: array([ nan,  nan,  nan,  nan,  nan, 1.12]), &#x27;upper&#x27;: array([nan, nan, nan, nan, nan, 3.1]), &#x27;m1i&#x27;: array([ nan,  nan, 54.1,  nan,  nan,  nan]), &#x27;sd1i&#x27;: array([ nan,  nan, 5.79,  nan,  nan,  nan]), &#x27;n1i&#x27;: array([nan, nan, 66., 75., nan, nan]), &#x27;m2i&#x27;: array([ nan,  nan, 51.7,  nan,  nan,  nan]), &#x27;sd2i&#x27;: array([ nan,  nan, 6.23,  nan,  nan,  nan]), &#x27;n2i&#x27;: array([nan, nan, 65., 88., nan, nan])}

  study   ri tval  phi  ni ai bi ci di   or lower upper  m1i sd1i n1i  m2i sd2i 
1     1 0.42   NA   NA  93 NA NA NA NA   NA    NA    NA   NA   NA  NA   NA   NA 
2     2   NA 2.85   NA 182 NA NA NA NA   NA    NA    NA   NA   NA  NA   NA   NA 
3     3   NA   NA   NA  NA NA NA NA NA   NA    NA    NA 54.1 5.79  66 51.7 6.23 
4     4   NA   NA 0.27 112 NA NA NA NA   NA    NA    NA   NA   NA  75   NA   NA 
5     5   NA   NA   NA  NA 61 36 39 57   NA    NA    NA   NA   NA  NA   NA   NA 
6     6   NA   NA   NA  NA NA NA NA NA 1.86  1.12   3.1   NA   NA  NA   NA   NA 
  n2i     yi     vi 
1  NA 0.4200 0.0074 
2  NA 0.2078 0.0051 
3  65     NA     NA 
4  88     NA     NA 
5  NA     NA     NA 
6  NA     NA     NA 


  study   ri tval  phi  ni ai bi ci di   or lower upper  m1i sd1i n1i  m2i sd2i 
1     1 0.42   NA   NA  93 NA NA NA NA   NA    NA    NA   NA   NA  NA   NA   NA 
2     2   NA 2.85   NA 182 NA NA NA NA   NA    NA    NA   NA   NA  NA   NA   NA 
3     3   NA   NA   NA  NA NA NA NA NA   NA    NA    NA 54.1 5.79  66 51.7 6.23 
4     4   NA   NA 0.27 112 NA NA NA NA   NA    NA    NA   NA   NA  75   NA   NA 
5     5   NA   NA   NA  NA 61 36 39 57   NA    NA    NA   NA   NA  NA   NA   NA 
6     6   NA   NA   NA  NA NA NA NA NA 1.86  1.12   3.1   NA   NA  NA   NA   NA 
  n2i     yi     vi 
1  NA 0.4200 0.0074 
2  NA 0.2078 0.0051 
3  65 0.2471 0.0109 
4  88     NA     NA 
5  NA     NA     NA 
6  NA     NA     NA 

   study    ri  tval   phi     ni  ...   m2i  sd2i   n2i        yi        vi
0    1.0  0.42   NaN   NaN   93.0  ...   NaN   NaN   NaN  0.420000  0.007373
1    2.0   NaN  2.85   NaN  182.0  ...   NaN   NaN   NaN  0.207790  0.005058
2    3.0   NaN   NaN   NaN    NaN  ...  51.7  6.23  65.0  0.247129  0.010938
3    4.0   NaN   NaN  0.27  112.0  ...   NaN   NaN  88.0       NaN       NaN
4    5.0   NaN   NaN   NaN    NaN  ...   NaN   NaN   NaN       NaN       NaN
5    6.0   NaN   NaN   NaN    NaN  ...   NaN   NaN   NaN       NaN       NaN

[6 rows x 20 columns]

  study   ri tval  phi  ni ai bi ci di   or lower upper  m1i sd1i n1i  m2i sd2i 
1     1 0.42   NA   NA  93 NA NA NA NA   NA    NA    NA   NA   NA  NA   NA   NA 
2     2   NA 2.85   NA 182 NA NA NA NA   NA    NA    NA   NA   NA  NA   NA   NA 
3     3   NA   NA   NA  NA NA NA NA NA   NA    NA    NA 54.1 5.79  66 51.7 6.23 
4     4   NA   NA 0.27 112 65 10 23 14   NA    NA    NA   NA   NA  75   NA   NA 
5     5   NA   NA   NA  NA 61 36 39 57   NA    NA    NA   NA   NA  NA   NA   NA 
6     6   NA   NA   NA  NA NA NA NA NA 1.86  1.12   3.1   NA   NA  NA   NA   NA 
  n2i     yi     vi 
1  NA 0.4200 0.0074 
2  NA 0.2078 0.0051 
3  65 0.2471 0.0109 
4  88 0.4654 0.0203 
5  NA 0.3429 0.0107 
6  NA     NA     NA 

   study    ri  tval   phi  ...        yi        vi      lnor     vlnor
0    1.0  0.42   NaN   NaN  ...  0.420000  0.007373       NaN       NaN
1    2.0   NaN  2.85   NaN  ...  0.207790  0.005058       NaN       NaN
2    3.0   NaN   NaN   NaN  ...  0.247129  0.010938       NaN       NaN
3    4.0   NaN   NaN  0.27  ...  0.465375  0.020262       NaN       NaN
4    5.0   NaN   NaN   NaN  ...  0.342922  0.010729       NaN       NaN
5    6.0   NaN   NaN   NaN  ...       NaN       NaN  0.620576  0.067453

[6 rows x 22 columns]
   study    ri  tval   phi  ...        yi        vi      lnor     vlnor
0    1.0  0.42   NaN   NaN  ...  0.420000  0.007373       NaN       NaN
1    2.0   NaN  2.85   NaN  ...  0.207790  0.005058       NaN       NaN
2    3.0   NaN   NaN   NaN  ...  0.247129  0.010938       NaN       NaN
3    4.0   NaN   NaN  0.27  ...  0.465375  0.020262       NaN       NaN
4    5.0   NaN   NaN   NaN  ...  0.342922  0.010729       NaN       NaN
5    6.0   NaN   NaN   NaN  ...  0.239415  0.009347  0.620576  0.067453

[6 rows x 22 columns]
   study    ri  tval   phi     ni  ...   m2i  sd2i   n2i        yi        vi
0    1.0  0.42   NaN   NaN   93.0  ...   NaN   NaN   NaN  0.420000  0.007373
1    2.0   NaN  2.85   NaN  182.0  ...   NaN   NaN   NaN  0.207790  0.005058
2    3.0   NaN   NaN   NaN    NaN  ...  51.7  6.23  65.0  0.247129  0.010938
3    4.0   NaN   NaN  0.27  112.0  ...   NaN   NaN  88.0  0.465375  0.020262
4    5.0   NaN   NaN   NaN    NaN  ...   NaN   NaN   NaN  0.342922  0.010729
5    6.0   NaN   NaN   NaN    NaN  ...   NaN   NaN   NaN  0.239415  0.009347

[6 rows x 20 columns]

Equal-Effects Model (k = 6)

I^2 (total heterogeneity / total variability):   13.82%
H^2 (total variability / sampling variability):  1.16

Test for Heterogeneity:
Q(df = 5) = 5.8020, p-val = 0.3260

Model Results:

estimate      se    zval    pval   ci.lb   ci.ub      
  0.2984  0.0385  7.7476  &lt;.0001  0.2229  0.3738  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre></details>
```

## Compared with R

```{raw} html
<div class="status-ok"><p><strong>Measured.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found.</p></div>
<dl class="ev">
<dt>Group</dt><dd>conv.delta</dd>
<dt>R reference cases</dt><dd>74</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>74 of the 74 R cases matched, 0 did not; 3 of the 74 are R errors, which Python also raised with the same text in 3; largest relative gap among passing value cases 8.0e-11 (first run on 3 December 2026; re-run on 4 December 2026 on the source as it stood after the fixes, with R 4.6.0 and <code>metafor</code> 5.3.4 run again in the same job; post-fix rerun of 13 December 2026 on the committed source of the package (local git commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/escalc))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">The largest relative gap among passing cases (7.96e-11) is the numerical derivative. On 13 December 2026 the Python side alone was run again on the committed source of local git commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 12 cases changed to matched and none to not matched; the comparison as a whole now matches 1419 of 1419 cases (1407 before). </p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#conv_delta">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.conv_delta(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/conv.delta.html"><code>conv.delta</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/conv.delta.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/conv_delta.html"><code>conv_delta</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/conv.delta.html"><code>conv.delta</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/conv.delta.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>conv.delta</code>.</p>
<p>R help page: <a href="topics/conv.delta.html"><code>conv.delta</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#effect-sizes-outcome-measures-data-prep">Effect Sizes / Outcome Measures / Data Prep</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
