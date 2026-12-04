```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `matreg`

```{raw} html
<p class="rd-title sig-summary">Fit Regression Models based on a Correlation and Covariance Matrix</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.matreg(</span><span class="sig-l">    y=None, x=None, R=None, n=None, V=None, cov=False, means=None, ztor=False,</span><span class="sig-l">    nearpd=False, level=95, digits=None</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/matreg_fit.py#L91-L339">Source on GitHub</a></p></div>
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
<p class="small ex-out">What this prints with <code>metafor</code> for Python (the first 60 lines):</p>
```

```{code-block} text
:class: rd-verbatim


         estimate      se     tval  df    pval    ci.lb    ci.ub      
intrcpt   34.0029  2.6427  12.8669  28  <.0001  28.5896  39.4161  *** 
hp        -0.0375  0.0096  -3.9018  28  0.0005  -0.0572  -0.0178  *** 
wt        -2.8786  0.9050  -3.1808  28  0.0036  -4.7323  -1.0248   ** 
am         2.0837  1.3764   1.5139  28  0.1413  -0.7358   4.9032      

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


         estimate      se     tval  df    pval    ci.lb    ci.ub      
intrcpt   34.0029  2.6427  12.8669  28  <.0001  28.5896  39.4161  *** 
hp        -0.0375  0.0096  -3.9018  28  0.0005  -0.0572  -0.0178  *** 
wt        -2.8786  0.9050  -3.1808  28  0.0036  -4.7323  -1.0248   ** 
am         2.0837  1.3764   1.5139  28  0.1413  -0.7358   4.9032      

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


         estimate      se     tval  df    pval    ci.lb    ci.ub      
intrcpt   34.0029  2.6427  12.8669  28  <.0001  28.5896  39.4161  *** 
hp        -0.0375  0.0096  -3.9018  28  0.0005  -0.0572  -0.0178  *** 
wt        -2.8786  0.9050  -3.1808  28  0.0036  -4.7323  -1.0248   ** 
am         2.0837  1.3764   1.5139  28  0.1413  -0.7358   4.9032      

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


    estimate      se     tval  df    pval    ci.lb    ci.ub      
hp   -0.4264  0.1074  -3.9709  29  0.0004  -0.6460  -0.2068  *** 
wt   -0.4673  0.1444  -3.2372  29  0.0030  -0.7626  -0.1721   ** 
am    0.1725  0.1120   1.5407  29  0.1342  -0.0565   0.4015      

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


    estimate      se     zval    pval    ci.lb    ci.ub      
hp   -0.4264  0.1060  -4.0218  <.0001  -0.6341  -0.2186  *** 
wt   -0.4673  0.1378  -3.3920  0.0007  -0.7374  -0.1973  *** 
am    0.1725  0.1097   1.5724  0.1158  -0.0425   0.3876      

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


Multivariate Meta-Analysis Model (k = 51; method: REML)

Variance Components:

outer factor: study     (nlvls = 9)
inner factor: var1.var2 (nlvls = 6)

            estim    sqrt  k.lvl  fixed      level 
tau^2.1    0.1611  0.4014      9     no  acog.perf 
tau^2.2    0.0604  0.2459      9     no  asom.perf 
tau^2.3    0.0468  0.2163      8     no  conf.perf 
```

```{raw} html
<p class="small rd-r-link">The same example in R: <a href="https://wviechtb.github.io/metafor/reference/matreg.html#examples">the examples of the R help page <code>matreg</code></a>.</p>
```

## Compared with R

```{raw} html
<div class="notice"><p><strong>Partly matches R.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Why the label is not Measured: matched: 59 of 65 recorded R cases; the record lists gaps (see the gap line).</p></div>
<dl class="ev">
<dt>Group</dt><dd>matreg (fit, confint, predict, errors)</dd>
<dt>R reference cases</dt><dd>65</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>59 of the 65 R cases matched, 6 did not; 23 of the 65 are R errors, which Python also raised with the same text in 21; largest relative gap among passing value cases 1.0e-10 (closed-form cases) (re-run on 3 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job)</dd>
<dt>Unmatched, measured gap</dt><dd>level above 100 is not rejected: Python returns NaN standard errors where R stops (1 case). nearpd on a badly conditioned matrix: first coefficient 47206195.3346141 where R gives 47206194.9433061, relative gap 8.3e-9 (2 cases). F is a single value with the degrees of freedom apart, where R returns a vector of three (1 case). A missing argument gives Python&#x27;s own message (1 case). One value case labelled as an error case in the harness (1.2e-10 relative, 1 case).</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">matreg with a formula or a data frame is not covered. </p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#matreg">this group on the Verification page</a>.</p>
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
