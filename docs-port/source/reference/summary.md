```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `summary`

```{raw} html
<p class="rd-title sig-summary">Print and Summary Methods for &#x27;escalc&#x27; Objects</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.summary(object, *args, **kw)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/__init__.py#L311-L319">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/print.escalc.html"><code>print.escalc</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">R: summary(): the summary of a fitted model or matreg fit (prints with the fit statistics).</pre></details><h4 class="py-notes-h">Value: the Python result</h4><p>The print function formats and prints the data, so that the estimates and sampling variances are rounded (to the number of digits specified). The summary function creates an object containing the original data (if append is set) and the components listed below. When the transf argument is specified, elements vi, sei, zi, and pval are not included (since these only apply to the untransformed estimates). Note that the actual variable names depend on the out_names (and var_names) arguments. If the data already contain variables with names as specified by out_names, the values for these variables will be overwritten when replace is set (the default); otherwise only missing values are replaced. Printing the result again rounds the added variables to the number of digits specified. In Python, print_escalc returns None. summary_escalc returns a new Escalc object. The text can also be obtained as a string with format_escalc.</p></div>
```

## Description

```{raw} html
<p>Function to print escalc results (and to obtain inferences for the individual studies/rows in such an object).</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

# S3 method for class 'escalc'
print_escalc(x, digits=None, file=None, **kwargs)
# S3 method for class 'escalc'
summary_escalc(
    object, out_names=('sei', 'zi', 'pval', 'ci.lb', 'ci.ub'), var_names=None,
    H0=0, append=True, replace=True, level=95, olim=None, digits, transf=None,
    **transf_args
)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="" data-r="x"><td><em>not an argument of summary</em></td><td><code>x</code></td><td><code>n/a</code></td><td>An Escalc object obtained with escalc (print_escalc).<br><span class="small">Python: taken by <a href="print_escalc.html"><code>print_escalc</code></a> (<code>x</code>, default <code>required</code>), which this help page also documents.</span></td></tr><tr data-args="object" data-r="object"><td><code>object</code></td><td><code>object</code></td><td><code>required</code></td><td>An Escalc object obtained with escalc (summary_escalc).</td></tr><tr data-args="" data-r="digits"><td><em>not an argument of summary</em></td><td><code>digits</code></td><td><code>n/a</code></td><td>Integer (or dict) to specify the number of decimal places to which the printed results should be rounded. The default is to take the value from the object.<br><span class="small">Python: R default for print: digits=attr(x,&quot;digits&quot;).</span><br><span class="small">Python: taken by <a href="summary_escalc.html"><code>summary_escalc</code></a> (<code>digits</code>, default <code>unset</code>), <a href="print_escalc.html"><code>print_escalc</code></a> (<code>digits</code>, default <code>None</code>), <a href="format_escalc.html"><code>format_escalc</code></a> (<code>digits</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="out.names"><td><em>not an argument of summary</em></td><td><code>out.names</code></td><td><code>n/a</code></td><td>Sequence of five strings to specify the variable names for the standard errors, test statistics, p-values, and lower/upper confidence interval bounds. Invalid names are adjusted with a warning.<br><span class="small">Python: taken by <a href="summary_escalc.html"><code>summary_escalc</code></a> (<code>out_names</code>, default <code>(&#x27;sei&#x27;, &#x27;zi&#x27;, &#x27;pval&#x27;, &#x27;ci.lb&#x27;, &#x27;ci.ub&#x27;)</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="var.names"><td><em>not an argument of summary</em></td><td><code>var.names</code></td><td><code>n/a</code></td><td>Sequence of two strings to specify the variable names for the estimates and the corresponding sampling variances (the default is to take the value from the object if possible).<br><span class="small">Python: taken by <a href="summary_escalc.html"><code>summary_escalc</code></a> (<code>var_names</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="H0"><td><em>not an argument of summary</em></td><td><code>H0</code></td><td><code>n/a</code></td><td>Numeric value to specify the value under the null hypothesis.<br><span class="small">Python: taken by <a href="summary_escalc.html"><code>summary_escalc</code></a> (<code>H0</code>, default <code>0</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="append"><td><em>not an argument of summary</em></td><td><code>append</code></td><td><code>n/a</code></td><td>Whether the data in object should be returned together with the additional variables that are calculated by the summary function.<br><span class="small">Python: taken by <a href="summary_escalc.html"><code>summary_escalc</code></a> (<code>append</code>, default <code>True</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="replace"><td><em>not an argument of summary</em></td><td><code>replace</code></td><td><code>n/a</code></td><td>Whether existing values for sei, zi, ci.lb, and ci.ub in the data should be replaced. Only relevant when the data already contain these variables. If True, all of the existing values will be overwritten. If False, only missing (NaN) values will be replaced.<br><span class="small">Python: taken by <a href="summary_escalc.html"><code>summary_escalc</code></a> (<code>replace</code>, default <code>True</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="level"><td><em>not an argument of summary</em></td><td><code>level</code></td><td><code>n/a</code></td><td>Numeric value between 0 and 100 to specify the confidence interval level (a value between 0.5 and 1 is read as a proportion).<br><span class="small">Python: taken by <a href="summary_escalc.html"><code>summary_escalc</code></a> (<code>level</code>, default <code>95</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="olim"><td><em>not an argument of summary</em></td><td><code>olim</code></td><td><code>n/a</code></td><td>Observation limits (lower, upper). If unspecified, no limits are used.<br><span class="small">Python: taken by <a href="summary_escalc.html"><code>summary_escalc</code></a> (<code>olim</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r="transf"><td><em>not an argument of summary</em></td><td><code>transf</code></td><td><code>n/a</code></td><td>A function to transform the estimates and interval bounds (e.g., transf=numpy.exp; see also the transf_* functions). If unspecified, no transformation is used. Any additional arguments needed for the function can be passed as extra keywords.<br><span class="small">Python: taken by <a href="summary_escalc.html"><code>summary_escalc</code></a> (<code>transf</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="args kw" data-r="..."><td><code>*args</code>, <code>**kw</code></td><td><code>...</code></td><td><code>n/a</code></td><td>print_escalc: further arguments for format_escalc (row_names, right, max, width). summary_escalc: extra keyword arguments passed on to transf.<br><span class="small">Python: also accepted here: <code>file</code> (Object with a write method to print to. Default is standard output.)</span></td></tr><tr data-args="" data-r=""><td><code>row_names</code><br><em>not an argument of summary</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> <br><span class="small">Python: taken by <a href="format_escalc.html"><code>format_escalc</code></a> (<code>row_names</code>, default <code>True</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r=""><td><code>right</code><br><em>not an argument of summary</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> <br><span class="small">Python: taken by <a href="format_escalc.html"><code>format_escalc</code></a> (<code>right</code>, default <code>True</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r=""><td><code>max</code><br><em>not an argument of summary</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> <br><span class="small">Python: taken by <a href="format_escalc.html"><code>format_escalc</code></a> (<code>max</code>, default <code>None</code>), which this help page also documents.</span></td></tr><tr data-args="" data-r=""><td><code>width</code><br><em>not an argument of summary</em></td><td><em>not in R</em></td><td><code>n/a</code></td><td><strong>Python only.</strong> <br><span class="small">Python: taken by <a href="format_escalc.html"><code>format_escalc</code></a> (<code>width</code>, default <code>80</code>), which this help page also documents.</span></td></tr></tbody></table>
```

## Value

```{raw} html
<p>The <code>print.escalc</code> function formats and prints the data frame, so that the estimates and sampling variances are rounded (to the number of digits specified).</p><p>The <code>summary.escalc</code> function creates an object that is a data frame containing the original data (if <code>append=TRUE</code>) and the following components:</p><table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody><tr><td><code>yi</code></td><td><code>yi</code></td><td>Estimates (transformed if transf is specified).</td></tr><tr><td><code>vi</code></td><td><code>vi</code></td><td>Corresponding sampling variances.</td></tr><tr><td><code>sei</code></td><td><code>sei</code></td><td>Corresponding standard errors.</td></tr><tr><td><code>zi</code></td><td><code>zi</code></td><td>Test statistics for testing $H_0{:}\; \theta_i = \text{H0}$ (i.e., (yi-H0)/sei).</td></tr><tr><td><code>pval</code></td><td><code>pval</code></td><td>Corresponding p-values.</td></tr><tr><td><code>ci.lb</code></td><td><code>ci.lb</code></td><td>Lower confidence interval bounds (transformed if transf is specified).</td></tr><tr><td><code>ci.ub</code></td><td><code>ci.ub</code></td><td>Upper confidence interval bounds (transformed if transf is specified).</td></tr></tbody></table><p>When the <code>transf</code> argument is specified, elements <code>vi</code>, <code>sei</code>, <code>zi</code>, and <code>pval</code> are not included (since these only apply to the untransformed estimates).</p><p>Note that the actual variable names above depend on the <code>out.names</code> (and <code>var.names</code>) arguments. If the data frame already contains variables with names as specified by the <code>out.names</code> argument, the values for these variables will be overwritten when <code>replace=TRUE</code> (which is the default). By setting <code>replace=FALSE</code>, only values that are <code>NA</code> will be replaced.</p><p>The <code>print.escalc</code> function again formats and prints the data frame, rounding the added variables to the number of digits specified.</p>
```

## Note

```{raw} html
<p>If some transformation function has been specified for the transf argument, then yi, ci.lb, and ci.ub will be transformed accordingly. However, vi and sei then still reflect the sampling variances and standard errors of the untransformed values.</p><p>The summary function computes level% Wald-type confidence intervals, which may or may not be the most accurate method for computing confidence intervals for the chosen effect size or outcome measure.</p><p>If the estimates are bounded (e.g., correlations are bounded between -1 and +1, proportions are bounded between 0 and 1), one can use the olim argument to enforce those limits (i.e., the estimates and confidence interval bounds cannot exceed those limits then).</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1–48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="escalc.html"><code>escalc</code></a>: compute effect sizes and their sampling variances</li><li><a href="format_escalc.html"><code>format_escalc</code></a>: the text that printing an effect size table produces</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/print.escalc.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

from metafor import load_dataset
import numpy as np
from metafor import escalc, summary_escalc

### calculate log risk ratios and corresponding sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=load_dataset("dat.bcg"))
print(dat)
### apply summary function
print(summary_escalc(dat))
print(summary_escalc(dat, transf=np.exp))
```

```{raw} html
<details class="ex-output"><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (89 lines, click to show)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(dat)</code></p><pre class="out">   trial               author year tpos  tneg cpos  cneg ablat      alloc 
1      1              Aronson 1948    4   119   11   128    44     random 
2      2     Ferguson &amp; Simes 1949    6   300   29   274    55     random 
3      3      Rosenthal et al 1960    3   228   11   209    42     random 
4      4    Hart &amp; Sutherland 1977   62 13536  248 12619    52     random 
5      5 Frimodt-Moller et al 1973   33  5036   47  5761    13  alternate 
6      6      Stein &amp; Aronson 1953  180  1361  372  1079    44  alternate 
7      7     Vandiviere et al 1973    8  2537   10   619    19     random 
8      8           TPT Madras 1980  505 87886  499 87892    13     random 
9      9     Coetzee &amp; Berjak 1968   29  7470   45  7232    27     random 
10    10      Rosenthal et al 1961   17  1699   65  1600    42 systematic 
11    11       Comstock et al 1974  186 50448  141 27197    18 systematic 
12    12   Comstock &amp; Webster 1969    5  2493    3  2338    33 systematic 
13    13       Comstock et al 1976   27 16886   29 17825    33 systematic 
        yi     vi 
1  -0.8893 0.3256 
2  -1.5854 0.1946 
3  -1.3481 0.4154 
4  -1.4416 0.0200 
5  -0.2175 0.0512 
6  -0.7861 0.0069 
7  -1.6209 0.2230 
8   0.0120 0.0040 
9  -0.4694 0.0564 
10 -1.3713 0.0730 
11 -0.3394 0.0124 
12  0.4459 0.5325 
13 -0.0173 0.0714 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(summary_escalc(dat))</code></p><pre class="out">   trial               author year tpos  tneg cpos  cneg ablat      alloc 
1      1              Aronson 1948    4   119   11   128    44     random 
2      2     Ferguson &amp; Simes 1949    6   300   29   274    55     random 
3      3      Rosenthal et al 1960    3   228   11   209    42     random 
4      4    Hart &amp; Sutherland 1977   62 13536  248 12619    52     random 
5      5 Frimodt-Moller et al 1973   33  5036   47  5761    13  alternate 
6      6      Stein &amp; Aronson 1953  180  1361  372  1079    44  alternate 
7      7     Vandiviere et al 1973    8  2537   10   619    19     random 
8      8           TPT Madras 1980  505 87886  499 87892    13     random 
9      9     Coetzee &amp; Berjak 1968   29  7470   45  7232    27     random 
10    10      Rosenthal et al 1961   17  1699   65  1600    42 systematic 
11    11       Comstock et al 1974  186 50448  141 27197    18 systematic 
12    12   Comstock &amp; Webster 1969    5  2493    3  2338    33 systematic 
13    13       Comstock et al 1976   27 16886   29 17825    33 systematic 
        yi     vi    sei       zi   pval   ci.lb   ci.ub 
1  -0.8893 0.3256 0.5706  -1.5586 0.1191 -2.0077  0.2290 
2  -1.5854 0.1946 0.4411  -3.5941 0.0003 -2.4500 -0.7208 
3  -1.3481 0.4154 0.6445  -2.0917 0.0365 -2.6113 -0.0849 
4  -1.4416 0.0200 0.1415 -10.1908 &lt;.0001 -1.7188 -1.1643 
5  -0.2175 0.0512 0.2263  -0.9613 0.3364 -0.6611  0.2260 
6  -0.7861 0.0069 0.0831  -9.4599 &lt;.0001 -0.9490 -0.6232 
7  -1.6209 0.2230 0.4722  -3.4323 0.0006 -2.5465 -0.6953 
8   0.0120 0.0040 0.0629   0.1899 0.8494 -0.1114  0.1353 
9  -0.4694 0.0564 0.2376  -1.9760 0.0482 -0.9350 -0.0038 
10 -1.3713 0.0730 0.2702  -5.0747 &lt;.0001 -1.9010 -0.8417 
11 -0.3394 0.0124 0.1114  -3.0460 0.0023 -0.5577 -0.1210 
12  0.4459 0.5325 0.7297   0.6111 0.5412 -0.9843  1.8762 
13 -0.0173 0.0714 0.2672  -0.0648 0.9483 -0.5410  0.5064 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(summary_escalc(dat, transf=np.exp))</code></p><pre class="out">   trial               author year tpos  tneg cpos  cneg ablat      alloc     yi 
1      1              Aronson 1948    4   119   11   128    44     random 0.4109 
2      2     Ferguson &amp; Simes 1949    6   300   29   274    55     random 0.2049 
3      3      Rosenthal et al 1960    3   228   11   209    42     random 0.2597 
4      4    Hart &amp; Sutherland 1977   62 13536  248 12619    52     random 0.2366 
5      5 Frimodt-Moller et al 1973   33  5036   47  5761    13  alternate 0.8045 
6      6      Stein &amp; Aronson 1953  180  1361  372  1079    44  alternate 0.4556 
7      7     Vandiviere et al 1973    8  2537   10   619    19     random 0.1977 
8      8           TPT Madras 1980  505 87886  499 87892    13     random 1.0120 
9      9     Coetzee &amp; Berjak 1968   29  7470   45  7232    27     random 0.6254 
10    10      Rosenthal et al 1961   17  1699   65  1600    42 systematic 0.2538 
11    11       Comstock et al 1974  186 50448  141 27197    18 systematic 0.7122 
12    12   Comstock &amp; Webster 1969    5  2493    3  2338    33 systematic 1.5619 
13    13       Comstock et al 1976   27 16886   29 17825    33 systematic 0.9828 
    ci.lb  ci.ub 
1  0.1343 1.2574 
2  0.0863 0.4864 
3  0.0734 0.9186 
4  0.1793 0.3121 
5  0.5163 1.2536 
6  0.3871 0.5362 
7  0.0784 0.4989 
8  0.8946 1.1449 
9  0.3926 0.9962 
10 0.1494 0.4310 
11 0.5725 0.8860 
12 0.3737 6.5284 
13 0.5821 1.6593 </pre></details>
```

## Compared with R

```{raw} html
<div class="status-ok"><p><strong>Measured, 1 case set aside.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found. Measured; 1 failing case set aside under the owner&#x27;s set-aside rules of 12 December 2026 (1 as R fault, not copied); each case is listed on this page with its rule in plain words, its evidence and a note. Every other recorded case of every group of this name matched, and no other unmatched case is recorded for it.</p></div>
<dl class="ev">
<dt>Group</dt><dd>summary (printed text and the numbers of the summary object, all classes)</dd>
<dt>R reference cases</dt><dd>96</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>95 of the 96 R cases matched, 1 did not; 2 of the 96 are R errors, which Python also raised with the same text in 2; of the 1 that did not match, 0 were classed as R numerical noise and 1 as differences of the package (first run on 5 December 2026 on the package as it stood at about 10:51 that morning (after the fixes made earlier that morning, not blind to them); rerun on 6 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind to the fixes), with R 4.6.0 and <code>metafor</code> 5.3.4; post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-predict-confint-allclasses-r14); post-fix rerun of 15 December 2026 on the committed source of the package (local commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/pc); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/pc); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 4465222c, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun/pc))</dd>
<dt>Unmatched, measured gap</dt><dd>1 case(s) did not match. 1 case(s) (g_cmel/summary): rma_glmm optimum differs by more than the kind B tolerance: since the rerun of 15 December 2026 only the CM.EL fit (se by 2.6e-5, vcov by 1.1e-5); in the run of 10 December 2026 also UM.FS (ci.lb by 1.2e-7) and IRR (beta by 1e-6, logLik by 4.7e-5)</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">All six model classes (rma_uni, rma_ls, rma_mh, rma_peto, rma_glmm, rma_mv) and edge inputs (missing values, k = 1 and 2, ties, zero variances); each case is counted for the generic its call exercises, and a case matches only if all its numbers and, where printed text is compared, its text agree, or R and Python both stop with the same message. R has no working confint or anova for rma_glmm and no anova for rma_mh or rma_peto; Python stops with the same text there, and those cases count as matched. Names are compared only where the Python result carries names. Not compared: printed text of logLik, AIC, BIC, coef and vcov (R returns classed objects). Not covered: selection models, robust, permutest, profile, blup; rma_glmm CM.AL and conditional IRR models; confint on rma_mv with UN structure over all components; predict(na_action) and confint(control) on rma_mv. A case is classed as R numerical noise when R&#x27;s own value or text moves under a change of 1e-12 in one input by more than the tolerance; such a case still counts as not matched. A second check re-counted every figure and re-ran failing cases by hand. It notes that 27 of the 150 error cases that match are errors at the fit step, before the function itself is reached, and that 9 matches lie above half of the tolerance. The comparison script had three faults of its own, repaired after the first run (1646 of 1781 matched at first); the first run is kept. Post-fix rerun, 6 December 2026: the first comparison gave 1646 of 1781 (1690 after the repair of the comparison script); <code>metafor</code> for Python was then fixed and only the Python side was rerun against the same stored R results and the same tolerances. The comparison is not blind to those results: the fixes were made knowing which cases failed. The rerun gave 1728 of 1781, and no case changed from matched to unmatched. Of the 38 cases that changed to matched, 26 are one change of the wording of an error message and only 12 are changes in numbers or printed output; some matches are on R&#x27;s own incidental error messages. On 15 December 2026 the Python side alone was run again on the committed source of local commit d85341f4 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 25 cases changed to matched and none to not matched; the comparison as a whole now matches 1753 of its 1781 compared cases (1728 of 1781 before; skipped cases and rows not run are not counted). On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 23 cases changed to matched and none to not matched; the comparison as a whole now matches 1776 of its 1781 compared cases (1753 of 1781 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 4465222c (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 0 cases changed to matched and none to not matched; the comparison as a whole now matches 1776 of its 1781 compared cases (1776 of 1781 before; skipped cases and rows not run are not counted). </p>
<dl class="ev">
<dt>Group</dt><dd>summary.matreg called as summary()</dd>
<dt>R reference cases</dt><dd>3</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>3 of the 3 R cases matched, 0 did not; 0 of the 3 are R errors, which Python also raised with the same text in 0 (run on 5 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; rerun of the Python side only on 8 December 2026 after the comparison script was repaired with the results already seen, not blind; post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-wp5-r14); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/wp5); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 4465222c, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun/wp5))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Typed inputs (no data set); each case is counted for the R function its call ends in. Post-fix rerun with two repairs of the comparison script, 6 December 2026, not blind: the first comparison gave 516 of 549 and the 5 December record 530 of 549; after the fixes, a rerun of the Python side against the same stored R results and tolerances, with the comparison script unchanged, gave 536 of 549; after two repairs of the script&#x27;s adapter (a named vector is read without a dictionary method; a matrix is written the way R&#x27;s serialiser wrote R&#x27;s) it gave 547 of 549. So 547 is a repaired, not a blind count and 536 is the count with the script unchanged. The four as.data.frame(confint) cases no longer compare column names; a side check found them equal (estimate, ci.lb, ci.ub). The values of the ten repaired cases had been seen to agree in that earlier rerun. The two se cases of a location-scale fit on the flat boundary are unresolved (an ill-conditioned fit; R&#x27;s own result is unstable) and are not set aside. On 8 December 2026 a rerun on the current source gave 540 of 549, because the script stopped while reading the result of cooks_distance_mv. The script was then repaired after the results were seen (not blind), and 7 cases of cooks_distance_mv are read again: 547 of 549, with the same stored R results and tolerances. Script repair of 8 December 2026, made after the results were seen (not blind): the adapter no longer stops on a result vector that gained a to_dict method; the package did not stop. On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 2 cases changed to matched (se/rma/ls, se/rma/ls-type-alpha) and none to not matched; the comparison as a whole now matches 549 of its 549 compared cases (547 of 549 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 4465222c (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 0 cases changed to matched and none to not matched; the comparison as a whole now matches 549 of its 549 compared cases (549 of 549 before; skipped cases and rows not run are not counted). The field by_function[&#x27;summary.rma&#x27;].export is carried from the superseded record (record-e2-wp5.json): the suite&#x27;s make_record.py writes &#x27;summary&#x27;, the record read before this rerun names the export summary_rma (harness copy of 16 December 2026 in which these cases call summary_rma); counts and outcomes are the rerun&#x27;s. </p>
<dl class="ev">
<dt>Group</dt><dd>summary.escalc called as summary()</dd>
<dt>R reference cases</dt><dd>4</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>4 of the 4 R cases matched, 0 did not; 0 of the 4 are R errors, which Python also raised with the same text in 0 (run on 5 December 2026, with R 4.6.0 and <code>metafor</code> 5.3.4 run in the same job; rerun of the Python side only on 8 December 2026 after the comparison script was repaired with the results already seen, not blind; post-fix rerun of 10 December 2026 on the package after further fixes, Python side only, against the same stored R results and the same tolerances (not blind; comparison folder py-wp5-r14); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 72925641, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/wp5); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 4465222c, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun/wp5))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Typed inputs (no data set); each case is counted for the R function its call ends in. Post-fix rerun with two repairs of the comparison script, 6 December 2026, not blind: the first comparison gave 516 of 549 and the 5 December record 530 of 549; after the fixes, a rerun of the Python side against the same stored R results and tolerances, with the comparison script unchanged, gave 536 of 549; after two repairs of the script&#x27;s adapter (a named vector is read without a dictionary method; a matrix is written the way R&#x27;s serialiser wrote R&#x27;s) it gave 547 of 549. So 547 is a repaired, not a blind count and 536 is the count with the script unchanged. The four as.data.frame(confint) cases no longer compare column names; a side check found them equal (estimate, ci.lb, ci.ub). The values of the ten repaired cases had been seen to agree in that earlier rerun. The two se cases of a location-scale fit on the flat boundary are unresolved (an ill-conditioned fit; R&#x27;s own result is unstable) and are not set aside. On 8 December 2026 a rerun on the current source gave 540 of 549, because the script stopped while reading the result of cooks_distance_mv. The script was then repaired after the results were seen (not blind), and 7 cases of cooks_distance_mv are read again: 547 of 549, with the same stored R results and tolerances. Script repair of 8 December 2026, made after the results were seen (not blind): the adapter no longer stops on a result vector that gained a to_dict method; the package did not stop. On 17 December 2026 the Python side alone was run again on the committed source of local commit 72925641 (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 2 cases changed to matched (se/rma/ls, se/rma/ls-type-alpha) and none to not matched; the comparison as a whole now matches 549 of its 549 compared cases (547 of 549 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 4465222c (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 0 cases changed to matched and none to not matched; the comparison as a whole now matches 549 of its 549 compared cases (549 of 549 before; skipped cases and rows not run are not counted). The field by_function[&#x27;summary.rma&#x27;].export is carried from the superseded record (record-e2-wp5.json): the suite&#x27;s make_record.py writes &#x27;summary&#x27;, the record read before this rerun names the export summary_rma (harness copy of 16 December 2026 in which these cases call summary_rma); counts and outcomes are the rerun&#x27;s. </p>
<div class="noise-note" id="noise-note"><p><strong>Measured; 1 failing case set aside under the owner&#x27;s set-aside rules of 12 December 2026 (1 as R fault, not copied); each case is listed on this page with its rule in plain words, its evidence and a note.</strong> The cases, each with its rule:</p><ul class="setaside-cases"><li class="setaside-case" data-rule="R2" data-case="g_cmel/summary"><code>g_cmel/summary</code> (group "summary (printed text and the numbers of the summary object, all classes)"): <strong>R fault, not copied</strong> (rule R2 of 12 December 2026): R itself errors or misbehaves here (shown with R&#x27;s own error or output and why it is a fault of R), and this package keeps working behaviour instead of copying the fault. Evidence: p100:cmel-pcT:g_cmel/summary; live R 5.3-4 run by the comparison&#x27;s own runner under the default and four non-default Hessian settings (records/setaside-evidence-p100/cmel/pcT/, made by make_pcT_R.py) and the package values at local commit 4465222c (implementation-pcT.json). Note: Data pcT, OR, CM.EL, ML, at source local commit 4465222c: 7 values and 1 printed lines differ from R&#x27;s default. se[1]: R default 0.20958698, this package 0.20958089, R&#x27;s other settings 0.20958086 to 0.20958089 (matches r = 4, r = 8, pracma, calculus); zval[1]: R default 1.6159999, this package 1.6160469, R&#x27;s other settings 1.6160468 to 1.616047 (matches r = 4, r = 8, pracma, calculus); pval[1]: R default 0.10609433, this package 0.10608418, R&#x27;s other settings 0.10608414 to 0.10608419 (matches r = 4, r = 8, pracma, calculus); ci.lb[1]: R default -0.072090391, this package -0.072078453, R&#x27;s other settings -0.072078461 to -0.072078411 (matches r = 4, r = 8, pracma, calculus); ci.ub[1]: R default 0.74947546, this package 0.74946352, R&#x27;s other settings 0.74946348 to 0.74946353 (matches r = 4, r = 8, pracma, calculus); QE.Wld[1]: R default 10.789798, this package 10.790133, R&#x27;s other settings 10.790132 to 10.790132 (matches r = 4, r = 8, pracma, calculus); QEp.Wld[1]: R default 0.14805437, this package 0.14803889, R&#x27;s other settings 0.14803895 to 0.14803895 (matches r = 4, r = 8, pracma, calculus); printed line 13: R default &#x27;Wld(df = 7) = 10.7898, p-val = 0.1481&#x27;, this package &#x27;Wld(df = 7) = 10.7901, p-val = 0.1480&#x27; (the same line as R with r = 4, r = 8, pracma, calculus). R2 (R fault, not copied) as read by the owner ruling of 16 December 2026 for the CM.EL model: R&#x27;s default numerical Hessian (numDeriv, r = 16) is noise limited on this likelihood and R&#x27;s own other settings (hessianCtrl r = 4 and r = 8, hesspack = &quot;pracma&quot; and &quot;calculus&quot;) contradict it; this package takes an accurate Hessian and does not copy R&#x27;s default.</li></ul><p class="small">The group result above is unchanged: its counts still treat these cases as not matched, the record is not edited, and the group keeps its own label. This name reads Measured because every one of its failing cases, in every group that covers it, is set aside under one of the rules named above, and no other case of those groups failed.</p></div>
<div class="notice" id="mac-only-note"><p><strong>Measured on macOS arm64 only.</strong> The comparisons behind this label (pc_summary_fresh) were run on macOS arm64, where rma_uni computes every fit (the heterogeneity estimators, moderators and rma.ls) and the methods that refit one (selmodel, profile, confint, influence, leave1out, permutest, vif, update) in the call order of R&#x27;s LINPACK and BLAS (the default on this platform since 17 December 2026; a fit runs about 2 to 5 times slower); rma_mv computes in the call order of R&#x27;s LAPACK and BLAS (its fits, and the methods that refit them, run about 4 to 6 times slower); rma_glmm uses lme4&#x27;s own arithmetic; the least-squares step of glm.fit() for the identity and log links, which rma_glmm uses, computes in the BLAS call order of R itself (the default on this platform since 17 December 2026). With the Mac defaults switched off the same comparisons were run again and at least one case of these groups no longer matches R; the three switches METAFOR_MV_RLINALG=0, METAFOR_GLM_VECLIB=0 and METAFOR_GLMM_EXACT=0 were set together in that rerun (20 December 2026, the comparisons behind the names that became Measured that day), so it does not show which of the switches a given case depends on; rows taken from a separate harness copy (the clubSandwich, vi0, gosh cluster, profile cl, predict vcov and rma_mv dfoptim optimiser rows) were not run with the defaults off and are left out of it. On other systems the earlier path is used, and the comparisons with R behind this label were not run there; METAFOR_GLMM_EXACT=0, METAFOR_GLM_VECLIB=0, METAFOR_MV_RLINALG=0 in the environment opts out on macOS arm64, and =1 opts in elsewhere (the same call order through SciPy&#x27;s BLAS, not R&#x27;s bits).</p></div>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#pc_summary_fresh">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.summary(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/print.rma.html"><code>print.rma</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/print.rma.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/SummaryRma-class.html"><code>SummaryRma-class</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/print.escalc.html"><code>print.escalc</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/print.escalc.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>summary.escalc</code>, <code>summary.matreg</code>, <code>summary.rma</code>.</p>
<p>R help page: <a href="topics/print.escalc.html"><code>print.escalc</code></a> (translated for Python on this page). Also documented on: <a href="topics/print.matreg.html"><code>print.matreg</code></a>, <a href="topics/print.rma.html"><code>print.rma</code></a>.</p>
<p>pkgdown section: <a href="index.html#print-methods">Print Methods</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
