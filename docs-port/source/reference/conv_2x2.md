```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Function</p>
```

# `conv_2x2`

```{raw} html
<p class="rd-title sig-summary">Reconstruct Cell Frequencies of 2×2 Tables</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">metafor.conv_2x2(</span><span class="sig-l">    ori=None, ri=None, x2i=None, ni=None, n1i=None, n2i=None, sens=None,</span><span class="sig-l">    spec=None, ppv=None, npv=None, correct=True, drop01=True, data=None,</span><span class="sig-l">    include=None, var_names=(&#x27;ai&#x27;, &#x27;bi&#x27;, &#x27;ci&#x27;, &#x27;di&#x27;), append=True,</span><span class="sig-l">    replace=&quot;ifna&quot;, **ddd</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/conv.py#L715-L1007">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small r-line">R version of this function: <a href="https://wviechtb.github.io/metafor/reference/conv.2x2.html"><code>conv.2x2</code></a> on the R <code>metafor</code> site.</p>
```

```{raw} html
<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> <span class="small">(added by this site; not part of R's help page)</span></p><details class="pydoc"><summary>Python docstring</summary><pre class="docstring">Reconstruct cell frequencies of 2x2 tables from summary statistics.

Reconstructs the cell counts ``ai``, ``bi``, ``ci``, ``di`` of 2x2 tables
from other statistics (R: ``conv.2x2()``). The table layout is::

                   variable 2, outcome +   variable 2, outcome -   total
    variable 1, +          ai                      bi               n1i
    variable 1, -          ci                      di
    total                  n2i                                      ni

Note that ``n2i`` here is the total number with the outcome of interest
on variable 2 (``ai + ci``). This differs from ``escalc``, where ``n2i``
is the size of the second group.

The table can be reconstructed from the total sample size ``ni``, both
marginal counts ``n1i`` and ``n2i``, and one of: the odds ratio
(``ori``; Bonett, 2007), the phi coefficient (``ri``) or a (signed)
chi-square statistic (``x2i``). For diagnostic studies, ``ni`` plus
(at least three of) sensitivity, specificity, positive and negative
predictive value are enough; the counts are then found by optimization
so that the reconstructed measures match the reported ones as closely as
possible.

Parameters
----------
ori : array_like or str, optional
    Odds ratios of the tables.
ri : array_like or str, optional
    Phi coefficients of the tables.
x2i : array_like or str, optional
    Chi-square statistics of Pearson&#x27;s test of independence. The sign
    gives the sign of the phi coefficient, which the statistic itself
    does not carry. If only a p-value is known, convert it first with
    a chi-square quantile function (1 df).
ni : array_like or str, optional
    Total sample sizes.
n1i : array_like or str, optional
    Marginal counts with the outcome of interest on the first variable.
n2i : array_like or str, optional
    Marginal counts with the outcome of interest on the second variable.
sens : array_like or str, optional
    Sensitivities (``ai / (ai + ci)``).
spec : array_like or str, optional
    Specificities (``di / (bi + di)``).
ppv : array_like or str, optional
    Positive predictive values (``ai / (ai + bi)``).
npv : array_like or str, optional
    Negative predictive values (``di / (ci + di)``).
correct : bool or array_like, default True
    Whether the chi-square statistics were computed with Yates&#x27;s
    continuity correction. May be a vector.
drop01 : bool, default True
    If True, studies where ``sens``, ``spec``, ``ppv`` or ``npv`` equals 0
    or 1 are dropped (their cell frequencies are set to missing), because
    reconstruction often fails then.
data : data frame, dict or None, optional
    Data containing the variables named in the other arguments.
include : array_like or str, optional
    Logical or 1-based numeric vector selecting the studies for which
    the cell frequencies are reconstructed.
var_names : sequence of str, default (&quot;ai&quot;, &quot;bi&quot;, &quot;ci&quot;, &quot;di&quot;)
    Four names for the reconstructed cell frequencies.
append : bool, default True
    If True and ``data`` is given, return ``data`` together with the
    reconstructed values; if False, return only the four new variables.
replace : {&quot;ifna&quot;, &quot;all&quot;, &quot;complete&quot;} or bool, default &quot;ifna&quot;
    How existing values in ``var_names`` are handled (only relevant when
    ``data`` is given and the variables already exist). ``&quot;ifna&quot;`` (or
    False) fills only missing values. ``&quot;all&quot;`` (or True) replaces all
    values for which a reconstruction is possible, but never overwrites a
    non-missing value with a missing one. ``&quot;complete&quot;`` replaces
    everything, including with missing values.
**ddd
    Only ``method`` is recognized, for the diagnostic case: ``&quot;optim&quot;``
    (default), ``&quot;simple&quot;`` or ``&quot;search&quot;``.

Returns
-------
data frame
    If ``data`` is None or ``append=False``: a data frame with the four
    reconstructed cell frequencies (``var_names``). Otherwise ``data``
    with these variables added or filled in, following ``replace``.

Notes
-----
The calculations are exact only for unrounded inputs. Rounded odds
ratios, phi coefficients and chi-square statistics can therefore give
slightly different counts than the true ones. If a marginal count is a
guess that is incompatible with the statistic, one or more counts come
out negative; a warning is issued and the cells of that study are set to
missing. Treat reconstructed tables with care.

See Also
--------
escalc : Compute effect sizes from 2x2 table data.
conv_delta : Transform estimates and variances with the delta method.

References
----------
Bonett, D. G. (2007). Transforming odds ratios into correlations for
meta-analytic research. *American Psychologist*, 62(3), 254-255.

Di Pietrantonj, C. (2006). Four-fold table cell frequencies imputation
in meta analysis. *Statistics in Medicine*, 25(13), 2299-2322.

Veroniki, A. A., Pavlides, M., Patsopoulos, N. A., &amp; Salanti, G. (2013).
Reconstructing 2 x 2 contingency tables from odds ratios using the Di
Pietrantonj method. *Research Synthesis Methods*, 4(1), 78-94.

Examples
--------
&gt;&gt;&gt; import numpy as np
&gt;&gt;&gt; import metafor as mf
&gt;&gt;&gt; out = mf.conv_2x2(ori=[2.5, 3.0], ni=[100, 200], n1i=[40, 80],
...                   n2i=[30, 50])
&gt;&gt;&gt; {k: np.round(v, 1).tolist() for k, v in out.to_dict().items()}
{&#x27;ai&#x27;: [17.0, 30.0], &#x27;bi&#x27;: [23.0, 50.0], &#x27;ci&#x27;: [13.0, 20.0], &#x27;di&#x27;: [47.0, 100.0]}

From a phi coefficient:

&gt;&gt;&gt; out = mf.conv_2x2(ri=[0.3], ni=[100], n1i=[40], n2i=[30])
&gt;&gt;&gt; [round(float(out[k][0])) for k in (&quot;ai&quot;, &quot;bi&quot;, &quot;ci&quot;, &quot;di&quot;)]
[19, 21, 11, 49]

A diagnostic study (counts are found by optimization):

&gt;&gt;&gt; out = mf.conv_2x2(sens=[0.8], spec=[0.9], ppv=[0.85], npv=[0.86],
...                   ni=[200])
&gt;&gt;&gt; [round(float(out[k][0])) for k in (&quot;ai&quot;, &quot;bi&quot;, &quot;ci&quot;, &quot;di&quot;)]
[67, 12, 17, 104]</pre></details><h4 class="py-notes-h">Value: the Python result</h4><p>If the data argument was not specified or append=False, a data frame with four variables called var_names with the reconstructed cell frequencies.</p><p>If data was specified and append=True, then the original data frame is returned. If var_names[j] (for j in {1, ..., 4}) is a variable in data and replace=&quot;ifna&quot; (or replace=False), then only missing values in this variable are replaced with the estimated frequencies (where possible) and otherwise a new variable called var_names[j] is added to the data frame.</p><p>If replace=&quot;all&quot; (or replace=True), then all values in var_names[j] where a reconstructed cell frequency can be computed are replaced, even for cases where the value in var_names[j] is not missing. However, non-missing values are never replaced with missing values. To also allow this (i.e., to completely replace all values), use replace=&quot;complete&quot;.</p><h4 class="py-notes-h">Examples</h4><p>The examples of the R help page, translated line by line.</p></div>
```

## Description

```{raw} html
<p>Function to reconstruct the cell frequencies of 2×2 tables based on other summary statistics.</p>
```

## Usage

```{code-block} python
:class: rd-verbatim

conv_2x2(
    ori=None, ri=None, x2i=None, ni=None, n1i=None, n2i=None, sens=None,
    spec=None, ppv=None, npv=None, correct=True, drop01=True, data=None,
    include=None, var_names=('ai', 'bi', 'ci', 'di'), append=True,
    replace="ifna", **ddd
)
```

## Arguments

```{raw} html
<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody><tr data-args="ori" data-r="ori"><td><code>ori</code></td><td><code>ori</code></td><td><code>None</code></td><td>optional vector with the odds ratios corresponding to the tables (array_like, or a column name (str) when data is given).</td></tr><tr data-args="ri" data-r="ri"><td><code>ri</code></td><td><code>ri</code></td><td><code>None</code></td><td>optional vector with the phi coefficients corresponding to the tables.</td></tr><tr data-args="x2i" data-r="x2i"><td><code>x2i</code></td><td><code>x2i</code></td><td><code>None</code></td><td>optional vector with the (signed) chi-square statistics corresponding to the tables.</td></tr><tr data-args="ni" data-r="ni"><td><code>ni</code></td><td><code>ni</code></td><td><code>None</code></td><td>vector with the total sample sizes.</td></tr><tr data-args="n1i" data-r="n1i"><td><code>n1i</code></td><td><code>n1i</code></td><td><code>None</code></td><td>vector with the marginal counts for the outcome of interest on the first variable.</td></tr><tr data-args="n2i" data-r="n2i"><td><code>n2i</code></td><td><code>n2i</code></td><td><code>None</code></td><td>vector with the marginal counts for the outcome of interest on the second variable.</td></tr><tr data-args="sens" data-r="sens"><td><code>sens</code></td><td><code>sens</code></td><td><code>None</code></td><td>optional vector with the sensitivities corresponding to the tables.</td></tr><tr data-args="spec" data-r="spec"><td><code>spec</code></td><td><code>spec</code></td><td><code>None</code></td><td>optional vector with the specificities corresponding to the tables.</td></tr><tr data-args="ppv" data-r="ppv"><td><code>ppv</code></td><td><code>ppv</code></td><td><code>None</code></td><td>optional vector with the positive predictive values corresponding to the tables.</td></tr><tr data-args="npv" data-r="npv"><td><code>npv</code></td><td><code>npv</code></td><td><code>None</code></td><td>optional vector with the negative predictive values corresponding to the tables.</td></tr><tr data-args="correct" data-r="correct"><td><code>correct</code></td><td><code>correct</code></td><td><code>True</code></td><td>optional logical (or vector thereof) to specify whether chi-square statistics were computed using Yates&#x27;s correction for continuity (the default is True).</td></tr><tr data-args="drop01" data-r="drop01"><td><code>drop01</code></td><td><code>drop01</code></td><td><code>True</code></td><td>logical to specify whether studies where sens, spec, ppv, and/or npv is equal to 0 or 1 should be dropped (the default is True).</td></tr><tr data-args="data" data-r="data"><td><code>data</code></td><td><code>data</code></td><td><code>None</code></td><td>optional data frame containing the variables given to the arguments above (a pandas DataFrame, an RFrame or a dict of columns).</td></tr><tr data-args="include" data-r="include"><td><code>include</code></td><td><code>include</code></td><td><code>None</code></td><td>optional (logical or numeric) vector to specify the subset of studies for which the cell frequencies should be reconstructed (numeric positions are 1-based, as in R).</td></tr><tr data-args="var_names" data-r="var.names"><td><code>var_names</code></td><td><code>var.names</code></td><td><code>(&#x27;ai&#x27;, &#x27;bi&#x27;, &#x27;ci&#x27;, &#x27;di&#x27;)</code></td><td>character vector with four elements to specify the names of the variables for the reconstructed cell frequencies.</td></tr><tr data-args="append" data-r="append"><td><code>append</code></td><td><code>append</code></td><td><code>True</code></td><td>logical to specify whether the data frame provided via the data argument should be returned together with the reconstructed values (the default is True).</td></tr><tr data-args="replace" data-r="replace"><td><code>replace</code></td><td><code>replace</code></td><td><code>&quot;ifna&quot;</code></td><td>character string or logical to specify how values in var_names should be replaced (only relevant when using the data argument and if variables in var_names already exist in the data frame). See the Value section for more details.</td></tr><tr data-args="ddd" data-r="..."><td><code>**ddd</code></td><td><code>...</code></td><td><code>n/a</code></td><td>other arguments. Only method is recognized, for the diagnostic case: &quot;optim&quot; (the default), &quot;simple&quot; or &quot;search&quot;.</td></tr></tbody></table>
```

## Details

```{raw} html
<p>For meta-analyses based on 2×2 table data, the problem often arises that some studies do not directly report the cell frequencies. The present function allows the reconstruction of such tables based on other summary statistics.</p><p>In particular, assume that the data of interest for a particular study are of the form:</p><p>|                      | variable 2, outcome + | variable 2, outcome - | total |<br>
|----------------------|-----------------------|-----------------------|-------|<br>
| variable 1, outcome + | ai | bi | n1i |<br>
| variable 1, outcome - | ci | di |     |<br>
| total                | n2i |    | ni  |</p><p>where ai, bi, ci, and di denote the cell frequencies (i.e., the number of individuals falling into a particular category), n1i (i.e., ai+bi) and n2i (i.e., ai+ci) are the marginal totals for the outcome of interest on the first and second variable, respectively, and ni is the total sample size (i.e., ai+bi+ci+di) of the study.</p><p>For example, if variable 1 denotes two different groups (e.g., treated versus control) and variable 2 indicates whether a particular outcome of interest has occurred or not (e.g., death, complications, failure to improve under the treatment), then n1i denotes the number of individuals in the treatment group, but n2i is not the number of individuals in the control group, but the total number of individuals who experienced the outcome of interest on variable 2. Note that the meaning of n2i is therefore different here compared to the escalc function (where n2i denotes ci+di).</p><p>If a study does not report the cell frequencies, but it reports the total sample size (which can be specified via the ni argument), the two marginal counts (which can be specified via the n1i and n2i arguments), and some other statistic corresponding to the table, then it may be possible to reconstruct the cell frequencies. The present function currently allows this for three different cases:</p><p>1. If the odds ratio $OR = \frac{a_i d_i}{b_i c_i}$ is known, then the cell frequencies can be reconstructed (Bonett, 2007). Odds ratios can be specified via the ori argument.<br>
2. If the phi coefficient $\phi = \frac{a_i d_i - b_i c_i}{\sqrt{n_{1i}(n_i-n_{1i})n_{2i}(n_i-n_{2i})}}$ is known, then the cell frequencies can again be reconstructed (own derivation). Phi coefficients can be specified via the ri argument.<br>
3. If the chi-square statistic from Pearson&#x27;s chi-square test of independence is known (which can be specified via the x2i argument), then it can be used to recalculate the phi coefficient and hence again the cell frequencies can be reconstructed. However, the chi-square statistic does not carry information about the sign of the phi coefficient. Therefore, values specified via the x2i argument can be positive or negative, which allows the specification of the correct sign. Also, when using a chi-square statistic as input, it is assumed that it was computed using Yates&#x27;s correction for continuity (unless correct=False). If the chi-square statistic is not known, but its p-value, one can first back-calculate the chi-square statistic using scipy.stats.chi2.isf(&lt;p-value&gt;, df=1).</p><p>Typically, the odds ratio, phi coefficient, or chi-square statistic (or its p-value) that can be extracted from a study will be rounded to a certain degree. The calculations underlying the function are exact only for unrounded values. Rounding can therefore introduce some discrepancies between the actual cell frequencies and the reconstructed ones.</p><p>If a marginal total is unknown, then external information needs to be used to &#x27;guestimate&#x27; the number of individuals that experienced the outcome of interest on this variable. Depending on the accuracy of such an estimate, the reconstructed cell frequencies will be more or less accurate and need to be treated with due caution.</p><p>The true marginal counts also put constraints on the possible values for the odds ratio, phi coefficient, and chi-square statistic. If a marginal count is replaced by a guestimate which is not compatible with the given statistic, one or more reconstructed cell frequencies may be negative. The function issues a warning if this happens and sets the cell frequencies to missing for such a study.</p><p>If only one of the two marginal counts is unknown but a 95% CI for the odds ratio is also available, then the R package estimraw can also be used to reconstruct the corresponding cell frequencies (Di Pietrantonj, 2006; but see Veroniki et al., 2013, for some cautions).</p><h3 class="rd-sub">Diagnostic Studies</h3><p>The present function can also be used to reconstruct 2×2 table data for diagnostic studies. Here, the table is assumed to be of the form:</p><p>|       | case | control |<br>
|-------|------|---------|<br>
| test+ | ai | bi |<br>
| test- | ci | di |</p><p>where ai denotes the number of true positives, bi the number of false positives, ci the number of false negatives, and di the number of true negatives.</p><p>If the total sample size (ni = ai + bi + ci + di) and the marginal totals are known (i.e, the number of positive tests, n1i, and the number of cases, n2i), then the diagnostic odds ratio (i.e., ori = ai * di / (bi * ci)) would be sufficient to reconstruct the table and the present function can be used as described above.</p><p>On the other hand, if the total sample size of the study (i.e., ni = ai + bi + ci + di), the sensitivity (i.e., sens = ai / (ai + ci)), specificity (i.e., spec = di / (bi + di)), positive predictive value (i.e., ppv = ai / (ai + bi)), and negative predictive value (i.e., npv = di / (ci + di)) are known, then this is also sufficient information to recreate the table. Actually, only three of the four diagnostic accuracy measures are needed to reconstruct the table.</p><p>In practice, when such accuracy measures are reported, the values are typically rounded to some extent. This introduces inaccuracies into the reconstruction. The present function uses optimization methods to reconstruct the table counts so that the discrepancy between the reported measures and the reconstructed ones are minimized. This is not guaranteed to reconstruct the actual table exactly, but should usually yield a close match, especially if all four measures are available. In some rare cases, the reconstruction may also fail even if all four measures are reported. This often happens if at least one of the reported accuracy measures is equal to 0 or 1. By default (i.e., when drop01=True), such studies are automatically dropped (i.e., the reconstructed cell frequencies are set to missing).</p>
```

## Value

```{raw} html
<p>If the <code>data</code> argument was not specified or <code>append=FALSE</code>, a data frame with four variables called <code>var.names</code> with the reconstructed cell frequencies.</p><p>If <code>data</code> was specified and <code>append=TRUE</code>, then the original data frame is returned. If <code>var.names[j]</code> (for $\text{j} \in \\\\{1, \ldots, 4\\\\}$) is a variable in <code>data</code> and <code>replace=&quot;ifna&quot;</code> (or <code>replace=FALSE</code>), then only missing values in this variable are replaced with the estimated frequencies (where possible) and otherwise a new variable called <code>var.names[j]</code> is added to the data frame.</p><p>If <code>replace=&quot;all&quot;</code> (or <code>replace=TRUE</code>), then all values in <code>var.names[j]</code> where a reconstructed cell frequency can be computed are replaced, even for cases where the value in <code>var.names[j]</code> is not missing. However, non-missing values are never replaced with missing values. To also allow this (i.e., to completely replace all values), use <code>replace=&quot;complete&quot;</code>.</p>
```

## Author

```{raw} html
<p>Wolfgang Viechtbauer (wvb@metafor-project.org, <a href="https://www.metafor-project.org">https://www.metafor-project.org</a>).</p><p class="small py-credit">metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer.</p>
```

## References

```{raw} html
<ul class="refs"><li>Bonett, D. G. (2007). Transforming odds ratios into correlations for meta-analytic research. American Psychologist, 62(3), 254–255. <a href="https://doi.org/10.1037/0003-066x.62.3.254">https://doi.org/10.1037/0003-066x.62.3.254</a></li><li>Di Pietrantonj, C. (2006). Four-fold table cell frequencies imputation in meta analysis. Statistics in Medicine, 25(13), 2299–2322. <a href="https://doi.org/10.1002/sim.2287">https://doi.org/10.1002/sim.2287</a></li><li>Veroniki, A. A., Pavlides, M., Patsopoulos, N. A., &amp; Salanti, G. (2013). Reconstructing 2 x 2 contingency tables from odds ratios using the Di Pietrantonj method: Difficulties, constraints and impact in meta-analysis results. Research Synthesis Methods, 4(1), 78–94. <a href="https://doi.org/10.1002/jrsm.1061">https://doi.org/10.1002/jrsm.1061</a></li><li>Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. Journal of Statistical Software, 36(3), 1–48. <a href="https://doi.org/10.18637/jss.v036.i03">https://doi.org/10.18637/jss.v036.i03</a></li></ul>
```

## See Also

```{raw} html
<ul class="see-also"><li><a href="escalc.html"><code>escalc</code></a>: compute effect sizes and their sampling variances</li></ul>
```

## Examples

```{raw} html
<p class="small">R's examples translated to Python (from <code>examples/rd/conv.2x2.py</code> in the repository, shown without the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python.</p>
```

```{code-block} python
:class: rd-verbatim

import numpy as np
import math
from metafor import escalc, conv_2x2
from metafor._rhelp import R_NA, qnorm

def na(*v):
    return np.array([R_NA if x is None else float(x) for x in v], dtype=float)

def chisq_test(tab, correct=True):
    # R: chisq.test(2x2 table): statistic (with Yates' correction by default) and p-value (df = 1)
    tab = np.asarray(tab, float)
    E = np.outer(tab.sum(1), tab.sum(0)) / tab.sum()
    yates = min(0.5, np.abs(tab - E).min()) if correct else 0.0
    stat = float((((np.abs(tab - E) - yates) ** 2) / E).sum())
    return stat, math.erfc(math.sqrt(stat / 2))

def r2(x):
    return float(np.round(x, 2))

# Python: block() builds the data.frame of the R example, fill() does the dat$... <- ... assignments
def block(scale):
    dat = dict(ai=na(36 * scale, None, None, None), bi=na(86 * scale, None, None, None),
               ci=na(20 * scale, None, None, None), di=na(98 * scale, None, None, None),
               oddsratio=na(None, None, None, None), phi=na(None, None, None, None), chisq=na(None, None, None, None),
               ni=na(None, None, None, None), n1i=na(None, None, None, None), n2i=na(None, None, None, None))
    return dat

def fill(dat):
    dat["oddsratio"][1] = r2(np.exp(np.asarray(escalc(measure="OR", ai="ai", bi="bi", ci="ci", di="di", data=dat)["yi"])[0]))
    dat["phi"][2] = r2(np.asarray(escalc(measure="PHI", ai="ai", bi="bi", ci="ci", di="di", data=dat)["yi"])[0])
    tab = [[dat["ai"][0], dat["bi"][0]], [dat["ci"][0], dat["di"][0]]]
    dat["chisq"][3] = r2(chisq_test(tab)[0])
    dat["ni"][1:] = dat["ai"][0] + dat["bi"][0] + dat["ci"][0] + dat["di"][0]
    dat["n1i"][1:] = dat["ai"][0] + dat["bi"][0]
    dat["n2i"][1:] = dat["ai"][0] + dat["ci"][0]
    return dat

############################################################################

### demonstration that the reconstruction of the 2x2 table works
### (note: the values in rows 2, 3, and 4 correspond to those in row 1)
dat = fill(block(1))
print(dat)

### reconstruct cell frequencies for rows 2, 3, and 4
dat = conv_2x2(ri="phi", ori="oddsratio", x2i="chisq", ni="ni", n1i="n1i", n2i="n2i", data=dat)
print(dat.to_pandas())

### same example but with cell frequencies that are 10 times as large
dat = fill(block(10))
dat = conv_2x2(ri="phi", ori="oddsratio", x2i="chisq", ni="ni", n1i="n1i", n2i="n2i", data=dat)
print(dat.to_pandas())   # slight inaccuracy in row 3 due to rounding

### demonstrate what happens when a true marginal count is guestimated
print(escalc(measure="PHI", ai=[176], bi=[24], ci=[72], di=[128]))
print(conv_2x2(ri=0.54, ni=400, n1i=200, n2i=248).to_pandas())   # using the true marginal counts
print(conv_2x2(ri=0.54, ni=400, n1i=200, n2i=200).to_pandas())   # marginal count for variable 2 is guestimated
print(conv_2x2(ri=0.54, ni=400, n1i=200, n2i=50).to_pandas())    # marginal count for variable 2 is incompatible

### demonstrate that using the correct sign for the chi-square statistic is important
chisq = r2(chisq_test([[40, 60], [60, 40]])[0])
print(conv_2x2(x2i=-chisq, ni=200, n1i=100, n2i=100).to_pandas())   # correct reconstruction
print(conv_2x2(x2i=chisq, ni=200, n1i=100, n2i=100).to_pandas())    # incorrect reconstruction

### demonstrate use of the 'correct' argument
tab = [[28, 14], [12, 18]]
chisq = r2(chisq_test(tab)[0])   # chi-square test with Yates' continuity correction
print(conv_2x2(x2i=chisq, ni=72, n1i=42, n2i=40).to_pandas())   # correct reconstruction
chisq = r2(chisq_test(tab, correct=False)[0])   # without Yates' continuity correction
print(conv_2x2(x2i=chisq, ni=72, n1i=42, n2i=40).to_pandas())   # incorrect reconstruction
print(conv_2x2(x2i=chisq, ni=72, n1i=42, n2i=40, correct=False).to_pandas())   # correct reconstruction

### recalculate chi-square statistic based on p-value
pval = r2(chisq_test(tab)[1])
chisq = qnorm(1 - pval / 2) ** 2   # R: qchisq(pval, df=1, lower.tail=FALSE)
print(conv_2x2(x2i=chisq, ni=72, n1i=42, n2i=40).to_pandas())

############################################################################

### reconstruct the 2x2 table counts for a diagnostic study
tab = np.array([[28, 5], [7, 18]], float)

### reconstruct from the diagnostic odds ratio and the marginals
dor = tab[0, 0] * tab[1, 1] / (tab[0, 1] * tab[1, 0])
cases = tab[0, 0] + tab[1, 0]
pos = tab[0, 0] + tab[0, 1]
n = tab.sum()
print(conv_2x2(ori=dor, n1i=pos, n2i=cases, ni=n).to_pandas())

### reconstruct from the diagnostic accuracy measures
sens = tab[0, 0] / tab[:, 0].sum()
spec = tab[1, 1] / tab[:, 1].sum()
ppv = tab[0, 0] / tab[0, :].sum()
npv = tab[1, 1] / tab[1, :].sum()
print(conv_2x2(sens=sens, spec=spec, ppv=ppv, npv=npv, ni=n).to_pandas())

### show that only three out of the four diagnostic statistics are needed
print(conv_2x2(sens=sens, spec=spec, ppv=ppv, ni=n).to_pandas())
print(conv_2x2(sens=sens, spec=spec, npv=npv, ni=n).to_pandas())
print(conv_2x2(sens=sens, ppv=ppv, npv=npv, ni=n).to_pandas())
print(conv_2x2(spec=spec, ppv=ppv, npv=npv, ni=n).to_pandas())

### reconstruct the 2x2 table counts from rounded statistics
dor, sens, spec, ppv, npv = (r2(v) for v in (dor, sens, spec, ppv, npv))
print(conv_2x2(ori=dor, n1i=pos, n2i=cases, ni=n).to_pandas())
print(conv_2x2(sens=sens, spec=spec, ppv=ppv, npv=npv, ni=n).to_pandas())
```

```{raw} html
<details class="ex-output" open><summary class="ex-out">What this prints with <code>metafor</code> for Python, each result under the call that printed it (49 lines)</summary><p class="small ex-call">Printed by <code class="ex-call-src">print(dat)</code></p><pre class="out">{&#x27;ai&#x27;: array([36., nan, nan, nan]), &#x27;bi&#x27;: array([86., nan, nan, nan]), &#x27;ci&#x27;: array([20., nan, nan, nan]), &#x27;di&#x27;: array([98., nan, nan, nan]), &#x27;oddsratio&#x27;: array([ nan, 2.05,  nan,  nan]), &#x27;phi&#x27;: array([ nan,  nan, 0.15,  nan]), &#x27;chisq&#x27;: array([ nan,  nan,  nan, 4.61]), &#x27;ni&#x27;: array([ nan, 240., 240., 240.]), &#x27;n1i&#x27;: array([ nan, 122., 122., 122.]), &#x27;n2i&#x27;: array([nan, 56., 56., 56.])}</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(dat.to_pandas())</code></p><pre class="out">     ai    bi    ci    di  oddsratio   phi  chisq     ni    n1i   n2i
0  36.0  86.0  20.0  98.0        NaN   NaN    NaN    NaN    NaN   NaN
1  36.0  86.0  20.0  98.0       2.05   NaN    NaN  240.0  122.0  56.0
2  36.0  86.0  20.0  98.0        NaN  0.15    NaN  240.0  122.0  56.0
3  36.0  86.0  20.0  98.0        NaN   NaN   4.61  240.0  122.0  56.0</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(dat.to_pandas())</code></p><pre class="out">      ai     bi     ci     di  oddsratio   phi  chisq      ni     n1i    n2i
0  360.0  860.0  200.0  980.0        NaN   NaN    NaN     NaN     NaN    NaN
1  360.0  860.0  200.0  980.0       2.05   NaN    NaN  2400.0  1220.0  560.0
2  361.0  859.0  199.0  981.0        NaN  0.15    NaN  2400.0  1220.0  560.0
3  360.0  860.0  200.0  980.0        NaN   NaN  52.19  2400.0  1220.0  560.0</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(escalc(measure=&quot;PHI&quot;, ai=[176], bi=[24], ci=[72], di=[128]))</code></p><pre class="out">      yi     vi 
1 0.5357 0.0017 </pre><p class="small ex-call">Printed by <code class="ex-call-src">print(conv_2x2(ri=0.54, ni=400, n1i=200, n2i=248).to_pandas())</code></p><pre class="out">      ai    bi    ci     di
0  176.0  24.0  72.0  128.0</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(conv_2x2(ri=0.54, ni=400, n1i=200, n2i=200).to_pandas())</code></p><pre class="out">      ai    bi    ci     di
0  154.0  46.0  46.0  154.0</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(conv_2x2(ri=0.54, ni=400, n1i=200, n2i=50).to_pandas())</code></p><pre class="out">   ai  bi  ci  di
0 NaN NaN NaN NaN</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(conv_2x2(x2i=-chisq, ni=200, n1i=100, n2i=100).to_pandas())</code></p><pre class="out">     ai    bi    ci    di
0  40.0  60.0  60.0  40.0</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(conv_2x2(x2i=chisq, ni=200, n1i=100, n2i=100).to_pandas())</code></p><pre class="out">     ai    bi    ci    di
0  60.0  40.0  40.0  60.0</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(conv_2x2(x2i=chisq, ni=72, n1i=42, n2i=40).to_pandas())</code></p><pre class="out">     ai    bi    ci    di
0  28.0  14.0  12.0  18.0</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(conv_2x2(x2i=chisq, ni=72, n1i=42, n2i=40).to_pandas())</code></p><pre class="out">     ai    bi    ci    di
0  29.0  13.0  11.0  19.0</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(conv_2x2(x2i=chisq, ni=72, n1i=42, n2i=40, correct=False).to_pandas())</code></p><pre class="out">     ai    bi    ci    di
0  28.0  14.0  12.0  18.0</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(conv_2x2(x2i=chisq, ni=72, n1i=42, n2i=40).to_pandas())</code></p><pre class="out">     ai    bi    ci    di
0  28.0  14.0  12.0  18.0</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(conv_2x2(ori=dor, n1i=pos, n2i=cases, ni=n).to_pandas())</code></p><pre class="out">     ai   bi   ci    di
0  28.0  5.0  7.0  18.0</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(conv_2x2(sens=sens, spec=spec, ppv=ppv, npv=npv, ni=n).to_pandas())</code></p><pre class="out">     ai   bi   ci    di
0  28.0  5.0  7.0  18.0</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(conv_2x2(sens=sens, spec=spec, ppv=ppv, ni=n).to_pandas())</code></p><pre class="out">     ai   bi   ci    di
0  28.0  5.0  7.0  18.0</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(conv_2x2(sens=sens, spec=spec, npv=npv, ni=n).to_pandas())</code></p><pre class="out">     ai   bi   ci    di
0  28.0  5.0  7.0  18.0</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(conv_2x2(sens=sens, ppv=ppv, npv=npv, ni=n).to_pandas())</code></p><pre class="out">     ai   bi   ci    di
0  28.0  5.0  7.0  18.0</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(conv_2x2(spec=spec, ppv=ppv, npv=npv, ni=n).to_pandas())</code></p><pre class="out">     ai   bi   ci    di
0  28.0  5.0  7.0  18.0</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(conv_2x2(ori=dor, n1i=pos, n2i=cases, ni=n).to_pandas())</code></p><pre class="out">     ai   bi   ci    di
0  28.0  5.0  7.0  18.0</pre><p class="small ex-call">Printed by <code class="ex-call-src">print(conv_2x2(sens=sens, spec=spec, ppv=ppv, npv=npv, ni=n).to_pandas())</code></p><pre class="out">     ai   bi   ci    di
0  28.0  5.0  7.0  18.0</pre></details>
```

## Compared with R

```{raw} html
<div class="status-ok"><p><strong>Measured.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found.</p></div>
<dl class="ev">
<dt>Group</dt><dd>conv.2x2 (tetrachoric and 2x2 conversions)</dd>
<dt>R reference cases</dt><dd>52</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>52 of the 52 R cases matched, 0 did not; 0 of the 52 are R errors, which Python also raised with the same text in 0 (first run on 3 December 2026; re-run on 4 December 2026 on the source as it stood after the fixes, with R 4.6.0 and <code>metafor</code> 5.3.4 run again in the same job; post-fix rerun of 13 December 2026 on the committed source of the package (local git commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/escalc))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">On 13 December 2026 the Python side alone was run again on the committed source of local git commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 12 cases changed to matched and none to not matched; the comparison as a whole now matches 1419 of 1419 cases (1407 before). </p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#conv_2x2">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.conv_2x2(...)</code>.</p><div class="same-elsewhere"><ul><li>R metafor: <a href="https://wviechtb.github.io/metafor/reference/conv.2x2.html"><code>conv.2x2</code></a> (<a href="https://search.r-project.org/CRAN/refmans/metafor/html/conv.2x2.html">CRAN manual</a>; <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>)</li><li>Julia: <a href="http://127.0.0.1:8766/reference/conv_2x2.html"><code>conv_2x2</code></a></li></ul></div>
```

```{raw} html
<details class="about-page"><summary>About this page</summary><p class="small">R help page <a href="topics/conv.2x2.html"><code>conv.2x2</code></a> of R <code>metafor</code> 5.3-4, translated for Python (R docs, external, not link-checked: <a href="https://wviechtb.github.io/metafor/reference/conv.2x2.html">wviechtb.github.io/metafor</a>).</p><div class="rd-where small"><p>R name(s): <code>conv.2x2</code>.</p>
<p>R help page: <a href="topics/conv.2x2.html"><code>conv.2x2</code></a> (translated for Python on this page).</p>
<p>pkgdown section: <a href="index.html#effect-sizes-outcome-measures-data-prep">Effect Sizes / Outcome Measures / Data Prep</a> (R <code>metafor</code> <code>_pkgdown.yml</code>, pinned commit 0031b3e).</p>
<p>R <code>metafor</code> is by Wolfgang Viechtbauer, GPL (>= 2). <code>metafor</code> for Python is translated from it and may differ in defaults and options; see Limitations.</p></div></details>
```
