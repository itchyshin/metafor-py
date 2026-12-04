---
orphan: true
---

```{raw} html
<p class="crumb"><a href="../index.html">Reference</a> / <a href="../index.html#r-help-topics">R help topics</a></p>
```

# `conv.delta`

```{raw} html
<p class="rd-title">Transform Estimates and their Sampling Variances using the Delta Method</p><p class="small">R help page <a href="conv.delta.html"><code>conv.delta</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/conv.delta.html">wviechtb.github.io/metafor</a>).</p><p>R functions on this help page: <code>conv.delta</code>.</p><p>Python functions documented here (each has its own reference page with its status against R):</p><ul><li><a href="../conv_delta.html"><code>conv_delta</code></a> <span class="badge ok" title="Measured">Measured</span></li></ul>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><h4 class="py-notes-h">Value: the Python result</h4><p>If data was not specified or append=False, an escalc data frame with two variables called var_names[0] (by default &quot;yi&quot;) and var_names[1] (by default &quot;vi&quot;) with the transformed estimates and the corresponding sampling variances (computed as described above).</p><p>If data was specified and append=True, then the original data are returned. If var_names[0] is a variable in data and replace=&quot;ifna&quot; (or replace=False), then only missing values in this variable are replaced with the transformed estimates (where possible) and otherwise a new variable called var_names[0] is added. Similarly, if var_names[1] is a variable in data and replace=&quot;ifna&quot; (or replace=False), then only missing values in this variable are replaced with the sampling variances calculated as described above (where possible) and otherwise a new variable called var_names[1] is added.</p><p>If replace=&quot;all&quot; (or replace=True), then all values in var_names[0] and var_names[1] are replaced, even for cases where the value is not missing. However, non-missing values are never replaced with missing values. To also allow this (i.e., to completely replace all values), use replace=&quot;complete&quot;.</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>yi</code></td><td><code>yi</code></td><td>The transformed estimates (named by var_names[0]).</td></tr><tr><td><code>vi</code></td><td><code>vi</code></td><td>Their sampling variances (named by var_names[1]).</td></tr></tbody></table><h4 class="py-notes-h">Examples</h4><p>The R examples of this help page, translated line by line.</p></div>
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
<ul class="see-also"><li><a href="../escalc.html"><code>escalc</code></a>: compute effect sizes and their sampling variances</li><li><a href="../deltamethod.html"><code>deltamethod</code></a>: standard errors and intervals for functions of the coefficients</li></ul>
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
<p class="small ex-out">What this prints with <code>metafor</code> for Python (the first 60 lines):</p>
```

```{code-block} text
:class: rd-verbatim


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
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/conv.delta.html#examples">the examples of the R help page <code>conv.delta</code></a>.</p>
```
