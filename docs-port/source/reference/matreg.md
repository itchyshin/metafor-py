```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `matreg`

```{raw} html
<p class="rd-title sig-summary">Fit Regression Models based on a Correlation and Covariance Matrix</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.matreg(</span><span class="sig-l">    y=None, x=None, R=None, n=None, V=None, cov=False, means=None, ztor=False,</span><span class="sig-l">    nearpd=False, level=95, digits=None</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/matreg_fit.py#L92-L350">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/matreg.html"><code>matreg</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<p class="small site-pointers">Worked example: <a href="../analyses/matreg-craft2003.html">matrix regression</a>.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><h4 class="py-notes-h">Value: the Python result</h4><p>An object of class Matreg (a dict whose entries can also be read as attributes). The results are formatted and printed with print_matreg (or print(res)). Extractor methods include res.coef(), res.vcov(), res.sigma(), res.logLik(), res.AIC() and res.BIC(), and the functions confint_matreg, summary_matreg and predict_matreg (some of these only work under the &#x27;Regular R Matrix&#x27; case).</p></div>
```

## Description

```{raw} html
<p>Function to fit regression models based on a correlation and covariance matrix.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

matreg(
    y=None, x=None, R=None, n=None, V=None, cov=False, means=None, ztor=False,
    nearpd=False, level=95, digits=None
)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="y" data-r="y"><td><code>y</code></td><td><code>y</code></td><td><code>None</code></td><td>model formula given as a string (e.g., &quot;y ~ x1 + x2&quot;) or the index (a 1-based number, as in R) or name (a string) of the outcome variable.</td></tr><tr data-args="x" data-r="x"><td><code>x</code></td><td><code>x</code></td><td><code>None</code></td><td>indices (given as a list of numbers) or names (given as a list of strings) of the predictor variables. Ignored when y is a formula.</td></tr><tr data-args="R" data-r="R"><td><code>R</code></td><td><code>R</code></td><td><code>None</code></td><td>correlation or covariance matrix (or only the lower triangular part including the diagonal), as a numpy array or nested list. To give variable names, pass a tuple (matrix, names).</td></tr><tr data-args="n" data-r="n"><td><code>n</code></td><td><code>n</code></td><td><code>None</code></td><td>sample size based on which the elements in the correlation/covariance matrix were computed.</td></tr><tr data-args="V" data-r="V"><td><code>V</code></td><td><code>V</code></td><td><code>None</code></td><td>variance-covariance matrix of the lower triangular elements of the correlation/covariance matrix. Either V or n should be specified, not both. See Details.</td></tr><tr data-args="cov" data-r="cov"><td><code>cov</code></td><td><code>cov</code></td><td><code>False</code></td><td>logical to specify whether R is a covariance matrix (the default is false).</td></tr><tr data-args="means" data-r="means"><td><code>means</code></td><td><code>means</code></td><td><code>None</code></td><td>optional vector to specify the means of the variables (only relevant when cov is true).</td></tr><tr data-args="ztor" data-r="ztor"><td><code>ztor</code></td><td><code>ztor</code></td><td><code>False</code></td><td>logical to specify whether R is a matrix of r-to-z transformed correlations and hence should be back-transformed to raw correlations (the default is false). See Details.</td></tr><tr data-args="nearpd" data-r="nearpd"><td><code>nearpd</code></td><td><code>nearpd</code></td><td><code>False</code></td><td>logical to specify whether the nearest positive semi-definite matrix (as computed by the nearPD function of the R package Matrix) should be used when the $R_{x,x}$ matrix cannot be inverted. See Note.</td></tr><tr data-args="level" data-r="level"><td><code>level</code></td><td><code>level</code></td><td><code>95</code></td><td>numeric value between 0 and 100 to specify the confidence interval level (the default is 95; see misc-options for details).</td></tr><tr data-args="digits" data-r="digits"><td><code>digits</code></td><td><code>digits</code></td><td><code>None</code></td><td>optional integer to specify the number of decimal places to which the printed results should be rounded.</td></tr><tr data-args="" data-r="..."><td><em>not available</em></td><td><code>...</code></td><td><code>n/a</code></td><td><strong>Not available yet.</strong> other arguments.<br><span class="small">Python: There is no catch-all argument in Python.</span></td></tr></tbody></table>
```

## Details

```{raw} html
<p>Let $R$ be a $p \times p$ correlation or covariance matrix. Let $y$ denote the row/column of the outcome variable and $x$ the row(s)/column(s) of the predictor variable(s) in this matrix. Let $m$ denote the length of $x$ (i.e., the number of predictors). Let $R_{x,x}$ and $R_{x,y}$ denote the corresponding submatrices of $R$. Then $b = R_{x,x}^{-1} R_{x,y}$ yields the standardized or raw regression coefficients (depending on whether $R$ is a correlation or covariance matrix, respectively) when regressing the outcome variable on the predictor variable(s).</p><p>The y and x variables can be specified as names (assuming that the matrix specified via R was given with variable names, as a tuple (matrix, names)) or as indices. One can also specify a model formula string via argument y, giving the name of the outcome variable on the left-hand side and the name(s) of the predictor(s) on the right-hand side.</p><h3 class="rd-sub">Regular R Matrix</h3><p>The $R$ matrix may be computed based on a single sample of $n$ subjects. In this case, one should specify the sample size via argument n. The variance-covariance matrix of the (standardized) regression coefficients is then given by $\text{Var}[b] = \hat{\sigma}^2 \times R_{x,x}^{-1}$, where $\hat{\sigma}^2 = (1 - b&#x27;R_{x,y}) / \text{df}$ is the estimated error variance and df denotes the residual degrees of freedom (which are $n-m-1$ when $R$ is a covariance matrix and $n-m$ when $R$ is a correlation matrix). The standard errors are then given by the square root of the diagonal elements of $\text{Var}[b]$. Test statistics (in this case, t-statistics) and the corresponding p-values can then be computed as in a regular regression analysis. When $R$ is a covariance matrix, one should set cov to true and specify the means of the $p$ variables in the $R$ matrix via argument means to obtain raw regression coefficients including the intercept and corresponding standard errors (when means is not specified, then the intercept estimate will be missing (NaN)).</p><h3 class="rd-sub">Meta-Analytic R Matrix</h3><p>Alternatively, $R$ may be the result of a meta-analysis of correlation coefficients. In this case, the elements in $R$ are pooled correlation coefficients and the variance-covariance matrix of these pooled coefficients should be specified via argument V. The order of elements in V should correspond to the order of elements in the lower triangular part of $R$ column-wise. For example, if $R$ is a $4 \times 4$ matrix of the form $\begin{bmatrix} 1 &amp; &amp; &amp; \\ r_{21} &amp; 1 &amp; &amp; \\ r_{31} &amp; r_{32} &amp; 1 &amp; \\ r_{41} &amp; r_{42} &amp; r_{43} &amp; 1 \end{bmatrix}$, then the elements are $r_{21}$, $r_{31}$, $r_{41}$, $r_{32}$, $r_{42}$, and $r_{43}$ and hence V should be a $6 \times 6$ variance-covariance matrix of these elements in this order.</p><p>The standardized regression coefficients are still computed as described above, but the variance-covariance matrix of the standardized regression coefficients (i.e., $\text{Var}[b]$) is then computed as a function of V as described in Becker (1992) using the multivariate delta method. The standard errors are then again given by the square root of the diagonal elements of $\text{Var}[b]$. Test statistics (in this case, z-statistics) and the corresponding p-values can then be computed in the usual manner.</p><p>In case $R$ is the result of a meta-analysis of Fisher r-to-z transformed correlation coefficients (and hence V is then the corresponding variance-covariance matrix of these pooled transformed coefficients), one should set argument ztor to true, so that the appropriate back-transformation is then applied to R (and V) within the function before the standardized regression coefficients will be computed.</p><p>Finally, $R$ may be a covariance matrix based on a meta-analysis (e.g., the estimated variance-covariance matrix of the random effects in a multivariate model). In this case, one should set cov to true and V should again be the variance-covariance matrix of the elements in $R$, but now including the diagonal. Hence, if $R$ is a $4 \times 4$ matrix of the form $\begin{bmatrix} \tau_1^2 &amp; &amp; &amp; \\ \tau_{21} &amp; \tau_2^2 &amp; &amp; \\ \tau_{31} &amp; \tau_{32} &amp; \tau_3^2 &amp; \\ \tau_{41} &amp; \tau_{42} &amp; \tau_{43} &amp; \tau_4^2 \end{bmatrix}$, then the elements are $\tau^2_1$, $\tau_{21}$, $\tau_{31}$, $\tau_{41}$, $\tau^2_2$, $\tau_{32}$, $\tau_{42}$, $\tau^2_3$, $\tau_{43}$, and $\tau^2_4$, and hence V should be a $10 \times 10$ variance-covariance matrix of these elements in this order. Argument means can then again be used to specify the means of the variables.</p>
```

## Value

```{raw} html
<p>An object of class <code>&quot;matreg&quot;</code>. The object is a list containing the following components:</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>tab</code></td><td><code>tab</code></td><td>a dict of arrays with the estimated (standardized) regression coefficients (beta), standard errors (se), test statistics (tval or zval), degrees of freedom (df, only for t-tests), p-values (pval), and lower/upper confidence interval bounds (ci.lb, ci.ub); row names are in rownames.</td></tr><tr><td><code>vb</code></td><td><code>vb</code></td><td>the variance-covariance matrix of the estimated model coefficients.</td></tr><tr><td><code>R2, R2adj, F, Fdf, Fp, QM, QMdf, QMp, fit_stats, ...</code></td><td><code>...</code></td><td>some additional elements/values.</td></tr></tbody></table><p>The results are formatted and printed with the <code>print</code> function. Extractor functions include <code>coef</code>, <code>vcov</code>, <code>se</code>, <code>sigma</code>, <code>confint</code>, <code>logLik</code>, <code>deviance</code>, <code>AIC</code>, and <code>BIC</code> (some of these only work under the &#x27;Regular $R$ Matrix&#x27; case).</p>
```

## Note

```{raw} html
<p>Only the lower triangular part of R (and V if it is specified) is used in the computations.</p><p>If $R_{x,x}$ is not invertible, an error will be issued. In this case, one can set argument nearpd to true, in which case the nearest positive semi-definite matrix (as computed by the nearPD function of the R package Matrix) will be used, which should be invertible. The results should be treated with caution when this is done.</p><p>When R is a covariance matrix with V and means specified, the means are treated as known constants when estimating the standard error of the intercept.</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Becker, B. J. (1992). Using results from replicated studies to estimate linear models. Journal of Educational Statistics, 17(4), 341-362. <a href="https://doi.org/10.3102/10769986017004341">https://doi.org/10.3102/10769986017004341</a></li><li>Becker, B. J. (1995). Corrections to &quot;Using results from replicated studies to estimate linear models&quot;. Journal of Educational and Behavioral Statistics, 20(1), 100-102. <a href="https://doi.org/10.3102/10769986020001100">https://doi.org/10.3102/10769986020001100</a></li><li>Becker, B. J., &amp; Aloe, A. (2019). Model-based meta-analysis and related approaches. In H. Cooper, L. V. Hedges, &amp; J. C. Valentine (Eds.), The handbook of research synthesis and meta-analysis (3rd ed., pp. 339-363). New York: Russell Sage Foundation.</li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="rma_mv.html"><code>rma_mv</code></a>: fit multilevel and multivariate models with several random effects</li><li><a href="rcalc.html"><code>rcalc</code></a>: covariance matrix of dependent correlation coefficients</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/matreg.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python. 1 part that R wraps in <code>\dontrun{}</code> is marked <em>not run by default (as in R)</em>.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
import metafor as mf
from metafor import *

from metafor import vec2mat
from metafor import Factor
def _dfcols(df):  # Python: rcalc/to_long/to_table/to_wide do not accept a DataFrame yet, so pass its columns
    return {c: df[c].to_numpy() for c in df.columns} if hasattr(df, "columns") else df

# four columns of R's 'mtcars' table (R datasets package), typed in so that the example runs on its own
_cols = ["mpg", "hp", "wt", "am"]
mtcars = np.column_stack([
    [21, 21, 22.8, 21.4, 18.7, 18.1, 14.3, 24.4, 22.8, 19.2, 17.8, 16.4, 17.3, 15.2, 10.4, 10.4,
     14.7, 32.4, 30.4, 33.9, 21.5, 15.5, 15.2, 13.3, 19.2, 27.3, 26, 30.4, 15.8, 19.7, 15, 21.4],            # mpg
    [110, 110, 93, 110, 175, 105, 245, 62, 95, 123, 123, 180, 180, 180, 205, 215,
     230, 66, 52, 65, 97, 150, 150, 245, 175, 66, 91, 113, 264, 175, 335, 109],                              # hp
    [2.62, 2.875, 2.32, 3.215, 3.44, 3.46, 3.57, 3.19, 3.15, 3.44, 3.44, 4.07, 3.73, 3.78, 5.25, 5.424,
     5.345, 2.2, 1.615, 1.835, 2.465, 3.52, 3.435, 3.84, 3.845, 1.935, 2.14, 1.513, 3.17, 2.77, 3.57, 2.78],  # wt
    [1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 1],          # am
])
n = mtcars.shape[0]

############################################################################

### first an example unrelated to meta-analysis, simply demonstrating that
### one can obtain the same results from lm() and matreg()

### fit a regression model with lm() to the 'mtcars' dataset
# L15-L16 lm() and summary(): the package has no lm(), so these R-side reference fits are not translated.

### covariance matrix of the dataset
S = np.cov(mtcars, rowvar=False)
mu = mtcars.mean(axis=0)

### fit the same regression model using matreg()
res = matreg("mpg ~ hp + wt + am", R=(S, _cols), cov=True, means=mu, n=n)
print(res)

### specify the outcome and predictors as character vectors
res = matreg(y="mpg", x=["hp", "wt", "am"], R=(S, _cols), cov=True, means=mu, n=n)
print(res)

### specify the outcome and predictors as indices
res = matreg(y=1, x=[2, 3, 4], R=(S, _cols), cov=True, means=mu, n=n)   # Python: positions in the four columns above
print(res)

### copy the 'mtcars' dataset to 'dat' and standardize all variables
# Python: dat[] <- scale(dat) and the lm() fit are not translated (the package has no lm())

### fit a regression model with lm() to obtain standardized regression coefficients ('betas')

### correlation matrix of the dataset
R = np.corrcoef(mtcars, rowvar=False)

### fit the same regression model using matreg()
res = matreg(y="mpg", x=["hp", "wt", "am"], R=(R, _cols), n=n)
print(res)

### note: the standard errors of the betas should not be used to construct CIs
### as they assume that the null hypothesis (H0: beta_j = 0) is true

### construct the var-cov matrix of correlations in R
V = rcalc(R, ni=n)["V"]

### fit the same regression model using matreg() but now supply V
res = matreg(y="mpg", x=["hp", "wt", "am"], R=(R, _cols), V=V)
print(res)

### the standard errors computed in this way can now be used to construct
### CIs for the betas (here, the difference is relatively small)

############################################################################

### copy data into 'dat'

### construct dataset and var-cov matrix of the correlations
tmp = rcalc("ri ~ var1 + var2 | study", ni="ni", data=_dfcols(load_dataset("dat.craft2003")))
V = tmp["V"]
dat = {k: tmp["dat"][k] for k in tmp["dat"].keys()}

### turn var1.var2 into a factor with the desired order of levels
dat["var1.var2"] = Factor(dat["var1.var2"], levels=["acog.perf", "asom.perf", "conf.perf", "acog.asom", "acog.conf", "asom.conf"])

### multivariate random-effects model
res = rma_mv("yi", V, mods="~ 0 + var1.var2", random="~ var1.var2 | study", struct="UN", data=dat)
print(res)

### restructure estimated mean correlations into a 4x4 matrix
R = vec2mat(np.ravel(res.beta))   # coef(res): the exported coef() rejects rma.mv fits ("must be an object of class rma")
print(np.round(R, 3))

### check that order in vcov(res) corresponds to order in R
print(np.round(res.vb, 4))
names4 = ["perf", "acog", "asom", "conf"]

### fit regression model with 'perf' as outcome and 'acog', 'asom', and 'conf' as predictors
print(matreg(1, [2, 3, 4], R=(R, names4), V=res.vb))

### can also specify variable names
print(matreg("perf", ["acog", "asom", "conf"], R=(R, names4), V=res.vb))

############################################################################

# ---- not run by default (as in R): R wraps this part in \dontrun{} ----
### repeat the above but with r-to-z transformed correlations
dat = load_dataset("dat.craft2003")
tmp = rcalc("ri ~ var1 + var2 | study", ni="ni", data=dat, rtoz=True)
V = tmp["V"]
dat = tmp["dat"]
# R sets the level order of var1.var2 to: acog.perf, asom.perf, conf.perf, acog.asom, acog.conf, asom.conf
res = rma_mv("yi", V, mods="~ 0 + var1.var2", random="~ var1.var2 | study", struct="UN", data=dat)
R = vec2mat(coef(res), dimnames=["perf", "acog", "asom", "conf"])
print(matreg(1, [2, 3, 4], R=R, V=vcov(res), ztor=True))
# ---- end of the part not run by default ----
### a different example based on van Houwelingen et al. (2002)

### create dataset in long format
dat_long0 = to_long(measure="OR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=_dfcols(load_dataset("dat.colditz1994")), append=False)
# Python: escalc(data=<to_long result>) collapses the Factor columns 'study' and 'group' to length-1 object arrays,
# so escalc() gets only the numeric columns and the factor columns are re-attached afterwards.
es = escalc(measure="PLO", xi="out1", mi="out2", data={"out1": np.asarray(dat_long0["out1"]), "out2": np.asarray(dat_long0["out2"])})
dat_long = {"study": dat_long0["study"], "group": dat_long0["group"], "out1": np.asarray(es["out1"]), "out2": np.asarray(es["out2"]),
            "yi": np.asarray(es["yi"]), "vi": np.asarray(es["vi"])}
# factor(group, levels=c(2,1), labels=c("con","exp")): the package Factor has no labels argument, so relabel first
dat_long["group"] = Factor(["con" if str(v) == "2" else "exp" for v in dat_long0["group"].values], levels=["con", "exp"])
print(dat_long)

### fit bivariate model
res = rma_mv("yi", "vi", mods="~ 0 + group", random="~ group | study", struct="UN", data=dat_long, method="ML")
print(res)

### regression of log(odds)_exp on log(odds)_con
# Python: matreg(x=1) with a scalar index raises "TypeError: 'int' object is not iterable"; x=[1] is used
print(matreg(y=2, x=[1], R=res.G, cov=True, means=np.ravel(res.beta), n=res.g_levels_comb_k))

### but the SE of the 'con' coefficient is not computed correctly, since we treat res$G above as if
### it was a var-cov matrix computed from raw data based on res$g.levels.comb.k (= 13) data points

### fit bivariate model and get the var-cov matrix of the estimates in res$G
res = rma_mv("yi", "vi", mods="~ 0 + group", random="~ group | study", struct="UN", data=dat_long, method="ML",
             cvvc="varcov", control=dict(nearpd=True))
# Python: without nearpd, rma_mv(cvvc="varcov") cannot compute the Hessian here, so res.vvc is not available

### now use res$vvc as the var-cov matrix of the estimates in res$G
print(matreg(y=2, x=[1], R=res.G, cov=True, means=np.ravel(res.beta), V=res.vvc))
```

```{raw} html
<details class="ex-output"><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (197 lines, click to show)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(res)</code></p><pre class="out">         estimate      se     tval  df    pval    ci.lb    ci.ub      
intrcpt   34.0029  2.6427  12.8669  28  &lt;.0001  28.5896  39.4161  *** 
hp        -0.0375  0.0096  -3.9018  28  0.0005  -0.0572  -0.0178  *** 
wt        -2.8786  0.9050  -3.1808  28  0.0036  -4.7323  -1.0248   ** 
am         2.0837  1.3764   1.5139  28  0.1413  -0.7358   4.9032      

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(res)</code></p><pre class="out">         estimate      se     tval  df    pval    ci.lb    ci.ub      
intrcpt   34.0029  2.6427  12.8669  28  &lt;.0001  28.5896  39.4161  *** 
hp        -0.0375  0.0096  -3.9018  28  0.0005  -0.0572  -0.0178  *** 
wt        -2.8786  0.9050  -3.1808  28  0.0036  -4.7323  -1.0248   ** 
am         2.0837  1.3764   1.5139  28  0.1413  -0.7358   4.9032      

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(res)</code></p><pre class="out">         estimate      se     tval  df    pval    ci.lb    ci.ub      
intrcpt   34.0029  2.6427  12.8669  28  &lt;.0001  28.5896  39.4161  *** 
hp        -0.0375  0.0096  -3.9018  28  0.0005  -0.0572  -0.0178  *** 
wt        -2.8786  0.9050  -3.1808  28  0.0036  -4.7323  -1.0248   ** 
am         2.0837  1.3764   1.5139  28  0.1413  -0.7358   4.9032      

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(res)</code></p><pre class="out">    estimate      se     tval  df    pval    ci.lb    ci.ub      
hp   -0.4264  0.1074  -3.9709  29  0.0004  -0.6460  -0.2068  *** 
wt   -0.4673  0.1444  -3.2372  29  0.0030  -0.7626  -0.1721   ** 
am    0.1725  0.1120   1.5407  29  0.1342  -0.0565   0.4015      

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(res)</code></p><pre class="out">    estimate      se     zval    pval    ci.lb    ci.ub      
hp   -0.4264  0.1060  -4.0218  &lt;.0001  -0.6341  -0.2186  *** 
wt   -0.4673  0.1378  -3.3920  0.0007  -0.7374  -0.1973  *** 
am    0.1725  0.1097   1.5724  0.1158  -0.0425   0.3876      

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(res)</code></p><pre class="out">Multivariate Meta-Analysis Model (k = 51; method: REML)

Variance Components:

outer factor: study     (nlvls = 9)
inner factor: var1.var2 (nlvls = 6)

            estim    sqrt  k.lvl  fixed      level 
tau^2.1    0.1611  0.4014      9     no  acog.perf 
tau^2.2    0.0604  0.2459      9     no  asom.perf 
tau^2.3    0.0468  0.2163      8     no  conf.perf 
tau^2.4    0.0047  0.0683      9     no  acog.asom 
tau^2.5    0.0125  0.1119      8     no  acog.conf 
tau^2.6    0.0111  0.1052      8     no  asom.conf 

           rho.acg.p  rho.asm.p  rho.cnf.  rho.acg.s  rho.acg.c  rho.asm.c   
acog.perf          1                                                         
asom.perf     0.9497          1                                              
conf.perf    -0.6178    -0.5969         1                                    
acog.asom     0.5491     0.4604   -0.9345          1                         
acog.conf     0.0432    -0.0495    0.7023    -0.6961          1              
asom.conf     0.3532     0.2688   -0.1311    -0.0891     0.4193          1   
           acg.p  asm.p  cnf.  acg.s  acg.c  asm.c 
acog.perf      -      9     8      9      8      8 
asom.perf     no      -     8      9      8      8 
conf.perf     no     no     -      8      8      8 
acog.asom     no     no    no      -      8      8 
acog.conf     no     no    no     no      -      8 
asom.conf     no     no    no     no     no      - 

Test for Residual Heterogeneity:
QE(df = 45) = 334.8358, p-val &lt; .0001

Test of Moderators (coefficients 1:6):
QM(df = 6) = 596.7709, p-val &lt; .0001

Model Results:

                    estimate      se     zval    pval    ci.lb    ci.ub      
var1.var2acog.perf   -0.0600  0.1408  -0.4264  0.6698  -0.3359   0.2159      
var1.var2asom.perf   -0.1423  0.0917  -1.5527  0.1205  -0.3220   0.0373      
var1.var2conf.perf    0.3167  0.0847   3.7393  0.0002   0.1507   0.4827  *** 
var1.var2acog.asom    0.5671  0.0367  15.4640  &lt;.0001   0.4953   0.6390  *** 
var1.var2acog.conf   -0.4888  0.0509  -9.6048  &lt;.0001  -0.5886  -0.3891  *** 
var1.var2asom.conf   -0.4750  0.0506  -9.3900  &lt;.0001  -0.5741  -0.3758  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(np.round(R, 3))</code></p><pre class="out">[[ 1.    -0.06  -0.142  0.317]
 [-0.06   1.     0.567 -0.489]
 [-0.142  0.567  1.    -0.475]
 [ 0.317 -0.489 -0.475  1.   ]]</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(np.round(res.vb, 4))</code></p><pre class="out">[[ 0.0198  0.0115 -0.0069  0.0017  0.0004  0.0018]
 [ 0.0115  0.0084 -0.0043  0.0009 -0.0002  0.001 ]
 [-0.0069 -0.0043  0.0072 -0.0017  0.0023 -0.0004]
 [ 0.0017  0.0009 -0.0017  0.0013 -0.0009 -0.0004]
 [ 0.0004 -0.0002  0.0023 -0.0009  0.0026  0.0011]
 [ 0.0018  0.001  -0.0004 -0.0004  0.0011  0.0026]]</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(matreg(1, [2, 3, 4], R=(R, names4), V=res.vb))</code></p><pre class="out">      estimate      se     zval    pval    ci.lb   ci.ub      
acog    0.1482  0.1566   0.9465  0.3439  -0.1587  0.4550      
asom   -0.0536  0.0768  -0.6979  0.4852  -0.2043  0.0970      
conf    0.3637  0.0910   3.9985  &lt;.0001   0.1854  0.5419  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(matreg(&quot;perf&quot;, [&quot;acog&quot;, &quot;asom&quot;, &quot;conf&quot;], R=(R, names4), V=res.vb))</code></p><pre class="out">      estimate      se     zval    pval    ci.lb   ci.ub      
acog    0.1482  0.1566   0.9465  0.3439  -0.1587  0.4550      
asom   -0.0536  0.0768  -0.6979  0.4852  -0.2043  0.0970      
conf    0.3637  0.0910   3.9985  &lt;.0001   0.1854  0.5419  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(matreg(1, [2, 3, 4], R=R, V=vcov(res), ztor=True))</code></p><pre class="out">      estimate      se     zval    pval    ci.lb    ci.ub      
acog    0.4254  0.0415  10.2421  &lt;.0001   0.3440   0.5068  *** 
asom   -0.3126  0.0555  -5.6336  &lt;.0001  -0.4214  -0.2039  *** 
conf    0.0970  0.1159   0.8366  0.4028  -0.1302   0.3242      

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(dat_long)</code></p><pre class="out">{&#x27;study&#x27;: Factor([&#x27;1&#x27;, &#x27;1&#x27;, &#x27;2&#x27;, &#x27;2&#x27;, &#x27;3&#x27;, &#x27;3&#x27;, &#x27;4&#x27;, &#x27;4&#x27;, &#x27;5&#x27;, &#x27;5&#x27;, &#x27;6&#x27;, &#x27;6&#x27;, &#x27;7&#x27;, &#x27;7&#x27;, &#x27;8&#x27;, &#x27;8&#x27;, &#x27;9&#x27;, &#x27;9&#x27;, &#x27;10&#x27;, &#x27;10&#x27;, &#x27;11&#x27;, &#x27;11&#x27;, &#x27;12&#x27;, &#x27;12&#x27;, &#x27;13&#x27;, &#x27;13&#x27;], levels=[&#x27;1&#x27;, &#x27;2&#x27;, &#x27;3&#x27;, &#x27;4&#x27;, &#x27;5&#x27;, &#x27;6&#x27;, &#x27;7&#x27;, &#x27;8&#x27;, &#x27;9&#x27;, &#x27;10&#x27;, &#x27;11&#x27;, &#x27;12&#x27;, &#x27;13&#x27;]), &#x27;group&#x27;: Factor([&#x27;exp&#x27;, &#x27;con&#x27;, &#x27;exp&#x27;, &#x27;con&#x27;, &#x27;exp&#x27;, &#x27;con&#x27;, &#x27;exp&#x27;, &#x27;con&#x27;, &#x27;exp&#x27;, &#x27;con&#x27;, &#x27;exp&#x27;, &#x27;con&#x27;, &#x27;exp&#x27;, &#x27;con&#x27;, &#x27;exp&#x27;, &#x27;con&#x27;, &#x27;exp&#x27;, &#x27;con&#x27;, &#x27;exp&#x27;, &#x27;con&#x27;, &#x27;exp&#x27;, &#x27;con&#x27;, &#x27;exp&#x27;, &#x27;con&#x27;, &#x27;exp&#x27;, &#x27;con&#x27;], levels=[&#x27;con&#x27;, &#x27;exp&#x27;]), &#x27;out1&#x27;: array([  4.,  11.,   6.,  29.,   3.,  11.,  62., 248.,  33.,  47., 180.,
       372.,   8.,  10., 505., 499.,  29.,  45.,  17.,  65., 186., 141.,
         5.,   3.,  27.,  29.]), &#x27;out2&#x27;: array([  119.,   128.,   300.,   274.,   228.,   209., 13536., 12619.,
        5036.,  5761.,  1361.,  1079.,  2537.,   619., 87886., 87892.,
        7470.,  7232.,  1699.,  1600., 50448., 27197.,  2493.,  2338.,
       16886., 17825.]), &#x27;yi&#x27;: array([-3.39282913, -2.45413499, -3.91202301, -2.24583228, -4.33073334,
       -2.94443898, -5.3859737 , -3.92953015, -5.02785983, -4.80871875,
       -2.02301815, -1.06489611, -5.75929602, -4.12552018, -5.15923737,
       -5.17125797, -5.55135445, -5.07960841, -4.60458178, -3.20337164,
       -5.60295171, -5.26210206, -6.21180417, -6.65843885, -6.43840329,
       -6.42106142]), &#x27;vi&#x27;: array([0.25840336, 0.09872159, 0.17      , 0.03813239, 0.3377193 ,
       0.09569378, 0.01620291, 0.0041115 , 0.0305016 , 0.02145018,
       0.00629031, 0.00361496, 0.12539417, 0.10161551, 0.00199158,
       0.00201539, 0.03461663, 0.0223605 , 0.05941211, 0.01600962,
       0.00539617, 0.00712897, 0.20040112, 0.33376105, 0.03709626,
       0.03453886])}</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(res)</code></p><pre class="out">Multivariate Meta-Analysis Model (k = 26; method: ML)

Variance Components:

outer factor: study (nlvls = 13)
inner factor: group (nlvls = 2)

            estim    sqrt  k.lvl  fixed  level 
tau^2.1    2.4073  1.5516     13     no    con 
tau^2.2    1.4314  1.1964     13     no    exp 

     rho.con  rho.exp    con  exp 
con        1               -   13 
exp   0.9467        1     no    - 

Test for Residual Heterogeneity:
QE(df = 24) = 5270.3863, p-val &lt; .0001

Test of Moderators (coefficients 1:2):
QM(df = 2) = 292.4633, p-val &lt; .0001

Model Results:

          estimate      se      zval    pval    ci.lb    ci.ub      
groupcon   -4.0960  0.4347   -9.4226  &lt;.0001  -4.9480  -3.2440  *** 
groupexp   -4.8337  0.3396  -14.2329  &lt;.0001  -5.4994  -4.1681  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(matreg(y=2, x=[1], R=res.G, cov=True, means=np.ravel(res.beta), n=res.g_levels_comb_k))</code></p><pre class="out">         estimate      se     tval  df    pval    ci.lb    ci.ub      
intrcpt   -1.8437  0.3265  -5.6477  11  0.0001  -2.5623  -1.1252  *** 
x1         0.7300  0.0749   9.7467  11  &lt;.0001   0.5651   0.8948  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(matreg(y=2, x=[1], R=res.G, cov=True, means=np.ravel(res.beta), V=res.vvc))</code></p><pre class="out">         estimate      se     zval    pval    ci.lb    ci.ub      
intrcpt   -1.8437  0.3548  -5.1967  &lt;.0001  -2.5391  -1.1484  *** 
x1         0.7300  0.0866   8.4276  &lt;.0001   0.5602   0.8998  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre></details>
```

## Compared with R

```{raw} html
<div class="status-ok"><p><strong>Measured, 1 case set aside.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Measured; 1 failing case set aside as R noise (jitter test, evidence tables matreg.tsv and matreg-elements.tsv in records/noise-evidence-12dec of the documentation folder (R&#x27;s text per seed in matreg-jitter-R.json, made by matreg-jitter-R.R on 12 December 2026; seed 0 reproduces the stored R text), with the five failing printed numbers re-measured on the post-fix record of 13 December 2026 (local commit fc082a3a, post-fix rerun, not blind) in matreg-postfix-remeasure.tsv; a random relative 1e-12 on every non-integer input of the R call, 20 seeds, live R 5.3-4; R&#x27;s own value moves by at least the gap to this package in each case). Every other recorded case of every group of this name matched, and no other unmatched case is recorded for it.</p></div>
<dl class="ev">
<dt>Group</dt><dd>matreg (every model class and edge inputs; value, printed-text and plot-data cases)</dd>
<dt>R reference cases</dt><dd>114</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>113 of the 114 compared R cases matched, 1 did not; 23 of the 114 are R errors, which Python also raised with the same text in 23; first comparison 107 of 114 (first comparison on 6 December 2026 (1106 of 1238 compared); post-fix rerun the same day of the Python side only (1147 of 1238) against the same stored R results, tolerances and comparison script; rerun on 9 December 2026 (1148 of 1238), after the repair of the jitter check of the comparison script, and rerun of the Python side only on 12 December 2026 (1149 of 1238); not blind to the fixes (R 4.6.0, <code>metafor</code> 5.3.4); post-fix rerun of 13 December 2026 on the committed source of the package (local commit fc082a3a, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder py-profile-family-postfix-13dec/profmat); post-fix rerun of 13 December 2026 on the committed source of the package (local commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/pf); post-fix rerun of 15 December 2026 on the committed source of the package (local commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/pf); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/pf); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 4465222c, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun/pf))</dd>
<dt>Unmatched, measured gap</dt><dd>1 case(s) did not match. 1 case(s) (matreg/ok/R-V-nearpd/print): R numerical noise: R&#x27;s own printed text changes under the 1e-12 jitter</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Redo, on every model class and edge inputs, of the earlier comparisons of profile, the variance-component confint, matreg and conv_fivenum; R and the package were both run in the first comparison. 1246 cases were fixed before the first run; 8 printed-text or plot cases whose R call stops were skipped, and 1238 were compared. Post-fix reruns, not blind: the first comparison matched 1106 of 1238 cases; after fixes to the package the Python side alone was run again the same day against the same stored R results and tolerances, and 1147 of 1238 matched (91 did not). 41 cases changed from not matched to matched (39 plot cases of plot_profile, whose returned axis label and title were missing for location-scale and selection-model fits; 2 cases of profile on rma_mh and rma_peto, which now stop with R&#x27;s no-method error) and none changed from matched to not matched. The 91 that differed in that rerun are classed in its record as 42 differences of the package and 49 R numerical noise by the rule fixed before the run (R&#x27;s own value or text moves under a change of 1e-12 in one input); 12 of the 49 were differences of the package in the first comparison and then differed only by a number that R itself does not reproduce, after the label problem was fixed. On 9 December 2026 the jitter check of the comparison script was repaired after the results were seen (not blind): the check in R now also perturbs the block that the nearest-positive-definite step works on, and only the result of that check was regenerated. In the rerun of the Python side that day, after further fixes to the package, 1148 of 1238 matched: 1 case changed to matched (matreg 1) and none to not matched; the record classes the 90 that differed as 33 differences of the package and 57 R numerical noise. On 12 December 2026, after further fixes to the package, the Python side alone was run again: 1149 of 1238 matched, 3 cases changed to matched (plot_profile 1, confint 2) and 2 to not matched (pls/bcg-scale-ablatc-ML/alpha=1/print, pls/bcg-scale-ablatc-ML/alpha=2); the record classes the 89 that differed as 38 differences of the package and 51 R numerical noise. After the fixes to the package of 13 December 2026 (local commit fc082a3a), 10 cases changed to matched (matreg 5, confint_matreg 2, summary_matreg 1, predict_matreg 2) and none to not matched, and 1159 of 1238 match (79 do not). The 79 that still differ are classed in the record as 35 differences of the package and 44 R numerical noise by the same rule. As before, the independent check judged that some of the cases the rule sets aside are not noise in substance and that two rest on a wider reading than the written rule, so this page sets aside only numeric value cases and none of those, and every printed-text or plot case stays counted as unmatched. Matches at kind B are to 1e-6 relative only. In the first comparison, 73 of the 170 conv_fivenum matches had R return NA for every mean and sd, so those check only &#x27;NA where R has NA&#x27;; this was not recounted. 5 of the 175 conv_fivenum cases still differ and were not investigated. Items R returns as NULL are not compared. Plot data is the sequence of drawing calls and their arguments, not pixels. On 13 December 2026 the Python side alone was run again on the committed source of local commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 5 cases changed to matched and none to not matched; the comparison as a whole then matched 1164 of 1246 cases (1159 before). Independently verified, with caveats, for the runs of 6 December only (the reruns of 9, 12 and 13 December have not been independently verified): the verifier&#x27;s own recount agrees (1106 before, 1147 after, 41 changed cases, none the other way) and found no loosening; the package source did not change during the run (one snapshot only, taken before the runs; no source file newer than it). Caveats: the 39 plot cases fixed are the axis label and title of plot_profile, not a change of the numbers; the 49 &#x27;R noise&#x27; cases of that rerun were not recounted by the verifier and the first comparison&#x27;s cautions on noise, kind B matches and conv_fivenum still stand; two cases of profile() on rma_mh and rma_peto are an error-text difference where both sides stop, not a bug; the review of the source changes was limited (821 changed files in the working copy), and those runs are tied to an uncommitted working copy. Post-fix rerun, not blind: the first comparison matched 107 of 114; the rerun of 13 December matched 113 of 114; the rerun of 15 December matched 113 of 114; the rerun of 17 December matched 113 of 114; the post-fix rerun matched 113 of 114. The counts of changes that follow are against the last earlier run named. 0 cases changed from not matched to matched; no case changed from matched to not matched (regressions: none). 1 further cases were skipped and are not counted (printed-text or plot cases whose underlying R call stops). State of the package at run time: the counts given here are from the rerun of 20 December 2026, on Python 3.14.8, NumPy 2.5.5, SciPy 1.18.1, BLAS and LAPACK Accelerate (macOS arm64), on the committed source of local commit 4465222c (not a released version); earlier runs of this comparison used the working copy of the package or earlier commits, as the run history says. Post-fix rerun, not blind. This site and its checks were built on Python 3.14.8 in a separate virtual environment, not on the stack of that run. Fixes to the package in local commit fc082a3a: matreg with nearpd = TRUE follows R&#x27;s eigen decomposition and matrix inverse routines, printed tables wrap at R&#x27;s width, the default grid of profile() is set with R&#x27;s qnorm(0.995), and the critical value of confint for selmodel uses R&#x27;s qnorm, both bit for bit. The comparison (cases, R results, tolerances, script) was not changed. Fixes to the arithmetic order of the rma.uni fit are not in this commit, so the selmodel profile cases that need them are still unmatched here. On 15 December 2026 the Python side alone was run again on the committed source of local commit d85341f4 (Python 3.14.8, NumPy 2.5.5, SciPy 1.18.1, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 9 cases changed to matched and none to not matched; the comparison as a whole now matches 1173 of its 1238 compared cases (1164 of 1238 before; skipped cases and rows not run are not counted). On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.14.8, NumPy 2.5.5, SciPy 1.18.1, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 61 cases changed to matched and none to not matched; the comparison as a whole now matches 1234 of its 1238 compared cases (1173 of 1238 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 4465222c (Python 3.14.8, NumPy 2.5.5, SciPy 1.18.1, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 0 cases changed to matched and none to not matched; the comparison as a whole now matches 1234 of its 1238 compared cases (1234 of 1238 before; skipped cases and rows not run are not counted). </p>
<dl class="ev">
<dt>Group</dt><dd>matreg (fit, confint, predict, errors)</dd>
<dt>R reference cases</dt><dd>65</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>65 of the 65 R cases matched, 0 did not; 23 of the 65 are R errors, which Python also raised with the same text in 23; largest relative gap among passing value cases 7.8e-15 (closed-form cases) (first run on 3 December 2026; re-run on 4 December 2026 on the source as it stood after the fixes, with R 4.6.0 and <code>metafor</code> 5.3.4 run again in the same job; post-fix rerun of 13 December 2026 on the committed source of the package (local commit fc082a3a, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder py-profile-family-postfix-13dec/rp); post-fix rerun of 15 December 2026 on the committed source of the package (local commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/rp); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/rp); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 4465222c, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun/rp))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">One case that was written as an error case returns a value in R; matreg is closed form, so the closed-form tolerance applies to it either way, and it matches (1 case: matreg|err/cov-with-R-and-ztor-no-means). matreg with a formula or a data frame is not covered. Fixes to the package in local commit fc082a3a: matreg with nearpd = TRUE follows R&#x27;s eigen decomposition and matrix inverse routines, printed tables wrap at R&#x27;s width, and the default grid of profile() is set with R&#x27;s qnorm(0.995), bit for bit. The comparison (cases, R results, tolerances, script) was not changed. Fixes to the arithmetic order of the rma.uni fit are not in this commit, so the selmodel profile cases that need them are still unmatched here. On 15 December 2026 the Python side alone was run again on the committed source of local commit d85341f4 (Python 3.14.8, NumPy 2.5.5, SciPy 1.18.1, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 1 case changed to matched and none to not matched; the comparison as a whole now matches 442 of its 450 compared cases (441 of 450 before; skipped cases and rows not run are not counted). On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.14.8, NumPy 2.5.5, SciPy 1.18.1, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 7 cases changed to matched (profile|ls/bcg-mods-scale/alpha=1, profile|ls/bcg-mods-scale/alpha=2, profile|ls/bcg-scale-ablat/alpha=2, profile|sel/bcg-beta/tau2=1, profile|sel/bcg-halfnorm/tau2=1, profile|sel/bcg-logistic/delta=1, profile|sel/hack-negexp/delta=1) and none to not matched; the comparison as a whole now matches 449 of its 450 compared cases (442 of 450 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 4465222c (Python 3.14.8, NumPy 2.5.5, SciPy 1.18.1, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 0 cases changed to matched and none to not matched; the comparison as a whole now matches 449 of its 450 compared cases (449 of 450 before; skipped cases and rows not run are not counted). </p>
<div class="noise-note" id="noise-note"><p><strong>Measured; 1 failing case set aside as R noise (jitter test, evidence tables matreg.tsv and matreg-elements.tsv in records/noise-evidence-12dec of the documentation folder (R&#x27;s text per seed in matreg-jitter-R.json, made by matreg-jitter-R.R on 12 December 2026; seed 0 reproduces the stored R text), with the five failing printed numbers re-measured on the post-fix record of 13 December 2026 (local commit fc082a3a, post-fix rerun, not blind) in matreg-postfix-remeasure.tsv; a random relative 1e-12 on every non-integer input of the R call, 20 seeds, live R 5.3-4; R&#x27;s own value moves by at least the gap to this package in each case).</strong> The cases are <code>matreg/ok/R-V-nearpd/print</code> (group "matreg (every model class and edge inputs; value, printed-text and plot-data cases)").</p><p class="small">The one case is the printed text of matreg(R = Rbad, V = Vc, nearpd = TRUE) (matreg/ok/R-V-nearpd/print). Five printed numbers of size 4.6e13 to 4.6e14 differ from R by 1 to 2 units in the last place (0.016 to 0.125); R&#x27;s own printed numbers move by 3.1e4 to 8.3e6 there under the jitter, in 20 of 20 seeds (condition number of R[x,x] after nearPD about 1e8). This measurement holds on the macOS arm64 build used for the stored R results and the records; it is not claimed for Linux x86_64 (OpenBLAS), where the nearPD results differ from R in the last bits and the gap is larger (about 9.4e-9 relative on the ill-conditioned fits; matreg-PLATFORM-NOTE.md in the same folder). The group result above is unchanged: its counts still treat these cases as not matched, and the group keeps its own label. This name reads Measured because every one of its failing cases, in every group that covers it, is shown to be R noise, and no other case of those groups failed.</p></div>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#profmat_matreg">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.matreg(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/matreg.html"><code>matreg</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/matreg.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/matreg.html"><code>matreg</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/matreg.html"><code>matreg</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/matreg.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>matreg</code>.</p>
<p>R help page: <a href="topics/matreg.html"><code>matreg</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#convenience-functions">Convenience Functions</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
