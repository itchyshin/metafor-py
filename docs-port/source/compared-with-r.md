---
orphan: true
---

# Compared with R

```{raw} html
<p>One entry for most R <code>metafor</code> functions or help topics (191 entries; a few, such as plain <code>rma</code> and <code>profile.rma</code>, have no entry of their own and their reference pages use the label of their group), grouped in the 12 sections of R <code>metafor</code>'s reference index. Each entry gives the R name, the name used here, renamed arguments, how the returned result differs, differences in behaviour, and the status of the comparison with R. Every status is worked out by the one site rule (see Verification) from the project's recorded comparison data; nothing is added. Each status is derived from the records by one rule. Measured: the record gives a tolerance and the number of R cases, every recorded case matched (no more passes than cases), and no gaps are listed. Matches R, tolerance not recorded: every recorded case matched and no gaps are listed, but no tolerance is recorded. Measured, K cases set aside: the same as Measured, except that K unmatched cases are set aside, and only when every unmatched case of the group is classed in the record as R numerical noise (the comparison itself ran R against R, with one input changed by 1e-12, as a check fixed before the run, and R moved by more than the tolerance, so the package could not be required to match R there). Set aside never covers a bug of the package, an error-text difference, a fault of R, a fault of the comparison script, a case where the gap is not shown to exceed the movement of R itself, or a noise rule based only on printed text; if any other unmatched case exists, the status is Partly matches R. Each set-aside case is listed by id. Partly matches R: any recorded failure, gap or unmatched case (other than the set-aside noise cases), or counts that do not show that every case matched; the status line gives N of M matched. Checked against R (translation test, N of M): no recorded comparison covers it, but its group passed a translation test against stored R <code>metafor</code> 5.3-4 output on simulated data with no failed test, and N of M tests passed. NOT VERIFIED against R: no comparison with R is on record (a check in one worked example or an R 5.3-4 cross-check is reported in the text, but it does not make the status a match). No R counterpart: the name has no R function or R behaviour to compare (a type, constant, loader or helper of the Python package) and no record compares it; such names are listed apart with one line each on what kind of name they are. A name that any record covers keeps the label of that record. Where groups share an exported name, each carries the weakest status of the members. Each exported name has one status, the same on every page. For a single exported name (never for a group), the owner&#x27;s set-aside rules of 12 December 2026 also let a failing case be set aside, each case listed on the name&#x27;s page with its rule, its evidence and a note; for that name these rules replace the exclusions above: R unstable: R&#x27;s own result turns NA, jumps to another optimum, or moves by at least the gap when every non-integer input of the R call is moved by a random relative 1e-12 (seeds 1 to 20; seed 0 reproduces the stored R value), including at a parameter boundary, with R&#x27;s values per seed as evidence; R fault, not copied: R itself errors or misbehaves here (shown with R&#x27;s own error or output and why it is a fault of R), and this package keeps working behaviour instead of copying the fault; printed digit flip: a printed case that differs from R only in last-digit flips, where every number behind the flipped text in the same case matches R within the record&#x27;s tolerance or is shown to be R noise; R&#x27;s text and this package&#x27;s text are shown side by side with the numbers; glmm optimiser end point: an rma_glmm case where this package&#x27;s fit lies inside the spread of R&#x27;s own lme4 end points across R&#x27;s own optimiser settings (at least: default, bobyqa with a tight rhoend, Nelder_Mead tight, nloptwrap), and R&#x27;s spread exceeds the gap. The name then reads Measured, K cases set aside only when every failing case of every group that covers it is set aside under one of these rules or as R noise, the failing case ids are known, the tolerance is recorded and the counts agree. Owner ruling of 16 December 2026: rule R2 (R fault, not copied) is read to cover a default numerical setting of R whose value R&#x27;s own alternative settings contradict; it is used for the CM.EL model of rma.glmm, whose default numerical Hessian (numDeriv, r = 16) is noise limited, and for no other case. The package then takes an accurate Hessian for CM.EL, and the entry holds only if the package matches a non-default setting of R within the record&#x27;s tolerance while R&#x27;s default does not. One further case is set aside as an intended difference from R, by the owner&#x27;s ruling of 20 December 2026: the print of NA (NA/na/print:as_character), where R prints NA and this package prints NaN. It is neither a fault of R nor an unstable R result. For 0 individual exported names () the label is decided by the name&#x27;s own groups alone: their own groups all matched, although a group that shares an exported name with them does not; each of their pages says so. The Reference index counts group results per exported name, so its counts are not the same as the counts of entries here.</p><p><strong>Status labels.</strong> The same one rule gives the status on every page of this site. Each exported name has one status, the same on its reference page, on Verification and here; a function in a group carries the weakest status of the group's members. An entry that covers several exported names shows the weakest of their statuses in its heading, and each name's own status next to its link under <em>Name here</em>. The text under <em>What was recorded</em> states what the record says; it is not a status.</p><ul><li><span class="badge ok">Measured</span> (158): The record gives a tolerance, the number of R cases and the number matched; every recorded case matched within that tolerance, and the record lists no gaps. The count here also includes entries whose names read Measured, K cases set aside: for those, K recorded R cases did not match and are set aside as R numerical noise or under the owner&#x27;s set-aside rules, each listed with its rule on the reference page of the name; every other recorded case matched.</li><li><span class="badge matches">Matches R, tolerance not recorded</span> (0): Every recorded R case matched and the record lists no gaps, but the record gives no tolerance (how close counts as a match), so the closeness of the agreement is not stated.</li><li><span class="badge partly">Partly matches R</span> (0): A comparison with R is on record, but at least one recorded case did not match, the record lists gaps (options not implemented or parts not checked), or the counts do not show that every case matched (no case count, or counts that do not agree with each other). The status line says how many of how many matched.</li><li><span class="badge nv">NOT VERIFIED against R</span> (30): No comparison with R is recorded for this one. Treat its results as unchecked; this does not mean it is wrong. A check in one worked example, or an R 5.3-4 cross-check, is reported in the text where there is one, but it does not make the status a match.</li><li><span class="badge na">Not applicable</span> (3): There is no function to compare: the R entry is a help page or a method with no separate code.</li></ul><p class="note">Most counts are for a whole group of functions that were tested together, not for one function alone. The recorded text under <em>What was recorded</em> says which group a count belongs to. An entry marked <em>not confirmed yet</em> has a record that the project has not finished checking.</p><p>Each entry links to its reference page where one exists. There is no search box: use the section list below or your browser's find.</p><p><strong>Differences that apply to many functions.</strong></p><ul><li><strong>Missing values (na_action).</strong> In R, how studies with missing values are handled is set with <code>options(na.action = ...)</code>. In Python it is a module option: <code>metafor.set_na_action(&quot;na.exclude&quot;)</code> sets it (and returns the old value, as <code>options()</code> does) and <code>metafor.get_na_action()</code> reads it; the default is <code>&quot;na.omit&quot;</code>. <code>rma</code>, <code>rma_uni</code>, <code>rma_mh</code>, <code>rma_peto</code>, <code>rma_mv</code> and <code>rma_glmm</code> read the option. <code>na_action</code> is no longer a working argument of these functions: as in R, where it would fall into <code>...</code>, it is disregarded with the warning &quot;Extra argument (&#x27;na.action&#x27;) disregarded.&quot; The value in force at fit time is stored on the fit and is the default of the diagnostics, many of which keep an <code>na_action</code> keyword that overrides it for one call. <code>forest()</code> reads the option when it is called: with <code>&quot;na.pass&quot;</code> it keeps a row for each study with missing values (checked on a six-study example with one missing estimate: rows 1 to 6, against 1 to 5 under <code>&quot;na.omit&quot;</code>).</li><li><strong>Digits of the axis labels (forest, funnel and the cumulative plots).</strong> R drops trailing zeros from axis labels only when <code>digits</code> is an R integer (<code>2L</code> gives -1, -0.5, 0) and keeps them when it is a double (<code>digits=2</code> gives -1.00, -0.50, 0.00). Python makes the same distinction. The default is an R-style integer 2, so the default labels are those of R. A plain Python int that you pass (<code>digits=1</code>) is read as an R double, as when an R user types <code>digits=1</code>, and the zeros are kept (-1.0, -0.5, 0.0). To get R&#x27;s <code>1L</code>, pass a NumPy integer such as <code>numpy.int32(1)</code>. Only the axis labels are affected, not the annotations. This is a change of behaviour for calls that pass <code>digits</code> as a plain int: earlier builds of the Python version did not make the distinction.</li><li><strong>Known numerical difference: an uncentred year moderator.</strong> For the BCG data with <code>mods = ~ ablat + year</code> (year about 1948 to 1980, not centred), the weighted cross-product matrix of the model, X&#x27;WX, is ill-conditioned in every tool: its condition number is about 2.8e11 with fixed-effect weights and 2.2e11 with REML weights (the model matrix X itself: 4.96e5). Results then differ from R by about 1e-10 in relative terms, which is just above the tolerance used for most comparisons: 1.0e-10 to 1.8e-10 on the polygon of the forest plot, up to 9.1e-10 on the p-value of the Q-test, and up to 6.4e-9 in absolute terms on the influence diagnostics. The tolerance was not changed, and these cases are counted as differences. Centring year (for example <code>year - 1970</code>) removes the ill-conditioning and is the advice for R too. An independent check against an exact reference computed with 100 digits (4 December) found that, for fixed-effect and DL fits, Python is closer to the exact values than R on predictions, confidence-interval bounds and hat values: the largest relative error is 3.4e-10 for R and 3.6e-12 for Python on the predictions, and 1.9e-9 for R and 1.6e-11 for Python on the upper confidence bounds. This does not extend to REML fits: there R is the nearest to the exact values on the coefficients and the variances. Python itself carries errors of up to about 2e-10 on bounds that are close to zero.</li><li><strong>Known difference from R&#x27;s default output: the Wald-type heterogeneity test of <code>rma_glmm</code> with <code>model=&quot;CM.EL&quot;</code>.</strong> For the BCG data R prints 268.45 by default and Python returns 163.0895. An independent check (4 December) found that the R value is a fault in R, which Python does not copy: R takes the statistic from a numerical Hessian (numDeriv), and with <code>metafor</code>&#x27;s setting <code>r=16</code> the step is about 5e-8 for coefficients near zero, which is too small. R&#x27;s value changes with the order of the studies (from 177.6 to 275.0). The exact value is 163.0895; R with <code>control=list(hessianCtrl=list(r=4))</code> gives 163.0902 and with <code>r=2</code> gives 163.0895. Where this statistic is compared, Python is compared with R at <code>r=4</code>; against R&#x27;s default output the case is counted as a difference.</li></ul><p class="small">For developers and auditors: <a href="base-functions.html">R base functions and what the Python code calls instead</a> (not needed to use <code>metafor</code>).</p><ul class="toc-list"><li><a href="#package-introduction">Package Introduction</a> (1)</li>
<li><a href="#effect-sizes-outcome-measures-data-prep">Effect Sizes / Outcome Measures / Data Prep</a> (7)</li>
<li><a href="#model-fitting">Model Fitting</a> (5)</li>
<li><a href="#plots-figures">Plots / Figures</a> (24)</li>
<li><a href="#publication-bias">Publication Bias</a> (7)</li>
<li><a href="#inference-methods">Inference Methods</a> (13)</li>
<li><a href="#model-diagnostics">Model Diagnostics</a> (10)</li>
<li><a href="#print-methods">Print Methods</a> (5)</li>
<li><a href="#extractor-functions">Extractor Functions</a> (16)</li>
<li><a href="#convenience-functions">Convenience Functions</a> (83)</li>
<li><a href="#other-methods">Other Methods</a> (17)</li>
<li><a href="#miscellaneous-documentation">Miscellaneous Documentation</a> (3)</li></ul>
```

## Package Introduction

```{raw} html
<p class="small">Entries in this section:</p><p class="anchors"><a href="#c-metafor-package"><code>metafor-package</code></a></p>
```

```{raw} html
<article class="cmp" id="c-metafor-package">
<h3><code>metafor-package</code> <span class="badge nv">NOT VERIFIED against R</span></h3>
<dl class="ev">
<dt>Name here</dt><dd>none (no function of this name here)</dd>
<dt>Argument renames</dt><dd>none</dd>
<dt>How results differ</dt><dd>Not applicable: this is a help page, not a function.</dd>
<dt>Behaviour differences</dt><dd><ul><li>R has a help page describing the whole package. The Python package has no function or object with this name; its documentation is the reference pages of this site.</li></ul></dd>
<dt>What was recorded</dt><dd>not verified</dd>
</dl>
</article>
```

## Effect Sizes / Outcome Measures / Data Prep

```{raw} html
<p class="small">Entries in this section:</p><p class="anchors"><a href="#c-escalc"><code>escalc</code></a> &middot; <a href="#c-rcalc"><code>rcalc</code></a> &middot; <a href="#c-vcalc"><code>vcalc</code></a> &middot; <a href="#c-conv-wald"><code>conv.wald</code></a> &middot; <a href="#c-conv-delta"><code>conv.delta</code></a> &middot; <a href="#c-conv-fivenum"><code>conv.fivenum</code></a> &middot; <a href="#c-conv-2x2"><code>conv.2x2</code></a></p>
```

```{raw} html
<article class="cmp" id="c-escalc">
<h3><code>escalc</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>escalc</code> &rarr; reference: <a href="reference/escalc.html"><code>escalc</code></a> <span class="badge ok" data-name="escalc">Measured</span></dd>
<dt>Argument renames</dt><dd><code>var.names</code> is <code>var_names</code> here; <code>add.measure</code> is <code>add_measure</code> here</dd>
<dt>How results differ</dt><dd>R returns a data frame of class escalc. Python returns an Escalc object (not a pandas DataFrame) holding named numpy columns, with row names stored as text starting at &quot;1&quot;, and the measure, ni and slab kept as attributes; pandas.DataFrame(obj.to_dict()) converts it. Missing values are R-style NA stored as a special NaN (not pandas NA).</dd>
<dt>Behaviour differences</dt><dd><ul><li>R looks up column names without quotes; in Python you pass an array or the column name as a string.</li><li>The default for add is written as 1/2 in R; in Python it is None and the function then uses 0.5, or 0 for the measures AS, PHI, ZPHI, RTET, ZTET, IRSD, PAS, PFT, IRS and IRFT.</li><li>The extra arguments onlyo1, addyi and addvi are passed as keyword arguments; any other extra argument is ignored with a warning.</li><li>The old R formula and weights interface is refused with an error.</li></ul></dd>
<dt>What was recorded</dt><dd>The record lists gaps: recorded group result is 2254 passes against 2491 R cases (about 40 of the 90 measures, plus slab, subset, flip and append); RTET agrees to 2e-9 on the same arm64 machine only Counts not reconciled: 2254 passes are recorded against 2491 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/escalc.html">R <code>metafor</code>: <code>escalc</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/escalc.py:647</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-rcalc">
<h3><code>rcalc</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>rcalc</code> &rarr; reference: <a href="reference/rcalc.html"><code>rcalc</code></a> <span class="badge ok" data-name="rcalc">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>R returns a list with elements dat (data frame) and V (matrix). Python returns a dict {&#x27;dat&#x27;: RFrame, &#x27;V&#x27;: RArray}, or a list of such dicts when simplify=False, or both entries None for a 0x0 or 1x1 matrix.</dd>
<dt>Behaviour differences</dt><dd><ul><li>x is a formula string such as &#x27;ri ~ var1 + var2 | study&#x27;, a square matrix, or a list or dict of matrices.</li><li>ni has no default and must be supplied; leaving it out is an error.</li><li>Extra arguments accepted are upper, simplify, rowid, vnames and noid; others are ignored with a warning.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (group result for the reshape functions: 979 passes against 978 R cases, gaps recorded as none; tolerance not recorded in the data) Counts not reconciled: 979 passes are recorded against 978 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/rcalc.html">R <code>metafor</code>: <code>rcalc</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/reshape.py:1663</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-vcalc">
<h3><code>vcalc</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>vcalc</code> &rarr; reference: <a href="reference/vcalc.html"><code>vcalc</code></a> <span class="badge ok" data-name="vcalc">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>R returns the variance-covariance matrix (a sparse Matrix object when sparse=TRUE). Python always returns a dense numpy array (k by k) with the same values, even when sparse=True.</dd>
<dt>Behaviour differences</dt><dd><ul><li>R&#x27;s extra arguments (nearPD settings and retdat) become the explicit retdat argument in Python. retdat=True raised a not-implemented error when this record was written; it works now (checked on fresh R cases with retdat, labelled and list rho, sparse type, 1 December status record). The R nearPD settings were not checked in this record.</li><li>rvars is a list of column names of data, or a string &#x27;first:last&#x27; naming a range of columns.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement within tolerance (32 of 32 R cases at 1e-10; from the group&#x27;s own report only) <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/vcalc.html">R <code>metafor</code>: <code>vcalc</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/vcalc.py:94</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-conv-wald">
<h3><code>conv.wald</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>conv_wald</code> &rarr; reference: <a href="reference/conv_wald.html"><code>conv_wald</code></a> <span class="badge ok" data-name="conv_wald">Measured</span></dd>
<dt>Argument renames</dt><dd><code>ci.lb</code> is <code>ci_lb</code> here; <code>ci.ub</code> is <code>ci_ub</code> here; <code>var.names</code> is <code>var_names</code> here</dd>
<dt>How results differ</dt><dd>R returns a data frame with yi and vi columns (appended to data when append=TRUE). Python returns the same kind of table as its own frame class (not pandas), with missing values stored as R-style NA.</dd>
<dt>Behaviour differences</dt><dd><ul><li>Only the extra argument cifac is accepted; others raise an error.</li><li>transf defaults to False in Python (R leaves it missing).</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (group result: Recorded as one group result for helpers and conversions (1121 passes against 1120 R cases); tolerance not recorded in the data) Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/conv.wald.html">R <code>metafor</code>: <code>conv.wald</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/conv.py:313</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-conv-delta">
<h3><code>conv.delta</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>conv_delta</code> &rarr; reference: <a href="reference/conv_delta.html"><code>conv_delta</code></a> <span class="badge ok" data-name="conv_delta">Measured</span></dd>
<dt>Argument renames</dt><dd><code>var.names</code> is <code>var_names</code> here</dd>
<dt>How results differ</dt><dd>R returns a data frame of transformed yi and vi. Python returns the same kind of table as its own frame class (not pandas), with R-style NA for missing values.</dd>
<dt>Behaviour differences</dt><dd><ul><li>transf is a Python function; the derivative used for the variance is found numerically, as in R.</li><li>Extra arguments are passed on to transf, and an argument whose name partly matches func, method or side raises an error.</li><li>yi, vi and transf must be given; otherwise an error is raised.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (group result: Recorded as one group result for helpers and conversions (1121 passes against 1120 R cases); tolerance not recorded in the data) Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/conv.delta.html">R <code>metafor</code>: <code>conv.delta</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/conv.py:212</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-conv-fivenum">
<h3><code>conv.fivenum</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>conv_fivenum</code> &rarr; reference: <a href="reference/conv_fivenum.html"><code>conv_fivenum</code></a> <span class="badge ok" data-name="conv_fivenum">Measured</span></dd>
<dt>Argument renames</dt><dd><code>var.names</code> is <code>var_names</code> here</dd>
<dt>How results differ</dt><dd>R returns a data frame with mean and sd columns. Python returns the same kind of table as its own frame class (not pandas), with R-style NA for missing values.</dd>
<dt>Behaviour differences</dt><dd><ul><li>The methods &quot;qe&quot;, &quot;bc&quot;, &quot;mln&quot; (translated from estmeansd) and &quot;blue&quot; (translated from metaBLUE) run in Python without those R packages. qe uses SciPy where R uses its own qgamma and qbeta, so it agrees with R to about 1e-10, or about 1e-5 when the gamma distribution is chosen. The methods qe, bc and mln need the optional add-on <code>metafor</code>-estmeansd (GPL-3.0-or-later); install it from the addons/estmeansd folder of the repository.</li><li>Only the extra arguments verbose and seed are accepted.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement within tolerance (checked by an independent reviewer against fresh R 5.3-4 runs: blue to 3.4e-15, bc to 4.5e-15, mln to 4.1e-15 (bc and mln with seed=), qe to about 1e-10 (about 1e-5 when the gamma distribution is chosen); R&#x27;s distribution choice and NA pattern reproduced in 500 of 500 random inputs; R&#x27;s skewness-test carry-over after a skipped row reproduced. The methods qe, bc and mln need the optional add-on <code>metafor</code>-estmeansd (GPL-3.0-or-later)) <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/conv.fivenum.html">R <code>metafor</code>: <code>conv.fivenum</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/conv.py:637</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-conv-2x2">
<h3><code>conv.2x2</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>conv_2x2</code> &rarr; reference: <a href="reference/conv_2x2.html"><code>conv_2x2</code></a> <span class="badge ok" data-name="conv_2x2">Measured</span></dd>
<dt>Argument renames</dt><dd><code>var.names</code> is <code>var_names</code> here</dd>
<dt>How results differ</dt><dd>R returns a data frame with columns ai, bi, ci, di (cell counts). Python returns the same kind of table as its own frame class (not pandas), with R-style NA for missing values.</dd>
<dt>Behaviour differences</dt><dd><ul><li>The method (&quot;simple&quot;, &quot;optim&quot; or &quot;search&quot;) is passed as an extra keyword argument; the default is &quot;optim&quot;.</li><li>Cell counts are rounded to whole numbers as in R.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (group result: Recorded as one group result for helpers and conversions (1121 passes against 1120 R cases); tolerance not recorded in the data) Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/conv.2x2.html">R <code>metafor</code>: <code>conv.2x2</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/conv.py:452</code></dd>
</dl>
</article>
```

## Model Fitting

```{raw} html
<p class="small">Entries in this section:</p><p class="anchors"><a href="#c-rma-uni"><code>rma.uni</code></a> &middot; <a href="#c-rma-mh"><code>rma.mh</code></a> &middot; <a href="#c-rma-peto"><code>rma.peto</code></a> &middot; <a href="#c-rma-glmm"><code>rma.glmm</code></a> &middot; <a href="#c-rma-mv"><code>rma.mv</code></a></p>
```

```{raw} html
<article class="cmp" id="c-rma-uni">
<h3><code>rma.uni</code> <span class="badge ok">Measured, 3 cases set aside</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>rma_uni</code> &rarr; reference: <a href="reference/rma_uni.html"><code>rma_uni</code></a> <span class="badge ok" data-name="rma_uni">Measured, 3 cases set aside</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Returns a Python class instance (RmaUni; RmaLs when a scale model is fitted) in place of an R list of class c(&quot;rma.uni&quot;,&quot;rma&quot;). Entries are attributes named as in R with &#x27;.&#x27; replaced by &#x27;_&#x27; (for example res.QE, res.tau2; res[&#x27;QE&#x27;] also works). Arrays are NumPy arrays with 0-based element access. R&#x27;s NA appears as NaN (the package also exposes an NA constant carrying R&#x27;s NA bit pattern). Printing the object gives R&#x27;s print text.</dd>
<dt>Behaviour differences</dt><dd><ul><li>The same function is also available as rma (an alias), as in R. The R arguments for raw data (ai, bi, ci, di, n1i, ..., xi, mi, ri, ...) and extras such as knha, dfs, vtype are passed as keyword arguments rather than listed in the signature.</li><li>btt and att are 1-based indices, as in R, even though Python arrays elsewhere are 0-based.</li><li>tau2 = Inf, method=&#x27;GENQM&#x27;, link=&#x27;identity&#x27; for location-scale models and optbeta/randhet were not available when this record was written; all of them run now. tau2 = Inf, link=&#x27;identity&#x27;, optbeta and randhet were checked on fresh R cases and equal R (28 cases, second check, 1 December, including R&#x27;s own &#x27;Error when trying to invert the Hessian.&#x27; and the missing standard errors that go with it). GENQ and GENQM are implemented but have no R reference (CompQuadForm is absent here).</li><li>measure=&#x27;GEN&#x27; with a yi that carries extra attributes is not reproduced the way R reads it.</li><li>Arguments in R&#x27;s signature but not in the Python signature: ai, bi, ci, di, n1i, n2i, x1i, x2i, t1i, t2i, m1i, m2i, sd1i, sd2i, xi, mi, ri, ti, fi, pi, sdi, r2i, mini, maxi, ni. These may still be accepted as extra keyword arguments; that was not checked.</li><li>Missing values: R reads options(na.action = ...); Python reads a module option. Set it with <code>metafor</code>.set_na_action(value) before fitting (it returns the old value, as options() does) and read it with <code>metafor</code>.get_na_action(); the default is &#x27;na.omit&#x27;. The Python signature still lists an na_action argument (default None), but it is not a working argument: as in R, where an na.action argument falls into &#x27;...&#x27;, it is disregarded with the warning &quot;Extra argument (&#x27;na.action&#x27;) disregarded.&quot; The value in force at fit time is stored on the fit (res.na_action) and is the default of the diagnostics.</li></ul></dd>
<dt>What was recorded</dt><dd>The record lists gaps: ls-norm flat likelihood (alpha2 -37.2 vs R -24.2, rel 0.54); measure=GEN (R reads a yi attribute JSON cannot carry); ls link=identity, optbeta and randhet were not implemented when this was recorded; they are available now and equal R on 28 fresh cases (second check, 1 December). (recorded group &#x27;rma.uni and rma.ls&#x27;: 401 (re-run when the comparison was recorded); R cases 409) <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/rma.uni.html">R <code>metafor</code>: <code>rma.uni</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/rma_uni.py:463</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-rma-mh">
<h3><code>rma.mh</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>rma_mh</code> &rarr; reference: <a href="reference/rma_mh.html"><code>rma_mh</code></a> <span class="badge ok" data-name="rma_mh">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Returns a Python class instance (RmaMh) in place of an R list of class c(&quot;rma.mh&quot;,&quot;rma&quot;). Entries are attributes named as in R with &#x27;.&#x27; replaced by &#x27;_&#x27; (for example res.QE, res.tau2; res[&#x27;QE&#x27;] also works). Arrays are NumPy arrays with 0-based element access. R&#x27;s NA appears as NaN (the package also exposes an NA constant carrying R&#x27;s NA bit pattern). Printing the object gives R&#x27;s print text.</dd>
<dt>Behaviour differences</dt><dd><ul><li>Defaults match R (measure=&#x27;OR&#x27;, drop00=True, correct=True, add=1/2, to=&#x27;only0&#x27;).</li><li>Counts for each study can be passed by keyword (ai, bi, ci, di, n1i, n2i, x1i, ...), as in R.</li><li>Missing values: R reads options(na.action = ...); Python reads a module option. Set it with <code>metafor</code>.set_na_action(value) before fitting (it returns the old value, as options() does) and read it with <code>metafor</code>.get_na_action(); the default is &#x27;na.omit&#x27;. The Python signature still lists an na_action argument (default None), but it is not a working argument: as in R, where an na.action argument falls into &#x27;...&#x27;, it is disregarded with the warning &quot;Extra argument (&#x27;na.action&#x27;) disregarded.&quot; The value in force at fit time is stored on the fit (res.na_action) and is the default of the diagnostics.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded group &#x27;rma.mh, rma.peto and their methods&#x27;: 137 (re-run when the comparison was recorded); R cases 137) <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/rma.mh.html">R <code>metafor</code>: <code>rma.mh</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/rma_mh_peto.py:317</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-rma-peto">
<h3><code>rma.peto</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>rma_peto</code> &rarr; reference: <a href="reference/rma_peto.html"><code>rma_peto</code></a> <span class="badge ok" data-name="rma_peto">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Returns a Python class instance (RmaPeto, a subclass of RmaMh) in place of an R list of class c(&quot;rma.peto&quot;,&quot;rma&quot;). Entries are attributes named as in R with &#x27;.&#x27; replaced by &#x27;_&#x27; (for example res.QE, res.tau2; res[&#x27;QE&#x27;] also works). Arrays are NumPy arrays with 0-based element access. R&#x27;s NA appears as NaN (the package also exposes an NA constant carrying R&#x27;s NA bit pattern). Printing the object gives R&#x27;s print text.</dd>
<dt>Behaviour differences</dt><dd><ul><li>Defaults match R (drop00=True, add=1/2, to=&#x27;only0&#x27;).</li><li>Because RmaPeto is built on RmaMh, a Peto fit is also an instance of the Mantel-Haenszel result class; R keeps them as separate classes.</li><li>Missing values: R reads options(na.action = ...); Python reads a module option. Set it with <code>metafor</code>.set_na_action(value) before fitting (it returns the old value, as options() does) and read it with <code>metafor</code>.get_na_action(); the default is &#x27;na.omit&#x27;. The Python signature still lists an na_action argument (default None), but it is not a working argument: as in R, where an na.action argument falls into &#x27;...&#x27;, it is disregarded with the warning &quot;Extra argument (&#x27;na.action&#x27;) disregarded.&quot; The value in force at fit time is stored on the fit (res.na_action) and is the default of the diagnostics.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded group &#x27;rma.mh, rma.peto and their methods&#x27;: 137 (re-run when the comparison was recorded); R cases 137) <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/rma.peto.html">R <code>metafor</code>: <code>rma.peto</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/rma_mh_peto.py:427</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-rma-glmm">
<h3><code>rma.glmm</code> <span class="badge ok">Measured, 11 cases set aside</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>rma_glmm</code> &rarr; reference: <a href="reference/rma_glmm.html"><code>rma_glmm</code></a> <span class="badge ok" data-name="rma_glmm">Measured, 11 cases set aside</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Returns a Python class instance (RmaGlmm) in place of an R list of class c(&quot;rma.glmm&quot;,&quot;rma&quot;). Entries are attributes named as in R with &#x27;.&#x27; replaced by &#x27;_&#x27; (for example res.QE, res.tau2; res[&#x27;QE&#x27;] also works). Arrays are NumPy arrays with 0-based element access. R&#x27;s NA appears as NaN (the package also exposes an NA constant carrying R&#x27;s NA bit pattern). Printing the object gives R&#x27;s print text.</dd>
<dt>Behaviour differences</dt><dd><ul><li>Missing values: R reads options(na.action = ...); Python reads a module option. Set it with <code>metafor</code>.set_na_action(value) before fitting (it returns the old value, as options() does) and read it with <code>metafor</code>.get_na_action(); the default is &#x27;na.omit&#x27;. The Python signature still lists an na_action argument (default None), but it is not a working argument: as in R, where an na.action argument falls into &#x27;...&#x27;, it is disregarded with the warning &quot;Extra argument (&#x27;na.action&#x27;) disregarded.&quot; The value in force at fit time is stored on the fit (res.na_action) and is the default of the diagnostics.</li><li>You must give measure; if you leave it out you get the error &#x27;argument is of length zero&#x27; (the code comments that R&#x27;s own message is masked there). model defaults to &#x27;UM.FS&#x27;, as in R.</li><li>Not available: the family, link, retfit and retdat arguments, running with more than one core (control ncpus &gt; 1), and the optimizers that need R packages absent here (GLMMadaptive, Epi, calculus, clogit). Log/identity-link measures of the experimental interface are also not available.</li><li>Fits are by Python optimizers, not R&#x27;s lme4/GLMMadaptive, so estimates can differ more than for the other model functions (see the comparison record).</li></ul></dd>
<dt>What was recorded</dt><dd>The record lists gaps: glmerCtrl maxfun UM.FS pval gap 0.73; CM.EL QE.Wld 0.39, and 1.6e14 on bobyqa and nlm FE; scaleX FALSE CM.AL vb 1.02; IRR hart cor pval relative gap 35 (35 means a 3500% relative difference from R&#x27;s value); UM.RS se relative gap up to 0.10 (10%). These are Python-only gaps (the project notes (overall summary)). (recorded group &#x27;rma_glmm fits&#x27;: 136 of the 334 scored cases (336 listed) within 1e-4 (group&#x27;s own report). The other 198 are above 1e-4: they are recorded as measured gaps and guarded by a known-gaps file, not as matches. (from the group&#x27;s own report only; not re-run when the comparison was recorded); R cases 336 listed, 334 scored (the project notes (overall summary) writes &#x27;336 / 339&#x27;; 2 not run in the provenance table)) <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/rma.glmm.html">R <code>metafor</code>: <code>rma.glmm</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/rma_glmm.py:114</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-rma-mv">
<h3><code>rma.mv</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>rma_mv</code> &rarr; reference: <a href="reference/rma_mv.html"><code>rma_mv</code></a> <span class="badge ok" data-name="rma_mv">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Returns a Python class instance (RmaMv) in place of an R list of class c(&quot;rma.mv&quot;,&quot;rma&quot;). Entries are attributes named as in R with &#x27;.&#x27; replaced by &#x27;_&#x27; (for example res.QE, res.tau2; res[&#x27;QE&#x27;] also works). Arrays are NumPy arrays with 0-based element access. R&#x27;s NA appears as NaN (the package also exposes an NA constant carrying R&#x27;s NA bit pattern). Printing the object gives R&#x27;s print text.</dd>
<dt>Behaviour differences</dt><dd><ul><li>The random-effects structure is given by &#x27;random&#x27; using plain column names or factor(&lt;name&gt;) only; other terms in a formula raise an error. struct defaults to &#x27;CS&#x27; (the Python default is None, which is turned into &#x27;CS&#x27;).</li><li>Not available: optbeta, beta, vccon, lambda1, lambda2, great-circle distances (dist other than euclidean, maximum, manhattan), and character/factor inner variables with the spatial (SP*) structures.</li><li>Missing values: R reads options(na.action = ...); Python reads a module option. Set it with <code>metafor</code>.set_na_action(value) before fitting (it returns the old value, as options() does) and read it with <code>metafor</code>.get_na_action(); the default is &#x27;na.omit&#x27;. The Python signature still lists an na_action argument (default None), but it is not a working argument: as in R, where an na.action argument falls into &#x27;...&#x27;, it is disregarded with the warning &quot;Extra argument (&#x27;na.action&#x27;) disregarded.&quot; The value in force at fit time is stored on the fit (res.na_action) and is the default of the diagnostics.</li></ul></dd>
<dt>What was recorded</dt><dd>The record lists gaps: full fits 101 R cases, 99 matched, R&#x27;s optimizer (nlminb) stops short on some, with 1e-6 to 1e-4 differences in p-values and tau2; sp-SPGAU, two-UN-HCS, sp-SPLIN, ucminf cases differ; likelihood evaluated at R&#x27;s estimates 96 of 96 (1 override: two-UN-HCS QM 3.7e-7) (recorded in the overall summary of the R comparison) <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/rma.mv.html">R <code>metafor</code>: <code>rma.mv</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/rma_mv.py:346</code></dd>
</dl>
</article>
```

## Plots / Figures

```{raw} html
<p class="small">Entries in this section:</p><p class="anchors"><a href="#c-funnel"><code>funnel</code></a> &middot; <a href="#c-forest"><code>forest</code></a> &middot; <a href="#c-forest-default"><code>forest.default</code></a> &middot; <a href="#c-forest-rma"><code>forest.rma</code></a> &middot; <a href="#c-forest-cumul-rma"><code>forest.cumul.rma</code></a> &middot; <a href="#c-addpoly"><code>addpoly</code></a> &middot; <a href="#c-addpoly-default"><code>addpoly.default</code></a> &middot; <a href="#c-addpoly-rma"><code>addpoly.rma</code></a> &middot; <a href="#c-addpoly-predict-rma"><code>addpoly.predict.rma</code></a> &middot; <a href="#c-regplot"><code>regplot</code></a> &middot; <a href="#c-baujat"><code>baujat</code></a> &middot; <a href="#c-labbe"><code>labbe</code></a> &middot; <a href="#c-radial"><code>radial</code></a> &middot; <a href="#c-llplot"><code>llplot</code></a> &middot; <a href="#c-gosh"><code>gosh</code></a> &middot; <a href="#c-plot-gosh-rma"><code>plot.gosh.rma</code></a> &middot; <a href="#c-plot-permutest-rma-uni"><code>plot.permutest.rma.uni</code></a> &middot; <a href="#c-plot-rma"><code>plot.rma</code></a> &middot; <a href="#c-plot-cumul-rma"><code>plot.cumul.rma</code></a> &middot; <a href="#c-plot-infl-rma-uni"><code>plot.infl.rma.uni</code></a> &middot; <a href="#c-plot-profile-rma"><code>plot.profile.rma</code></a> &middot; <a href="#c-plot-rma-uni-selmodel"><code>plot.rma.uni.selmodel</code></a> &middot; <a href="#c-plot-vif-rma"><code>plot.vif.rma</code></a> &middot; <a href="#c-qqnorm-rma"><code>qqnorm.rma</code></a></p>
```

```{raw} html
<article class="cmp" id="c-funnel">
<h3><code>funnel</code> <span class="badge ok">Measured</span> <span class="badge nv">not confirmed yet</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>funnel</code> &rarr; reference: <a href="reference/funnel.html"><code>funnel</code></a> <span class="badge ok" data-name="funnel">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Returns a dictionary (whose entries can also be read as attributes, e.g. res.xlim), carrying the matplotlib figure and axes, in place of R&#x27;s invisibly returned list.</dd>
<dt>Behaviour differences</dt><dd><ul><li>One Python function covers funnel.rma and funnel.default: a fitted model goes to the funnel.rma method, a vector of estimates (with vi or sei, and optionally ni and subset) to the funnel.default method, as in R.</li><li>Not available: funnel for rma.mv models with moderators (the call stops with an error that says so).</li><li>refline=None means the default. R&#x27;s refline=NULL has no working Python equivalent yet (refline=float(&#x27;nan&#x27;) raises an error). lty is a pair, default (3, 3).</li><li>Extra arguments refline2, level2, lty2, ci_res are accepted; any other unknown keyword raises an error. The plot is re-drawn with matplotlib, so it does not match R&#x27;s picture pixel for pixel; with draw=False the function only returns the numbers behind the plot. The record states: data and shapes agree with R, rendering is a re-draw, not a pixel copy.</li><li>The recorded plot comparison was run on the funnel.rma and funnel.default methods; funnel sends its input to those methods, and the comparison was not re-run on funnel itself.</li><li>Arguments in R&#x27;s signature but not in the Python signature: pch.fill. These may still be accepted as extra keyword arguments; that was not checked.</li><li>Digits of the axis labels: R drops trailing zeros from the axis labels only when digits is an R integer (2L gives -1, -0.5, 0) and keeps them when it is a double (digits=2 gives -1.00, -0.50, 0.00). Python follows the same rule. When digits is not given, R&#x27;s integer defaults are used (zeros dropped). A plain Python int that you pass (digits=1, digits=2) is read as an R double, as when an R user types digits=1, so the zeros are kept (-1.0, -0.5, 0.0); to get R&#x27;s 1L, pass a NumPy integer such as numpy.int32(1). The annotations are not affected, only the axis labels. This is a change of behaviour for calls that pass digits as a plain int: earlier builds of the Python version did not make the distinction, so such a call can now show different axis labels.</li></ul></dd>
<dt>What was recorded</dt><dd>The record lists gaps: funnel.mv only matches with R&#x27;s sigma2 (0.313243533, not the REML optimum) held fixed; free fit differs 2.5e-8. (recorded group &#x27;funnel.rma / funnel.default&#x27;: 28 (from the group&#x27;s own report only; not re-run when the comparison was recorded); R cases 28) <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/funnel.html">R <code>metafor</code>: <code>funnel</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/_funnel.py:31</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-forest">
<h3><code>forest</code> <span class="badge ok">Measured, 1 case set aside</span> <span class="badge nv">not confirmed yet</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>forest</code> &rarr; reference: <a href="reference/forest.html"><code>forest</code></a> <span class="badge ok" data-name="forest">Measured, 1 case set aside</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Returns a dictionary (whose entries can also be read as attributes, e.g. res.xlim), carrying the matplotlib figure and axes, in place of R&#x27;s invisibly returned list.</dd>
<dt>Behaviour differences</dt><dd><ul><li>One Python function, forest, covers R&#x27;s forest generic and its three methods: a fitted model goes to forest.rma, the result of cumul() to forest.cumul.rma, and a vector of estimates (with vi or sei, or with ci_lb and ci_ub) to forest.default.</li><li>Fits from rma_uni, rma_mh, rma_peto, rma_mv and selection models work; an rma.ls fit raises R&#x27;s error (&quot;Method not available for objects of class rma.ls&quot;). predstyle=&#x27;line&#x27;, &#x27;shade&#x27; and &#x27;dist&#x27; work; the preddist argument works (checked on fresh R cases, 1 December status record).</li><li>The plot is re-drawn with matplotlib, so it does not match R&#x27;s picture pixel for pixel; with draw=False the function only returns the numbers behind the plot. The record states: data and shapes agree with R, rendering is a re-draw, not a pixel copy.</li><li>The recorded plot comparison describes the forest.rma, forest.default and forest.cumul.rma methods; forest sends its input to them, and the comparison was not re-run on forest itself.</li><li>Digits of the axis labels: R drops trailing zeros from the axis labels only when digits is an R integer (2L gives -1, -0.5, 0) and keeps them when it is a double (digits=2 gives -1.00, -0.50, 0.00). Python follows the same rule. The default is an R-style integer 2 (zeros dropped), like R&#x27;s digits=2L. A plain Python int that you pass (digits=1, digits=2) is read as an R double, as when an R user types digits=1, so the zeros are kept (-1.0, -0.5, 0.0); to get R&#x27;s 1L, pass a NumPy integer such as numpy.int32(1). The annotations are not affected, only the axis labels. This is a change of behaviour for calls that pass digits as a plain int: earlier builds of the Python version did not make the distinction, so such a call can now show different axis labels.</li></ul></dd>
<dt>What was recorded</dt><dd>The record lists gaps: forest.mods2: R&#x27;s own fit error (cond ~5e5), Py 1.0e-10 abs, both closer to exact than R. (recorded group &#x27;forest.rma, forest.default&#x27;: 34 (from the group&#x27;s own report only; not re-run when the comparison was recorded); R cases 35) <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/forest.html">R <code>metafor</code>: <code>forest</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/_forest.py:60</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-forest-default">
<h3><code>forest.default</code> <span class="badge nv">NOT VERIFIED against R</span></h3>
<dl class="ev">
<dt>Name here</dt><dd>none (no function of this name here) &rarr; reference: <a href="reference/forest.html"><code>forest</code></a> <span class="badge ok" data-name="forest">Measured, 1 case set aside</span></dd>
<dt>Argument renames</dt><dd>none</dd>
<dt>How results differ</dt><dd>Handled by forest: a vector of estimates with vi or sei (or ci_lb and ci_ub) goes to the forest.default method. Returns a dictionary of plot data in place of R&#x27;s invisibly returned list.</dd>
<dt>Behaviour differences</dt><dd><ul><li>forest(yi, vi=vi), forest(yi, sei=sei) and forest(yi, ci_lb=lb, ci_ub=ub) each run (checked with live calls); there is no separate forest.default function to call.</li><li>Digits of the axis labels: R drops trailing zeros from the axis labels only when digits is an R integer (2L gives -1, -0.5, 0) and keeps them when it is a double (digits=2 gives -1.00, -0.50, 0.00). Python follows the same rule. The default is an R-style integer 2 (zeros dropped), like R&#x27;s digits=2L. A plain Python int that you pass (digits=1, digits=2) is read as an R double, as when an R user types digits=1, so the zeros are kept (-1.0, -0.5, 0.0); to get R&#x27;s 1L, pass a NumPy integer such as numpy.int32(1). The annotations are not affected, only the axis labels. This is a change of behaviour for calls that pass digits as a plain int: earlier builds of the Python version did not make the distinction, so such a call can now show different axis labels.</li></ul></dd>
<dt>What was recorded</dt><dd>not verified <span class="small">This R function itself has no comparison with R on record. The status next to each Python name above is that function's own status, which comes from its own record (a recorded group comparison or a translation test).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/forest.default.html">R <code>metafor</code>: <code>forest.default</code></a></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-forest-rma">
<h3><code>forest.rma</code> <span class="badge ok">Measured, 1 case set aside</span> <span class="badge nv">not confirmed yet</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>forest</code> &rarr; reference: <a href="reference/forest.html"><code>forest</code></a> <span class="badge ok" data-name="forest">Measured, 1 case set aside</span></dd>
<dt>Argument renames</dt><dd><code>ilab.lab</code> is <code>ilab_lab</code> here; <code>ilab.xpos</code> is <code>ilab_xpos</code> here; <code>ilab.pos</code> is <code>ilab_pos</code> here; <code>cex.lab</code> is <code>cex_lab</code> here; <code>cex.axis</code> is <code>cex_axis</code> here</dd>
<dt>How results differ</dt><dd>Returns a dictionary (whose entries can also be read as attributes, e.g. res.xlim), carrying the matplotlib figure and axes, in place of R&#x27;s invisibly returned list.</dd>
<dt>Behaviour differences</dt><dd><ul><li>R&#x27;s forest.rma arguments ilab.lab, ilab.xpos, ilab.pos, cex.lab, cex.axis are written with underscores (listed under argument_renames).</li><li>Not available: preddist, and forest for rma.ls fits (R gives an error for these too).</li><li>Extra settings (textpos, top, rowadj, decreasing, at_lab, predtype, clim) are taken as keyword arguments.</li><li>The plot is re-drawn with matplotlib, so it does not match R&#x27;s picture pixel for pixel; with draw=False the function only returns the numbers behind the plot. The record states: data and shapes agree with R, rendering is a re-draw, not a pixel copy.</li><li>The recorded plot comparison describes the code of the forest methods, which the exported forest calls in this build; it was not re-run on the exported function.</li><li>Arguments in R&#x27;s signature but not in the Python signature: preddist, predlim, fonts. These may still be accepted as extra keyword arguments; that was not checked.</li><li>Digits of the axis labels: R drops trailing zeros from the axis labels only when digits is an R integer (2L gives -1, -0.5, 0) and keeps them when it is a double (digits=2 gives -1.00, -0.50, 0.00). Python follows the same rule. The default is an R-style integer 2 (zeros dropped), like R&#x27;s digits=2L. A plain Python int that you pass (digits=1, digits=2) is read as an R double, as when an R user types digits=1, so the zeros are kept (-1.0, -0.5, 0.0); to get R&#x27;s 1L, pass a NumPy integer such as numpy.int32(1). The annotations are not affected, only the axis labels. This is a change of behaviour for calls that pass digits as a plain int: earlier builds of the Python version did not make the distinction, so such a call can now show different axis labels.</li></ul></dd>
<dt>What was recorded</dt><dd>The record lists gaps: forest.mods2: R&#x27;s own fit error (cond ~5e5), Py 1.0e-10 abs, both closer to exact than R. (recorded group &#x27;forest.rma, forest.default&#x27;: 34 (from the group&#x27;s own report only; not re-run when the comparison was recorded); R cases 35) <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/forest.rma.html">R <code>metafor</code>: <code>forest.rma</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/_forest.py:60</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-forest-cumul-rma">
<h3><code>forest.cumul.rma</code> <span class="badge ok">Measured, 1 case set aside</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>forest.cumul.rma</code> &rarr; reference: <a href="reference/forest.html"><code>forest</code></a> <span class="badge ok" data-name="forest">Measured, 1 case set aside</span></dd>
<dt>Argument renames</dt><dd><code>ilab.lab</code> is <code>ilab_lab</code> here; <code>ilab.xpos</code> is <code>ilab_xpos</code> here; <code>ilab.pos</code> is <code>ilab_pos</code> here; <code>cex.lab</code> is <code>cex_lab</code> here; <code>cex.axis</code> is <code>cex_axis</code> here</dd>
<dt>How results differ</dt><dd>Returns a dictionary (whose entries can also be read as attributes, e.g. res.xlim), carrying the matplotlib figure and axes, in place of R&#x27;s invisibly returned list.</dd>
<dt>Behaviour differences</dt><dd><ul><li>In this build, forest() sends the result of cumul() to the forest.cumul.rma method, as R does; the method has no exported name of its own.</li><li>The plot is re-drawn with matplotlib, so it does not match R&#x27;s picture pixel for pixel; with draw=False the function only returns the numbers behind the plot. The record states: data and shapes agree with R, rendering is a re-draw, not a pixel copy.</li><li>Arguments in R&#x27;s signature but not in the Python signature: fonts. These may still be accepted as extra keyword arguments; that was not checked.</li><li>Digits of the axis labels: R drops trailing zeros from the axis labels only when digits is an R integer (2L gives -1, -0.5, 0) and keeps them when it is a double (digits=2 gives -1.00, -0.50, 0.00). Python follows the same rule. The default is an R-style integer 2 (zeros dropped), like R&#x27;s digits=2L. A plain Python int that you pass (digits=1, digits=2) is read as an R double, as when an R user types digits=1, so the zeros are kept (-1.0, -0.5, 0.0); to get R&#x27;s 1L, pass a NumPy integer such as numpy.int32(1). The annotations are not affected, only the axis labels. This is a change of behaviour for calls that pass digits as a plain int: earlier builds of the Python version did not make the distinction, so such a call can now show different axis labels.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded group &#x27;cumul data, plot.cumul, forest.cumul&#x27;: 12 (from the group&#x27;s own report only; not re-run when the comparison was recorded); R cases 12) <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/forest.cumul.rma.html">R <code>metafor</code>: <code>forest.cumul.rma</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/forest_plot.py:1399</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-addpoly">
<h3><code>addpoly</code> <span class="badge ok">Measured, 1 case set aside</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>addpoly</code> &rarr; reference: <a href="reference/addpoly.html"><code>addpoly</code></a> <span class="badge ok" data-name="addpoly">Measured, 1 case set aside</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Returns a dictionary of plot data with no R-style entries (R returns nothing useful); it carries the drawing record (trace), and fig/ax when drawn.</dd>
<dt>Behaviour differences</dt><dd><ul><li>One Python function dispatches on the argument like R&#x27;s generic: an rma fit goes to addpoly.rma, a predict() result to addpoly.predict.rma, anything else to addpoly.default.</li><li>addpoly.default needs the trace of an existing forest plot (argument &#x27;trace&#x27;); without it a ValueError is raised.</li><li>Not available: predstyle=&#x27;dist&#x27; and preddist, predtail, predstyle=&#x27;shade&#x27; with a transformation.</li><li>The plot is re-drawn with matplotlib, so it does not match R&#x27;s picture pixel for pixel; with draw=False the function only returns the numbers behind the plot. The record states: data and shapes agree with R, rendering is a re-draw, not a pixel copy.</li></ul></dd>
<dt>What was recorded</dt><dd>The record lists gaps: dist/preddist were not implemented when this was recorded; they are now, and were checked on fresh R cases (1 December status record). (recorded group &#x27;addpoly (default, rma, predict)&#x27;: 6 (from the group&#x27;s own report only; not re-run when the comparison was recorded); R cases 6) <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/addpoly.html">R <code>metafor</code>: <code>addpoly</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/addpoly_plot.py:444</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-addpoly-default">
<h3><code>addpoly.default</code> <span class="badge ok">Measured, 1 case set aside</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>addpoly.default</code> &rarr; reference: <a href="reference/addpoly.html"><code>addpoly</code></a> <span class="badge ok" data-name="addpoly">Measured, 1 case set aside</span></dd>
<dt>Argument renames</dt><dd><code>ci.lb</code> is <code>ci_lb</code> here; <code>ci.ub</code> is <code>ci_ub</code> here; <code>pi.lb</code> is <code>pi_lb</code> here; <code>pi.ub</code> is <code>pi_ub</code> here</dd>
<dt>How results differ</dt><dd>Returns a dictionary (whose entries can also be read as attributes, e.g. res.xlim), carrying the matplotlib figure and axes, in place of R&#x27;s invisibly returned list.</dd>
<dt>Behaviour differences</dt><dd><ul><li>R&#x27;s pi.lb/pi.ub attributes are given as separate keyword arguments (pi_se, pi_dist, pi_ddf, pi_level). cr_lb and cr_ub are accepted as old names.</li><li>Requires trace= of an existing forest plot.</li><li>Not exported under a name of its own; call it through addpoly(), as in R.</li><li>The plot is re-drawn with matplotlib, so it does not match R&#x27;s picture pixel for pixel; with draw=False the function only returns the numbers behind the plot. The record states: data and shapes agree with R, rendering is a re-draw, not a pixel copy.</li></ul></dd>
<dt>What was recorded</dt><dd>The record lists gaps: dist/preddist were not implemented when this was recorded; they are now, and were checked on fresh R cases (1 December status record). (recorded group &#x27;addpoly (default, rma, predict)&#x27;: 6 (from the group&#x27;s own report only; not re-run when the comparison was recorded); R cases 6) <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/addpoly.default.html">R <code>metafor</code>: <code>addpoly.default</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/addpoly_plot.py:38</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-addpoly-rma">
<h3><code>addpoly.rma</code> <span class="badge ok">Measured, 1 case set aside</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>addpoly.rma</code> &rarr; reference: <a href="reference/addpoly.html"><code>addpoly</code></a> <span class="badge ok" data-name="addpoly">Measured, 1 case set aside</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Returns a dictionary (whose entries can also be read as attributes, e.g. res.xlim), carrying the matplotlib figure and axes, in place of R&#x27;s invisibly returned list.</dd>
<dt>Behaviour differences</dt><dd><ul><li>Requires trace= of an existing forest plot. Not exported in __all__; call it through addpoly().</li><li>Not available: predstyle=&#x27;dist&#x27; and preddist.</li><li>The plot is re-drawn with matplotlib, so it does not match R&#x27;s picture pixel for pixel; with draw=False the function only returns the numbers behind the plot. The record states: data and shapes agree with R, rendering is a re-draw, not a pixel copy.</li></ul></dd>
<dt>What was recorded</dt><dd>The record lists gaps: dist/preddist were not implemented when this was recorded; they are now, and were checked on fresh R cases (1 December status record). (recorded group &#x27;addpoly (default, rma, predict)&#x27;: 6 (from the group&#x27;s own report only; not re-run when the comparison was recorded); R cases 6) <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/addpoly.rma.html">R <code>metafor</code>: <code>addpoly.rma</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/addpoly_plot.py:386</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-addpoly-predict-rma">
<h3><code>addpoly.predict.rma</code> <span class="badge ok">Measured, 1 case set aside</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>addpoly.predict.rma</code> &rarr; reference: <a href="reference/addpoly.html"><code>addpoly</code></a> <span class="badge ok" data-name="addpoly">Measured, 1 case set aside</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Returns a dictionary (whose entries can also be read as attributes, e.g. res.xlim), carrying the matplotlib figure and axes, in place of R&#x27;s invisibly returned list.</dd>
<dt>Behaviour differences</dt><dd><ul><li>Requires trace= of an existing forest plot. Not exported in __all__; call it through addpoly().</li><li>Not available: predstyle=&#x27;dist&#x27; and preddist.</li><li>The plot is re-drawn with matplotlib, so it does not match R&#x27;s picture pixel for pixel; with draw=False the function only returns the numbers behind the plot. The record states: data and shapes agree with R, rendering is a re-draw, not a pixel copy.</li></ul></dd>
<dt>What was recorded</dt><dd>The record lists gaps: dist/preddist were not implemented when this was recorded; they are now, and were checked on fresh R cases (1 December status record). (recorded group &#x27;addpoly (default, rma, predict)&#x27;: 6 (from the group&#x27;s own report only; not re-run when the comparison was recorded); R cases 6) <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/addpoly.predict.rma.html">R <code>metafor</code>: <code>addpoly.predict.rma</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/addpoly_plot.py:420</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-regplot">
<h3><code>regplot</code> <span class="badge ok">Measured, 2 cases set aside</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>regplot</code> &rarr; reference: <a href="reference/regplot.html"><code>regplot</code></a> <span class="badge ok" data-name="regplot">Measured, 2 cases set aside</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Returns a dictionary (whose entries can also be read as attributes, e.g. res.xlim), carrying the matplotlib figure and axes, in place of R&#x27;s invisibly returned list.</dd>
<dt>Behaviour differences</dt><dd><ul><li>Only rma.uni fits work. pred= cannot be a predict() object (use True/False).</li><li>The Python signature adds grep, fixed, at_lab and draw/ax arguments.</li><li>The plot is re-drawn with matplotlib, so it does not match R&#x27;s picture pixel for pixel; with draw=False the function only returns the numbers behind the plot. The record states: data and shapes agree with R, rendering is a re-draw, not a pixel copy.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded group &#x27;regplot&#x27;: 8 (from the group&#x27;s own report only; not re-run when the comparison was recorded); R cases 8) <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/regplot.html">R <code>metafor</code>: <code>regplot</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/regression_plot.py:51</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-baujat">
<h3><code>baujat</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>baujat</code> &rarr; reference: <a href="reference/baujat.html"><code>baujat</code></a> <span class="badge ok" data-name="baujat">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Returns a dictionary (whose entries can also be read as attributes, e.g. res.xlim), carrying the matplotlib figure and axes, in place of R&#x27;s invisibly returned list.</dd>
<dt>Behaviour differences</dt><dd><ul><li>The progbar argument is in the Python signature (default False); no progress bar is drawn.</li><li>baujat for rma_mh fits with person-time measures was recorded as not available; a test call with measure IRR now runs, and the 1 December status record lists person-time measures as independently checked on fresh R cases.</li><li>The plot is re-drawn with matplotlib, so it does not match R&#x27;s picture pixel for pixel; with draw=False the function only returns the numbers behind the plot. The record states: data and shapes agree with R, rendering is a re-draw, not a pixel copy.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded group &#x27;baujat&#x27;: 8 (from the group&#x27;s own report only; not re-run when the comparison was recorded); R cases 8) <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/baujat.html">R <code>metafor</code>: <code>baujat</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/baujat_plot.py:50</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-labbe">
<h3><code>labbe</code> <span class="badge ok">Measured, 2 cases set aside</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>labbe</code> &rarr; reference: <a href="reference/labbe.html"><code>labbe</code></a> <span class="badge ok" data-name="labbe">Measured, 2 cases set aside</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Returns a dictionary (whose entries can also be read as attributes, e.g. res.xlim), carrying the matplotlib figure and axes, in place of R&#x27;s invisibly returned list.</dd>
<dt>Behaviour differences</dt><dd><ul><li>labbe(ci=, pi=) works for rma.uni fits only.</li><li>The Python signature adds llim, addyi and addvi.</li><li>The plot is re-drawn with matplotlib, so it does not match R&#x27;s picture pixel for pixel; with draw=False the function only returns the numbers behind the plot. The record states: data and shapes agree with R, rendering is a re-draw, not a pixel copy.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded group &#x27;labbe&#x27;: 7 (from the group&#x27;s own report only; not re-run when the comparison was recorded); R cases 7) <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/labbe.html">R <code>metafor</code>: <code>labbe</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/labbe_plot.py:32</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-radial">
<h3><code>radial</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>radial</code> &rarr; reference: <a href="reference/radial.html"><code>radial</code></a> <span class="badge ok" data-name="radial">Measured</span></dd>
<dt>Argument renames</dt><dd><code>arc.res</code> is <code>arc_res</code> here; <code>cex.lab</code> is <code>cex_lab</code> here; <code>cex.axis</code> is <code>cex_axis</code> here</dd>
<dt>How results differ</dt><dd>Returns a dictionary (whose entries can also be read as attributes, e.g. res.xlim), carrying the matplotlib figure and axes, in place of R&#x27;s invisibly returned list.</dd>
<dt>Behaviour differences</dt><dd><ul><li>Only rma.uni, rma.mh and rma.peto fits work. The recorded comparison notes that a fit with moderators is an error in R as well.</li><li>R&#x27;s arc.res is written arc_res.</li><li>The plot is re-drawn with matplotlib, so it does not match R&#x27;s picture pixel for pixel; with draw=False the function only returns the numbers behind the plot. The record states: data and shapes agree with R, rendering is a re-draw, not a pixel copy.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded group &#x27;radial (uni, mh, peto; mods = R error)&#x27;: 9 (from the group&#x27;s own report only; not re-run when the comparison was recorded); R cases 9) <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/radial.html">R <code>metafor</code>: <code>radial</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/radial_plot.py:18</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-llplot">
<h3><code>llplot</code> <span class="badge ok">Measured, 17 cases set aside</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>llplot</code> &rarr; reference: <a href="reference/llplot.html"><code>llplot</code></a> <span class="badge ok" data-name="llplot">Measured, 17 cases set aside</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Returns a dictionary (whose entries can also be read as attributes, e.g. res.xlim), carrying the matplotlib figure and axes, in place of R&#x27;s invisibly returned list.</dd>
<dt>Behaviour differences</dt><dd><ul><li>R arguments are the same except that the Python version adds onlyo1, addyi and addvi.</li><li>The Peto, RR and RD cases raise errors in R itself and are not part of the comparison.</li><li>The plot is re-drawn with matplotlib, so it does not match R&#x27;s picture pixel for pixel; with draw=False the function only returns the numbers behind the plot. The record states: data and shapes agree with R, rendering is a re-draw, not a pixel copy.</li></ul></dd>
<dt>What was recorded</dt><dd>The record lists gaps: llplot.OR: Py 3.3e-10 rel; llplot.OR.scale: Py 1.9e-10. R&#x27;s BiasedUrn dFNCHypergeo rounding; both implementations agree with 40-digit mpmath to 1e-15. (recorded group &#x27;llplot (GEN, OR; PETO/RR/RD = R errors)&#x27;: 5 (from the group&#x27;s own report only; not re-run when the comparison was recorded); R cases 7) <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/llplot.html">R <code>metafor</code>: <code>llplot</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/likelihood_plot.py:58</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-gosh">
<h3><code>gosh</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>gosh</code> &rarr; reference: <a href="reference/gosh.html"><code>gosh</code></a> <span class="badge ok" data-name="gosh">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Returns a Gosh object (a dictionary) holding all subset fits, as R returns a list of class gosh.rma.</dd>
<dt>Behaviour differences</dt><dd><ul><li>R draws random subsets when there are more than 10^6; they depend on R&#x27;s random number generator. This record said that case raised an error; random subsets are implemented now with a translation of R&#x27;s generator and are identical to R&#x27;s on fresh cases (arm64 and x86-64, second check, 1 December). parallel runs use worker processes; gosh(time=TRUE) and the progress bar are absent. A fast=True switch is added (closed forms for weighted intercept-only FE and DL models).</li><li>For the DL refit, Python&#x27;s heterogeneity H2 differs from R for 36 of 511 subsets (R uses Q/(k-1)).</li><li>rma.mh and rma.peto fits need the stored data (x.outdat_f).</li><li>progbar, parallel, ncpus and cl are in the Python signature now. Not in the signature: time (gosh(time=TRUE) is absent).</li></ul></dd>
<dt>What was recorded</dt><dd>The record lists gaps: Python refit H2 differs from R for 36 of 511 DL subsets (R uses Q/(k-1)); random subsets and the mods pairs layout were not implemented when this was recorded; random subsets are now identical to R&#x27;s (second check, 1 December). (recorded group &#x27;gosh + plot.gosh&#x27;: 7 (from the group&#x27;s own report only; not re-run when the comparison was recorded); R cases 7) <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/gosh.html">R <code>metafor</code>: <code>gosh</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/gosh_plot.py:81</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-plot-gosh-rma">
<h3><code>plot.gosh.rma</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>plot_gosh</code> &rarr; reference: <a href="reference/plot_gosh.html"><code>plot_gosh</code></a> <span class="badge ok" data-name="plot_gosh">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Returns a dictionary (whose entries can also be read as attributes, e.g. res.xlim), carrying the matplotlib figure and axes, in place of R&#x27;s invisibly returned list.</dd>
<dt>Behaviour differences</dt><dd><ul><li>plot with trim= and the pairs display for models with moderators were recorded as not available; both run now (4 fresh R cases equal R, 1 December status record: trim, pairs display, extra arguments). main is not drawn on the pairs display.</li><li>The plot is re-drawn with matplotlib, so it does not match R&#x27;s picture pixel for pixel; with draw=False the function only returns the numbers behind the plot. The record states: data and shapes agree with R, rendering is a re-draw, not a pixel copy.</li></ul></dd>
<dt>What was recorded</dt><dd>The record lists gaps: Python refit H2 differs from R for 36 of 511 DL subsets (R uses Q/(k-1)); random subsets and the mods pairs layout were not implemented when this was recorded; they are now (second check, 1 December). (recorded group &#x27;gosh + plot.gosh&#x27;: 7 (from the group&#x27;s own report only; not re-run when the comparison was recorded); R cases 7) <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/plot.gosh.rma.html">R <code>metafor</code>: <code>plot.gosh.rma</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/gosh_plot.py:159</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-plot-permutest-rma-uni">
<h3><code>plot.permutest.rma.uni</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>plot_permutest</code> &rarr; reference: <a href="reference/plot_permutest.html"><code>plot_permutest</code></a> <span class="badge ok" data-name="plot_permutest">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Returns a dictionary (whose entries can also be read as attributes), carrying the matplotlib figure and axes, in place of R&#x27;s invisibly returned list.</dd>
<dt>Behaviour differences</dt><dd><ul><li>This row said that no plot method for the permutest result was found; plot_permutest exists and runs on a permutest result (a test call with draw=False returned plot data). The 1 December status record lists it as Done: tested on R&#x27;s own permutest objects, end to end only for exact DL fits.</li><li>The plot is re-drawn with matplotlib, so it does not match R&#x27;s picture pixel for pixel.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (the 1 December status record lists it as Done; this record has no case count of its own; tested on R&#x27;s own permutest objects; end to end only for exact DL fits) <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/plot.permutest.rma.uni.html">R <code>metafor</code>: <code>plot.permutest.rma.uni</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/tr_missing_plot_methods.py:387</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-plot-rma">
<h3><code>plot.rma</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>plot_rma</code> &rarr; reference: <a href="reference/plot_rma.html"><code>plot_rma</code></a> <span class="badge ok" data-name="plot_rma">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Returns a dictionary (whose entries can also be read as attributes, e.g. res.xlim), carrying the matplotlib figure and axes, in place of R&#x27;s invisibly returned list.</dd>
<dt>Behaviour differences</dt><dd><ul><li>A single plot_rma function covers R&#x27;s plot.rma.uni, plot.rma.mh and plot.rma.peto; models with moderators work for rma.uni only.</li><li>The qqplot panel exists only in Python&#x27;s record (the comparison notes it as Python only).</li><li>The plot is re-drawn with matplotlib, so it does not match R&#x27;s picture pixel for pixel; with draw=False the function only returns the numbers behind the plot. The record states: data and shapes agree with R, rendering is a re-draw, not a pixel copy.</li></ul></dd>
<dt>What was recorded</dt><dd>The record lists gaps: qqplot panel only in Python. (recorded group &#x27;plot.rma.uni / mh / peto&#x27;: 6 (from the group&#x27;s own report only; not re-run when the comparison was recorded); R cases 6) <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>In the source</dt><dd><code>src/metafor/rma_plot.py:53</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-plot-cumul-rma">
<h3><code>plot.cumul.rma</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>plot_cumul</code> &rarr; reference: <a href="reference/plot_cumul.html"><code>plot_cumul</code></a> <span class="badge ok" data-name="plot_cumul">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Returns a dictionary (whose entries can also be read as attributes, e.g. res.xlim), carrying the matplotlib figure and axes, in place of R&#x27;s invisibly returned list.</dd>
<dt>Behaviour differences</dt><dd><ul><li>The cumulative results can be computed for rma.uni, rma.mh and rma.peto fits only (for the latter two, the stored data x.outdat_f is needed).</li><li>The plot is re-drawn with matplotlib, so it does not match R&#x27;s picture pixel for pixel; with draw=False the function only returns the numbers behind the plot. The record states: data and shapes agree with R, rendering is a re-draw, not a pixel copy.</li><li>Digits of the axis labels: R drops trailing zeros from the axis labels only when digits is an R integer (2L gives -1, -0.5, 0) and keeps them when it is a double (digits=2 gives -1.00, -0.50, 0.00). Python follows the same rule. When digits is not given, R&#x27;s integer defaults are used (zeros dropped). A plain Python int that you pass (digits=1, digits=2) is read as an R double, as when an R user types digits=1, so the zeros are kept (-1.0, -0.5, 0.0); to get R&#x27;s 1L, pass a NumPy integer such as numpy.int32(1). The annotations are not affected, only the axis labels. This is a change of behaviour for calls that pass digits as a plain int: earlier builds of the Python version did not make the distinction, so such a call can now show different axis labels.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded group &#x27;cumul data, plot.cumul, forest.cumul&#x27;: 12 (from the group&#x27;s own report only; not re-run when the comparison was recorded); R cases 12) <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/plot.cumul.rma.html">R <code>metafor</code>: <code>plot.cumul.rma</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/cumul_plot.py:194</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-plot-infl-rma-uni">
<h3><code>plot.infl.rma.uni</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>plot_infl</code> &rarr; reference: <a href="reference/plot_infl.html"><code>plot_infl</code></a> <span class="badge ok" data-name="plot_infl">Measured</span></dd>
<dt>Argument renames</dt><dd><code>slab.style</code> is <code>slab_style</code> here; <code>bg.infl</code> is <code>bg_infl</code> here; <code>col.na</code> is <code>col_na</code> here</dd>
<dt>How results differ</dt><dd>Returns a dictionary (whose entries can also be read as attributes, e.g. res.xlim), carrying the matplotlib figure and axes, in place of R&#x27;s invisibly returned list.</dd>
<dt>Behaviour differences</dt><dd><ul><li>slab.style, bg.infl and col.na are written with underscores.</li><li>The plot is re-drawn with matplotlib, so it does not match R&#x27;s picture pixel for pixel; with draw=False the function only returns the numbers behind the plot. The record states: data and shapes agree with R, rendering is a re-draw, not a pixel copy.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded group &#x27;plot.infl.rma.uni&#x27;: 6 (from the group&#x27;s own report only; not re-run when the comparison was recorded); R cases 6) <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/plot.infl.rma.uni.html">R <code>metafor</code>: <code>plot.infl.rma.uni</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/influence_plot.py:46</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-plot-profile-rma">
<h3><code>plot.profile.rma</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>plot_profile</code> &rarr; reference: <a href="reference/plot_profile.html"><code>plot_profile</code></a> <span class="badge ok" data-name="plot_profile">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Returns a dictionary (whose entries can also be read as attributes, e.g. res.xlim), carrying the matplotlib figure and axes, in place of R&#x27;s invisibly returned list.</dd>
<dt>Behaviour differences</dt><dd><ul><li>Plotting a profile of several components is not available.</li><li>The recorded comparison covers the plot half only; the profile computation itself is recorded separately (profile.rma.uni and profile.rma.mv: 30 of 30 cases, with an override at rtol 1e-5 for rma.mv).</li><li>The plot is re-drawn with matplotlib, so it does not match R&#x27;s picture pixel for pixel; with draw=False the function only returns the numbers behind the plot. The record states: data and shapes agree with R, rendering is a re-draw, not a pixel copy.</li></ul></dd>
<dt>What was recorded</dt><dd>The record lists gaps: the plotting step matched R in 2 of 2 recorded cases; the profile calculation that feeds the plot is recorded separately (profile: 30 of 30 cases, with profile plots listed as NOT VERIFIED), so the plot as a whole is not verified. (recorded group &#x27;plot.profile&#x27;: 2 (from the group&#x27;s own report only; not re-run when the comparison was recorded); R cases 2) <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/profile.rma.html">R <code>metafor</code>: <code>plot.profile.rma</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/profile_plot.py:24</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-plot-rma-uni-selmodel">
<h3><code>plot.rma.uni.selmodel</code> <span class="badge ok">Measured, 6 cases set aside</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>plot_selmodel</code> &rarr; reference: <a href="reference/plot_selmodel.html"><code>plot_selmodel</code></a> <span class="badge ok" data-name="plot_selmodel">Measured, 6 cases set aside</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Returns a dictionary of plot data, in place of R&#x27;s invisibly returned list.</dd>
<dt>Behaviour differences</dt><dd><ul><li>This row said that no plot method for selection-model fits was found; plot_selmodel exists. The 1 December status record lists it as Done, independently checked on 4 fresh R cases from Python&#x27;s own fit (8e-10 or better); ci=&#x27;boot&#x27; was not checked afresh.</li><li>The plot is re-drawn with matplotlib, so it does not match R&#x27;s picture pixel for pixel.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (4 fresh R cases, 1 December status record) <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/plot.rma.uni.selmodel.html">R <code>metafor</code>: <code>plot.rma.uni.selmodel</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/tr_selmodel_confint_plot.py:370</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-plot-vif-rma">
<h3><code>plot.vif.rma</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>plot_vif</code> &rarr; reference: <a href="reference/plot_vif.html"><code>plot_vif</code></a> <span class="badge ok" data-name="plot_vif">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Returns a dictionary of plot data, in place of R&#x27;s invisibly returned list.</dd>
<dt>Behaviour differences</dt><dd><ul><li>This row said that no plot method for vif results was found; plot_vif exists. The 1 December status record lists it as Done, independently checked on 3 fresh R cases with Python&#x27;s own vif(sim=).</li><li>The plot is re-drawn with matplotlib, so it does not match R&#x27;s picture pixel for pixel.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (3 fresh R cases, 1 December status record) <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/plot.vif.rma.html">R <code>metafor</code>: <code>plot.vif.rma</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/tr_missing_plot_methods.py:625</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-qqnorm-rma">
<h3><code>qqnorm.rma</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>qqnorm</code> &rarr; reference: <a href="reference/qqnorm.html"><code>qqnorm</code></a> <span class="badge ok" data-name="qqnorm">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Returns a dictionary (whose entries can also be read as attributes, e.g. res.xlim), carrying the matplotlib figure and axes, in place of R&#x27;s invisibly returned list.</dd>
<dt>Behaviour differences</dt><dd><ul><li>envelope=TRUE (the pseudo confidence envelope) was not available when this record was written because it relies on R&#x27;s random number generator; it works now with a translation of R&#x27;s generator and equals R on 7 fresh cases with a new seed (to 6e-14; 1 December status record). The recorded comparison covers envelope=FALSE only. The Python default for envelope is None.</li><li>type=&#x27;rstudent&#x27; was recorded as not available for rma_mh and rma_peto fits; a test call on an rma_mh fit now returns plot data (not compared with R here).</li><li>R&#x27;s qqnorm methods for rma.glmm and rma.mv are &#x27;not currently implemented&#x27; in R itself; Python&#x27;s glmm result also reports the method as not available.</li><li>The plot is re-drawn with matplotlib, so it does not match R&#x27;s picture pixel for pixel; with draw=False the function only returns the numbers behind the plot. The record states: data and shapes agree with R, rendering is a re-draw, not a pixel copy.</li></ul></dd>
<dt>What was recorded</dt><dd>The record lists gaps: envelope=TRUE was not implemented when this was recorded; it is now (7 fresh R cases, 1 December status record). (recorded group &#x27;qqnorm (envelope=FALSE)&#x27;: 8 (from the group&#x27;s own report only; not re-run when the comparison was recorded); R cases 8) <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>In the source</dt><dd><code>src/metafor/qqnorm_plot.py:31</code></dd>
</dl>
</article>
```

## Publication Bias

```{raw} html
<p class="small">Entries in this section:</p><p class="anchors"><a href="#c-regtest"><code>regtest</code></a> &middot; <a href="#c-ranktest"><code>ranktest</code></a> &middot; <a href="#c-trimfill"><code>trimfill</code></a> &middot; <a href="#c-selmodel"><code>selmodel</code></a> &middot; <a href="#c-hc"><code>hc</code></a> &middot; <a href="#c-fsn"><code>fsn</code></a> &middot; <a href="#c-tes"><code>tes</code></a></p>
```

```{raw} html
<article class="cmp" id="c-regtest">
<h3><code>regtest</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>regtest</code> &rarr; reference: <a href="reference/regtest.html"><code>regtest</code></a> <span class="badge ok" data-name="regtest">Measured</span></dd>
<dt>Argument renames</dt><dd><code>ret.fit</code> is <code>ret_fit</code> here</dd>
<dt>How results differ</dt><dd>Returns a BiasResult object with fields est, ci_lb, ci_ub, zval, pval, dfs, ddf, fit, method, model, predictor, digits, ret_fit (the R names with dots changed to underscores). not confirmed in the code or reports read: how missing values are returned (R NA versus NaN or missing) and whether any index fields count from 0 or 1.</dd>
<dt>Behaviour differences</dt><dd><ul><li>The arguments subset and data are not in the Python signature, so rows cannot be selected or looked up by name from a data frame; pass the model or the vectors directly.</li><li>The argument ret.fit is written ret_fit because Python names cannot contain a dot.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance: group record for trimfill, regtest, ranktest, fsn, tes, hc, hettest and vif together: 603 R reference cases (51 of them R errors), 603 Python passes, no gaps reported for Python (recorded test report, re-run when recorded); no per-function breakdown; vif(sim) and vif(reestimate) on rma.mv not verified <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/regtest.html">R <code>metafor</code>: <code>regtest</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/bias_tests.py:455</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-ranktest">
<h3><code>ranktest</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>ranktest</code> &rarr; reference: <a href="reference/ranktest.html"><code>ranktest</code></a> <span class="badge ok" data-name="ranktest">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Returns a BiasResult object with fields tau, pval and digits. not confirmed in the code or reports read: how missing values are returned (R NA versus NaN or missing) and whether any index fields count from 0 or 1.</dd>
<dt>Behaviour differences</dt><dd><ul><li>The arguments subset and data are not in the Python signature; pass the model or the vectors directly.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance: group record for trimfill, regtest, ranktest, fsn, tes, hc, hettest and vif together: 603 R reference cases (51 of them R errors), 603 Python passes, no gaps reported for Python (recorded test report, re-run when recorded); no per-function breakdown; vif(sim) and vif(reestimate) on rma.mv not verified <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/ranktest.html">R <code>metafor</code>: <code>ranktest</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/bias_tests.py:627</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-trimfill">
<h3><code>trimfill (trimfill.rma.uni)</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>trimfill</code> &rarr; reference: <a href="reference/trimfill.html"><code>trimfill</code></a> <span class="badge ok" data-name="trimfill">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Returns an RmaUniTrimfill object, a subclass of the Python random-effects model class (R class rma.uni.trimfill, rma.uni, rma). Other field names were not compared one by one. not confirmed in the code or reports read: how missing values are returned (R NA versus NaN or missing) and whether any index fields count from 0 or 1.</dd>
<dt>Behaviour differences</dt><dd><ul><li>Only works on a model with no moderators; it raises an error otherwise, as R does.</li><li>It refuses models that came from rma.ls, robust, selmodel or a generic fit, and stops with an error when there is only one study.</li><li>Python is a single function; R has a generic function that dispatches on the model class.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance: group record for trimfill, regtest, ranktest, fsn, tes, hc, hettest and vif together: 603 R reference cases (51 of them R errors), 603 Python passes, no gaps reported for Python (recorded test report, re-run when recorded); no per-function breakdown; vif(sim) and vif(reestimate) on rma.mv not verified <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/trimfill.html">R <code>metafor</code>: <code>trimfill</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/bias_tests.py:299</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-selmodel">
<h3><code>selmodel (selmodel.rma.uni)</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>selmodel</code> &rarr; reference: <a href="reference/selmodel.html"><code>selmodel</code></a> <span class="badge ok" data-name="selmodel">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Returns an RmaUniSelmodel object with fields such as LRT, LRTdf, LRTp, LRT_tau2, LRTp_tau2, alternative and betaspec in addition to the usual model fields (R names with dots changed to underscores). not confirmed in the code or reports read: how missing values are returned (R NA versus NaN or missing) and whether any index fields count from 0 or 1.</dd>
<dt>Behaviour differences</dt><dd><ul><li>type=&#x27;stepcon&#x27; is fitted with a translation of Rsolnp::solnp (also optimizer=&#x27;solnp&#x27; for every type); when this record was written it was missing. The Nelder-Mead and nlminb optimisers, also listed here as missing then, have been added (nlminb is a translation of R&#x27;s <code>PORT</code> routine). Optimisers nloptr, alabama and constrOptim.nl for stepcon, other optimisers, and hesspack=&#x27;calculus&#x27;, are still not available. The 17 types fitted with the BFGS optimiser are available. Independent checks (new data sets, R run with two linear-algebra libraries): stepcon main fits equal R to about 1e-8 in the log-likelihood and 1e-5 in the estimates except in flat directions; the LRT.tau2 refit depends on the linear-algebra library and differs from R under both libraries in 2 of 14 new refits.</li><li>confint for a selmodel fit was not verified when this record was written; the 1 December status record lists confint.rma.uni.selmodel as Done (profile bounds compared at 1e-4 absolute).</li></ul></dd>
<dt>What was recorded</dt><dd>The record lists gaps: 212 R reference cases (35 of them R errors); Python passed 208; the 4 not matched were the Nelder-Mead, nlminb and stepcon optimiser cases that Python did not implement when this was recorded (all three have been added since). Tolerances in the report: beta and tau2 1e-7, delta 1e-6, Hessian-derived values 1e-5, with 19 per-case overrides (recorded test report, re-run when recorded) <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/selmodel.html">R <code>metafor</code>: <code>selmodel</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/_selmodel.py:529</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-hc">
<h3><code>hc (hc.rma.uni)</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>hc</code> &rarr; reference: <a href="reference/hc.html"><code>hc</code></a> <span class="badge ok" data-name="hc">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Returns a BiasResult object with fields beta, se, ci_lb, ci_ub, tau2 and method, plus the same quantities from the ordinary model under names ending in _rma (beta_rma, se_rma, ...). not confirmed in the code or reports read: how missing values are returned (R NA versus NaN or missing) and whether any index fields count from 0 or 1.</dd>
<dt>Behaviour differences</dt><dd><ul><li>In the Python signature transf defaults to False; in R it has no default value in the usage line. What happens with transf=True was not checked.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance: group record for trimfill, regtest, ranktest, fsn, tes, hc, hettest and vif together: 603 R reference cases (51 of them R errors), 603 Python passes, no gaps reported for Python (recorded test report, re-run when recorded); no per-function breakdown; vif(sim) and vif(reestimate) on rma.mv not verified <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/hc.html">R <code>metafor</code>: <code>hc</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/bias_tests.py:1172</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-fsn">
<h3><code>fsn</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>fsn</code> &rarr; reference: <a href="reference/fsn.html"><code>fsn</code></a> <span class="badge ok" data-name="fsn">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Returns a BiasResult object with fields fsnum, alpha, type, method, target, meanes, pval, tau2, est and their _fsn variants, plus ub_sign and digits. not confirmed in the code or reports read: how missing values are returned (R NA versus NaN or missing) and whether any index fields count from 0 or 1.</dd>
<dt>Behaviour differences</dt><dd><ul><li>The arguments subset and data are not in the Python signature; pass the model or the vectors directly.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance: group record for trimfill, regtest, ranktest, fsn, tes, hc, hettest and vif together: 603 R reference cases (51 of them R errors), 603 Python passes, no gaps reported for Python (recorded test report, re-run when recorded); no per-function breakdown; vif(sim) and vif(reestimate) on rma.mv not verified <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/fsn.html">R <code>metafor</code>: <code>fsn</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/bias_tests.py:729</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-tes">
<h3><code>tes</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>tes</code> &rarr; reference: <a href="reference/tes.html"><code>tes</code></a> <span class="badge ok" data-name="tes">Measured</span></dd>
<dt>Argument renames</dt><dd><code>tes.alternative</code> is <code>tes_alternative</code> here; <code>tes.alpha</code> is <code>tes_alpha</code> here</dd>
<dt>How results differ</dt><dd>Returns a BiasResult object with fields k, O, E, OEratio, X2, pval, power, sig, theta, theta_lim, test, tes_alpha, tes_alternative, digits. not confirmed in the code or reports read: how missing values are returned (R NA versus NaN or missing) and whether any index fields count from 0 or 1.</dd>
<dt>Behaviour differences</dt><dd><ul><li>The arguments subset and data are not in the Python signature; pass the model or the vectors directly.</li><li>Argument names with dots are written with underscores.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance: group record for trimfill, regtest, ranktest, fsn, tes, hc, hettest and vif together: 603 R reference cases (51 of them R errors), 603 Python passes, no gaps reported for Python (recorded test report, re-run when recorded); no per-function breakdown; vif(sim) and vif(reestimate) on rma.mv not verified <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/tes.html">R <code>metafor</code>: <code>tes</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/bias_tests.py:1009</code></dd>
</dl>
</article>
```

## Inference Methods

```{raw} html
<p class="small">Entries in this section:</p><p class="anchors"><a href="#c-anova-rma"><code>anova.rma</code></a> &middot; <a href="#c-confint-rma"><code>confint.rma</code></a> &middot; <a href="#c-permutest"><code>permutest</code></a> &middot; <a href="#c-robust"><code>robust</code></a> &middot; <a href="#c-cumul"><code>cumul</code></a> &middot; <a href="#c-fitted-rma"><code>fitted.rma</code></a> &middot; <a href="#c-predict-rma"><code>predict.rma</code></a> &middot; <a href="#c-ranef"><code>ranef</code></a> &middot; <a href="#c-blup"><code>blup</code></a> &middot; <a href="#c-fitstats"><code>fitstats</code></a> &middot; <a href="#c-hettest"><code>hettest</code></a> &middot; <a href="#c-simulate-rma"><code>simulate.rma</code></a> &middot; <a href="#c-update-rma"><code>update.rma</code></a></p>
```

```{raw} html
<article class="cmp" id="c-anova-rma">
<h3><code>anova.rma</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>anova</code> &rarr; reference: <a href="reference/anova.html"><code>anova</code></a> <span class="badge ok" data-name="anova">Measured</span></dd>
<dt>Argument renames</dt><dd><code>object</code> is <code>x</code> here</dd>
<dt>How results differ</dt><dd>Returns a ListRma object with fields such as QM, QMdf, QMp, btt, k, p, m, test, type and digits (R class anova.rma). not confirmed in the code or reports read: how missing values are returned (R NA versus NaN or missing) and whether any index fields count from 0 or 1.</dd>
<dt>Behaviour differences</dt><dd><ul><li>The first argument is called x in Python and object in R; call it by position to be safe.</li><li>It is a plain function (<code>metafor</code>.anova), not a method that R picks from the class of the model.</li></ul></dd>
<dt>What was recorded</dt><dd>The record lists gaps: group record for the result methods (predict, confint, anova, coef, vcov, fitstats, ranef, blup, residuals, weights, influence): 1295 R cases, 1293 Python passes; the recorded gap is confint for rma.ls ML/REML (R stops at the edge of its search window or another local optimum, relative gap 1.8e-2); no per-function breakdown <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/anova.rma.html">R <code>metafor</code>: <code>anova.rma</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/uni_methods.py:1122</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-confint-rma">
<h3><code>confint.rma</code> <span class="badge ok">Measured, 10 cases set aside</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>confint</code> &rarr; reference: <a href="reference/confint.html"><code>confint</code></a> <span class="badge ok" data-name="confint">Measured, 10 cases set aside</span></dd>
<dt>Argument renames</dt><dd><code>object</code> is <code>x</code> here</dd>
<dt>How results differ</dt><dd>Returns a ListRma object with fields random, random_rows, random_cols, fixed_cols, ci_null, lb_sign, ub_sign, tau2_min and digits. not confirmed in the code or reports read: how missing values are returned (R NA versus NaN or missing) and whether any index fields count from 0 or 1.</dd>
<dt>Behaviour differences</dt><dd><ul><li>One function stands in for several R methods; whether it covers every model class (rma.glmm, rma.mv, rma.ls, selection model) was not confirmed here.</li><li>Python has an extra alpha argument, which R uses for rma.ls objects.</li><li>confint for a selection-model fit (confint.rma.uni.selmodel) was not verified against R.</li></ul></dd>
<dt>What was recorded</dt><dd>The record lists gaps: group record for the result methods (predict, confint, anova, coef, vcov, fitstats, ranef, blup, residuals, weights, influence): 1295 R cases, 1293 Python passes; the recorded gap is confint for rma.ls ML/REML (R stops at the edge of its search window or another local optimum, relative gap 1.8e-2); no per-function breakdown <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>In the source</dt><dd><code>src/metafor/uni_methods.py:950</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-permutest">
<h3><code>permutest (permutest.rma.uni, permutest.rma.ls)</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>permutest and permutest_ls</code> &rarr; reference: <a href="reference/permutest.html"><code>permutest</code></a> <span class="badge ok" data-name="permutest">Measured</span>, <a href="reference/permutest_ls.html"><code>permutest_ls</code></a> <span class="badge ok" data-name="permutest_ls">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>permutest returns a PermutestRmaUni object with fields such as QM, QMp, QM_perm, beta, se, zval, pval, ci_lb, ci_ub, beta_perm, zval_perm, exact, exact_iter, permci and digits. not confirmed in the code or reports read: how missing values are returned (R NA versus NaN or missing) and whether any index fields count from 0 or 1.</dd>
<dt>Behaviour differences</dt><dd><ul><li>The rma.ls version is a separate function, permutest_ls, rather than one function that picks the method from the model.</li><li>The progress bar is off by default in Python (progbar=False); in R it is on.</li><li>Python has an extra rng argument for supplying your own random number generator; without it Python follows R&#x27;s own random stream, as recorded in the report.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance for permutest on rma.uni: 50 R reference cases, 50 Python passes (exact, random with R&#x27;s own random numbers, permci). For permutest_ls the record lists gaps: 22 R cases, 18 Python passes; 4 cases (LSA6) differ because the rma.ls refits fail at different permutations, p-values differ by up to 14% (recorded test report, not re-run) Random numbers: permutest uses the code&#x27;s own copy of R&#x27;s generator, so a given seed reproduces R&#x27;s permutations; only if you pass rng= does it use NumPy&#x27;s generator, which does not match R. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/permutest.html">R <code>metafor</code>: <code>permutest</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/_permutest.py:90; src/metafor/permutest_location_scale.py:76</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-robust">
<h3><code>robust (robust.rma.uni, robust.rma.mv)</code> <span class="badge ok">Measured, 2 cases set aside</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>robust</code> &rarr; reference: <a href="reference/robust.html"><code>robust</code></a> <span class="badge ok" data-name="robust">Measured, 2 cases set aside</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Returns a RobustRmaUni object, a subclass of the Python random-effects model class, with the usual model fields plus cluster. not confirmed in the code or reports read: how missing values are returned (R NA versus NaN or missing) and whether any index fields count from 0 or 1. The class used for rma.mv input was not checked.</dd>
<dt>Behaviour differences</dt><dd><ul><li>In the Python signature cluster defaults to None; in R it has no default. What happens when it is left out was not checked.</li><li>Python has one function; R has separate methods for rma.uni and rma.mv fits.</li></ul></dd>
<dt>What was recorded</dt><dd>The record lists gaps: 192 R reference cases (9 of them R errors), 191 Python passes; the gaps are the M_assmod/CS/vcov=CR3 cases, where R stops with an error about a near-singular matrix (reciprocal condition number 1.25e-16 in R, 2.9e-16 in Python). Python suite counts depend on the SciPy version: 385 of 385 pass under SciPy 1.18, 44 rounding failures near 1e-10 under SciPy 1.16. print.robust.rma was not verified (recorded test report) <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/robust.html">R <code>metafor</code>: <code>robust</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/robust.py:20</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-cumul">
<h3><code>cumul (cumul.rma.uni, cumul.rma.mh, cumul.rma.peto)</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>cumul</code> &rarr; reference: <a href="reference/cumul.html"><code>cumul</code></a> <span class="badge ok" data-name="cumul">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Returns a ListRma object with fields k, estimate, se, zval, pval, ci_lb, ci_ub, Q, Qp, tau2, I2, H2, slab, ids, slab_null, order, digits, transf, level, test, measure. not confirmed in the code or reports read: how missing values are returned (R NA versus NaN or missing) and whether any index fields count from 0 or 1.</dd>
<dt>Behaviour differences</dt><dd><ul><li>Python has no progbar argument.</li><li>Python adds decreasing and na_action arguments; the R usage line does not list them. na_action (default None) overrides, for one call, the missing-value option the model was fitted with (see set_na_action).</li><li>Only works on models with no moderators and on rma.uni, rma.mh and rma.peto fits; other fits raise an error.</li><li>order must have one entry per row of the original data set (including rows with missing values).</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance as part of the influence family (hatvalues, weights, rstandard, rstudent, influence, cooks.distance, dfbetas, leave1out, cumul): 446 R cases for the whole group; the later re-run passed all (692 of 692 Python cases); an earlier run showed 3 failures and a cumul ci.ub gap of about 1.7e-9 with a badly conditioned moderator, which did not reproduce; no cumul-only count (recorded test report) Counts not reconciled: 446 R cases are recorded against 689 or 692 passes. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/cumul.html">R <code>metafor</code>: <code>cumul</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/influence_diagnostics.py:313</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-fitted-rma">
<h3><code>fitted.rma</code> <span class="badge nv">NOT VERIFIED against R</span> <span class="badge nv">not confirmed yet</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>fitted</code> &rarr; reference: <a href="reference/fitted.html"><code>fitted</code></a> <span class="badge ok" data-name="fitted">Measured</span></dd>
<dt>Argument renames</dt><dd><code>object</code> is <code>x</code> here</dd>
<dt>How results differ</dt><dd>Returns a NumPy array of fitted values, with rows that had missing data dropped; for an rma.ls model it returns a dict with entries location and scale. Whether R returns a named vector was not checked.</dd>
<dt>Behaviour differences</dt><dd><ul><li>The result has no study labels attached (a plain array), whereas R returns a named vector; this naming difference was not confirmed against R here.</li></ul></dd>
<dt>What was recorded</dt><dd>not verified (the recorded group for the result methods does not list fitted; no R comparison is recorded for it) <span class="small">This R function itself has no comparison with R on record. The status next to each Python name above is that function's own status, which comes from its own record (a recorded group comparison or a translation test).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/fitted.rma.html">R <code>metafor</code>: <code>fitted.rma</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/uni_methods.py:1479</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-predict-rma">
<h3><code>predict.rma</code> <span class="badge ok">Measured, 3 cases set aside</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>predict</code> &rarr; reference: <a href="reference/predict.html"><code>predict</code></a> <span class="badge ok" data-name="predict">Measured, 3 cases set aside</span></dd>
<dt>Argument renames</dt><dd><code>object</code> is <code>x</code> here; <code>tau2.levels</code> is <code>tau2_levels</code> here; <code>gamma2.levels</code> is <code>gamma2_levels</code> here</dd>
<dt>How results differ</dt><dd>Returns a ListRma object with fields pred, se, ci_lb, ci_ub, pi_lb, pi_ub, cr_lb, cr_ub, slab, digits, method, transf, pred_type, pi_dist, pi_se (R class list.rma). not confirmed in the code or reports read: how missing values are returned (R NA versus NaN or missing) and whether any index fields count from 0 or 1.</dd>
<dt>Behaviour differences</dt><dd><ul><li>One function covers both the ordinary and the rma.ls versions; the newscale and addz arguments only apply to rma.ls fits.</li></ul></dd>
<dt>What was recorded</dt><dd>The record lists gaps: group record for the result methods (predict, confint, anova, coef, vcov, fitstats, ranef, blup, residuals, weights, influence): 1295 R cases, 1293 Python passes; the recorded gap is confint for rma.ls ML/REML (R stops at the edge of its search window or another local optimum, relative gap 1.8e-2); no per-function breakdown <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/predict.rma.html">R <code>metafor</code>: <code>predict.rma</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/uni_methods.py:579</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-ranef">
<h3><code>ranef (ranef.rma.uni, ranef.rma.mv)</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>ranef</code> &rarr; reference: <a href="reference/ranef.html"><code>ranef</code></a> <span class="badge ok" data-name="ranef">Measured</span></dd>
<dt>Argument renames</dt><dd><code>object</code> is <code>x</code> here</dd>
<dt>How results differ</dt><dd>Returns a ListRma object with fields pred, se, pi_lb, pi_ub, slab and transf. not confirmed in the code or reports read: how missing values are returned (R NA versus NaN or missing) and whether any index fields count from 0 or 1.</dd>
<dt>Behaviour differences</dt><dd><ul><li>The Python signature has no digits argument and no ... argument, so extra arguments raise an error.</li><li>Whether Python handles rma.mv models here (R has a separate method with a verbose argument) was not confirmed.</li></ul></dd>
<dt>What was recorded</dt><dd>The record lists gaps: group record for the result methods (predict, confint, anova, coef, vcov, fitstats, ranef, blup, residuals, weights, influence): 1295 R cases, 1293 Python passes; the recorded gap is confint for rma.ls ML/REML (R stops at the edge of its search window or another local optimum, relative gap 1.8e-2); no per-function breakdown Note: for an rma_mv fit, ranef hands the fit to ranef_mv, and the rma_mv cases of the comparisons are counted for ranef_mv. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/ranef.html">R <code>metafor</code>: <code>ranef</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/uni_methods.py:377</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-blup">
<h3><code>blup (blup.rma.uni)</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>blup</code> &rarr; reference: <a href="reference/blup.html"><code>blup</code></a> <span class="badge ok" data-name="blup">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Returns a ListRma object with fields pred, se, pi_lb, pi_ub, slab and transf. not confirmed in the code or reports read: how missing values are returned (R NA versus NaN or missing) and whether any index fields count from 0 or 1.</dd>
<dt>Behaviour differences</dt><dd><ul><li>The Python signature has no digits argument and no ... argument, so extra arguments raise an error.</li></ul></dd>
<dt>What was recorded</dt><dd>The record lists gaps: group record for the result methods (predict, confint, anova, coef, vcov, fitstats, ranef, blup, residuals, weights, influence): 1295 R cases, 1293 Python passes; the recorded gap is confint for rma.ls ML/REML (R stops at the edge of its search window or another local optimum, relative gap 1.8e-2); no per-function breakdown <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/blup.html">R <code>metafor</code>: <code>blup</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/uni_methods.py:372</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-fitstats">
<h3><code>fitstats (fitstats.rma and the logLik, deviance, AIC, BIC, df.residual and nobs methods on the same help page)</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>fitstats; also deviance, nobs, df_residual</code> &rarr; reference: <a href="reference/fitstats.html"><code>fitstats</code></a> <span class="badge ok" data-name="fitstats">Measured</span>, <a href="reference/deviance.html"><code>deviance</code></a> <span class="badge ok" data-name="deviance">Measured</span>, <a href="reference/nobs.html"><code>nobs</code></a> <span class="badge ok" data-name="nobs">Measured</span>, <a href="reference/df_residual.html"><code>df_residual</code></a> <span class="badge ok" data-name="df_residual">Measured</span>, <a href="reference/logLik.html"><code>logLik</code></a> <span class="badge ok" data-name="logLik">Measured</span>, <a href="reference/AIC.html"><code>AIC</code></a> <span class="badge ok" data-name="AIC">Measured</span>, <a href="reference/BIC.html"><code>BIC</code></a> <span class="badge ok" data-name="BIC">Measured</span></dd>
<dt>Argument renames</dt><dd><code>object</code> is <code>x</code> here</dd>
<dt>How results differ</dt><dd>fitstats returns a plain dict {column name: {row name: value}} (columns ML or REML for one model, obj1, obj2, ... or the names given for several), with rows logLik, deviance, AIC, BIC, AICc; R returns a 5-row matrix. logLik, AIC and BIC are also exported (src/metafor/__init__.py:61); their signatures were not compared here. The native_signature lists only the four functions checked.</dd>
<dt>Behaviour differences</dt><dd><ul><li>Several models are passed as extra positional arguments and named with the names argument; R takes them through ... and names them from the call.</li><li>Results are a nested dict, not a matrix, so use dict indexing (result[&#x27;REML&#x27;][&#x27;AIC&#x27;]).</li></ul></dd>
<dt>What was recorded</dt><dd>For fitstats only, the record lists gaps (deviance, nobs, df_residual, logLik, AIC and BIC are not verified): group record for the result methods (predict, confint, anova, coef, vcov, fitstats, ranef, blup, residuals, weights, influence): 1295 R cases, 1293 Python passes; the recorded gap is confint for rma.ls ML/REML (R stops at the edge of its search window or another local optimum, relative gap 1.8e-2); no per-function breakdown Caution: Each of fitstats, logLik, deviance, AIC, BIC, nobs, df_residual and fitted has groups of its own in the recorded comparisons with R <code>metafor</code> 5.3-4: the methods comparison and the fits comparison (one group per function), and for fitstats, logLik, AIC and BIC also the comparison of predict, confint and the fit statistics on every model class; fitted also the comparison of residuals and influence. The counts are in the group lines of each page; an earlier version of this note said these names had no group result of their own, which was out of date. Besides those groups they were checked in one worked example (the REML example on the Examples pages): logLik and AIC as full-precision numbers, and the printed block (logLik, deviance, AIC, BIC, AICc) as R&#x27;s rounded printed text, which matches; nobs and df_residual were not checked there. A separate R 5.3-4 cross-check on simulated data (first run against R 5.0-1 and re-run against 5.3-4 with identical results; it is not one of the recorded test reports, so it does not change any status here) compared logLik, deviance, AIC, BIC, nobs, df_residual and fitted: 72 of 73 checks match, and the one left is fitted for an rma_mv ML fit (2.9e-8 relative). <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/fitstats.html">R <code>metafor</code>: <code>fitstats</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/uni_methods.py:1064; deviance src/metafor/uni_methods.py:1013; nobs src/metafor/uni_methods.py:1493; df_residual src/metafor/uni_methods.py:1488</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-hettest">
<h3><code>hettest</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>hettest</code> &rarr; reference: <a href="reference/hettest.html"><code>hettest</code></a> <span class="badge ok" data-name="hettest">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Returns a BiasResult object with fields statistic, df, pval, test, method, boot, iter, tau2i and digits. not confirmed in the code or reports read: how missing values are returned (R NA versus NaN or missing) and whether any index fields count from 0 or 1.</dd>
<dt>Behaviour differences</dt><dd><ul><li>The arguments subset and data are not in the Python signature; pass the model or the vectors directly.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance: group record for trimfill, regtest, ranktest, fsn, tes, hc, hettest and vif together: 603 R reference cases (51 of them R errors), 603 Python passes, no gaps reported for Python (recorded test report, re-run when recorded); no per-function breakdown; vif(sim) and vif(reestimate) on rma.mv not verified <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/hettest.html">R <code>metafor</code>: <code>hettest</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/bias_tests.py:1433</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-simulate-rma">
<h3><code>simulate.rma</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>simulate_rma</code> &rarr; reference: <a href="reference/simulate_rma.html"><code>simulate_rma</code></a> <span class="badge ok" data-name="simulate_rma">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Returns the new fit(s), as R does (return type not compared in this record).</dd>
<dt>Behaviour differences</dt><dd><ul><li>No generic simulate(): call simulate_rma(x, nsim, seed). The seed uses a translation of R&#x27;s generator. This row said that no such function was found; it exists and the 1 December status record lists it as Done (a naming difference only).</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (the 1 December status record lists it as Done; this record has no case count of its own; a naming difference) <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/simulate.rma.html">R <code>metafor</code>: <code>simulate.rma</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/tr_rma_model_object_utilities.py:602</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-update-rma">
<h3><code>update.rma</code> <span class="badge ok">Measured, 2 cases set aside</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>update_rma</code> &rarr; reference: <a href="reference/update_rma.html"><code>update_rma</code></a> <span class="badge ok" data-name="update_rma">Measured, 2 cases set aside</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Returns the new fit(s), as R does (return type not compared in this record).</dd>
<dt>Behaviour differences</dt><dd><ul><li>No generic update(): call update_rma(x, formula_, ...); it needs the stored call record of the fit. This row said that no such function was found; it exists and the 1 December status record lists it as Done (a naming difference only).</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (the 1 December status record lists it as Done; this record has no case count of its own; a naming difference) <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/update.rma.html">R <code>metafor</code>: <code>update.rma</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/tr_rma_model_object_utilities.py:518</code></dd>
</dl>
</article>
```

## Model Diagnostics

```{raw} html
<p class="small">Entries in this section:</p><p class="anchors"><a href="#c-cooks-distance-rma-uni-cooks-distance-rma-mv"><code>cooks.distance.rma.uni / cooks.distance.rma.mv</code></a> &middot; <a href="#c-dfbetas-rma-uni-dfbetas-rma-mv"><code>dfbetas.rma.uni / dfbetas.rma.mv</code></a> &middot; <a href="#c-hatvalues-rma-uni-hatvalues-rma-mv"><code>hatvalues.rma.uni / hatvalues.rma.mv</code></a> &middot; <a href="#c-influence-rma-uni"><code>influence.rma.uni</code></a> &middot; <a href="#c-leave1out"><code>leave1out</code></a> &middot; <a href="#c-residuals-rma"><code>residuals.rma</code></a> &middot; <a href="#c-rstandard-rma-uni-rma-mh-rma-peto-rma-mv"><code>rstandard.rma.uni / .rma.mh / .rma.peto / .rma.mv</code></a> &middot; <a href="#c-rstudent-rma-uni-rma-mh-rma-peto-rma-mv"><code>rstudent.rma.uni / .rma.mh / .rma.peto / .rma.mv</code></a> &middot; <a href="#c-vif-vif-rma"><code>vif / vif.rma</code></a> &middot; <a href="#c-weights-rma-uni-rma-mh-rma-peto-rma-mv-rma-glmm"><code>weights.rma.uni / .rma.mh / .rma.peto / .rma.mv / .rma.glmm</code></a></p>
```

```{raw} html
<article class="cmp" id="c-cooks-distance-rma-uni-cooks-distance-rma-mv">
<h3><code>cooks.distance.rma.uni / cooks.distance.rma.mv</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>cooks_distance</code> &rarr; reference: <a href="reference/cooks_distance.html"><code>cooks_distance</code></a> <span class="badge ok" data-name="cooks_distance">Measured</span></dd>
<dt>Argument renames</dt><dd><code>model</code> is <code>x</code> here</dd>
<dt>How results differ</dt><dd>R returns a named numeric vector (names are the study labels). Python returns a plain NumPy array without names; the labels are not attached. With the default option &#x27;na.omit&#x27; (see set_na_action) the array is shorter than the data, as in R. Missing is NaN, not NA.</dd>
<dt>Behaviour differences</dt><dd><ul><li>One function handles both single-level models (rma_uni) and multilevel models (rma_mv); R has two separate methods.</li><li>R&#x27;s progbar, parallel, ncpus and cl arguments do not exist; there is no progress bar and no parallel running.</li><li>btt (which coefficients enter the distance) is a named argument in Python; in R it is passed through &#x27;...&#x27; to influence().</li><li>Missing-value handling follows the module option set with set_na_action (default &#x27;na.omit&#x27;; read it with get_na_action), the counterpart of R&#x27;s options(&#x27;na.action&#x27;); the value in force when the model was fitted is stored on the fit and is the default here, and an na_action keyword (default None) overrides it for one call. Missing values are NaN in Python arrays and NA in R.</li></ul></dd>
<dt>What was recorded</dt><dd>The record lists gaps: group result for the influence family (rma.uni, mh, peto, mv), 446 R cases for the whole group, recorded as all matched (one report 689 pass / 3 fail, a later re-run 692 / 0; the two differ). Gaps: rma.mv with reestimate=TRUE needs a looser tolerance of 1e-4 (gap 2.7e-5); on one older comparison set influence ids for a subset fit differed (got 1,2,3 want 1,3,4) and leave1out results had no print method. Counts not reconciled: 446 R cases are recorded against 689 or 692 passes. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>In the source</dt><dd><code>src/metafor/influence_diagnostics.py:688</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-dfbetas-rma-uni-dfbetas-rma-mv">
<h3><code>dfbetas.rma.uni / dfbetas.rma.mv</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>dfbetas</code> &rarr; reference: <a href="reference/dfbetas.html"><code>dfbetas</code></a> <span class="badge ok" data-name="dfbetas">Measured</span></dd>
<dt>Argument renames</dt><dd><code>model</code> is <code>x</code> here</dd>
<dt>How results differ</dt><dd>R returns a list.rma data frame with one column per coefficient. Python returns a ListRma object that you read by key: one entry per coefficient (for example &#x27;intrcpt&#x27;, &#x27;X1&#x27;) plus &#x27;slab&#x27; (labels as strings) and &#x27;digits&#x27;. Column names are the model&#x27;s coefficient names.</dd>
<dt>Behaviour differences</dt><dd><ul><li>One function covers both rma_uni and rma_mv fits.</li><li>R&#x27;s progbar, parallel, ncpus and cl arguments are not available.</li><li>The result is a keyed object, not a data frame, so use result[&#x27;intrcpt&#x27;] rather than a column lookup on a data frame.</li><li>Missing-value handling follows the module option set with set_na_action (default &#x27;na.omit&#x27;; read it with get_na_action), the counterpart of R&#x27;s options(&#x27;na.action&#x27;); the value in force when the model was fitted is stored on the fit and is the default here, and an na_action keyword (default None) overrides it for one call. Missing values are NaN in Python arrays and NA in R.</li></ul></dd>
<dt>What was recorded</dt><dd>The record lists gaps: group result for the influence family (rma.uni, mh, peto, mv), 446 R cases for the whole group, recorded as all matched (one report 689 pass / 3 fail, a later re-run 692 / 0; the two differ). Gaps: rma.mv with reestimate=TRUE needs a looser tolerance of 1e-4 (gap 2.7e-5); on one older comparison set influence ids for a subset fit differed (got 1,2,3 want 1,3,4) and leave1out results had no print method. Counts not reconciled: 446 R cases are recorded against 689 or 692 passes. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>In the source</dt><dd><code>src/metafor/influence_diagnostics.py:695</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-hatvalues-rma-uni-hatvalues-rma-mv">
<h3><code>hatvalues.rma.uni / hatvalues.rma.mv</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>hatvalues</code> &rarr; reference: <a href="reference/hatvalues.html"><code>hatvalues</code></a> <span class="badge ok" data-name="hatvalues">Measured</span></dd>
<dt>Argument renames</dt><dd><code>model</code> is <code>x</code> here</dd>
<dt>How results differ</dt><dd>R returns a named vector (names are study labels) or a matrix with row and column names. Python returns a plain NumPy array or 2-D array with no names. Leverage values within 10 machine epsilons of 1 are set to exactly 1, as in R.</dd>
<dt>Behaviour differences</dt><dd><ul><li>Valid values of type are &#x27;diagonal&#x27; (the leverage of each study) and &#x27;matrix&#x27; (the full hat matrix); an unknown value raises an error.</li><li>Missing-value handling follows the module option set with set_na_action (default &#x27;na.omit&#x27;; read it with get_na_action), the counterpart of R&#x27;s options(&#x27;na.action&#x27;); the value in force when the model was fitted is stored on the fit and is the default here, and an na_action keyword (default None) overrides it for one call. Missing values are NaN in Python arrays and NA in R.</li></ul></dd>
<dt>What was recorded</dt><dd>The record lists gaps: group result for the influence family (rma.uni, mh, peto, mv), 446 R cases for the whole group, recorded as all matched (one report 689 pass / 3 fail, a later re-run 692 / 0; the two differ). Gaps: rma.mv with reestimate=TRUE needs a looser tolerance of 1e-4 (gap 2.7e-5); on one older comparison set influence ids for a subset fit differed (got 1,2,3 want 1,3,4) and leave1out results had no print method. Counts not reconciled: 446 R cases are recorded against 689 or 692 passes. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>In the source</dt><dd><code>src/metafor/influence_diagnostics.py:466</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-influence-rma-uni">
<h3><code>influence.rma.uni</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>influence</code> &rarr; reference: <a href="reference/influence.html"><code>influence</code></a> <span class="badge ok" data-name="influence">Measured</span></dd>
<dt>Argument renames</dt><dd><code>model</code> is <code>x</code> here</dd>
<dt>How results differ</dt><dd>R returns an object of class infl.rma.uni with parts inf, dfbs, ids, not.na, is.infl, tau2, QE, k, p, m, digits. Python returns a ListRma with the same parts, but names use underscores (not_na, is_infl, ci_lb style) because dots are not valid in Python names. inf holds rstudent, dffits, cook_d, cov_r, tau2_del, QE_del, hat, weight, inf (a &#x27;*&#x27; flag) and slab (R: cook.d, cov.r, tau2.del, QE.del). ids are 1-based and follow the original row numbers of the data, as in R.</dd>
<dt>Behaviour differences</dt><dd><ul><li>btt and measure are ordinary named arguments in Python; in R they are passed through &#x27;...&#x27;.</li><li>Only models without location-scale terms are handled; rma_ls fits are rejected with an error (R rejects them too).</li><li>R&#x27;s progbar argument does not exist.</li><li>Missing-value handling follows the module option set with set_na_action (default &#x27;na.omit&#x27;; read it with get_na_action), the counterpart of R&#x27;s options(&#x27;na.action&#x27;); the value in force when the model was fitted is stored on the fit and is the default here, and an na_action keyword (default None) overrides it for one call. Missing values are NaN in Python arrays and NA in R.</li></ul></dd>
<dt>What was recorded</dt><dd>The record lists gaps: group result for the influence family (rma.uni, mh, peto, mv), 446 R cases for the whole group, recorded as all matched (one report 689 pass / 3 fail, a later re-run 692 / 0; the two differ). Gaps: rma.mv with reestimate=TRUE needs a looser tolerance of 1e-4 (gap 2.7e-5); on one older comparison set influence ids for a subset fit differed (got 1,2,3 want 1,3,4) and leave1out results had no print method. Counts not reconciled: 446 R cases are recorded against 689 or 692 passes. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/influence.rma.uni.html">R <code>metafor</code>: <code>influence.rma.uni</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/influence_diagnostics.py:545</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-leave1out">
<h3><code>leave1out (generic) / leave1out.rma.uni / .rma.mh / .rma.peto</code> <span class="badge ok">Measured</span> <span class="badge nv">not confirmed yet</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>leave1out</code> &rarr; reference: <a href="reference/leave1out.html"><code>leave1out</code></a> <span class="badge ok" data-name="leave1out">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>R returns a list.rma object with estimate, se, zval, pval, ci.lb, ci.ub, Q, Qp, tau2, I2, H2 (plus slab and digits). Python returns a ListRma with estimate, se, zval, pval, ci_lb, ci_ub, Q, Qp, tau2, I2, H2, slab, digits and transf. When a model with Knapp-Hartung (t) tests is used, R renames zval to tval; this was not checked in Python.</dd>
<dt>Behaviour differences</dt><dd><ul><li>Works on models without moderators only (an error is raised otherwise), and not on rma_ls fits; the same limit applies in R.</li><li>One function covers rma_uni, rma_mh and rma_peto fits; R has three methods behind one generic.</li><li>transf is a Python function applied to the estimates and bounds; targs gives its extra arguments.</li><li>R&#x27;s progbar argument does not exist.</li><li>Missing-value handling follows the module option set with set_na_action (default &#x27;na.omit&#x27;; read it with get_na_action), the counterpart of R&#x27;s options(&#x27;na.action&#x27;); the value in force when the model was fitted is stored on the fit and is the default here, and an na_action keyword (default None) overrides it for one call. Missing values are NaN in Python arrays and NA in R.</li></ul></dd>
<dt>What was recorded</dt><dd>The record lists gaps: group result for the influence family (rma.uni, mh, peto, mv), 446 R cases for the whole group, recorded as all matched (one report 689 pass / 3 fail, a later re-run 692 / 0; the two differ). Gaps: rma.mv with reestimate=TRUE needs a looser tolerance of 1e-4 (gap 2.7e-5); on one older comparison set influence ids for a subset fit differed (got 1,2,3 want 1,3,4) and leave1out results had no print method. Counts not reconciled: 446 R cases are recorded against 689 or 692 passes. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/leave1out.html">R <code>metafor</code>: <code>leave1out</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/influence_diagnostics.py:233</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-residuals-rma">
<h3><code>residuals.rma</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>residuals</code> &rarr; reference: <a href="reference/residuals.html"><code>residuals</code></a> <span class="badge ok" data-name="residuals">Measured</span></dd>
<dt>Argument renames</dt><dd><code>object</code> is <code>x</code> here</dd>
<dt>How results differ</dt><dd>R returns a named numeric vector; Python returns a plain NumPy array without names. Rows removed because of missing values are dropped (as with R&#x27;s default na.omit); missing results are NaN. Values below 100 machine epsilons are cleaned to zero.</dd>
<dt>Behaviour differences</dt><dd><ul><li>type accepts &#x27;response&#x27;, &#x27;rstandard&#x27;, &#x27;rstudent&#x27;, &#x27;pearson&#x27; and &#x27;cholesky&#x27;; for rma_mh fits &#x27;pearson&#x27; is treated as &#x27;rstandard&#x27;, as in R.</li><li>Missing-value handling follows the option in force when the model was fitted (set_na_action, the counterpart of R&#x27;s options(&#x27;na.action&#x27;)). Under &#x27;na.exclude&#x27; the result keeps an entry for each study with missing values (checked on a six-study example with one missing estimate: 6 values, against 5 under &#x27;na.omit&#x27;). residuals() also accepts an na_action keyword that overrides the option for one call, although its signature, residuals(x, *args, **kw), does not list it. This was not compared with R case by case here.</li><li>Cholesky residuals are refused for rma_mh fits with an error, as in R.</li></ul></dd>
<dt>What was recorded</dt><dd>The record lists gaps: result methods group (predict, confint, anova, coef, vcov, fitstats, ranef, blup, residuals, weights, influence), 1295 R cases, 1293 recorded as agreeing with R. The one recorded gap is confint for location-scale models (upper bound 2.3535 vs R 2.3114, relative 1.8e-2), not residuals. The record covers the whole group, not residuals alone. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/residuals.rma.html">R <code>metafor</code>: <code>residuals.rma</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/uni_methods.py:1509</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-rstandard-rma-uni-rma-mh-rma-peto-rma-mv">
<h3><code>rstandard.rma.uni / .rma.mh / .rma.peto / .rma.mv</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>rstandard</code> &rarr; reference: <a href="reference/rstandard.html"><code>rstandard</code></a> <span class="badge ok" data-name="rstandard">Measured</span></dd>
<dt>Argument renames</dt><dd><code>model</code> is <code>x</code> here</dd>
<dt>How results differ</dt><dd>R returns a list.rma object with resid, se, z (plus slab, digits). Python returns a ListRma with resid, se, z, slab (strings) and digits. Residuals within 100 machine epsilons of zero are set to 0.</dd>
<dt>Behaviour differences</dt><dd><ul><li>One function covers rma_uni, rma_mh, rma_peto and rma_mv; type applies to rma_uni and cluster to rma_mv only.</li><li>R has no conditional residuals for rma.mv; Python does not add any.</li><li>Missing-value handling follows the module option set with set_na_action (default &#x27;na.omit&#x27;; read it with get_na_action), the counterpart of R&#x27;s options(&#x27;na.action&#x27;); the value in force when the model was fitted is stored on the fit and is the default here, and an na_action keyword (default None) overrides it for one call. Missing values are NaN in Python arrays and NA in R.</li></ul></dd>
<dt>What was recorded</dt><dd>The record lists gaps: group result for the influence family (rma.uni, mh, peto, mv), 446 R cases for the whole group, recorded as all matched (one report 689 pass / 3 fail, a later re-run 692 / 0; the two differ). Gaps: rma.mv with reestimate=TRUE needs a looser tolerance of 1e-4 (gap 2.7e-5); on one older comparison set influence ids for a subset fit differed (got 1,2,3 want 1,3,4) and leave1out results had no print method. Counts not reconciled: 446 R cases are recorded against 689 or 692 passes. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>In the source</dt><dd><code>src/metafor/influence_diagnostics.py:509</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-rstudent-rma-uni-rma-mh-rma-peto-rma-mv">
<h3><code>rstudent.rma.uni / .rma.mh / .rma.peto / .rma.mv</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>rstudent</code> &rarr; reference: <a href="reference/rstudent.html"><code>rstudent</code></a> <span class="badge ok" data-name="rstudent">Measured</span></dd>
<dt>Argument renames</dt><dd><code>model</code> is <code>x</code> here</dd>
<dt>How results differ</dt><dd>R returns a list.rma object with resid, se, z. Python returns a ListRma with resid, se, z, slab (strings) and digits. A study whose model cannot be refitted without it gives NaN (R: NA).</dd>
<dt>Behaviour differences</dt><dd><ul><li>One function covers rma_uni, rma_mh, rma_peto and rma_mv; cluster and reestimate apply to rma_mv only.</li><li>R&#x27;s progbar, parallel, ncpus and cl arguments are not available.</li><li>Missing-value handling follows the module option set with set_na_action (default &#x27;na.omit&#x27;; read it with get_na_action), the counterpart of R&#x27;s options(&#x27;na.action&#x27;); the value in force when the model was fitted is stored on the fit and is the default here, and an na_action keyword (default None) overrides it for one call. Missing values are NaN in Python arrays and NA in R.</li></ul></dd>
<dt>What was recorded</dt><dd>The record lists gaps: group result for the influence family (rma.uni, mh, peto, mv), 446 R cases for the whole group, recorded as all matched (one report 689 pass / 3 fail, a later re-run 692 / 0; the two differ). Gaps: rma.mv with reestimate=TRUE needs a looser tolerance of 1e-4 (gap 2.7e-5); on one older comparison set influence ids for a subset fit differed (got 1,2,3 want 1,3,4) and leave1out results had no print method. Counts not reconciled: 446 R cases are recorded against 689 or 692 passes. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>In the source</dt><dd><code>src/metafor/influence_diagnostics.py:677</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-vif-vif-rma">
<h3><code>vif / vif.rma</code> <span class="badge ok">Measured, 8 cases set aside</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>vif</code> &rarr; reference: <a href="reference/vif.html"><code>vif</code></a> <span class="badge ok" data-name="vif">Measured, 8 cases set aside</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>R returns an object of class vif.rma. Python returns a BiasResult object with fields vif, vifs, table, test, names, bttspec and digits. Exact R element names were not compared here.</dd>
<dt>Behaviour differences</dt><dd><ul><li>sim=True (or a number of simulations) raised NotImplementedError when this record was written. It works now: sim and reestimate are listed as Done in the 1 December status record, independently checked against fresh R cases. For the scale part of a location-scale model, vif(sim=, reestimate=TRUE) uses the scale coefficients where R 5.3-4 uses the location ones (a likely slip in R).</li><li>reestimate=True raised NotImplementedError for rma_mv models when this record was written; a test call with an rma_mv fit now runs (not compared with R here). It works for rma_uni and location-scale fits.</li><li>R&#x27;s parallel, ncpus and cl arguments are not available; extra settings such as fixed and intercept are read from keyword arguments.</li><li>VIFs are refused for intercept-only models with an error.</li></ul></dd>
<dt>What was recorded</dt><dd>The record lists gaps: publication-bias and diagnostic tests group (trimfill, regtest, ranktest, fsn, tes, hc, hettest, vif), 603 R cases (51 are R errors), 603 recorded as agreeing with R; vif(reestimate=TRUE) on rma_mv was recorded as not available and NOT VERIFIED, and vif(sim) as not available, when this record was written; both run now (vif is Done in the 1 December status record). The record is for the whole group. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>In the source</dt><dd><code>src/metafor/bias_tests.py:1767</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-weights-rma-uni-rma-mh-rma-peto-rma-mv-rma-glmm">
<h3><code>weights.rma.uni / .rma.mh / .rma.peto / .rma.mv / .rma.glmm</code> <span class="badge ok">Measured</span> <span class="badge nv">not confirmed yet</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>weights</code> &rarr; reference: <a href="reference/weights.html"><code>weights</code></a> <span class="badge ok" data-name="weights">Measured</span></dd>
<dt>Argument renames</dt><dd><code>object</code> is <code>x</code> here</dd>
<dt>How results differ</dt><dd>R returns a named vector of weights in percent (names are study labels) or, for type=&#x27;matrix&#x27;, a matrix. Python returns a plain NumPy array without names (percent weights summing to 100 for type=&#x27;diagonal&#x27;).</dd>
<dt>Behaviour differences</dt><dd><ul><li>The default type is &#x27;diagonal&#x27;; &#x27;matrix&#x27; gives the full weight matrix. An unknown type raises an error.</li><li>rma_glmm fits are not covered by the weights function (R has weights.rma.glmm); not checked beyond the dispatch code.</li><li>Fits from rma_mh and rma_peto are handled by a different code path than rma_uni; the two are chosen automatically.</li><li>Missing-value handling follows the module option set with set_na_action (default &#x27;na.omit&#x27;; read it with get_na_action), the counterpart of R&#x27;s options(&#x27;na.action&#x27;); the value in force when the model was fitted is stored on the fit and is the default here, and an na_action keyword (default None) overrides it for one call. Missing values are NaN in Python arrays and NA in R.</li></ul></dd>
<dt>What was recorded</dt><dd>The record lists gaps: weights is named in two records, the influence family (446 R cases for the group, recorded as all matched, 689 pass / 3 fail in one report and 692 / 0 in a re-run) and the result-methods group (1295 R cases, 1293 recorded as agreeing with R). Neither record is for weights alone; gaps are those listed for the influence family. Counts not reconciled: 446 R cases are recorded against 689 or 692 passes. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>In the source</dt><dd><code>src/metafor/__init__.py:69 (wrapper); src/metafor/influence_diagnostics.py:483</code></dd>
</dl>
</article>
```

## Print Methods

```{raw} html
<p class="small">Entries in this section:</p><p class="anchors"><a href="#c-print-vcovmat"><code>print.vcovmat</code></a> &middot; <a href="#c-format-escalc"><code>format.escalc</code></a> &middot; <a href="#c-print-escalc"><code>print.escalc</code></a> &middot; <a href="#c-summary-escalc"><code>summary.escalc</code></a> &middot; <a href="#c-print-confint-matreg"><code>print.confint.matreg</code></a></p>
```

```{raw} html
<article class="cmp" id="c-print-vcovmat">
<h3><code>print.vcovmat</code> <span class="badge nv">NOT VERIFIED against R</span> <span class="badge nv">not confirmed yet</span></h3>
<dl class="ev">
<dt>Name here</dt><dd>none when this record was written; now <code>format_vcovmat</code> &rarr; reference: <a href="reference/format_vcovmat.html"><code>format_vcovmat</code></a> <span class="badge ok" data-name="format_vcovmat">Measured, 12 cases set aside</span></dd>
<dt>Update</dt><dd>This record was written before <code>format_vcovmat</code> was added, so where it says there is no Python version it is out of date. It is the Python version of this R function now; the status of each is shown next to its link under Name here.</dd>
<dt>Argument renames</dt><dd><code>x</code> is <code>m</code> here</dd>
<dt>How results differ</dt><dd>Returns text, not printed output; no Vcovmat class was found (the vcov entry of a ListRma is used).</dd>
<dt>Behaviour differences</dt><dd><ul><li>Only an internal function renders this matrix; it takes digits and tol but not the zero and na arguments.</li><li>It is not exported, so ordinary users reach it only through printing a ListRma result.</li></ul></dd>
<dt>What was recorded</dt><dd>not verified <span class="small">This R function itself has no comparison with R on record. The status next to each Python name above is that function's own status, which comes from its own record (a recorded group comparison or a translation test).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/methods.vcovmat.html">R <code>metafor</code>: <code>print.vcovmat</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/print_rma.py:327</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-format-escalc">
<h3><code>format.escalc (no such function in the pinned R source; the text-building part of print.escalc)</code> <span class="badge ok">Measured</span> <span class="badge nv">not confirmed yet</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>format_escalc</code> &rarr; reference: <a href="reference/format_escalc.html"><code>format_escalc</code></a> <span class="badge ok" data-name="format_escalc">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Returns the text that print.escalc would write, as one Python string, including the leading and trailing blank lines. R&#x27;s print.escalc writes to the screen and returns nothing useful.</dd>
<dt>Behaviour differences</dt><dd><ul><li>This function is Python-only: it returns the printed table as a string so it can be stored or compared.</li><li>row_names, right and max are the print.data.frame options that R passes through &#x27;...&#x27;; width stands in for R&#x27;s getOption(&#x27;width&#x27;).</li><li>Columns for estimates, variances, standard errors, test statistics, p-values and bounds are rounded to the number of digits stored in the object (or the digits argument), and p-values use R&#x27;s &#x27;&lt; .0001&#x27; style.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance: escalc methods group (escalc methods test suite), 240 pass / 0 fail; the number of R cases is not stated in the reports and the record does not say which methods the 240 cases cover. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>In the source</dt><dd><code>src/metafor/escalc_methods.py:1105</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-print-escalc">
<h3><code>print.escalc</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>print_escalc</code> &rarr; reference: <a href="reference/print_escalc.html"><code>print_escalc</code></a> <span class="badge ok" data-name="print_escalc">Measured</span></dd>
<dt>Argument renames</dt><dd><code>...</code> is <code>kwargs</code> here</dd>
<dt>How results differ</dt><dd>Returns nothing; it writes the text from format_escalc to standard output or to the file object given in file (R has no file argument). R prints through the console styling; Python prints plain text.</dd>
<dt>Behaviour differences</dt><dd><ul><li>Extra printing options (row_names, right, max, width) are passed as keyword arguments.</li><li>With digits=None the number of digits stored in the escalc object is used, as in R.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance: escalc methods group (escalc methods test suite), 240 pass / 0 fail; the number of R cases is not stated in the reports and the record does not say which methods the 240 cases cover. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/print.escalc.html">R <code>metafor</code>: <code>print.escalc</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/escalc_methods.py:1163</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-summary-escalc">
<h3><code>summary.escalc</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>summary_escalc</code> &rarr; reference: <a href="reference/summary_escalc.html"><code>summary_escalc</code></a> <span class="badge ok" data-name="summary_escalc">Measured</span></dd>
<dt>Argument renames</dt><dd><code>out.names</code> is <code>out_names</code> here; <code>var.names</code> is <code>var_names</code> here; <code>...</code> is <code>transf_args</code> here</dd>
<dt>How results differ</dt><dd>R returns an object of class escalc (a data frame with added columns). Python returns a new Escalc table object; the original is not changed. The added column names keep R&#x27;s dotted style (&#x27;ci.lb&#x27;, &#x27;ci.ub&#x27;).</dd>
<dt>Behaviour differences</dt><dd><ul><li>transf must be a Python function applied element by element; extra keyword arguments are passed to it, as R passes &#x27;...&#x27; on.</li><li>out_names must have five entries; names that are not valid are changed and a warning is given, as in R.</li><li>When var_names is not given, the yi and vi column names are taken from the object, or from columns called &#x27;yi&#x27; and &#x27;vi&#x27;; otherwise an error is raised.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance: escalc methods group (escalc methods test suite), 240 pass / 0 fail; the number of R cases is not stated in the reports and the record does not say which methods the 240 cases cover. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/print.escalc.html">R <code>metafor</code>: <code>summary.escalc</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/escalc_methods.py:927</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-print-confint-matreg">
<h3><code>print.confint.matreg</code> <span class="badge nv">NOT VERIFIED against R</span></h3>
<dl class="ev">
<dt>Name here</dt><dd>none when this record was written; now <code>format_confint_matreg</code>, <code>print_confint_matreg</code> &rarr; reference: <a href="reference/format_confint_matreg.html"><code>format_confint_matreg</code></a> <span class="badge ok" data-name="format_confint_matreg">Measured</span>, <a href="reference/print_confint_matreg.html"><code>print_confint_matreg</code></a> <span class="badge ok" data-name="print_confint_matreg">Measured</span></dd>
<dt>Update</dt><dd>This record was written before <code>format_confint_matreg</code>, <code>print_confint_matreg</code> were added, so where it says there is no Python version it is out of date. They are the Python version of this R function now; the status of each is shown next to its link under Name here.</dd>
<dt>Argument renames</dt><dd>none</dd>
<dt>How results differ</dt><dd>Not available.</dd>
<dt>Behaviour differences</dt><dd><ul><li>No print method exists for matreg confidence intervals because confint for matreg is not provided.</li></ul></dd>
<dt>What was recorded</dt><dd>not verified (the matreg record covers only the matreg() fit itself; methods on the result are not itemised) <span class="small">This R function itself has no comparison with R on record. The status next to each Python name above is that function's own status, which comes from its own record (a recorded group comparison or a translation test).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/methods.matreg.html">R <code>metafor</code>: <code>print.confint.matreg</code></a></dd>
</dl>
</article>
```

## Extractor Functions

```{raw} html
<p class="small">Entries in this section:</p><p class="anchors"><a href="#c-aic-matreg"><code>AIC.matreg</code></a> &middot; <a href="#c-bic-matreg"><code>BIC.matreg</code></a> &middot; <a href="#c-coef-deltamethod"><code>coef.deltamethod</code></a> &middot; <a href="#c-coef-matreg"><code>coef.matreg</code></a> &middot; <a href="#c-coef-permutest-rma-uni"><code>coef.permutest.rma.uni</code></a> &middot; <a href="#c-coef-rma"><code>coef.rma</code></a> &middot; <a href="#c-coef-summary-rma"><code>coef.summary.rma</code></a> &middot; <a href="#c-confint-matreg"><code>confint.matreg</code></a> &middot; <a href="#c-formula-rma"><code>formula.rma</code></a> &middot; <a href="#c-loglik-matreg"><code>logLik.matreg</code></a> &middot; <a href="#c-model-matrix-rma"><code>model.matrix.rma</code></a> &middot; <a href="#c-sigma-matreg"><code>sigma.matreg</code></a> &middot; <a href="#c-vcov-deltamethod"><code>vcov.deltamethod</code></a> &middot; <a href="#c-vcov-matreg"><code>vcov.matreg</code></a> &middot; <a href="#c-vcov-rma"><code>vcov.rma</code></a> &middot; <a href="#c-se-rma"><code>se.rma</code></a></p>
```

```{raw} html
<article class="cmp" id="c-aic-matreg">
<h3><code>AIC.matreg</code> <span class="badge nv">NOT VERIFIED against R</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>Matreg.AIC</code> &rarr; reference: <a href="reference/Matreg-class.html"><code>Matreg</code></a> <span class="badge ok" data-name="Matreg">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Python returns a plain float.</dd>
<dt>Behaviour differences</dt><dd><ul><li>The AIC is available only for the regression fitted from sample sizes (t-tests); otherwise a ValueError is raised. The method takes only REML (default False); the R arguments k and correct and extra model arguments (...) are not accepted.</li></ul></dd>
<dt>What was recorded</dt><dd>not verified (the matreg record covers only the matreg() fit itself; methods on the result are not itemised) <span class="small">This R function itself has no comparison with R on record. The status next to each Python name above is that function's own status, which comes from its own record (a recorded group comparison or a translation test).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/methods.matreg.html">R <code>metafor</code>: <code>AIC.matreg</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/matreg_fit.py:60</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-bic-matreg">
<h3><code>BIC.matreg</code> <span class="badge nv">NOT VERIFIED against R</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>Matreg.BIC</code> &rarr; reference: <a href="reference/Matreg-class.html"><code>Matreg</code></a> <span class="badge ok" data-name="Matreg">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Python returns a plain float.</dd>
<dt>Behaviour differences</dt><dd><ul><li>The BIC is available only for the regression fitted from sample sizes (t-tests); otherwise a ValueError is raised. The method takes only REML (default False); extra model arguments (...) are not accepted.</li></ul></dd>
<dt>What was recorded</dt><dd>not verified (the matreg record covers only the matreg() fit itself; methods on the result are not itemised) <span class="small">This R function itself has no comparison with R on record. The status next to each Python name above is that function's own status, which comes from its own record (a recorded group comparison or a translation test).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/methods.matreg.html">R <code>metafor</code>: <code>BIC.matreg</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/matreg_fit.py:65</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-coef-deltamethod">
<h3><code>coef.deltamethod</code> <span class="badge nv">NOT VERIFIED against R</span></h3>
<dl class="ev">
<dt>Name here</dt><dd>none when this record was written; now <code>coef_deltamethod</code> &rarr; reference: <a href="reference/coef_deltamethod.html"><code>coef_deltamethod</code></a> <span class="badge ok" data-name="coef_deltamethod">Measured</span></dd>
<dt>Update</dt><dd>This record was written before <code>coef_deltamethod</code> was added, so where it says there is no Python version it is out of date. It is the Python version of this R function now; the status of each is shown next to its link under Name here.</dd>
<dt>Argument renames</dt><dd>none</dd>
<dt>How results differ</dt><dd>No Python equivalent because deltamethod() is not provided.</dd>
<dt>Behaviour differences</dt><dd><ul><li>deltamethod() is not exported, so there is no result object to extract from.</li></ul></dd>
<dt>What was recorded</dt><dd>not verified <span class="small">This R function itself has no comparison with R on record. The status next to each Python name above is that function's own status, which comes from its own record (a recorded group comparison or a translation test).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/methods.deltamethod.html">R <code>metafor</code>: <code>coef.deltamethod</code></a></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-coef-matreg">
<h3><code>coef.matreg</code> <span class="badge nv">NOT VERIFIED against R</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>Matreg.coef</code> &rarr; reference: <a href="reference/Matreg-class.html"><code>Matreg</code></a> <span class="badge ok" data-name="Matreg">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>R returns a named numeric vector. Python returns a NamedVec (an ordered name-to-number mapping) from coef().</dd>
<dt>Behaviour differences</dt><dd><ul><li>coef() of a Matreg result works through the package-level coef() function (1 December status record: Done). This row said that it raised a TypeError.</li></ul></dd>
<dt>What was recorded</dt><dd>not verified (the matreg record covers only the matreg() fit itself; methods on the result are not itemised) <span class="small">This R function itself has no comparison with R on record. The status next to each Python name above is that function's own status, which comes from its own record (a recorded group comparison or a translation test).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/methods.matreg.html">R <code>metafor</code>: <code>coef.matreg</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/matreg_fit.py:44</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-coef-permutest-rma-uni">
<h3><code>coef.permutest.rma.uni</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>coef</code> &rarr; reference: <a href="reference/coef.html"><code>coef</code></a> <span class="badge ok" data-name="coef">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Returns a table (an RDataFrame) of the coefficients, as R does.</dd>
<dt>Behaviour differences</dt><dd><ul><li>coef() of a permutation-test result works and equals R (1 December status record: Done; it was recorded here as raising a TypeError).</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (1 December status record: coef() of a permutation-test result works and equals R) <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/coef.permutest.rma.uni.html">R <code>metafor</code>: <code>coef.permutest.rma.uni</code></a></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-coef-rma">
<h3><code>coef.rma</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>coef</code> &rarr; reference: <a href="reference/coef.html"><code>coef</code></a> <span class="badge ok" data-name="coef">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>R returns a named numeric vector (a list of beta and alpha for location-scale models). Python returns a NamedVec (an ordered name-to-number mapping) for ordinary models and a plain dict {&#x27;beta&#x27;: ..., &#x27;alpha&#x27;: ...} for location-scale models; names are the same (&#x27;intrcpt&#x27;, ...).</dd>
<dt>Behaviour differences</dt><dd><ul><li>The function takes a fitted model; coef() also accepts a summary object, a permutation-test result and a Matreg result (this row said that it raised a TypeError for them).</li><li>type is an explicit argument (R reads it from ...); type=&#x27;beta&#x27; or type=&#x27;alpha&#x27; selects one set of coefficients of a location-scale model.</li></ul></dd>
<dt>What was recorded</dt><dd>The record lists gaps: recorded only inside the result-methods group (1293 pass against 1295 R cases); the recorded gap is in confint for location-scale models, and coef itself is not itemised <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/coef.rma.html">R <code>metafor</code>: <code>coef.rma</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/uni_methods.py:1435</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-coef-summary-rma">
<h3><code>coef.summary.rma</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>coef</code> &rarr; reference: <a href="reference/coef.html"><code>coef</code></a> <span class="badge ok" data-name="coef">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Returns the coefficient table (an RDataFrame), as R does.</dd>
<dt>Behaviour differences</dt><dd><ul><li>coef() applied to a summary object returns the full coefficient table, as in R (1 December status record: Done, 3 fresh R cases; this row said that coef() rejected it).</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (3 fresh R cases, 1 December status record) <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/coef.rma.html">R <code>metafor</code>: <code>coef.summary.rma</code></a></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-confint-matreg">
<h3><code>confint.matreg</code> <span class="badge nv">NOT VERIFIED against R</span></h3>
<dl class="ev">
<dt>Name here</dt><dd>none when this record was written; now <code>confint_matreg</code> &rarr; reference: <a href="reference/confint_matreg.html"><code>confint_matreg</code></a> <span class="badge ok" data-name="confint_matreg">Measured</span></dd>
<dt>Update</dt><dd>This record was written before <code>confint_matreg</code> was added, so where it says there is no Python version it is out of date. It is the Python version of this R function now; the status of each is shown next to its link under Name here.</dd>
<dt>Argument renames</dt><dd>none</dd>
<dt>How results differ</dt><dd>Not available: the Matreg result has no confint method.</dd>
<dt>Behaviour differences</dt><dd><ul><li>Confidence intervals of a matreg() fit cannot be requested after the fact; the coefficient table in the result already has the interval limits (ci.lb, ci.ub) at the level given to matreg().</li></ul></dd>
<dt>What was recorded</dt><dd>not verified (the matreg record covers only the matreg() fit itself; methods on the result are not itemised) <span class="small">This R function itself has no comparison with R on record. The status next to each Python name above is that function's own status, which comes from its own record (a recorded group comparison or a translation test).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/methods.matreg.html">R <code>metafor</code>: <code>confint.matreg</code></a></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-formula-rma">
<h3><code>formula.rma</code> <span class="badge nv">NOT VERIFIED against R</span></h3>
<dl class="ev">
<dt>Name here</dt><dd>none when this record was written; now <code>formula_rma</code> &rarr; reference: <a href="reference/formula_rma.html"><code>formula_rma</code></a> <span class="badge ok" data-name="formula_rma">Measured, 2 cases set aside</span></dd>
<dt>Update</dt><dd>This record was written before <code>formula_rma</code> was added, so where it says there is no Python version it is out of date. It is the Python version of this R function now; the status of each is shown next to its link under Name here.</dd>
<dt>Argument renames</dt><dd>none</dd>
<dt>How results differ</dt><dd>R returns a formula object. A formula(x) function in the code returns the stored formula text of the moderators (None when no formula was given) but is not exported from the package.</dd>
<dt>Behaviour differences</dt><dd><ul><li>The package does not export formula(); the moderator formula is stored on the fitted model as formula_mods (text) and may be None.</li></ul></dd>
<dt>What was recorded</dt><dd>not verified <span class="small">This R function itself has no comparison with R on record. The status next to each Python name above is that function's own status, which comes from its own record (a recorded group comparison or a translation test).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/formula.rma.html">R <code>metafor</code>: <code>formula.rma</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/glmm_methods.py:253 (defined, not exported)</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-loglik-matreg">
<h3><code>logLik.matreg</code> <span class="badge nv">NOT VERIFIED against R</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>Matreg.logLik</code> &rarr; reference: <a href="reference/Matreg-class.html"><code>Matreg</code></a> <span class="badge ok" data-name="Matreg">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Python returns a plain float. R&#x27;s logLik returns an object of class logLik that carries extra attributes (such as the number of parameters); the Python float carries none.</dd>
<dt>Behaviour differences</dt><dd><ul><li>The log-likelihood is available only for the regression fitted from sample sizes (t-tests); otherwise a ValueError is raised. The method takes only REML (default False); extra model arguments (...) are not accepted.</li></ul></dd>
<dt>What was recorded</dt><dd>not verified (the matreg record covers only the matreg() fit itself; methods on the result are not itemised) <span class="small">This R function itself has no comparison with R on record. The status next to each Python name above is that function's own status, which comes from its own record (a recorded group comparison or a translation test).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/methods.matreg.html">R <code>metafor</code>: <code>logLik.matreg</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/matreg_fit.py:55</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-model-matrix-rma">
<h3><code>model.matrix.rma</code> <span class="badge nv">NOT VERIFIED against R</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>model_matrix (different meaning)</code> &rarr; reference: <a href="reference/model_matrix.html"><code>model_matrix</code></a> <span class="badge ok" data-name="model_matrix">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>R returns the model matrix of a fitted model. The exported name model_matrix does something else: it builds a design matrix from a formula text and a data table and returns (matrix, column_names).</dd>
<dt>Behaviour differences</dt><dd><ul><li>Do not use the exported model_matrix to get the design matrix of a fitted model; its arguments are (rhs, data, k) and it expands a formula. The design matrix of a fit is the .X attribute (a NumPy array with k rows). An extractor with the R meaning exists in the code but is not exported.</li></ul></dd>
<dt>What was recorded</dt><dd>not verified <span class="small">This R function itself has no comparison with R on record. The status next to each Python name above is that function's own status, which comes from its own record (a recorded group comparison or a translation test).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/model.matrix.rma.html">R <code>metafor</code>: <code>model.matrix.rma</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/formula_utils.py:202</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-sigma-matreg">
<h3><code>sigma.matreg</code> <span class="badge nv">NOT VERIFIED against R</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>Matreg.sigma</code> &rarr; reference: <a href="reference/Matreg-class.html"><code>Matreg</code></a> <span class="badge ok" data-name="Matreg">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Python returns a plain float.</dd>
<dt>Behaviour differences</dt><dd><ul><li>The method raises a ValueError unless the regression was fitted from sample sizes with t-tests (test is &#x27;t&#x27;). The REML argument defaults to True, as in R.</li></ul></dd>
<dt>What was recorded</dt><dd>not verified (the matreg record covers only the matreg() fit itself; methods on the result are not itemised) <span class="small">This R function itself has no comparison with R on record. The status next to each Python name above is that function's own status, which comes from its own record (a recorded group comparison or a translation test).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/methods.matreg.html">R <code>metafor</code>: <code>sigma.matreg</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/matreg_fit.py:50</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-vcov-deltamethod">
<h3><code>vcov.deltamethod</code> <span class="badge nv">NOT VERIFIED against R</span></h3>
<dl class="ev">
<dt>Name here</dt><dd>none when this record was written; now <code>vcov_deltamethod</code> &rarr; reference: <a href="reference/vcov_deltamethod.html"><code>vcov_deltamethod</code></a> <span class="badge ok" data-name="vcov_deltamethod">Measured</span></dd>
<dt>Update</dt><dd>This record was written before <code>vcov_deltamethod</code> was added, so where it says there is no Python version it is out of date. It is the Python version of this R function now; the status of each is shown next to its link under Name here.</dd>
<dt>Argument renames</dt><dd>none</dd>
<dt>How results differ</dt><dd>No Python equivalent because deltamethod() is not provided.</dd>
<dt>Behaviour differences</dt><dd><ul><li>deltamethod() is not exported, so there is no result object to extract from.</li></ul></dd>
<dt>What was recorded</dt><dd>not verified <span class="small">This R function itself has no comparison with R on record. The status next to each Python name above is that function's own status, which comes from its own record (a recorded group comparison or a translation test).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/methods.deltamethod.html">R <code>metafor</code>: <code>vcov.deltamethod</code></a></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-vcov-matreg">
<h3><code>vcov.matreg</code> <span class="badge nv">NOT VERIFIED against R</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>Matreg.vcov</code> &rarr; reference: <a href="reference/Matreg-class.html"><code>Matreg</code></a> <span class="badge ok" data-name="Matreg">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>R returns a named matrix. Python returns a plain NumPy array (vb) with no names; the names are in the result&#x27;s rownames.</dd>
<dt>Behaviour differences</dt><dd><ul><li>vcov() of a Matreg result works through the package-level vcov() function (1 December status record: Done). This row said that it raised a TypeError.</li></ul></dd>
<dt>What was recorded</dt><dd>not verified (the matreg record covers only the matreg() fit itself; methods on the result are not itemised) <span class="small">This R function itself has no comparison with R on record. The status next to each Python name above is that function's own status, which comes from its own record (a recorded group comparison or a translation test).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/methods.matreg.html">R <code>metafor</code>: <code>vcov.matreg</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/matreg_fit.py:47</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-vcov-rma">
<h3><code>vcov.rma</code> <span class="badge ok">Measured, 1 case set aside</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>vcov</code> &rarr; reference: <a href="reference/vcov.html"><code>vcov</code></a> <span class="badge ok" data-name="vcov">Measured, 1 case set aside</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>R returns a matrix with row and column names. Python returns a plain NumPy array (no names) for type=&#x27;fixed&#x27;, and a ListRma holding two arrays for location-scale models.</dd>
<dt>Behaviour differences</dt><dd><ul><li>The argument type accepts the same eight choices as R (&#x27;fixed&#x27;, &#x27;beta&#x27;, &#x27;alpha&#x27;, &#x27;delta&#x27;, &#x27;obs&#x27;, &#x27;marginal&#x27;, &#x27;fitted&#x27;, &#x27;resid&#x27;); the matrices come back without row or column labels.</li><li>Works only for the ordinary univariate and Mantel-Haenszel/Peto fits; Matreg results use their own .vcov() method.</li></ul></dd>
<dt>What was recorded</dt><dd>The record lists gaps: recorded only inside the result-methods group (1293 pass against 1295 R cases); the recorded gap is in confint for location-scale models, and vcov itself is not itemised <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/vcov.rma.html">R <code>metafor</code>: <code>vcov.rma</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/uni_methods.py:1449</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-se-rma">
<h3><code>se.rma</code> <span class="badge nv">NOT VERIFIED against R</span></h3>
<dl class="ev">
<dt>Name here</dt><dd>none when this record was written; now <code>se_rma</code> &rarr; reference: <a href="reference/se_rma.html"><code>se_rma</code></a> <span class="badge ok" data-name="se_rma">Measured</span></dd>
<dt>Update</dt><dd>This record was written before <code>se_rma</code> was added, so where it says there is no Python version it is out of date. It is the Python version of this R function now; the status of each is shown next to its link under Name here.</dd>
<dt>Argument renames</dt><dd>none</dd>
<dt>How results differ</dt><dd>R returns a named numeric vector of standard errors. A function se(x) exists in the code (named dict of the standard errors) but is not exported from the package.</dd>
<dt>Behaviour differences</dt><dd><ul><li>The package does not export se(); standard errors are available as the .se attribute of the fitted model (an array) and in the coefficient table.</li></ul></dd>
<dt>What was recorded</dt><dd>not verified <span class="small">This R function itself has no comparison with R on record. The status next to each Python name above is that function's own status, which comes from its own record (a recorded group comparison or a translation test).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/se.html">R <code>metafor</code>: <code>se.rma</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/glmm_methods.py:264 (defined, not exported)</code></dd>
</dl>
</article>
```

## Convenience Functions

```{raw} html
<p class="small">Entries in this section:</p><p class="anchors"><a href="#c-aggregate-escalc"><code>aggregate.escalc</code></a> &middot; <a href="#c-bldiag"><code>bldiag</code></a> &middot; <a href="#c-blsplit"><code>blsplit</code></a> &middot; <a href="#c-cmicalc"><code>cmicalc</code></a> &middot; <a href="#c-contrmat"><code>contrmat</code></a> &middot; <a href="#c-deltamethod"><code>deltamethod</code></a> &middot; <a href="#c-dfround"><code>dfround</code></a> &middot; <a href="#c-emmprep"><code>emmprep</code></a> &middot; <a href="#c-fmtp"><code>fmtp</code></a> &middot; <a href="#c-fmtp2"><code>fmtp2</code></a> &middot; <a href="#c-fmtt"><code>fmtt</code></a> &middot; <a href="#c-fmtx"><code>fmtx</code></a> &middot; <a href="#c-getmfopt"><code>getmfopt</code></a> &middot; <a href="#c-matreg"><code>matreg</code></a> &middot; <a href="#c-metafor-news"><code>metafor.news</code></a> &middot; <a href="#c-pairmat"><code>pairmat</code></a> &middot; <a href="#c-predict-matreg"><code>predict.matreg</code></a> &middot; <a href="#c-replmiss"><code>replmiss</code></a> &middot; <a href="#c-reporter"><code>reporter</code></a> &middot; <a href="#c-reporter-rma-uni"><code>reporter.rma.uni</code></a> &middot; <a href="#c-setmfopt"><code>setmfopt</code></a> &middot; <a href="#c-to-long"><code>to.long</code></a> &middot; <a href="#c-to-table"><code>to.table</code></a> &middot; <a href="#c-to-wide"><code>to.wide</code></a> &middot; <a href="#c-transf-abt"><code>transf.abt</code></a> &middot; <a href="#c-transf-ahw"><code>transf.ahw</code></a> &middot; <a href="#c-transf-arcsin"><code>transf.arcsin</code></a> &middot; <a href="#c-transf-clestod"><code>transf.clestod</code></a> &middot; <a href="#c-transf-dtobesd"><code>transf.dtobesd</code></a> &middot; <a href="#c-transf-dtocles"><code>transf.dtocles</code></a> &middot; <a href="#c-transf-dtocles-int"><code>transf.dtocles.int</code></a> &middot; <a href="#c-transf-dtocliffd"><code>transf.dtocliffd</code></a> &middot; <a href="#c-transf-dtolnor-logis"><code>transf.dtolnor.logis</code></a> &middot; <a href="#c-transf-dtolnor-norm"><code>transf.dtolnor.norm</code></a> &middot; <a href="#c-transf-dtomd"><code>transf.dtomd</code></a> &middot; <a href="#c-transf-dtoovl"><code>transf.dtoovl</code></a> &middot; <a href="#c-transf-dtorbis"><code>transf.dtorbis</code></a> &middot; <a href="#c-transf-dtorpb"><code>transf.dtorpb</code></a> &middot; <a href="#c-transf-dtou1"><code>transf.dtou1</code></a> &middot; <a href="#c-transf-dtou2"><code>transf.dtou2</code></a> &middot; <a href="#c-transf-dtou3"><code>transf.dtou3</code></a> &middot; <a href="#c-transf-exp-int"><code>transf.exp.int</code></a> &middot; <a href="#c-transf-exp-mode"><code>transf.exp.mode</code></a> &middot; <a href="#c-transf-iabt"><code>transf.iabt</code></a> &middot; <a href="#c-transf-iabt-int"><code>transf.iabt.int</code></a> &middot; <a href="#c-transf-iabt-mode"><code>transf.iabt.mode</code></a> &middot; <a href="#c-transf-iahw"><code>transf.iahw</code></a> &middot; <a href="#c-transf-iahw-int"><code>transf.iahw.int</code></a> &middot; <a href="#c-transf-iahw-mode"><code>transf.iahw.mode</code></a> &middot; <a href="#c-transf-iarcsin"><code>transf.iarcsin</code></a> &middot; <a href="#c-transf-iarcsin-int"><code>transf.iarcsin.int</code></a> &middot; <a href="#c-transf-iarcsin-mode"><code>transf.iarcsin.mode</code></a> &middot; <a href="#c-transf-iirft"><code>transf.iirft</code></a> &middot; <a href="#c-transf-ilogit"><code>transf.ilogit</code></a> &middot; <a href="#c-transf-ilogit-int"><code>transf.ilogit.int</code></a> &middot; <a href="#c-transf-ilogit-mode"><code>transf.ilogit.mode</code></a> &middot; <a href="#c-transf-ipft"><code>transf.ipft</code></a> &middot; <a href="#c-transf-ipft-hm"><code>transf.ipft.hm</code></a> &middot; <a href="#c-transf-iprobit"><code>transf.iprobit</code></a> &middot; <a href="#c-transf-iprobit-int"><code>transf.iprobit.int</code></a> &middot; <a href="#c-transf-iprobit-mode"><code>transf.iprobit.mode</code></a> &middot; <a href="#c-transf-irft"><code>transf.irft</code></a> &middot; <a href="#c-transf-isqrt"><code>transf.isqrt</code></a> &middot; <a href="#c-transf-lnortod-logis"><code>transf.lnortod.logis</code></a> &middot; <a href="#c-transf-lnortod-norm"><code>transf.lnortod.norm</code></a> &middot; <a href="#c-transf-lnortord"><code>transf.lnortord</code></a> &middot; <a href="#c-transf-lnortorr"><code>transf.lnortorr</code></a> &middot; <a href="#c-transf-lnortortet-digby"><code>transf.lnortortet.digby</code></a> &middot; <a href="#c-transf-lnortortet-pearson"><code>transf.lnortortet.pearson</code></a> &middot; <a href="#c-transf-logit"><code>transf.logit</code></a> &middot; <a href="#c-transf-pft"><code>transf.pft</code></a> &middot; <a href="#c-transf-probit"><code>transf.probit</code></a> &middot; <a href="#c-transf-r2toz"><code>transf.r2toz</code></a> &middot; <a href="#c-transf-rpbtod"><code>transf.rpbtod</code></a> &middot; <a href="#c-transf-rpbtorbis"><code>transf.rpbtorbis</code></a> &middot; <a href="#c-transf-rtod"><code>transf.rtod</code></a> &middot; <a href="#c-transf-rtorpb"><code>transf.rtorpb</code></a> &middot; <a href="#c-transf-rtoz"><code>transf.rtoz</code></a> &middot; <a href="#c-transf-ztor"><code>transf.ztor</code></a> &middot; <a href="#c-transf-ztor-int"><code>transf.ztor.int</code></a> &middot; <a href="#c-transf-ztor-mode"><code>transf.ztor.mode</code></a> &middot; <a href="#c-transf-ztor2"><code>transf.ztor2</code></a> &middot; <a href="#c-vec2mat"><code>vec2mat</code></a></p>
```

```{raw} html
<article class="cmp" id="c-aggregate-escalc">
<h3><code>aggregate.escalc</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>aggregate_escalc</code> &rarr; reference: <a href="reference/aggregate_escalc.html"><code>aggregate_escalc</code></a> <span class="badge ok" data-name="aggregate_escalc">Measured</span></dd>
<dt>Argument renames</dt><dd><code>na.rm</code> is <code>na_rm</code> here; <code>var.names</code> is <code>var_names</code> here</dd>
<dt>How results differ</dt><dd>R returns an escalc data frame. Python returns the package&#x27;s Escalc table type.</dd>
<dt>Behaviour differences</dt><dd><ul><li>na.rm is written na_rm and var.names is var_names. select takes column names or 0-based positions; subset takes a logical mask or 1-based positions.</li><li>The digits argument, if left out, takes an internal &#x27;unset&#x27; marker (R: missing).</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded as the escalc-methods group: 240 pass, 0 fail; the report does not say which methods the 240 cases cover) <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/aggregate.escalc.html">R <code>metafor</code>: <code>aggregate.escalc</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/escalc_methods.py:1260</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-bldiag">
<h3><code>bldiag</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>bldiag</code> &rarr; reference: <a href="reference/bldiag.html"><code>bldiag</code></a> <span class="badge ok" data-name="bldiag">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>R returns a matrix (class vcovmat is kept when any input has it). Python returns an RArray that keeps the class &#x27;vcovmat&#x27; when any input has it.</dd>
<dt>Behaviour differences</dt><dd><ul><li>Blocks are passed as separate arguments or as one list or dict. Scalars and vectors become diagonal blocks, and sparse inputs are made dense.</li><li>order permutes rows and columns as in R; because Python cannot see whether R&#x27;s order() was called inside the argument, the extra flag order_called must be set when the value is already the output of order().</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the reshape group: 979 Python passes against 978 R cases; no per-function breakdown is reported) Counts not reconciled: 979 passes are recorded against 978 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/bldiag.html">R <code>metafor</code>: <code>bldiag</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/reshape.py:1431</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-blsplit">
<h3><code>blsplit</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>blsplit</code> &rarr; reference: <a href="reference/blsplit.html"><code>blsplit</code></a> <span class="badge ok" data-name="blsplit">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>R returns a list of blocks (named by cluster). Python returns a dict keyed by the cluster labels as text; a missing cluster uses the key None.</dd>
<dt>Behaviour differences</dt><dd><ul><li>fun can be a callable or the name of a NumPy function; args can be a dict (named extra arguments), a list or tuple (positional) or None.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the reshape group: 979 Python passes against 978 R cases; no per-function breakdown is reported) Counts not reconciled: 979 passes are recorded against 978 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/blsplit.html">R <code>metafor</code>: <code>blsplit</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/reshape.py:1533</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-cmicalc">
<h3><code>cmicalc</code> <span class="badge nv">NOT VERIFIED against R</span></h3>
<dl class="ev">
<dt>Name here</dt><dd>none when this record was written; now <code>cmicalc</code> &rarr; reference: <a href="reference/cmicalc.html"><code>cmicalc</code></a> <span class="badge ok" data-name="cmicalc">Measured</span></dd>
<dt>Update</dt><dd>This record was written before <code>cmicalc</code> was added, so where it says there is no Python version it is out of date. It is the Python version of this R function now; the status of each is shown next to its link under Name here.</dd>
<dt>Argument renames</dt><dd>none</dd>
<dt>How results differ</dt><dd>No Python function of this name; nothing is returned.</dd>
<dt>Behaviour differences</dt><dd><ul><li>This function is not provided in the Python package (not in the list of exported names); use the R package for it.</li></ul></dd>
<dt>What was recorded</dt><dd>not verified <span class="small">This R function itself has no comparison with R on record. The status next to each Python name above is that function's own status, which comes from its own record (a recorded group comparison or a translation test).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/cmicalc.html">R <code>metafor</code>: <code>cmicalc</code></a></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-contrmat">
<h3><code>contrmat</code> <span class="badge nv">NOT VERIFIED against R</span></h3>
<dl class="ev">
<dt>Name here</dt><dd>none when this record was written; now <code>contrmat</code> &rarr; reference: <a href="reference/contrmat.html"><code>contrmat</code></a> <span class="badge ok" data-name="contrmat">Measured</span></dd>
<dt>Update</dt><dd>This record was written before <code>contrmat</code> was added, so where it says there is no Python version it is out of date. It is the Python version of this R function now; the status of each is shown next to its link under Name here.</dd>
<dt>Argument renames</dt><dd>none</dd>
<dt>How results differ</dt><dd>No Python function of this name; nothing is returned.</dd>
<dt>Behaviour differences</dt><dd><ul><li>This function is not provided in the Python package (not in the list of exported names); use the R package for it.</li></ul></dd>
<dt>What was recorded</dt><dd>not verified <span class="small">This R function itself has no comparison with R on record. The status next to each Python name above is that function's own status, which comes from its own record (a recorded group comparison or a translation test).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/contrmat.html">R <code>metafor</code>: <code>contrmat</code></a></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-deltamethod">
<h3><code>deltamethod</code> <span class="badge nv">NOT VERIFIED against R</span></h3>
<dl class="ev">
<dt>Name here</dt><dd>none when this record was written; now <code>deltamethod</code> &rarr; reference: <a href="reference/deltamethod.html"><code>deltamethod</code></a> <span class="badge ok" data-name="deltamethod">Measured</span></dd>
<dt>Update</dt><dd>This record was written before <code>deltamethod</code> was added, so where it says there is no Python version it is out of date. It is the Python version of this R function now; the status of each is shown next to its link under Name here.</dd>
<dt>Argument renames</dt><dd>none</dd>
<dt>How results differ</dt><dd>No Python function of this name; nothing is returned.</dd>
<dt>Behaviour differences</dt><dd><ul><li>This function is not provided in the Python package (not in the list of exported names); use the R package for it.</li></ul></dd>
<dt>What was recorded</dt><dd>not verified <span class="small">This R function itself has no comparison with R on record. The status next to each Python name above is that function's own status, which comes from its own record (a recorded group comparison or a translation test).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/deltamethod.html">R <code>metafor</code>: <code>deltamethod</code></a></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-dfround">
<h3><code>dfround</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>dfround</code> &rarr; reference: <a href="reference/dfround.html"><code>dfround</code></a> <span class="badge ok" data-name="dfround">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Both return the rounded data frame; Python returns an RDataFrame (the package&#x27;s own table type).</dd>
<dt>Behaviour differences</dt><dd><ul><li>Python accepts an RDataFrame, a NumPy 2-D array, an RMatrix or a pandas-like table; a plain dict is rejected with the same error R gives for a non-data-frame.</li><li>If digits is not given both use 0.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the group &#x27;helpers, conv, fmt, transf&#x27;: 1121 Python passes against 1120 R cases, 0 failed; no per-function breakdown is reported) Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/dfround.html">R <code>metafor</code>: <code>dfround</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/helpers.py:126</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-emmprep">
<h3><code>emmprep</code> <span class="badge ok">Measured, 2 cases set aside</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>emmprep</code> &rarr; reference: <a href="reference/emmprep.html"><code>emmprep</code></a> <span class="badge ok" data-name="emmprep">Measured, 2 cases set aside</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>R returns the reference grid created by emmeans::qdrg. Python returns an EmmGrid object built by the package&#x27;s own code (the R emmeans package is not used).</dd>
<dt>Behaviour differences</dt><dd><ul><li>Works for ordinary univariate and rma.glmm fits fitted with a moderator formula; it stops with an error if redundant predictors were dropped or no formula was given.</li><li>The data, df, sigma and tran inputs can be passed as keyword arguments; the verbose output is written to the stream given by file (default standard output).</li><li>Joint tests and contrasts on the result are not covered by the recorded comparison.</li></ul></dd>
<dt>What was recorded</dt><dd>The record lists gaps: 27 cases within 1e-4; 8 not implemented when this was recorded (emmprep is Done in the 1 December status record; only emmeans() on the grid was checked); joint tests and contrasts not covered <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/emmprep.html">R <code>metafor</code>: <code>emmprep</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/mf_options.py:253</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-fmtp">
<h3><code>fmtp</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>fmtp</code> &rarr; reference: <a href="reference/fmtp.html"><code>fmtp</code></a> <span class="badge ok" data-name="fmtp">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>R returns a character vector. Python returns an RStrVec (a list of strings that prints like an R character vector, with a leading [1]).</dd>
<dt>Behaviour differences</dt><dd><ul><li>Formats p-values as text. Defaults match R (digits 4, no leading zero added).</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the group &#x27;helpers, conv, fmt, transf&#x27;: 1121 Python passes against 1120 R cases, 0 failed; no per-function breakdown is reported) Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/formatters.html">R <code>metafor</code>: <code>fmtp</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/fmt.py:35</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-fmtp2">
<h3><code>fmtp2</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>fmtp2</code> &rarr; reference: <a href="reference/fmtp2.html"><code>fmtp2</code></a> <span class="badge ok" data-name="fmtp2">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>R returns a character vector. Python returns an RStrVec (a list of strings that prints like an R character vector, with a leading [1]).</dd>
<dt>Behaviour differences</dt><dd><ul><li>Formats p-values as text using the two cutoffs (0.001 and 0.06) as R does; defaults match R.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the group &#x27;helpers, conv, fmt, transf&#x27;: 1121 Python passes against 1120 R cases, 0 failed; no per-function breakdown is reported) Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/formatters.html">R <code>metafor</code>: <code>fmtp2</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/fmt.py:65</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-fmtt">
<h3><code>fmtt</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>fmtt</code> &rarr; reference: <a href="reference/fmtt.html"><code>fmtt</code></a> <span class="badge ok" data-name="fmtt">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>R returns a character vector. Python returns an RStrVec (a list of strings that prints like an R character vector, with a leading [1]).</dd>
<dt>Behaviour differences</dt><dd><ul><li>Formats a test statistic with its degrees of freedom and p-value as text. Python&#x27;s digits default is 4.0 (a float) where R has 4; the output was shown to agree on one example (t(df = 5) = 2.1000, p-val = 0.0300).</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the group &#x27;helpers, conv, fmt, transf&#x27;: 1121 Python passes against 1120 R cases, 0 failed; no per-function breakdown is reported) Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/formatters.html">R <code>metafor</code>: <code>fmtt</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/fmt.py:170</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-fmtx">
<h3><code>fmtx</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>fmtx</code> &rarr; reference: <a href="reference/fmtx.html"><code>fmtx</code></a> <span class="badge ok" data-name="fmtx">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>R returns a character vector. Python returns an RStrVec (a list of strings that prints like an R character vector, with a leading [1]).</dd>
<dt>Behaviour differences</dt><dd><ul><li>Formats numbers as text with a fixed number of digits; defaults match R.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the group &#x27;helpers, conv, fmt, transf&#x27;: 1121 Python passes against 1120 R cases, 0 failed; no per-function breakdown is reported) Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/formatters.html">R <code>metafor</code>: <code>fmtx</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/fmt.py:100</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-getmfopt">
<h3><code>getmfopt</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>getmfopt</code> &rarr; reference: <a href="reference/getmfopt.html"><code>getmfopt</code></a> <span class="badge ok" data-name="getmfopt">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>R returns the option value or the default. Python returns the same, read from a module-level store instead of R&#x27;s options(&#x27;<code>metafor</code>&#x27;).</dd>
<dt>Behaviour differences</dt><dd><ul><li>The option name is passed as a string (getmfopt(&#x27;digits&#x27;)); R takes the unquoted name (getmfopt(digits)).</li><li>The option store is a Python dict held in the package, not R&#x27;s session options, so settings do not carry over to or from R.</li><li>Asking for an option when the stored state is not a dict raises an error that mimics R&#x27;s &#x27;subscript out of bounds&#x27;.</li></ul></dd>
<dt>What was recorded</dt><dd>The record lists gaps: 58 of 61 getmfopt/setmfopt cases pass and 3 were not run; option effects 11 of 11 <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/mfopt.html">R <code>metafor</code>: <code>getmfopt</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/mf_options.py:35</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-matreg">
<h3><code>matreg</code> <span class="badge ok">Measured, 1 case set aside</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>matreg</code> &rarr; reference: <a href="reference/matreg.html"><code>matreg</code></a> <span class="badge ok" data-name="matreg">Measured, 1 case set aside</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>R returns an object of class matreg (a list). Python returns a Matreg, a dict subclass whose entries can also be read as attributes; the keys are given in both R-style dotted form (&#x27;fit.stats&#x27;, &#x27;sigma2.ml&#x27;) and underscore form (&#x27;fit_stats&#x27;, &#x27;sigma2_ml&#x27;).</dd>
<dt>Behaviour differences</dt><dd><ul><li>The R arguments digits and ... are not accepted.</li><li>The data are given as R (a correlation or covariance matrix); to supply variable names pass R as a tuple (matrix, names). The formula form y=&#x27;a~b&#x27; is accepted as text.</li><li>The level argument keeps R&#x27;s meaning (95 for 95 per cent).</li><li>Print, summary, confint and predict for the result are not provided; only coef, vcov, sigma, logLik, AIC and BIC methods exist.</li><li>R arguments with no Python counterpart in the signature: digits.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement within tolerance (23 of 23 cases agree to 1e-10; print, summary, confint and predict of the result are recorded as not verified) <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/matreg.html">R <code>metafor</code>: <code>matreg</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/matreg_fit.py:71</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-metafor-news">
<h3><code>metafor.news</code> <span class="badge nv">NOT VERIFIED against R</span></h3>
<dl class="ev">
<dt>Name here</dt><dd>none (no function of this name here)</dd>
<dt>Argument renames</dt><dd>none</dd>
<dt>How results differ</dt><dd>No Python function of this name; nothing is returned.</dd>
<dt>Behaviour differences</dt><dd><ul><li>This function is not provided in the Python package (not in the list of exported names); use the R package for it.</li></ul></dd>
<dt>What was recorded</dt><dd>not verified</dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/metafor.news.html">R <code>metafor</code>: <code>metafor.news</code></a></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-pairmat">
<h3><code>pairmat</code> <span class="badge nv">NOT VERIFIED against R</span></h3>
<dl class="ev">
<dt>Name here</dt><dd>none when this record was written; now <code>pairmat</code> &rarr; reference: <a href="reference/pairmat.html"><code>pairmat</code></a> <span class="badge ok" data-name="pairmat">Measured</span></dd>
<dt>Update</dt><dd>This record was written before <code>pairmat</code> was added, so where it says there is no Python version it is out of date. It is the Python version of this R function now; the status of each is shown next to its link under Name here.</dd>
<dt>Argument renames</dt><dd>none</dd>
<dt>How results differ</dt><dd>No Python function of this name; nothing is returned.</dd>
<dt>Behaviour differences</dt><dd><ul><li>This function is not provided in the Python package (not in the list of exported names); use the R package for it.</li></ul></dd>
<dt>What was recorded</dt><dd>not verified <span class="small">This R function itself has no comparison with R on record. The status next to each Python name above is that function's own status, which comes from its own record (a recorded group comparison or a translation test).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/pairmat.html">R <code>metafor</code>: <code>pairmat</code></a></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-predict-matreg">
<h3><code>predict.matreg</code> <span class="badge nv">NOT VERIFIED against R</span></h3>
<dl class="ev">
<dt>Name here</dt><dd>none when this record was written; now <code>predict_matreg</code>, <code>format_predict_matreg</code>, <code>print_predict_matreg</code> &rarr; reference: <a href="reference/predict_matreg.html"><code>predict_matreg</code></a> <span class="badge ok" data-name="predict_matreg">Measured</span>, <a href="reference/format_predict_matreg.html"><code>format_predict_matreg</code></a> <span class="badge ok" data-name="format_predict_matreg">Measured</span>, <a href="reference/print_predict_matreg.html"><code>print_predict_matreg</code></a> <span class="badge ok" data-name="print_predict_matreg">Measured</span></dd>
<dt>Update</dt><dd>This record was written before <code>predict_matreg</code>, <code>format_predict_matreg</code>, <code>print_predict_matreg</code> were added, so where it says there is no Python version it is out of date. They are the Python version of this R function now; the status of each is shown next to its link under Name here.</dd>
<dt>Argument renames</dt><dd>none</dd>
<dt>How results differ</dt><dd>Not available: the Matreg result has no predict method.</dd>
<dt>Behaviour differences</dt><dd><ul><li>Predictions from a matreg() fit are not provided by the package.</li></ul></dd>
<dt>What was recorded</dt><dd>not verified (the matreg record covers only the matreg() fit itself; methods on the result are not itemised) <span class="small">This R function itself has no comparison with R on record. The status next to each Python name above is that function's own status, which comes from its own record (a recorded group comparison or a translation test).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/predict.matreg.html">R <code>metafor</code>: <code>predict.matreg</code></a></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-replmiss">
<h3><code>replmiss</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>replmiss</code> &rarr; reference: <a href="reference/replmiss.html"><code>replmiss</code></a> <span class="badge ok" data-name="replmiss">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>R returns a vector of the same type as x. Python returns a list when given a list and a NumPy array when given an array.</dd>
<dt>Behaviour differences</dt><dd><ul><li>Replaces missing entries of x with the value y (optionally looked up in data). In Python a missing number is NaN.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the group &#x27;helpers, conv, fmt, transf&#x27;: 1121 Python passes against 1120 R cases, 0 failed; no per-function breakdown is reported) Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/replmiss.html">R <code>metafor</code>: <code>replmiss</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/helpers.py:32</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-reporter">
<h3><code>reporter</code> <span class="badge ok">Measured, 2 cases set aside</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>reporter</code> &rarr; reference: <a href="reference/reporter.html"><code>reporter</code></a> <span class="badge ok" data-name="reporter">Measured, 2 cases set aside</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Python returns the path of the written .Rmd file. R returns the path of the output file invisibly, after rendering.</dd>
<dt>Behaviour differences</dt><dd><ul><li>Only the R Markdown text is written. Rendering to html, pdf or docx, copying references.bib and apa.csl, saving the .rdata file and opening the output are not done.</li><li>Because Python has no deparse(substitute(x)), the model&#x27;s name and call text are passed as object_name and call.</li><li>The default for open is False (R: TRUE).</li></ul></dd>
<dt>What was recorded</dt><dd>The record lists gaps: R Markdown text 11 of 11 lines-for-lines and error messages 13 of 13; reporter to PDF needs pdflatex and is not verified <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/reporter.html">R <code>metafor</code>: <code>reporter</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/mf_options.py:634</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-reporter-rma-uni">
<h3><code>reporter.rma.uni</code> <span class="badge ok">Measured, 2 cases set aside</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>reporter</code> &rarr; reference: <a href="reference/reporter.html"><code>reporter</code></a> <span class="badge ok" data-name="reporter">Measured, 2 cases set aside</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>As for reporter(): Python returns the path of the written .Rmd file; there is no separate method.</dd>
<dt>Behaviour differences</dt><dd><ul><li>In Python this is the one function reporter(); it handles the univariate-model case. Rendering, bibliography copying, the .rdata file and open=TRUE are not done; object_name and call replace R&#x27;s deparse(substitute(x)) and capture.output(x$call).</li><li>The defaults differ: open is False (R: TRUE), verbose is False (R: TRUE), and footnotes is False as in R.</li></ul></dd>
<dt>What was recorded</dt><dd>The record lists gaps: R Markdown text 11 of 11 and error messages 13 of 13; reporter to PDF needs pdflatex and is not verified <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/reporter.html">R <code>metafor</code>: <code>reporter.rma.uni</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/mf_options.py:634</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-setmfopt">
<h3><code>setmfopt</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>setmfopt</code> &rarr; reference: <a href="reference/setmfopt.html"><code>setmfopt</code></a> <span class="badge ok" data-name="setmfopt">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Python returns None (R returns nothing visible).</dd>
<dt>Behaviour differences</dt><dd><ul><li>Options are given as keyword arguments (setmfopt(digits=3)); unnamed arguments are ignored, as in R. Setting an option to None removes it, as setting it to NULL does in R.</li><li>The checks on the values (space must be logical, digits numeric, theme one of the listed names, fg and bg text) follow R and raise ValueError.</li></ul></dd>
<dt>What was recorded</dt><dd>The record lists gaps: 58 of 61 getmfopt/setmfopt cases pass and 3 were not run; option effects 11 of 11 <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/mfopt.html">R <code>metafor</code>: <code>setmfopt</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/mf_options.py:70</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-to-long">
<h3><code>to.long</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>to_long</code> &rarr; reference: <a href="reference/to_long.html"><code>to_long</code></a> <span class="badge ok" data-name="to_long">Measured</span></dd>
<dt>Argument renames</dt><dd><code>var.names</code> is <code>var_names</code> here</dd>
<dt>How results differ</dt><dd>R returns a data frame. Python returns an RFrame (the package&#x27;s table type).</dd>
<dt>Behaviour differences</dt><dd><ul><li>var.names is written var_names. subset takes a logical mask or 1-based positions (as in R), and append takes True/False, 1-based column positions or (partial) column names.</li><li>The na.action is read from the package&#x27;s options store rather than R&#x27;s options.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the reshape group: 979 Python passes against 978 R cases; no per-function breakdown is reported) Counts not reconciled: 979 passes are recorded against 978 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/to.long.html">R <code>metafor</code>: <code>to.long</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/reshape.py:869</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-to-table">
<h3><code>to.table</code> <span class="badge ok">Measured</span> <span class="badge nv">not confirmed yet</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>to_table</code> &rarr; reference: <a href="reference/to_table.html"><code>to_table</code></a> <span class="badge ok" data-name="to_table">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>unconfirmed: R returns a table (the return value of to.table is not compared here); Python returns the package&#x27;s own array-with-names type.</dd>
<dt>Behaviour differences</dt><dd><ul><li>Arguments follow R; extra keyword arguments are accepted. Python&#x27;s positions in rows and cols are not recorded here as 0- or 1-based (unconfirmed).</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the reshape group: 979 Python passes against 978 R cases; no per-function breakdown is reported) Counts not reconciled: 979 passes are recorded against 978 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/to.table.html">R <code>metafor</code>: <code>to.table</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/reshape.py:1031</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-to-wide">
<h3><code>to.wide</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>to_wide</code> &rarr; reference: <a href="reference/to_wide.html"><code>to_wide</code></a> <span class="badge ok" data-name="to_wide">Measured</span></dd>
<dt>Argument renames</dt><dd><code>var.names</code> is <code>var_names</code> here</dd>
<dt>How results differ</dt><dd>R returns a data frame. Python returns the package&#x27;s table type (RFrame).</dd>
<dt>Behaviour differences</dt><dd><ul><li>var.names is written var_names and its default is a tuple. postfix defaults to (&#x27;.1&#x27;, &#x27;.2&#x27;) as in R.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the reshape group: 979 Python passes against 978 R cases; no per-function breakdown is reported) Counts not reconciled: 979 passes are recorded against 978 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/to.wide.html">R <code>metafor</code>: <code>to.wide</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/reshape.py:1147</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-transf-abt">
<h3><code>transf.abt</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>transf_abt</code> &rarr; reference: <a href="reference/transf_abt.html"><code>transf_abt</code></a> <span class="badge ok" data-name="transf_abt">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Python returns a float for a single number and a NumPy array for a vector (R returns a numeric vector); out-of-range input gives NaN (R: NaN with a warning).</dd>
<dt>Behaviour differences</dt><dd><ul><li>Scalar input returns a Python float and vector input returns a NumPy array; values outside the valid range give NaN with a warning (&#x27;NaNs produced&#x27;), as in R.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the group &#x27;helpers, conv, fmt, transf&#x27;: 1121 Python passes against 1120 R cases, 0 failed; no per-function breakdown is reported) Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/transf.html">R <code>metafor</code>: <code>transf.abt</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/transf.py:580</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-transf-ahw">
<h3><code>transf.ahw</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>transf_ahw</code> &rarr; reference: <a href="reference/transf_ahw.html"><code>transf_ahw</code></a> <span class="badge ok" data-name="transf_ahw">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Python returns a float for a single number and a NumPy array for a vector (R returns a numeric vector); out-of-range input gives NaN (R: NaN with a warning).</dd>
<dt>Behaviour differences</dt><dd><ul><li>Scalar input returns a Python float and vector input returns a NumPy array; values outside the valid range give NaN with a warning (&#x27;NaNs produced&#x27;), as in R.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the group &#x27;helpers, conv, fmt, transf&#x27;: 1121 Python passes against 1120 R cases, 0 failed; no per-function breakdown is reported) Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/transf.html">R <code>metafor</code>: <code>transf.ahw</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/transf.py:528</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-transf-arcsin">
<h3><code>transf.arcsin</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>transf_arcsin</code> &rarr; reference: <a href="reference/transf_arcsin.html"><code>transf_arcsin</code></a> <span class="badge ok" data-name="transf_arcsin">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Python returns a float for a single number and a NumPy array for a vector (R returns a numeric vector); out-of-range input gives NaN (R: NaN with a warning).</dd>
<dt>Behaviour differences</dt><dd><ul><li>Scalar input returns a Python float and vector input returns a NumPy array; values outside the valid range give NaN with a warning (&#x27;NaNs produced&#x27;), as in R.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the group &#x27;helpers, conv, fmt, transf&#x27;: 1121 Python passes against 1120 R cases, 0 failed; no per-function breakdown is reported) Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/transf.html">R <code>metafor</code>: <code>transf.arcsin</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/transf.py:338</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-transf-clestod">
<h3><code>transf.clestod</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>transf_clestod</code> &rarr; reference: <a href="reference/transf_clestod.html"><code>transf_clestod</code></a> <span class="badge ok" data-name="transf_clestod">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Python returns a float for a single number and a NumPy array for a vector (R returns a numeric vector); out-of-range input gives NaN (R: NaN with a warning).</dd>
<dt>Behaviour differences</dt><dd><ul><li>Scalar input returns a Python float and vector input returns a NumPy array; values outside the valid range give NaN with a warning (&#x27;NaNs produced&#x27;), as in R.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the group &#x27;helpers, conv, fmt, transf&#x27;: 1121 Python passes against 1120 R cases, 0 failed; no per-function breakdown is reported) Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/transf.html">R <code>metafor</code>: <code>transf.clestod</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/transf.py:662</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-transf-dtobesd">
<h3><code>transf.dtobesd</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>transf_dtobesd</code> &rarr; reference: <a href="reference/transf_dtobesd.html"><code>transf_dtobesd</code></a> <span class="badge ok" data-name="transf_dtobesd">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Python returns a float for a single number and a NumPy array for a vector (R returns a numeric vector); out-of-range input gives NaN (R: NaN with a warning).</dd>
<dt>Behaviour differences</dt><dd><ul><li>Scalar input returns a Python float and vector input returns a NumPy array; values outside the valid range give NaN with a warning (&#x27;NaNs produced&#x27;), as in R.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the group &#x27;helpers, conv, fmt, transf&#x27;: 1121 Python passes against 1120 R cases, 0 failed; no per-function breakdown is reported) Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/transf.html">R <code>metafor</code>: <code>transf.dtobesd</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/transf.py:691</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-transf-dtocles">
<h3><code>transf.dtocles</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>transf_dtocles</code> &rarr; reference: <a href="reference/transf_dtocles.html"><code>transf_dtocles</code></a> <span class="badge ok" data-name="transf_dtocles">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Python returns a float for a single number and a NumPy array for a vector (R returns a numeric vector); out-of-range input gives NaN (R: NaN with a warning).</dd>
<dt>Behaviour differences</dt><dd><ul><li>Scalar input returns a Python float and vector input returns a NumPy array; values outside the valid range give NaN with a warning (&#x27;NaNs produced&#x27;), as in R.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the group &#x27;helpers, conv, fmt, transf&#x27;: 1121 Python passes against 1120 R cases, 0 failed; no per-function breakdown is reported) Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/transf.html">R <code>metafor</code>: <code>transf.dtocles</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/transf.py:657</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-transf-dtocles-int">
<h3><code>transf.dtocles.int</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>transf_dtocles_int</code> &rarr; reference: <a href="reference/transf_dtocles_int.html"><code>transf_dtocles_int</code></a> <span class="badge ok" data-name="transf_dtocles_int">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Python returns a NumPy array, including for a single number input (observed for transf_ilogit_int: a length-1 array); R returns a numeric vector.</dd>
<dt>Behaviour differences</dt><dd><ul><li>Needs targs as a dict holding tau2 (for example {&#x27;tau2&#x27;: 0.1}); leaving it out raises a ValueError. R names the same list element tau2 in targs.</li><li>For a single number as input, Python returns a length-1 NumPy array rather than a plain float (observed for transf_ilogit_int).</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the group &#x27;helpers, conv, fmt, transf&#x27;: 1121 Python passes against 1120 R cases, 0 failed; no per-function breakdown is reported) Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/transf.html">R <code>metafor</code>: <code>transf.dtocles.int</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/transf.py:671</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-transf-dtocliffd">
<h3><code>transf.dtocliffd</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>transf_dtocliffd</code> &rarr; reference: <a href="reference/transf_dtocliffd.html"><code>transf_dtocliffd</code></a> <span class="badge ok" data-name="transf_dtocliffd">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Python returns a float for a single number and a NumPy array for a vector (R returns a numeric vector); out-of-range input gives NaN (R: NaN with a warning).</dd>
<dt>Behaviour differences</dt><dd><ul><li>Scalar input returns a Python float and vector input returns a NumPy array; values outside the valid range give NaN with a warning (&#x27;NaNs produced&#x27;), as in R.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the group &#x27;helpers, conv, fmt, transf&#x27;: 1121 Python passes against 1120 R cases, 0 failed; no per-function breakdown is reported) Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/transf.html">R <code>metafor</code>: <code>transf.dtocliffd</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/transf.py:686</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-transf-dtolnor-logis">
<h3><code>transf.dtolnor.logis</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>transf_dtolnor_logis</code> &rarr; reference: <a href="reference/transf_dtolnor_logis.html"><code>transf_dtolnor_logis</code></a> <span class="badge ok" data-name="transf_dtolnor_logis">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Python returns a float for a single number and a NumPy array for a vector (R returns a numeric vector); out-of-range input gives NaN (R: NaN with a warning).</dd>
<dt>Behaviour differences</dt><dd><ul><li>Scalar input returns a Python float and vector input returns a NumPy array; values outside the valid range give NaN with a warning (&#x27;NaNs produced&#x27;), as in R.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the group &#x27;helpers, conv, fmt, transf&#x27;: 1121 Python passes against 1120 R cases, 0 failed; no per-function breakdown is reported) Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/transf.html">R <code>metafor</code>: <code>transf.dtolnor.logis</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/transf.py:859</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-transf-dtolnor-norm">
<h3><code>transf.dtolnor.norm</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>transf_dtolnor_norm</code> &rarr; reference: <a href="reference/transf_dtolnor_norm.html"><code>transf_dtolnor_norm</code></a> <span class="badge ok" data-name="transf_dtolnor_norm">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Python returns a float for a single number and a NumPy array for a vector (R returns a numeric vector); out-of-range input gives NaN (R: NaN with a warning).</dd>
<dt>Behaviour differences</dt><dd><ul><li>Scalar input returns a Python float and vector input returns a NumPy array; values outside the valid range give NaN with a warning (&#x27;NaNs produced&#x27;), as in R.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the group &#x27;helpers, conv, fmt, transf&#x27;: 1121 Python passes against 1120 R cases, 0 failed; no per-function breakdown is reported) Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/transf.html">R <code>metafor</code>: <code>transf.dtolnor.norm</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/transf.py:854</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-transf-dtomd">
<h3><code>transf.dtomd</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>transf_dtomd</code> &rarr; reference: <a href="reference/transf_dtomd.html"><code>transf_dtomd</code></a> <span class="badge ok" data-name="transf_dtomd">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Python returns a float for a single number and a NumPy array for a vector (R returns a numeric vector); out-of-range input gives NaN (R: NaN with a warning).</dd>
<dt>Behaviour differences</dt><dd><ul><li>Scalar input returns a Python float and vector input returns a NumPy array; values outside the valid range give NaN with a warning (&#x27;NaNs produced&#x27;), as in R.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the group &#x27;helpers, conv, fmt, transf&#x27;: 1121 Python passes against 1120 R cases, 0 failed; no per-function breakdown is reported) Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/transf.html">R <code>metafor</code>: <code>transf.dtomd</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/transf.py:698</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-transf-dtoovl">
<h3><code>transf.dtoovl</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>transf_dtoovl</code> &rarr; reference: <a href="reference/transf_dtoovl.html"><code>transf_dtoovl</code></a> <span class="badge ok" data-name="transf_dtoovl">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Python returns a float for a single number and a NumPy array for a vector (R returns a numeric vector); out-of-range input gives NaN (R: NaN with a warning).</dd>
<dt>Behaviour differences</dt><dd><ul><li>Scalar input returns a Python float and vector input returns a NumPy array; values outside the valid range give NaN with a warning (&#x27;NaNs produced&#x27;), as in R.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the group &#x27;helpers, conv, fmt, transf&#x27;: 1121 Python passes against 1120 R cases, 0 failed; no per-function breakdown is reported) Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/transf.html">R <code>metafor</code>: <code>transf.dtoovl</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/transf.py:652</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-transf-dtorbis">
<h3><code>transf.dtorbis</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>transf_dtorbis</code> &rarr; reference: <a href="reference/transf_dtorbis.html"><code>transf_dtorbis</code></a> <span class="badge ok" data-name="transf_dtorbis">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Python returns a float for a single number and a NumPy array for a vector (R returns a numeric vector); out-of-range input gives NaN (R: NaN with a warning).</dd>
<dt>Behaviour differences</dt><dd><ul><li>Scalar input returns a Python float and vector input returns a NumPy array; values outside the valid range give NaN with a warning (&#x27;NaNs produced&#x27;), as in R.</li><li>The extra argument(s) n1i, n2i have no default in R&#x27;s signature; in Python they default to None, and None stands for R&#x27;s missing (for example transf_rtorpb(0.3) uses pi = 0.5 as R does). Where R has no fallback (for example ni for transf_ipft), Python raises a ValueError saying the argument is missing.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the group &#x27;helpers, conv, fmt, transf&#x27;: 1121 Python passes against 1120 R cases, 0 failed; no per-function breakdown is reported) Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/transf.html">R <code>metafor</code>: <code>transf.dtorbis</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/transf.py:734</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-transf-dtorpb">
<h3><code>transf.dtorpb</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>transf_dtorpb</code> &rarr; reference: <a href="reference/transf_dtorpb.html"><code>transf_dtorpb</code></a> <span class="badge ok" data-name="transf_dtorpb">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Python returns a float for a single number and a NumPy array for a vector (R returns a numeric vector); out-of-range input gives NaN (R: NaN with a warning).</dd>
<dt>Behaviour differences</dt><dd><ul><li>Scalar input returns a Python float and vector input returns a NumPy array; values outside the valid range give NaN with a warning (&#x27;NaNs produced&#x27;), as in R.</li><li>The extra argument(s) n1i, n2i have no default in R&#x27;s signature; in Python they default to None, and None stands for R&#x27;s missing (for example transf_rtorpb(0.3) uses pi = 0.5 as R does). Where R has no fallback (for example ni for transf_ipft), Python raises a ValueError saying the argument is missing.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the group &#x27;helpers, conv, fmt, transf&#x27;: 1121 Python passes against 1120 R cases, 0 failed; no per-function breakdown is reported) Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/transf.html">R <code>metafor</code>: <code>transf.dtorpb</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/transf.py:726</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-transf-dtou1">
<h3><code>transf.dtou1</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>transf_dtou1</code> &rarr; reference: <a href="reference/transf_dtou1.html"><code>transf_dtou1</code></a> <span class="badge ok" data-name="transf_dtou1">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Python returns a float for a single number and a NumPy array for a vector (R returns a numeric vector); out-of-range input gives NaN (R: NaN with a warning).</dd>
<dt>Behaviour differences</dt><dd><ul><li>Scalar input returns a Python float and vector input returns a NumPy array; values outside the valid range give NaN with a warning (&#x27;NaNs produced&#x27;), as in R.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the group &#x27;helpers, conv, fmt, transf&#x27;: 1121 Python passes against 1120 R cases, 0 failed; no per-function breakdown is reported) Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/transf.html">R <code>metafor</code>: <code>transf.dtou1</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/transf.py:636</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-transf-dtou2">
<h3><code>transf.dtou2</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>transf_dtou2</code> &rarr; reference: <a href="reference/transf_dtou2.html"><code>transf_dtou2</code></a> <span class="badge ok" data-name="transf_dtou2">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Python returns a float for a single number and a NumPy array for a vector (R returns a numeric vector); out-of-range input gives NaN (R: NaN with a warning).</dd>
<dt>Behaviour differences</dt><dd><ul><li>Scalar input returns a Python float and vector input returns a NumPy array; values outside the valid range give NaN with a warning (&#x27;NaNs produced&#x27;), as in R.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the group &#x27;helpers, conv, fmt, transf&#x27;: 1121 Python passes against 1120 R cases, 0 failed; no per-function breakdown is reported) Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/transf.html">R <code>metafor</code>: <code>transf.dtou2</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/transf.py:642</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-transf-dtou3">
<h3><code>transf.dtou3</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>transf_dtou3</code> &rarr; reference: <a href="reference/transf_dtou3.html"><code>transf_dtou3</code></a> <span class="badge ok" data-name="transf_dtou3">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Python returns a float for a single number and a NumPy array for a vector (R returns a numeric vector); out-of-range input gives NaN (R: NaN with a warning).</dd>
<dt>Behaviour differences</dt><dd><ul><li>Scalar input returns a Python float and vector input returns a NumPy array; values outside the valid range give NaN with a warning (&#x27;NaNs produced&#x27;), as in R.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the group &#x27;helpers, conv, fmt, transf&#x27;: 1121 Python passes against 1120 R cases, 0 failed; no per-function breakdown is reported) Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/transf.html">R <code>metafor</code>: <code>transf.dtou3</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/transf.py:647</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-transf-exp-int">
<h3><code>transf.exp.int</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>transf_exp_int</code> &rarr; reference: <a href="reference/transf_exp_int.html"><code>transf_exp_int</code></a> <span class="badge ok" data-name="transf_exp_int">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Python returns a NumPy array, including for a single number input (observed for transf_ilogit_int: a length-1 array); R returns a numeric vector.</dd>
<dt>Behaviour differences</dt><dd><ul><li>Needs targs as a dict holding tau2 (for example {&#x27;tau2&#x27;: 0.1}); leaving it out raises a ValueError. R names the same list element tau2 in targs.</li><li>For a single number as input, Python returns a length-1 NumPy array rather than a plain float (observed for transf_ilogit_int).</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the group &#x27;helpers, conv, fmt, transf&#x27;: 1121 Python passes against 1120 R cases, 0 failed; no per-function breakdown is reported) Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/transf.html">R <code>metafor</code>: <code>transf.exp.int</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/transf.py:263</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-transf-exp-mode">
<h3><code>transf.exp.mode</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>transf_exp_mode</code> &rarr; reference: <a href="reference/transf_exp_mode.html"><code>transf_exp_mode</code></a> <span class="badge ok" data-name="transf_exp_mode">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Python returns a NumPy array, including for a single number input (observed for transf_ilogit_int: a length-1 array); R returns a numeric vector.</dd>
<dt>Behaviour differences</dt><dd><ul><li>Needs targs as a dict holding tau2 (for example {&#x27;tau2&#x27;: 0.1}); leaving it out raises a ValueError.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the group &#x27;helpers, conv, fmt, transf&#x27;: 1121 Python passes against 1120 R cases, 0 failed; no per-function breakdown is reported) Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/transf.html">R <code>metafor</code>: <code>transf.exp.mode</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/transf.py:270</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-transf-iabt">
<h3><code>transf.iabt</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>transf_iabt</code> &rarr; reference: <a href="reference/transf_iabt.html"><code>transf_iabt</code></a> <span class="badge ok" data-name="transf_iabt">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Python returns a float for a single number and a NumPy array for a vector (R returns a numeric vector); out-of-range input gives NaN (R: NaN with a warning).</dd>
<dt>Behaviour differences</dt><dd><ul><li>Scalar input returns a Python float and vector input returns a NumPy array; values outside the valid range give NaN with a warning (&#x27;NaNs produced&#x27;), as in R.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the group &#x27;helpers, conv, fmt, transf&#x27;: 1121 Python passes against 1120 R cases, 0 failed; no per-function breakdown is reported) Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/transf.html">R <code>metafor</code>: <code>transf.iabt</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/transf.py:588</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-transf-iabt-int">
<h3><code>transf.iabt.int</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>transf_iabt_int</code> &rarr; reference: <a href="reference/transf_iabt_int.html"><code>transf_iabt_int</code></a> <span class="badge ok" data-name="transf_iabt_int">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Python returns a NumPy array, including for a single number input (observed for transf_ilogit_int: a length-1 array); R returns a numeric vector.</dd>
<dt>Behaviour differences</dt><dd><ul><li>Needs targs as a dict holding tau2 (for example {&#x27;tau2&#x27;: 0.1}); leaving it out raises a ValueError. R names the same list element tau2 in targs.</li><li>For a single number as input, Python returns a length-1 NumPy array rather than a plain float (observed for transf_ilogit_int).</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the group &#x27;helpers, conv, fmt, transf&#x27;: 1121 Python passes against 1120 R cases, 0 failed; no per-function breakdown is reported) Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/transf.html">R <code>metafor</code>: <code>transf.iabt.int</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/transf.py:597</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-transf-iabt-mode">
<h3><code>transf.iabt.mode</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>transf_iabt_mode</code> &rarr; reference: <a href="reference/transf_iabt_mode.html"><code>transf_iabt_mode</code></a> <span class="badge ok" data-name="transf_iabt_mode">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Python returns a NumPy array, including for a single number input (observed for transf_ilogit_int: a length-1 array); R returns a numeric vector.</dd>
<dt>Behaviour differences</dt><dd><ul><li>Needs targs as a dict holding tau2 (for example {&#x27;tau2&#x27;: 0.1}); leaving it out raises a ValueError.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the group &#x27;helpers, conv, fmt, transf&#x27;: 1121 Python passes against 1120 R cases, 0 failed; no per-function breakdown is reported) Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/transf.html">R <code>metafor</code>: <code>transf.iabt.mode</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/transf.py:616</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-transf-iahw">
<h3><code>transf.iahw</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>transf_iahw</code> &rarr; reference: <a href="reference/transf_iahw.html"><code>transf_iahw</code></a> <span class="badge ok" data-name="transf_iahw">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Python returns a float for a single number and a NumPy array for a vector (R returns a numeric vector); out-of-range input gives NaN (R: NaN with a warning).</dd>
<dt>Behaviour differences</dt><dd><ul><li>Scalar input returns a Python float and vector input returns a NumPy array; values outside the valid range give NaN with a warning (&#x27;NaNs produced&#x27;), as in R.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the group &#x27;helpers, conv, fmt, transf&#x27;: 1121 Python passes against 1120 R cases, 0 failed; no per-function breakdown is reported) Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/transf.html">R <code>metafor</code>: <code>transf.iahw</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/transf.py:535</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-transf-iahw-int">
<h3><code>transf.iahw.int</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>transf_iahw_int</code> &rarr; reference: <a href="reference/transf_iahw_int.html"><code>transf_iahw_int</code></a> <span class="badge ok" data-name="transf_iahw_int">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Python returns a NumPy array, including for a single number input (observed for transf_ilogit_int: a length-1 array); R returns a numeric vector.</dd>
<dt>Behaviour differences</dt><dd><ul><li>Needs targs as a dict holding tau2 (for example {&#x27;tau2&#x27;: 0.1}); leaving it out raises a ValueError. R names the same list element tau2 in targs.</li><li>For a single number as input, Python returns a length-1 NumPy array rather than a plain float (observed for transf_ilogit_int).</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the group &#x27;helpers, conv, fmt, transf&#x27;: 1121 Python passes against 1120 R cases, 0 failed; no per-function breakdown is reported) Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/transf.html">R <code>metafor</code>: <code>transf.iahw.int</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/transf.py:544</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-transf-iahw-mode">
<h3><code>transf.iahw.mode</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>transf_iahw_mode</code> &rarr; reference: <a href="reference/transf_iahw_mode.html"><code>transf_iahw_mode</code></a> <span class="badge ok" data-name="transf_iahw_mode">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Python returns a NumPy array, including for a single number input (observed for transf_ilogit_int: a length-1 array); R returns a numeric vector.</dd>
<dt>Behaviour differences</dt><dd><ul><li>Needs targs as a dict holding tau2 (for example {&#x27;tau2&#x27;: 0.1}); leaving it out raises a ValueError.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the group &#x27;helpers, conv, fmt, transf&#x27;: 1121 Python passes against 1120 R cases, 0 failed; no per-function breakdown is reported) Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/transf.html">R <code>metafor</code>: <code>transf.iahw.mode</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/transf.py:563</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-transf-iarcsin">
<h3><code>transf.iarcsin</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>transf_iarcsin</code> &rarr; reference: <a href="reference/transf_iarcsin.html"><code>transf_iarcsin</code></a> <span class="badge ok" data-name="transf_iarcsin">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Python returns a float for a single number and a NumPy array for a vector (R returns a numeric vector); out-of-range input gives NaN (R: NaN with a warning).</dd>
<dt>Behaviour differences</dt><dd><ul><li>Scalar input returns a Python float and vector input returns a NumPy array; values outside the valid range give NaN with a warning (&#x27;NaNs produced&#x27;), as in R.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the group &#x27;helpers, conv, fmt, transf&#x27;: 1121 Python passes against 1120 R cases, 0 failed; no per-function breakdown is reported) Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/transf.html">R <code>metafor</code>: <code>transf.iarcsin</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/transf.py:348</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-transf-iarcsin-int">
<h3><code>transf.iarcsin.int</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>transf_iarcsin_int</code> &rarr; reference: <a href="reference/transf_iarcsin_int.html"><code>transf_iarcsin_int</code></a> <span class="badge ok" data-name="transf_iarcsin_int">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Python returns a NumPy array, including for a single number input (observed for transf_ilogit_int: a length-1 array); R returns a numeric vector.</dd>
<dt>Behaviour differences</dt><dd><ul><li>Needs targs as a dict holding tau2 (for example {&#x27;tau2&#x27;: 0.1}); leaving it out raises a ValueError. R names the same list element tau2 in targs.</li><li>For a single number as input, Python returns a length-1 NumPy array rather than a plain float (observed for transf_ilogit_int).</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the group &#x27;helpers, conv, fmt, transf&#x27;: 1121 Python passes against 1120 R cases, 0 failed; no per-function breakdown is reported) Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/transf.html">R <code>metafor</code>: <code>transf.iarcsin.int</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/transf.py:360</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-transf-iarcsin-mode">
<h3><code>transf.iarcsin.mode</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>transf_iarcsin_mode</code> &rarr; reference: <a href="reference/transf_iarcsin_mode.html"><code>transf_iarcsin_mode</code></a> <span class="badge ok" data-name="transf_iarcsin_mode">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Python returns a NumPy array, including for a single number input (observed for transf_ilogit_int: a length-1 array); R returns a numeric vector.</dd>
<dt>Behaviour differences</dt><dd><ul><li>Needs targs as a dict holding tau2 (for example {&#x27;tau2&#x27;: 0.1}); leaving it out raises a ValueError.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the group &#x27;helpers, conv, fmt, transf&#x27;: 1121 Python passes against 1120 R cases, 0 failed; no per-function breakdown is reported) Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/transf.html">R <code>metafor</code>: <code>transf.iarcsin.mode</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/transf.py:379</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-transf-iirft">
<h3><code>transf.iirft</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>transf_iirft</code> &rarr; reference: <a href="reference/transf_iirft.html"><code>transf_iirft</code></a> <span class="badge ok" data-name="transf_iirft">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Python returns a float for a single number and a NumPy array for a vector (R returns a numeric vector); out-of-range input gives NaN (R: NaN with a warning).</dd>
<dt>Behaviour differences</dt><dd><ul><li>Scalar input returns a Python float and vector input returns a NumPy array; values outside the valid range give NaN with a warning (&#x27;NaNs produced&#x27;), as in R.</li><li>The extra argument(s) ti have no default in R&#x27;s signature; in Python they default to None, and None stands for R&#x27;s missing (for example transf_rtorpb(0.3) uses pi = 0.5 as R does). Where R has no fallback (for example ni for transf_ipft), Python raises a ValueError saying the argument is missing.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the group &#x27;helpers, conv, fmt, transf&#x27;: 1121 Python passes against 1120 R cases, 0 failed; no per-function breakdown is reported) Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/transf.html">R <code>metafor</code>: <code>transf.iirft</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/transf.py:513</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-transf-ilogit">
<h3><code>transf.ilogit</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>transf_ilogit</code> &rarr; reference: <a href="reference/transf_ilogit.html"><code>transf_ilogit</code></a> <span class="badge ok" data-name="transf_ilogit">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Python returns a float for a single number and a NumPy array for a vector (R returns a numeric vector); out-of-range input gives NaN (R: NaN with a warning).</dd>
<dt>Behaviour differences</dt><dd><ul><li>Scalar input returns a Python float and vector input returns a NumPy array; values outside the valid range give NaN with a warning (&#x27;NaNs produced&#x27;), as in R.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the group &#x27;helpers, conv, fmt, transf&#x27;: 1121 Python passes against 1120 R cases, 0 failed; no per-function breakdown is reported) Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/transf.html">R <code>metafor</code>: <code>transf.ilogit</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/transf.py:289</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-transf-ilogit-int">
<h3><code>transf.ilogit.int</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>transf_ilogit_int</code> &rarr; reference: <a href="reference/transf_ilogit_int.html"><code>transf_ilogit_int</code></a> <span class="badge ok" data-name="transf_ilogit_int">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Python returns a NumPy array, including for a single number input (observed for transf_ilogit_int: a length-1 array); R returns a numeric vector.</dd>
<dt>Behaviour differences</dt><dd><ul><li>Needs targs as a dict holding tau2 (for example {&#x27;tau2&#x27;: 0.1}); leaving it out raises a ValueError. R names the same list element tau2 in targs.</li><li>For a single number as input, Python returns a length-1 NumPy array rather than a plain float (observed for transf_ilogit_int).</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the group &#x27;helpers, conv, fmt, transf&#x27;: 1121 Python passes against 1120 R cases, 0 failed; no per-function breakdown is reported) Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/transf.html">R <code>metafor</code>: <code>transf.ilogit.int</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/transf.py:295</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-transf-ilogit-mode">
<h3><code>transf.ilogit.mode</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>transf_ilogit_mode</code> &rarr; reference: <a href="reference/transf_ilogit_mode.html"><code>transf_ilogit_mode</code></a> <span class="badge ok" data-name="transf_ilogit_mode">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Python returns a NumPy array, including for a single number input (observed for transf_ilogit_int: a length-1 array); R returns a numeric vector.</dd>
<dt>Behaviour differences</dt><dd><ul><li>Needs targs as a dict holding tau2 (for example {&#x27;tau2&#x27;: 0.1}); leaving it out raises a ValueError.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the group &#x27;helpers, conv, fmt, transf&#x27;: 1121 Python passes against 1120 R cases, 0 failed; no per-function breakdown is reported) Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/transf.html">R <code>metafor</code>: <code>transf.ilogit.mode</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/transf.py:309</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-transf-ipft">
<h3><code>transf.ipft</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>transf_ipft</code> &rarr; reference: <a href="reference/transf_ipft.html"><code>transf_ipft</code></a> <span class="badge ok" data-name="transf_ipft">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Python returns a float for a single number and a NumPy array for a vector (R returns a numeric vector); out-of-range input gives NaN (R: NaN with a warning).</dd>
<dt>Behaviour differences</dt><dd><ul><li>Scalar input returns a Python float and vector input returns a NumPy array; values outside the valid range give NaN with a warning (&#x27;NaNs produced&#x27;), as in R.</li><li>The extra argument(s) ni have no default in R&#x27;s signature; in Python they default to None, and None stands for R&#x27;s missing (for example transf_rtorpb(0.3) uses pi = 0.5 as R does). Where R has no fallback (for example ni for transf_ipft), Python raises a ValueError saying the argument is missing.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the group &#x27;helpers, conv, fmt, transf&#x27;: 1121 Python passes against 1120 R cases, 0 failed; no per-function breakdown is reported) Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/transf.html">R <code>metafor</code>: <code>transf.ipft</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/transf.py:476</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-transf-ipft-hm">
<h3><code>transf.ipft.hm</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>transf_ipft_hm</code> &rarr; reference: <a href="reference/transf_ipft_hm.html"><code>transf_ipft_hm</code></a> <span class="badge ok" data-name="transf_ipft_hm">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Python returns a float for a single number and a NumPy array for a vector (R returns a numeric vector); out-of-range input gives NaN (R: NaN with a warning).</dd>
<dt>Behaviour differences</dt><dd><ul><li>Needs targs (a dict) as in R; Python gives it a default of None.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the group &#x27;helpers, conv, fmt, transf&#x27;: 1121 Python passes against 1120 R cases, 0 failed; no per-function breakdown is reported) Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/transf.html">R <code>metafor</code>: <code>transf.ipft.hm</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/transf.py:482</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-transf-iprobit">
<h3><code>transf.iprobit</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>transf_iprobit</code> &rarr; reference: <a href="reference/transf_iprobit.html"><code>transf_iprobit</code></a> <span class="badge ok" data-name="transf_iprobit">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Python returns a float for a single number and a NumPy array for a vector (R returns a numeric vector); out-of-range input gives NaN (R: NaN with a warning).</dd>
<dt>Behaviour differences</dt><dd><ul><li>Scalar input returns a Python float and vector input returns a NumPy array; values outside the valid range give NaN with a warning (&#x27;NaNs produced&#x27;), as in R.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the group &#x27;helpers, conv, fmt, transf&#x27;: 1121 Python passes against 1120 R cases, 0 failed; no per-function breakdown is reported) Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/transf.html">R <code>metafor</code>: <code>transf.iprobit</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/transf.py:408</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-transf-iprobit-int">
<h3><code>transf.iprobit.int</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>transf_iprobit_int</code> &rarr; reference: <a href="reference/transf_iprobit_int.html"><code>transf_iprobit_int</code></a> <span class="badge ok" data-name="transf_iprobit_int">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Python returns a NumPy array, including for a single number input (observed for transf_ilogit_int: a length-1 array); R returns a numeric vector.</dd>
<dt>Behaviour differences</dt><dd><ul><li>Needs targs as a dict holding tau2 (for example {&#x27;tau2&#x27;: 0.1}); leaving it out raises a ValueError. R names the same list element tau2 in targs.</li><li>For a single number as input, Python returns a length-1 NumPy array rather than a plain float (observed for transf_ilogit_int).</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the group &#x27;helpers, conv, fmt, transf&#x27;: 1121 Python passes against 1120 R cases, 0 failed; no per-function breakdown is reported) Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/transf.html">R <code>metafor</code>: <code>transf.iprobit.int</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/transf.py:413</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-transf-iprobit-mode">
<h3><code>transf.iprobit.mode</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>transf_iprobit_mode</code> &rarr; reference: <a href="reference/transf_iprobit_mode.html"><code>transf_iprobit_mode</code></a> <span class="badge ok" data-name="transf_iprobit_mode">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Python returns a NumPy array, including for a single number input (observed for transf_ilogit_int: a length-1 array); R returns a numeric vector.</dd>
<dt>Behaviour differences</dt><dd><ul><li>Needs targs as a dict holding tau2 (for example {&#x27;tau2&#x27;: 0.1}); leaving it out raises a ValueError.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the group &#x27;helpers, conv, fmt, transf&#x27;: 1121 Python passes against 1120 R cases, 0 failed; no per-function breakdown is reported) Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/transf.html">R <code>metafor</code>: <code>transf.iprobit.mode</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/transf.py:427</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-transf-irft">
<h3><code>transf.irft</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>transf_irft</code> &rarr; reference: <a href="reference/transf_irft.html"><code>transf_irft</code></a> <span class="badge ok" data-name="transf_irft">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Python returns a float for a single number and a NumPy array for a vector (R returns a numeric vector); out-of-range input gives NaN (R: NaN with a warning).</dd>
<dt>Behaviour differences</dt><dd><ul><li>Scalar input returns a Python float and vector input returns a NumPy array; values outside the valid range give NaN with a warning (&#x27;NaNs produced&#x27;), as in R.</li><li>The extra argument(s) ti have no default in R&#x27;s signature; in Python they default to None, and None stands for R&#x27;s missing (for example transf_rtorpb(0.3) uses pi = 0.5 as R does). Where R has no fallback (for example ni for transf_ipft), Python raises a ValueError saying the argument is missing.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the group &#x27;helpers, conv, fmt, transf&#x27;: 1121 Python passes against 1120 R cases, 0 failed; no per-function breakdown is reported) Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/transf.html">R <code>metafor</code>: <code>transf.irft</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/transf.py:507</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-transf-isqrt">
<h3><code>transf.isqrt</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>transf_isqrt</code> &rarr; reference: <a href="reference/transf_isqrt.html"><code>transf_isqrt</code></a> <span class="badge ok" data-name="transf_isqrt">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Python returns a float for a single number and a NumPy array for a vector (R returns a numeric vector); out-of-range input gives NaN (R: NaN with a warning).</dd>
<dt>Behaviour differences</dt><dd><ul><li>Scalar input returns a Python float and vector input returns a NumPy array; values outside the valid range give NaN with a warning (&#x27;NaNs produced&#x27;), as in R.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the group &#x27;helpers, conv, fmt, transf&#x27;: 1121 Python passes against 1120 R cases, 0 failed; no per-function breakdown is reported) Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/transf.html">R <code>metafor</code>: <code>transf.isqrt</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/transf.py:495</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-transf-lnortod-logis">
<h3><code>transf.lnortod.logis</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>transf_lnortod_logis</code> &rarr; reference: <a href="reference/transf_lnortod_logis.html"><code>transf_lnortod_logis</code></a> <span class="badge ok" data-name="transf_lnortod_logis">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Python returns a float for a single number and a NumPy array for a vector (R returns a numeric vector); out-of-range input gives NaN (R: NaN with a warning).</dd>
<dt>Behaviour differences</dt><dd><ul><li>Scalar input returns a Python float and vector input returns a NumPy array; values outside the valid range give NaN with a warning (&#x27;NaNs produced&#x27;), as in R.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the group &#x27;helpers, conv, fmt, transf&#x27;: 1121 Python passes against 1120 R cases, 0 failed; no per-function breakdown is reported) Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/transf.html">R <code>metafor</code>: <code>transf.lnortod.logis</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/transf.py:849</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-transf-lnortod-norm">
<h3><code>transf.lnortod.norm</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>transf_lnortod_norm</code> &rarr; reference: <a href="reference/transf_lnortod_norm.html"><code>transf_lnortod_norm</code></a> <span class="badge ok" data-name="transf_lnortod_norm">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Python returns a float for a single number and a NumPy array for a vector (R returns a numeric vector); out-of-range input gives NaN (R: NaN with a warning).</dd>
<dt>Behaviour differences</dt><dd><ul><li>Scalar input returns a Python float and vector input returns a NumPy array; values outside the valid range give NaN with a warning (&#x27;NaNs produced&#x27;), as in R.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the group &#x27;helpers, conv, fmt, transf&#x27;: 1121 Python passes against 1120 R cases, 0 failed; no per-function breakdown is reported) Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/transf.html">R <code>metafor</code>: <code>transf.lnortod.norm</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/transf.py:844</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-transf-lnortord">
<h3><code>transf.lnortord</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>transf_lnortord</code> &rarr; reference: <a href="reference/transf_lnortord.html"><code>transf_lnortord</code></a> <span class="badge ok" data-name="transf_lnortord">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Python returns a float for a single number and a NumPy array for a vector (R returns a numeric vector); out-of-range input gives NaN (R: NaN with a warning).</dd>
<dt>Behaviour differences</dt><dd><ul><li>Scalar input returns a Python float and vector input returns a NumPy array; values outside the valid range give NaN with a warning (&#x27;NaNs produced&#x27;), as in R.</li><li>The extra argument(s) pc have no default in R&#x27;s signature; in Python they default to None, and None stands for R&#x27;s missing (for example transf_rtorpb(0.3) uses pi = 0.5 as R does). Where R has no fallback (for example ni for transf_ipft), Python raises a ValueError saying the argument is missing.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the group &#x27;helpers, conv, fmt, transf&#x27;: 1121 Python passes against 1120 R cases, 0 failed; no per-function breakdown is reported) Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/transf.html">R <code>metafor</code>: <code>transf.lnortord</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/transf.py:828</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-transf-lnortorr">
<h3><code>transf.lnortorr</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>transf_lnortorr</code> &rarr; reference: <a href="reference/transf_lnortorr.html"><code>transf_lnortorr</code></a> <span class="badge ok" data-name="transf_lnortorr">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Python returns a float for a single number and a NumPy array for a vector (R returns a numeric vector); out-of-range input gives NaN (R: NaN with a warning).</dd>
<dt>Behaviour differences</dt><dd><ul><li>Scalar input returns a Python float and vector input returns a NumPy array; values outside the valid range give NaN with a warning (&#x27;NaNs produced&#x27;), as in R.</li><li>The extra argument(s) pc have no default in R&#x27;s signature; in Python they default to None, and None stands for R&#x27;s missing (for example transf_rtorpb(0.3) uses pi = 0.5 as R does). Where R has no fallback (for example ni for transf_ipft), Python raises a ValueError saying the argument is missing.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the group &#x27;helpers, conv, fmt, transf&#x27;: 1121 Python passes against 1120 R cases, 0 failed; no per-function breakdown is reported) Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/transf.html">R <code>metafor</code>: <code>transf.lnortorr</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/transf.py:836</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-transf-lnortortet-digby">
<h3><code>transf.lnortortet.digby</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>transf_lnortortet_digby</code> &rarr; reference: <a href="reference/transf_lnortortet_digby.html"><code>transf_lnortortet_digby</code></a> <span class="badge ok" data-name="transf_lnortortet_digby">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Python returns a float for a single number and a NumPy array for a vector (R returns a numeric vector); out-of-range input gives NaN (R: NaN with a warning).</dd>
<dt>Behaviour differences</dt><dd><ul><li>Scalar input returns a Python float and vector input returns a NumPy array; values outside the valid range give NaN with a warning (&#x27;NaNs produced&#x27;), as in R.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the group &#x27;helpers, conv, fmt, transf&#x27;: 1121 Python passes against 1120 R cases, 0 failed; no per-function breakdown is reported) Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/transf.html">R <code>metafor</code>: <code>transf.lnortortet.digby</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/transf.py:871</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-transf-lnortortet-pearson">
<h3><code>transf.lnortortet.pearson</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>transf_lnortortet_pearson</code> &rarr; reference: <a href="reference/transf_lnortortet_pearson.html"><code>transf_lnortortet_pearson</code></a> <span class="badge ok" data-name="transf_lnortortet_pearson">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Python returns a float for a single number and a NumPy array for a vector (R returns a numeric vector); out-of-range input gives NaN (R: NaN with a warning).</dd>
<dt>Behaviour differences</dt><dd><ul><li>Scalar input returns a Python float and vector input returns a NumPy array; values outside the valid range give NaN with a warning (&#x27;NaNs produced&#x27;), as in R.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the group &#x27;helpers, conv, fmt, transf&#x27;: 1121 Python passes against 1120 R cases, 0 failed; no per-function breakdown is reported) Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/transf.html">R <code>metafor</code>: <code>transf.lnortortet.pearson</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/transf.py:864</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-transf-logit">
<h3><code>transf.logit</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>transf_logit</code> &rarr; reference: <a href="reference/transf_logit.html"><code>transf_logit</code></a> <span class="badge ok" data-name="transf_logit">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Python returns a float for a single number and a NumPy array for a vector (R returns a numeric vector); out-of-range input gives NaN (R: NaN with a warning).</dd>
<dt>Behaviour differences</dt><dd><ul><li>Scalar input returns a Python float and vector input returns a NumPy array; values outside the valid range give NaN with a warning (&#x27;NaNs produced&#x27;), as in R.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the group &#x27;helpers, conv, fmt, transf&#x27;: 1121 Python passes against 1120 R cases, 0 failed; no per-function breakdown is reported) Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/transf.html">R <code>metafor</code>: <code>transf.logit</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/transf.py:281</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-transf-pft">
<h3><code>transf.pft</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>transf_pft</code> &rarr; reference: <a href="reference/transf_pft.html"><code>transf_pft</code></a> <span class="badge ok" data-name="transf_pft">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Python returns a float for a single number and a NumPy array for a vector (R returns a numeric vector); out-of-range input gives NaN (R: NaN with a warning).</dd>
<dt>Behaviour differences</dt><dd><ul><li>Scalar input returns a Python float and vector input returns a NumPy array; values outside the valid range give NaN with a warning (&#x27;NaNs produced&#x27;), as in R.</li><li>The extra argument(s) ni have no default in R&#x27;s signature; in Python they default to None, and None stands for R&#x27;s missing (for example transf_rtorpb(0.3) uses pi = 0.5 as R does). Where R has no fallback (for example ni for transf_ipft), Python raises a ValueError saying the argument is missing.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the group &#x27;helpers, conv, fmt, transf&#x27;: 1121 Python passes against 1120 R cases, 0 failed; no per-function breakdown is reported) Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/transf.html">R <code>metafor</code>: <code>transf.pft</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/transf.py:460</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-transf-probit">
<h3><code>transf.probit</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>transf_probit</code> &rarr; reference: <a href="reference/transf_probit.html"><code>transf_probit</code></a> <span class="badge ok" data-name="transf_probit">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Python returns a float for a single number and a NumPy array for a vector (R returns a numeric vector); out-of-range input gives NaN (R: NaN with a warning).</dd>
<dt>Behaviour differences</dt><dd><ul><li>Scalar input returns a Python float and vector input returns a NumPy array; values outside the valid range give NaN with a warning (&#x27;NaNs produced&#x27;), as in R.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the group &#x27;helpers, conv, fmt, transf&#x27;: 1121 Python passes against 1120 R cases, 0 failed; no per-function breakdown is reported) Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/transf.html">R <code>metafor</code>: <code>transf.probit</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/transf.py:400</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-transf-r2toz">
<h3><code>transf.r2toz</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>transf_r2toz</code> &rarr; reference: <a href="reference/transf_r2toz.html"><code>transf_r2toz</code></a> <span class="badge ok" data-name="transf_r2toz">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Python returns a float for a single number and a NumPy array for a vector (R returns a numeric vector); out-of-range input gives NaN (R: NaN with a warning).</dd>
<dt>Behaviour differences</dt><dd><ul><li>Scalar input returns a Python float and vector input returns a NumPy array; values outside the valid range give NaN with a warning (&#x27;NaNs produced&#x27;), as in R.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the group &#x27;helpers, conv, fmt, transf&#x27;: 1121 Python passes against 1120 R cases, 0 failed; no per-function breakdown is reported) Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/transf.html">R <code>metafor</code>: <code>transf.r2toz</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/transf.py:247</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-transf-rpbtod">
<h3><code>transf.rpbtod</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>transf_rpbtod</code> &rarr; reference: <a href="reference/transf_rpbtod.html"><code>transf_rpbtod</code></a> <span class="badge ok" data-name="transf_rpbtod">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Python returns a float for a single number and a NumPy array for a vector (R returns a numeric vector); out-of-range input gives NaN (R: NaN with a warning).</dd>
<dt>Behaviour differences</dt><dd><ul><li>Scalar input returns a Python float and vector input returns a NumPy array; values outside the valid range give NaN with a warning (&#x27;NaNs produced&#x27;), as in R.</li><li>The extra argument(s) n1i, n2i have no default in R&#x27;s signature; in Python they default to None, and None stands for R&#x27;s missing (for example transf_rtorpb(0.3) uses pi = 0.5 as R does). Where R has no fallback (for example ni for transf_ipft), Python raises a ValueError saying the argument is missing.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the group &#x27;helpers, conv, fmt, transf&#x27;: 1121 Python passes against 1120 R cases, 0 failed; no per-function breakdown is reported) Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/transf.html">R <code>metafor</code>: <code>transf.rpbtod</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/transf.py:799</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-transf-rpbtorbis">
<h3><code>transf.rpbtorbis</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>transf_rpbtorbis</code> &rarr; reference: <a href="reference/transf_rpbtorbis.html"><code>transf_rpbtorbis</code></a> <span class="badge ok" data-name="transf_rpbtorbis">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Python returns a float for a single number and a NumPy array for a vector (R returns a numeric vector); out-of-range input gives NaN (R: NaN with a warning).</dd>
<dt>Behaviour differences</dt><dd><ul><li>Scalar input returns a Python float and vector input returns a NumPy array; values outside the valid range give NaN with a warning (&#x27;NaNs produced&#x27;), as in R.</li><li>The extra argument(s) pi have no default in R&#x27;s signature; in Python they default to None, and None stands for R&#x27;s missing (for example transf_rtorpb(0.3) uses pi = 0.5 as R does). Where R has no fallback (for example ni for transf_ipft), Python raises a ValueError saying the argument is missing.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the group &#x27;helpers, conv, fmt, transf&#x27;: 1121 Python passes against 1120 R cases, 0 failed; no per-function breakdown is reported) Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/transf.html">R <code>metafor</code>: <code>transf.rpbtorbis</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/transf.py:764</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-transf-rtod">
<h3><code>transf.rtod</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>transf_rtod</code> &rarr; reference: <a href="reference/transf_rtod.html"><code>transf_rtod</code></a> <span class="badge ok" data-name="transf_rtod">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Python returns a float for a single number and a NumPy array for a vector (R returns a numeric vector); out-of-range input gives NaN (R: NaN with a warning).</dd>
<dt>Behaviour differences</dt><dd><ul><li>Scalar input returns a Python float and vector input returns a NumPy array; values outside the valid range give NaN with a warning (&#x27;NaNs produced&#x27;), as in R.</li><li>The extra argument(s) n1i, n2i have no default in R&#x27;s signature; in Python they default to None, and None stands for R&#x27;s missing (for example transf_rtorpb(0.3) uses pi = 0.5 as R does). Where R has no fallback (for example ni for transf_ipft), Python raises a ValueError saying the argument is missing.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the group &#x27;helpers, conv, fmt, transf&#x27;: 1121 Python passes against 1120 R cases, 0 failed; no per-function breakdown is reported) Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/transf.html">R <code>metafor</code>: <code>transf.rtod</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/transf.py:782</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-transf-rtorpb">
<h3><code>transf.rtorpb</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>transf_rtorpb</code> &rarr; reference: <a href="reference/transf_rtorpb.html"><code>transf_rtorpb</code></a> <span class="badge ok" data-name="transf_rtorpb">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Python returns a float for a single number and a NumPy array for a vector (R returns a numeric vector); out-of-range input gives NaN (R: NaN with a warning).</dd>
<dt>Behaviour differences</dt><dd><ul><li>Scalar input returns a Python float and vector input returns a NumPy array; values outside the valid range give NaN with a warning (&#x27;NaNs produced&#x27;), as in R.</li><li>The extra argument(s) pi have no default in R&#x27;s signature; in Python they default to None, and None stands for R&#x27;s missing (for example transf_rtorpb(0.3) uses pi = 0.5 as R does). Where R has no fallback (for example ni for transf_ipft), Python raises a ValueError saying the argument is missing.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the group &#x27;helpers, conv, fmt, transf&#x27;: 1121 Python passes against 1120 R cases, 0 failed; no per-function breakdown is reported) Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/transf.html">R <code>metafor</code>: <code>transf.rtorpb</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/transf.py:773</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-transf-rtoz">
<h3><code>transf.rtoz</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>transf_rtoz</code> &rarr; reference: <a href="reference/transf_rtoz.html"><code>transf_rtoz</code></a> <span class="badge ok" data-name="transf_rtoz">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Python returns a float for a single number and a NumPy array for a vector (R returns a numeric vector); out-of-range input gives NaN (R: NaN with a warning).</dd>
<dt>Behaviour differences</dt><dd><ul><li>Scalar input returns a Python float and vector input returns a NumPy array; values outside the valid range give NaN with a warning (&#x27;NaNs produced&#x27;), as in R.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the group &#x27;helpers, conv, fmt, transf&#x27;: 1121 Python passes against 1120 R cases, 0 failed; no per-function breakdown is reported) Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/transf.html">R <code>metafor</code>: <code>transf.rtoz</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/transf.py:203</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-transf-ztor">
<h3><code>transf.ztor</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>transf_ztor</code> &rarr; reference: <a href="reference/transf_ztor.html"><code>transf_ztor</code></a> <span class="badge ok" data-name="transf_ztor">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Python returns a float for a single number and a NumPy array for a vector (R returns a numeric vector); out-of-range input gives NaN (R: NaN with a warning).</dd>
<dt>Behaviour differences</dt><dd><ul><li>Scalar input returns a Python float and vector input returns a NumPy array; values outside the valid range give NaN with a warning (&#x27;NaNs produced&#x27;), as in R.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the group &#x27;helpers, conv, fmt, transf&#x27;: 1121 Python passes against 1120 R cases, 0 failed; no per-function breakdown is reported) Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/transf.html">R <code>metafor</code>: <code>transf.ztor</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/transf.py:211</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-transf-ztor-int">
<h3><code>transf.ztor.int</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>transf_ztor_int</code> &rarr; reference: <a href="reference/transf_ztor_int.html"><code>transf_ztor_int</code></a> <span class="badge ok" data-name="transf_ztor_int">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Python returns a NumPy array, including for a single number input (observed for transf_ilogit_int: a length-1 array); R returns a numeric vector.</dd>
<dt>Behaviour differences</dt><dd><ul><li>Needs targs as a dict holding tau2 (for example {&#x27;tau2&#x27;: 0.1}); leaving it out raises a ValueError. R names the same list element tau2 in targs.</li><li>For a single number as input, Python returns a length-1 NumPy array rather than a plain float (observed for transf_ilogit_int).</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the group &#x27;helpers, conv, fmt, transf&#x27;: 1121 Python passes against 1120 R cases, 0 failed; no per-function breakdown is reported) Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/transf.html">R <code>metafor</code>: <code>transf.ztor.int</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/transf.py:217</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-transf-ztor-mode">
<h3><code>transf.ztor.mode</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>transf_ztor_mode</code> &rarr; reference: <a href="reference/transf_ztor_mode.html"><code>transf_ztor_mode</code></a> <span class="badge ok" data-name="transf_ztor_mode">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Python returns a NumPy array, including for a single number input (observed for transf_ilogit_int: a length-1 array); R returns a numeric vector.</dd>
<dt>Behaviour differences</dt><dd><ul><li>Needs targs as a dict holding tau2 (for example {&#x27;tau2&#x27;: 0.1}); leaving it out raises a ValueError.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the group &#x27;helpers, conv, fmt, transf&#x27;: 1121 Python passes against 1120 R cases, 0 failed; no per-function breakdown is reported) Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/transf.html">R <code>metafor</code>: <code>transf.ztor.mode</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/transf.py:231</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-transf-ztor2">
<h3><code>transf.ztor2</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>transf_ztor2</code> &rarr; reference: <a href="reference/transf_ztor2.html"><code>transf_ztor2</code></a> <span class="badge ok" data-name="transf_ztor2">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Python returns a float for a single number and a NumPy array for a vector (R returns a numeric vector); out-of-range input gives NaN (R: NaN with a warning).</dd>
<dt>Behaviour differences</dt><dd><ul><li>Scalar input returns a Python float and vector input returns a NumPy array; values outside the valid range give NaN with a warning (&#x27;NaNs produced&#x27;), as in R.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (recorded only as the group &#x27;helpers, conv, fmt, transf&#x27;: 1121 Python passes against 1120 R cases, 0 failed; no per-function breakdown is reported) Counts not reconciled: 1121 passes are recorded against 1120 R cases. These numbers are not a match count. <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/transf.html">R <code>metafor</code>: <code>transf.ztor2</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/transf.py:254</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-vec2mat">
<h3><code>vec2mat</code> <span class="badge nv">NOT VERIFIED against R</span></h3>
<dl class="ev">
<dt>Name here</dt><dd>none when this record was written; now <code>vec2mat</code> &rarr; reference: <a href="reference/vec2mat.html"><code>vec2mat</code></a> <span class="badge ok" data-name="vec2mat">Measured</span></dd>
<dt>Update</dt><dd>This record was written before <code>vec2mat</code> was added, so where it says there is no Python version it is out of date. It is the Python version of this R function now; the status of each is shown next to its link under Name here.</dd>
<dt>Argument renames</dt><dd>none</dd>
<dt>How results differ</dt><dd>No Python function of this name; nothing is returned.</dd>
<dt>Behaviour differences</dt><dd><ul><li>This function is not provided in the Python package (not in the list of exported names); use the R package for it.</li></ul></dd>
<dt>What was recorded</dt><dd>not verified <span class="small">This R function itself has no comparison with R on record. The status next to each Python name above is that function's own status, which comes from its own record (a recorded group comparison or a translation test).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/vec2mat.html">R <code>metafor</code>: <code>vec2mat</code></a></dd>
</dl>
</article>
```

## Other Methods

```{raw} html
<p class="small">Entries in this section:</p><p class="anchors"><a href="#c-escalc-2"><code>[.escalc</code></a> &middot; <a href="#c-escalc-3"><code>$&lt;-.escalc</code></a> &middot; <a href="#c-cbind-escalc"><code>cbind.escalc</code></a> &middot; <a href="#c-rbind-escalc"><code>rbind.escalc</code></a> &middot; <a href="#c-head-escalc"><code>head.escalc</code></a> &middot; <a href="#c-as-data-frame-list-rma"><code>as.data.frame.list.rma</code></a> &middot; <a href="#c-as-matrix-list-rma"><code>as.matrix.list.rma</code></a> &middot; <a href="#c-list-rma"><code>[.list.rma</code></a> &middot; <a href="#c-head-list-rma"><code>head.list.rma</code></a> &middot; <a href="#c-tail-list-rma"><code>tail.list.rma</code></a> &middot; <a href="#c-list-rma-2"><code>$&lt;-.list.rma</code></a> &middot; <a href="#c-as-data-frame-confint-rma"><code>as.data.frame.confint.rma</code></a> &middot; <a href="#c-as-data-frame-list-confint-rma"><code>as.data.frame.list.confint.rma</code></a> &middot; <a href="#c-as-data-frame-anova-rma"><code>as.data.frame.anova.rma</code></a> &middot; <a href="#c-as-data-frame-list-anova-rma"><code>as.data.frame.list.anova.rma</code></a> &middot; <a href="#c-as-data-frame-vif-rma"><code>as.data.frame.vif.rma</code></a> &middot; <a href="#c-vcovmat"><code>[.vcovmat</code></a></p>
```

```{raw} html
<article class="cmp" id="c-escalc-2">
<h3><code>[.escalc</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>getitem_escalc</code> &rarr; reference: <a href="reference/getitem_escalc.html"><code>getitem_escalc</code></a> <span class="badge ok" data-name="getitem_escalc">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Returns an Escalc object (or an AttrArray when a single column is picked); missing rows are shown as NA entries.</dd>
<dt>Behaviour differences</dt><dd><ul><li>Row numbers you pass are counted from 0 in Python (R counts from 1), so row 1 here is the second row; a row that does not exist gives an all-missing row, as in R.</li><li>Row selection accepts positions, row names, true/false vectors or a function of the columns; the effect-size attributes (sample sizes, study labels, measure) are carried to the result.</li><li>When drop=TRUE would give a single row of several columns, R returns a list; Python raises NotImplementedError instead.</li><li>After register_escalc_methods() runs (done on import), plain Python indexing e[...] calls this function.</li><li>The column-only form x[j] of R is selected with list_style=True.</li></ul></dd>
<dt>What was recorded</dt><dd>escalc methods suite: 240 pass, 0 fail in the recorded comparison (group result for the whole suite, not per function): agreement with R is recorded, with no numerical tolerance, <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/methods.escalc.html">R <code>metafor</code>: <code>[.escalc</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/escalc_methods.py:582</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-escalc-3">
<h3><code>$&lt;-.escalc</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>dollar_assign_escalc</code> &rarr; reference: <a href="reference/dollar_assign_escalc.html"><code>dollar_assign_escalc</code></a> <span class="badge ok" data-name="dollar_assign_escalc">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Changes the object in place and returns nothing useful; R returns a modified copy.</dd>
<dt>Behaviour differences</dt><dd><ul><li>Python changes the table you pass in place; R makes a copy.</li><li>Giving None removes the variable (R uses NULL).</li><li>A shorter value is repeated to fill the rows if its length divides the row count, otherwise an error is raised, as in R.</li><li>After registration, e[&#x27;name&#x27;] = value calls this function.</li></ul></dd>
<dt>What was recorded</dt><dd>escalc methods suite: 240 pass, 0 fail in the recorded comparison (group result for the whole suite, not per function): agreement with R is recorded, with no numerical tolerance, <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/methods.escalc.html">R <code>metafor</code>: <code>$&lt;-.escalc</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/escalc_methods.py:660</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-cbind-escalc">
<h3><code>cbind.escalc</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>cbind_escalc</code> &rarr; reference: <a href="reference/cbind_escalc.html"><code>cbind_escalc</code></a> <span class="badge ok" data-name="cbind_escalc">Measured</span></dd>
<dt>Argument renames</dt><dd><code>...</code> is <code>*args, **named</code> here</dd>
<dt>How results differ</dt><dd>Returns an Escalc object when the first argument is one.</dd>
<dt>Behaviour differences</dt><dd><ul><li>Python takes named items as keyword arguments; R takes them as name=value inside the dots.</li><li>The deparse.level argument has no equivalent; column names come only from the keywords or the input columns.</li><li>Also reachable as the static method Escalc.cbind.</li></ul></dd>
<dt>What was recorded</dt><dd>escalc methods suite: 240 pass, 0 fail in the recorded comparison (group result for the whole suite, not per function): agreement with R is recorded, with no numerical tolerance, <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/methods.escalc.html">R <code>metafor</code>: <code>cbind.escalc</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/escalc_methods.py:726</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-rbind-escalc">
<h3><code>rbind.escalc</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>rbind_escalc</code> &rarr; reference: <a href="reference/rbind_escalc.html"><code>rbind_escalc</code></a> <span class="badge ok" data-name="rbind_escalc">Measured</span></dd>
<dt>Argument renames</dt><dd><code>deparse.level</code> is <code>deparse_level</code> here</dd>
<dt>How results differ</dt><dd>Returns an Escalc object; sample-size and study-label bookkeeping of the effect size columns is carried over.</dd>
<dt>Behaviour differences</dt><dd><ul><li>Tables must have the same column names (any order); otherwise an error is raised, as in R.</li><li>Also reachable as the static method Escalc.rbind.</li></ul></dd>
<dt>What was recorded</dt><dd>escalc methods suite: 240 pass, 0 fail in the recorded comparison (group result for the whole suite, not per function): agreement with R is recorded, with no numerical tolerance, <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/methods.escalc.html">R <code>metafor</code>: <code>rbind.escalc</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/escalc_methods.py:823</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-head-escalc">
<h3><code>head.escalc</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>head_escalc</code> &rarr; reference: <a href="reference/head_escalc.html"><code>head_escalc</code></a> <span class="badge ok" data-name="head_escalc">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Returns an Escalc object with all attributes kept.</dd>
<dt>Behaviour differences</dt><dd><ul><li>Row counts are the same as in R (first n rows; a negative n drops rows from the end).</li><li>Also reachable as the method Escalc.head.</li></ul></dd>
<dt>What was recorded</dt><dd>escalc methods suite: 240 pass, 0 fail in the recorded comparison (group result for the whole suite, not per function): agreement with R is recorded, with no numerical tolerance, <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>In the source</dt><dd><code>src/metafor/escalc_methods.py:1169</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-as-data-frame-list-rma">
<h3><code>as.data.frame.list.rma</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>as_data_frame_list_rma</code> &rarr; reference: <a href="reference/as_data_frame_list_rma.html"><code>as_data_frame_list_rma</code></a> <span class="badge ok" data-name="as_data_frame_list_rma">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Returns the same content as R (return type not compared in this record).</dd>
<dt>Behaviour differences</dt><dd><ul><li>This row said that no Python counterpart was found; as_data_frame_list_rma exists and the 1 December status record lists it as Done.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (the 1 December status record lists it as Done; this record has no case count of its own) <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/methods.list.rma.html">R <code>metafor</code>: <code>as.data.frame.list.rma</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/tr_list_rma_vcovmat.py:144</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-as-matrix-list-rma">
<h3><code>as.matrix.list.rma</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>as_matrix_list_rma</code> &rarr; reference: <a href="reference/as_matrix_list_rma.html"><code>as_matrix_list_rma</code></a> <span class="badge ok" data-name="as_matrix_list_rma">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Returns the same content as R (return type not compared in this record).</dd>
<dt>Behaviour differences</dt><dd><ul><li>This row said that no Python counterpart was found; as_matrix_list_rma exists and the 1 December status record lists it as Done.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (the 1 December status record lists it as Done; this record has no case count of its own) <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/methods.list.rma.html">R <code>metafor</code>: <code>as.matrix.list.rma</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/tr_list_rma_vcovmat.py:168</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-list-rma">
<h3><code>[.list.rma</code> <span class="badge nv">NOT VERIFIED against R</span> <span class="badge nv">not confirmed yet</span></h3>
<dl class="ev">
<dt>Name here</dt><dd>none when this record was written; now <code>subset_list_rma</code> &rarr; reference: <a href="reference/subset_list_rma.html"><code>subset_list_rma</code></a> <span class="badge ok" data-name="subset_list_rma">Measured</span></dd>
<dt>Update</dt><dd>This record was written before <code>subset_list_rma</code> was added, so where it says there is no Python version it is out of date. It is the Python version of this R function now; the status of each is shown next to its link under Name here.</dd>
<dt>Argument renames</dt><dd>none</dd>
<dt>How results differ</dt><dd>No Python counterpart found.</dd>
<dt>Behaviour differences</dt><dd><ul><li>I found no Python function for this R method in src/metafor. The Python result of predict() and similar calls (class ListRma) supports only key lookup (x[&#x27;name&#x27;]), keys() and to_dict(); the API contract lists a counterpart, but its code was not found.</li><li>Key access x[&#x27;name&#x27;] exists for single entries only.</li></ul></dd>
<dt>What was recorded</dt><dd>not verified <span class="small">This R function itself has no comparison with R on record. The status next to each Python name above is that function's own status, which comes from its own record (a recorded group comparison or a translation test).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/methods.list.rma.html">R <code>metafor</code>: <code>[.list.rma</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/uni_methods.py:33 (class ListRma, no such method found)</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-head-list-rma">
<h3><code>head.list.rma</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>head_list_rma</code> &rarr; reference: <a href="reference/head_list_rma.html"><code>head_list_rma</code></a> <span class="badge ok" data-name="head_list_rma">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Returns the same content as R (return type not compared in this record).</dd>
<dt>Behaviour differences</dt><dd><ul><li>This row said that no Python counterpart was found; head_list_rma exists and the 1 December status record lists it as Done. There is no generic head() or tail(): call the function by name.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (the 1 December status record lists it as Done; this record has no case count of its own) <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/methods.list.rma.html">R <code>metafor</code>: <code>head.list.rma</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/tr_list_rma_vcovmat.py:119</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-tail-list-rma">
<h3><code>tail.list.rma</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>tail_list_rma</code> &rarr; reference: <a href="reference/tail_list_rma.html"><code>tail_list_rma</code></a> <span class="badge ok" data-name="tail_list_rma">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Returns the same content as R (return type not compared in this record).</dd>
<dt>Behaviour differences</dt><dd><ul><li>This row said that no Python counterpart was found; tail_list_rma exists and the 1 December status record lists it as Done. There is no generic head() or tail(): call the function by name.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (the 1 December status record lists it as Done; this record has no case count of its own) <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/methods.list.rma.html">R <code>metafor</code>: <code>tail.list.rma</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/tr_list_rma_vcovmat.py:126</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-list-rma-2">
<h3><code>$&lt;-.list.rma</code> <span class="badge nv">NOT VERIFIED against R</span> <span class="badge nv">not confirmed yet</span></h3>
<dl class="ev">
<dt>Name here</dt><dd>none when this record was written; now <code>set_list_rma</code> &rarr; reference: <a href="reference/set_list_rma.html"><code>set_list_rma</code></a> <span class="badge ok" data-name="set_list_rma">Measured</span></dd>
<dt>Update</dt><dd>This record was written before <code>set_list_rma</code> was added, so where it says there is no Python version it is out of date. It is the Python version of this R function now; the status of each is shown next to its link under Name here.</dd>
<dt>Argument renames</dt><dd>none</dd>
<dt>How results differ</dt><dd>No Python counterpart found.</dd>
<dt>Behaviour differences</dt><dd><ul><li>I found no Python function for this R method in src/metafor. The Python result of predict() and similar calls (class ListRma) supports only key lookup (x[&#x27;name&#x27;]), keys() and to_dict(); the API contract lists a counterpart, but its code was not found.</li><li>Not confirmed whether assignment is supported.</li></ul></dd>
<dt>What was recorded</dt><dd>not verified <span class="small">This R function itself has no comparison with R on record. The status next to each Python name above is that function's own status, which comes from its own record (a recorded group comparison or a translation test).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/methods.list.rma.html">R <code>metafor</code>: <code>$&lt;-.list.rma</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/uni_methods.py:33 (class ListRma, no such method found)</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-as-data-frame-confint-rma">
<h3><code>as.data.frame.confint.rma</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>as_data_frame_confint</code> &rarr; reference: <a href="reference/as_data_frame_confint.html"><code>as_data_frame_confint</code></a> <span class="badge ok" data-name="as_data_frame_confint">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Returns the same content as R (return type not compared in this record).</dd>
<dt>Behaviour differences</dt><dd><ul><li>This row said that no Python counterpart was found; as_data_frame_confint exists and the 1 December status record lists it as Done.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (the 1 December status record lists it as Done; this record has no case count of its own) <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/methods.confint.rma.html">R <code>metafor</code>: <code>as.data.frame.confint.rma</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/tr_list_rma_vcovmat.py:436</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-as-data-frame-list-confint-rma">
<h3><code>as.data.frame.list.confint.rma</code> <span class="badge nv">NOT VERIFIED against R</span> <span class="badge nv">not confirmed yet</span></h3>
<dl class="ev">
<dt>Name here</dt><dd>none when this record was written; now <code>as_data_frame_list_confint</code> &rarr; reference: <a href="reference/as_data_frame_list_confint.html"><code>as_data_frame_list_confint</code></a> <span class="badge ok" data-name="as_data_frame_list_confint">Measured</span></dd>
<dt>Update</dt><dd>This record was written before <code>as_data_frame_list_confint</code> was added, so where it says there is no Python version it is out of date. It is the Python version of this R function now; the status of each is shown next to its link under Name here.</dd>
<dt>Argument renames</dt><dd>none</dd>
<dt>How results differ</dt><dd>No Python counterpart found.</dd>
<dt>Behaviour differences</dt><dd><ul><li>I found no Python function for this R method in src/metafor; the Python confint() and anova() return their own result objects.</li><li>Convert the result with its own fields instead.</li></ul></dd>
<dt>What was recorded</dt><dd>not verified <span class="small">This R function itself has no comparison with R on record. The status next to each Python name above is that function's own status, which comes from its own record (a recorded group comparison or a translation test).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/methods.confint.rma.html">R <code>metafor</code>: <code>as.data.frame.list.confint.rma</code></a></dd>
<dt>In the source</dt><dd><code>not found in src/metafor</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-as-data-frame-anova-rma">
<h3><code>as.data.frame.anova.rma</code> <span class="badge nv">NOT VERIFIED against R</span> <span class="badge nv">not confirmed yet</span></h3>
<dl class="ev">
<dt>Name here</dt><dd>none when this record was written; now <code>as_data_frame_anova</code> &rarr; reference: <a href="reference/as_data_frame_anova.html"><code>as_data_frame_anova</code></a> <span class="badge ok" data-name="as_data_frame_anova">Measured</span></dd>
<dt>Update</dt><dd>This record was written before <code>as_data_frame_anova</code> was added, so where it says there is no Python version it is out of date. It is the Python version of this R function now; the status of each is shown next to its link under Name here.</dd>
<dt>Argument renames</dt><dd>none</dd>
<dt>How results differ</dt><dd>No Python counterpart found.</dd>
<dt>Behaviour differences</dt><dd><ul><li>I found no Python function for this R method in src/metafor; the Python confint() and anova() return their own result objects.</li><li>Convert the result with its own fields instead.</li></ul></dd>
<dt>What was recorded</dt><dd>not verified <span class="small">This R function itself has no comparison with R on record. The status next to each Python name above is that function's own status, which comes from its own record (a recorded group comparison or a translation test).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/methods.anova.rma.html">R <code>metafor</code>: <code>as.data.frame.anova.rma</code></a></dd>
<dt>In the source</dt><dd><code>not found in src/metafor</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-as-data-frame-list-anova-rma">
<h3><code>as.data.frame.list.anova.rma</code> <span class="badge ok">Measured</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>as_data_frame_list_anova</code> &rarr; reference: <a href="reference/as_data_frame_list_anova.html"><code>as_data_frame_list_anova</code></a> <span class="badge ok" data-name="as_data_frame_list_anova">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Returns the same content as R (return type not compared in this record).</dd>
<dt>Behaviour differences</dt><dd><ul><li>This row said that no Python counterpart was found; as_data_frame_list_anova exists and the 1 December status record lists it as Done.</li></ul></dd>
<dt>What was recorded</dt><dd>The record reports agreement with R but gives no numerical tolerance (the 1 December status record lists it as Done; this record has no case count of its own) <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 has replaced it; the status shown here comes from that comparison (see Verification).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/methods.anova.rma.html">R <code>metafor</code>: <code>as.data.frame.list.anova.rma</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/tr_list_rma_vcovmat.py:374</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-as-data-frame-vif-rma">
<h3><code>as.data.frame.vif.rma</code> <span class="badge nv">NOT VERIFIED against R</span></h3>
<dl class="ev">
<dt>Name here</dt><dd><code>as_data_frame_vif</code> &rarr; reference: <a href="reference/as_data_frame_vif.html"><code>as_data_frame_vif</code></a> <span class="badge ok" data-name="as_data_frame_vif">Measured</span></dd>
<dt>Argument renames</dt><dd>none (same argument names)</dd>
<dt>How results differ</dt><dd>Returns a plain dict of columns (spec, coefs, m, vif, sif and rownames), not a data frame; for a model with location and scale parts it returns a dict with beta and alpha entries.</dd>
<dt>Behaviour differences</dt><dd><ul><li>It is exported as <code>metafor</code>.as_data_frame_vif (earlier builds did not export it).</li><li>The spec column is dropped when every specification is numeric.</li></ul></dd>
<dt>What was recorded</dt><dd>not verified <span class="small">This R function itself has no comparison with R on record. The status next to each Python name above is that function's own status, which comes from its own record (a recorded group comparison or a translation test).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/methods.vif.rma.html">R <code>metafor</code>: <code>as.data.frame.vif.rma</code></a></dd>
<dt>In the source</dt><dd><code>src/metafor/bias_tests.py:1851</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-vcovmat">
<h3><code>[.vcovmat</code> <span class="badge nv">NOT VERIFIED against R</span> <span class="badge nv">not confirmed yet</span></h3>
<dl class="ev">
<dt>Name here</dt><dd>none when this record was written; now <code>subset_vcovmat</code> &rarr; reference: <a href="reference/subset_vcovmat.html"><code>subset_vcovmat</code></a> <span class="badge ok" data-name="subset_vcovmat">Measured, 10 cases set aside</span></dd>
<dt>Update</dt><dd>This record was written before <code>subset_vcovmat</code> was added, so where it says there is no Python version it is out of date. It is the Python version of this R function now; the status of each is shown next to its link under Name here.</dd>
<dt>Argument renames</dt><dd>none</dd>
<dt>How results differ</dt><dd>No Python counterpart found.</dd>
<dt>Behaviour differences</dt><dd><ul><li>I found no subsetting method for this matrix class in src/metafor; the API contract lists one.</li></ul></dd>
<dt>What was recorded</dt><dd>not verified <span class="small">This R function itself has no comparison with R on record. The status next to each Python name above is that function's own status, which comes from its own record (a recorded group comparison or a translation test).</span></dd>
<dt>R page</dt><dd><a href="https://wviechtb.github.io/metafor/reference/methods.vcovmat.html">R <code>metafor</code>: <code>[.vcovmat</code></a></dd>
<dt>In the source</dt><dd><code>not found in src/metafor</code></dd>
</dl>
</article>
```

## Miscellaneous Documentation

```{raw} html
<p class="small">Entries in this section:</p><p class="anchors"><a href="#c-misc-models"><code>misc-models</code></a> &middot; <a href="#c-misc-recs"><code>misc-recs</code></a> &middot; <a href="#c-misc-options"><code>misc-options</code></a></p>
```

```{raw} html
<article class="cmp" id="c-misc-models">
<h3><code>misc-models</code> <span class="badge na">Not applicable</span></h3>
<dl class="ev">
<dt>Name here</dt><dd>none (no function of this name here)</dd>
<dt>Argument renames</dt><dd>none</dd>
<dt>How results differ</dt><dd>Not applicable.</dd>
<dt>Behaviour differences</dt><dd><ul><li>This is a help page in R, not a function. The Python site has no page for it.</li></ul></dd>
<dt>What was recorded</dt><dd>not applicable (no function)</dd>
<dt>In the source</dt><dd><code>n/a</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-misc-recs">
<h3><code>misc-recs</code> <span class="badge na">Not applicable</span></h3>
<dl class="ev">
<dt>Name here</dt><dd>none (no function of this name here)</dd>
<dt>Argument renames</dt><dd>none</dd>
<dt>How results differ</dt><dd>Not applicable.</dd>
<dt>Behaviour differences</dt><dd><ul><li>This is a help page in R, not a function. The Python site has no page for it.</li></ul></dd>
<dt>What was recorded</dt><dd>not applicable (no function)</dd>
<dt>In the source</dt><dd><code>n/a</code></dd>
</dl>
</article>
```

```{raw} html
<article class="cmp" id="c-misc-options">
<h3><code>misc-options</code> <span class="badge na">Not applicable</span></h3>
<dl class="ev">
<dt>Name here</dt><dd>none (no function of this name here)</dd>
<dt>Argument renames</dt><dd>none</dd>
<dt>How results differ</dt><dd>Not applicable.</dd>
<dt>Behaviour differences</dt><dd><ul><li>This is a help page in R, not a function. The Python site has no page for it.</li></ul></dd>
<dt>What was recorded</dt><dd>not applicable (no function)</dd>
<dt>In the source</dt><dd><code>n/a</code></dd>
</dl>
</article>
```
