```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Type</p>
```

# `EmmGrid`

```{raw} html
<p class="rd-title sig-summary">Reference grid for estimated marginal means, as returned by :func:`emmprep`.</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">class metafor.EmmGrid(</span><span class="sig-l">    bhat, V, df, sigma, tran, formula, data, names, at=None, cov_reduce=None</span><span class="sig-l">)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/mf_options.py#L659-L1438">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small no-rd">No R help page: this is a Python-only type: R <code>metafor</code> has no help page for this name, so this page shows the Python signature and docstring only.</p>
```

## Documentation

```{raw} html
<pre class="docstring">Reference grid for estimated marginal means, as returned by :func:`emmprep`.

It holds the model coefficients, their variance-covariance matrix, the degrees of freedom, the residual
standard deviation ``sigma``, the link transformation, the model formula and the data. The reference grid
itself (all combinations of the factor levels, covariates at their means or at the values in ``at``) is
available as :attr:`levels` and :attr:`linfct`. The method :meth:`emmeans` computes estimated marginal means
(equal weights over the levels of the other factors); :meth:`pairs`, :meth:`contrast`, :meth:`test`,
:meth:`joint_tests` and :meth:`regrid` work on them as in the emmeans package, also within by variables
(a ``|`` in the specification). Weights other than equal weights, bias adjustment and trend estimation are
not available.

Attributes
----------
bhat : dict
    Coefficient estimates by name.
V : numpy.ndarray
    Variance-covariance matrix of the coefficients.
df : float
    Degrees of freedom (``inf`` if the model used z-tests).
sigma : float
    Residual standard deviation (square root of tau^2).
tran : str or None
    Link transformation (&quot;log&quot;, &quot;logit&quot;, &quot;probit&quot;, &quot;sqrt&quot;) or None.
formula : str
    Right-hand-side model formula.
data : dict
    Data used for the reference grid.
names : list of str
    Coefficient names.
levels : dict
    The levels (factors) or values (covariates) of each variable of the reference grid.
linfct : numpy.ndarray
    The linear functions (model matrix rows) of the reference grid, first variable varying fastest.

See Also
--------
emmprep</pre>
```


## R <code>metafor</code>

```{raw} html
<p>No R <code>metafor</code> function of this name. This is a Python-side name (container type, constant or helper).</p>
```

## Compared with R

```{raw} html
<div class="status-ok"><p><strong>Measured.</strong> The function&#x27;s group has a recorded comparison against R <code>metafor</code> 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found.</p></div>
<dl class="ev">
<dt>Group</dt><dd>the emmGrid of emmprep(): class and slots (bhat, V, df, sigma, tran, names, formula)</dd>
<dt>R reference cases</dt><dd>64</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>64 of the 64 compared R cases matched, 0 did not; 0 of the 64 are R errors, which Python also raised with the same text in 0; largest relative gap among passing value cases 2.9e-15; first comparison 64 of 64 (first comparison on 6 December 2026 (3054 of 3349); reruns of the Python side only on 6 December (3166) and 7 December 2026 (3181) against the same stored R results, tolerances and comparison script (post-fix, not blind); on 8 December 2026 the comparison script was repaired after the results were seen (3218 of 3349), and repaired again later that day after further fixes to the package (3292); reruns of the Python side only on 9 December (3292) and 10 December (3292); on 12 December, after further fixes to the package and a third repair of the script, 3293; after the fix to the package of 13 December 2026, 3303 of 3349; not blind (R 4.6.0, <code>metafor</code> 5.3.4); post-fix rerun of 13 December 2026 on the committed source of the package (local commit fc082a3a, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder py-rmals-mv-postfix-13dec/rt); post-fix rerun of 13 December 2026 on the committed source of the package (local commit 9c23b26f, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances (post-fix rerun, not blind; comparison folder docs-wire-py-14dec/rt); post-fix rerun of 15 December 2026 on the committed source of the package (local commit d85341f4, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the rma_mv R-order path on (the default on that platform) and the lme4-exact arithmetic of rma_glmm (post-fix rerun, not blind; comparison folder docs-wire-py-15dec-c/rt); post-fix rerun of 17 December 2026 on the committed source of the package (local commit 5b482be8, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with R&#x27;s arithmetic on by default for rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm (post-fix rerun, not blind; comparison folder e2-rerun-17dec/suite/rt); post-fix rerun of 20 December 2026 on the committed source of the package (local commit 4465222c, exported with git archive; uncommitted edits were not used), Python side only, against the same stored R results and the same tolerances, on macOS arm64 with the R-order defaults of that platform on (post-fix rerun, not blind; comparison folder p100/rerun/rt))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Python result classes and conditions (class chain, elements, call, warnings, error classes, IMPLEMENTED) against the R behaviour they stand for; every element of an R object is its own case. Post-fix rerun, not blind: the first comparison matched 3054 of 3349 cases, the rerun of 6 December 3166, and the rerun of 7 December 2026 3181 (168 did not), each of the Python side only against the same stored R results, tolerances and comparison script. 15 cases changed to matched on 7 December (PredictMatreg: its class and access by R name; IMPLEMENTED: the measures HR and HD are now listed). On 8 December 2026 the comparison script was repaired after the results were seen (not blind): it now gives Python the same dimension names that it gives R, and counts an attribute that is NULL in R and absent in Python as a match; 3218 of 3349 matched. Later the same day the package gained classes that stand for R&#x27;s classes rma, predict.rma and cumul.rma, and fixes to outdat of rma_uni and rma_mh and to update of a call with a formula. The comparison script&#x27;s table of class names was given lines for the three new classes, again after the results were seen (not blind); 74 cases changed to matched and none to not matched, and 3292 of 3349 matched. The reruns of 9 and 10 December matched the same 3292 cases. On 12 December, after further fixes to the package and a third repair of the script, 3293 of 3349 matched: 2 cases changed to matched and 1 to not matched (a/l_1/el/alpha). After the fix to the package of 13 December 2026 (local commit fc082a3a), 10 cases changed to matched and none to not matched, and 3303 of 3349 match (46 do not). 15 of the 19 names now match in every case (RmaUni, RmaMh, RmaPeto, ListRma, Matreg, SummaryMatreg, ConfintMatreg, PredictMatreg, DeltaMethod, EmmGrid, RmaCall, ConfintMvError, SelmodelCIError, MetaforWarning, IMPLEMENTED). Of the 46 that still differ, 18 are a design difference of the class chain (Escalc is not a data frame in Python), 2 are classed as faults of the comparison script (left unrepaired and counted as not matched), 3 are other differences of the package (internals of rma_mv), 8 are R numerical noise by the rule fixed before the run, 9 are location-scale fits at a boundary where R&#x27;s own result is sensitive, and 6 are numeric gaps just above the tolerance that R&#x27;s own movement does not explain. Names and dimension names are recorded but not compared. In the first comparison 142 of the matches compared nothing but &#x27;absent on both sides&#x27; (an R NULL against a Python None, 101; positions of missing values only, 41), and 13 matches at kind B rest on the absolute tolerance near zero; these were not recounted for the reruns. Cases that the record classes as faults of the comparison are stated for each name and stay counted as not matched. On 13 December 2026 the Python side alone was run again on the committed source of local commit 9c23b26f, against the same stored R results and tolerances (post-fix rerun, not blind): 20 cases changed to matched and none to not matched; the comparison as a whole then matched 3323 of 3349 cases (3303 before). Independently verified, with caveats, for the runs of 6 December only (the reruns of 7 December and later, up to that of 13 December, have not been independently verified): the verifier&#x27;s own recount agrees with the record (3054 and 295 before, 3166 and 183 after, the 112 changed cases the same ones), found no loosening (the written rules, stored R results, runner and comparison script are byte-identical to the first comparison), and found the package source unchanged during the run. Caveats: say &#x27;post-fix rerun, not blind&#x27;, and do not say that the package now agrees with R: 183 of 3349 still failed in that rerun; &#x27;fixed&#x27; means only the 112 changed cases; the 44 warning cases show only the category and equal text; the comparison script ran twice on the same output, with identical results; the review of the source changes was partial (about 70 changed source files from several sessions, so the fixes could not be separated from other work). Of the first comparison&#x27;s caveats: the tolerance file was written 2 seconds before the first R output of the preliminary probes; the class map is the comparison&#x27;s own table; the source was an uncommitted working copy. Post-fix rerun, not blind: the first comparison matched 64 of 64; the rerun of 6 December matched 64 of 64; the rerun of 7 December matched 64 of 64; the script repair of 8 December matched 64 of 64; the class-name repair of 8 December matched 64 of 64; the rerun of 9 December matched 64 of 64; the rerun of 10 December matched 64 of 64; the rerun of 12 December matched 64 of 64; the rerun of 13 December matched 64 of 64; the rerun of 16 December matched 64 of 64; the rerun of 17 December matched 64 of 64; the post-fix rerun matched 64 of 64. The counts of changes that follow are against the last earlier run named. 0 cases changed from not matched to matched; no case changed from matched to not matched (regressions: none). R <code>metafor</code> has no function of this name: the R counterpart is an object of an R class (what an R function returns), a set of names or a warning, not a <code>metafor</code> function, and the comparison is of the object&#x27;s class, elements and conditions. Where the class chain differs from R&#x27;s, that is a deliberate design difference of the Python package (for example an Escalc object is not a data frame); these cases are still counted as not matched. State of the package at run time: the counts given here are from the rerun of 20 December 2026, on Python 3.14.8, NumPy 2.5.5, SciPy 1.18.1, BLAS and LAPACK Accelerate (macOS arm64), on the committed source of local commit 4465222c (not a released version); earlier runs of this comparison used the working copy of the package or earlier commits, as the run history says. Post-fix rerun, not blind. This site and its checks were built on Python 3.14.8 in a separate virtual environment, not on the stack of that run. Script repair of 12 December 2026, made after the results were seen (not blind): a stale assert on the outcomes of the first comparison in the record script, which stopped the run once outcomes had changed, was replaced by a print. No case, R value or tolerance changed. Fix to the package in local commit fc082a3a: rma.mv results follow R (NA instead of None for hessian and vvc, level labels of the mf.* factors, and an opt.res that carries R&#x27;s par, the vector of all variance parameters, and the objective value). The comparison (cases, R results, tolerances, script) was not changed; the record script is the one repaired on 12 December, used unchanged. On 15 December 2026 the Python side alone was run again on the committed source of local commit d85341f4 (Python 3.14.8, NumPy 2.5.5, SciPy 1.18.1, BLAS and LAPACK Accelerate (macOS arm64); the rma_mv R-order path on, the default on that platform; rma_glmm on its lme4-exact arithmetic), against the same stored R results and tolerances (post-fix rerun, not blind): 6 cases changed to matched and none to not matched; the comparison as a whole now matches 3329 of its 3349 compared cases (3323 of 3349 before; skipped cases and rows not run are not counted). Harness repair of 16 December 2026, made after the results were seen (not blind): the runner writes a list of strings in the &#x27;dist&#x27; slot of an rma.mv object as a list of scalars, the way R&#x27;s list holds one character value per random-effects term (before, it was written as one character vector, so two cases of RmaMv differed in container type only). The comparison script, the tolerances and the stored R results were not changed, and the source of the package was the same (local commit 8461d4a9, source files as in local commit d85341f4). Two cases changed to matched (a/m_nest/el/dist, a/m_cs/el/dist), none to not matched; the comparison as a whole then matched 3331 of 3349 cases. On 17 December 2026 the Python side alone was run again on the committed source of local commit 5b482be8 (Python 3.14.8, NumPy 2.5.5, SciPy 1.18.1, BLAS and LAPACK Accelerate (macOS arm64); rma_uni, rma.ls, rma_mv, the glm.fit least squares and rma_glmm in R&#x27;s arithmetic, the default on that platform), against the same stored R results and tolerances (post-fix rerun, not blind): 9 cases changed to matched and none to not matched; the comparison as a whole now matches 3340 of its 3349 compared cases (3331 of 3349 before; skipped cases and rows not run are not counted). On 20 December 2026 the Python side alone was run again on the committed source of local commit 4465222c (Python 3.14.8, NumPy 2.5.5, SciPy 1.18.1, BLAS and LAPACK Accelerate (macOS arm64); the R-order defaults of macOS arm64 on), against the same stored R results and tolerances (post-fix rerun, not blind): 0 cases changed to matched and none to not matched; the comparison as a whole now matches 3340 of its 3349 compared cases (3340 of 3349 before; skipped cases and rows not run are not counted). </p>
<dl class="ev">
<dt>Group</dt><dd>joint_tests of regrid()ed grids (regrid, then joint_tests, with and without by)</dd>
<dt>R reference cases</dt><dd>140</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>140 of the 140 R cases matched, 0 did not; 41 of the 140 are R errors, which Python also raised with the same text in 41; largest relative gap among passing value cases 2.4e-08 (; run on 11 December 2026 on the current source (implementation local commit 9ea74534) against the R 5.3.4 results of the py-regrid-joint-r15 run, kept unchanged; post-fix rerun, not blind: the author had seen the r15 failures (comparison folder py-regrid-joint-r16))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Compares emmeans::joint_tests() with the Python joint_tests of regrid()ed grids (140 cases), of the reference grid of emmprep() (12) and of emmeans() results (4) on 26 fits (rma.uni, rma.mv, rma.ls). The case list, R results and tolerances are those of py-regrid-joint-r15 (4 + 4 cases did not match there: the confounded row of joint_tests, and joint_tests of an emmeans() result); <code>metafor</code> for Python was fixed and the suite run again as py-regrid-joint-r16, with column order now counted exactly also for cases with by. The methods belong to the class EmmGrid (joint_tests of an emmeans() result is a method of the table that emmeans() returns). </p>
<dl class="ev">
<dt>Group</dt><dd>joint_tests of the reference grid of emmprep()</dd>
<dt>R reference cases</dt><dd>12</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>12 of the 12 R cases matched, 0 did not; 0 of the 12 are R errors, which Python also raised with the same text in 0; largest relative gap among passing value cases 1.1e-10 (; run on 11 December 2026 on the current source (implementation local commit 9ea74534) against the R 5.3.4 results of the py-regrid-joint-r15 run, kept unchanged; post-fix rerun, not blind: the author had seen the r15 failures (comparison folder py-regrid-joint-r16))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Compares emmeans::joint_tests() with the Python joint_tests of regrid()ed grids (140 cases), of the reference grid of emmprep() (12) and of emmeans() results (4) on 26 fits (rma.uni, rma.mv, rma.ls). The case list, R results and tolerances are those of py-regrid-joint-r15 (4 + 4 cases did not match there: the confounded row of joint_tests, and joint_tests of an emmeans() result); <code>metafor</code> for Python was fixed and the suite run again as py-regrid-joint-r16, with column order now counted exactly also for cases with by. The methods belong to the class EmmGrid (joint_tests of an emmeans() result is a method of the table that emmeans() returns). </p>
<dl class="ev">
<dt>Group</dt><dd>joint_tests of an emmeans() result</dd>
<dt>R reference cases</dt><dd>4</dd>
<dt>Matched by <code>metafor</code> for Python</dt><dd>4 of the 4 R cases matched, 0 did not; 0 of the 4 are R errors, which Python also raised with the same text in 0; largest relative gap among passing value cases 8.6e-15 (; run on 11 December 2026 on the current source (implementation local commit 9ea74534) against the R 5.3.4 results of the py-regrid-joint-r15 run, kept unchanged; post-fix rerun, not blind: the author had seen the r15 failures (comparison folder py-regrid-joint-r16))</dd>
<dt>Unmatched, measured gap</dt><dd>none among the cases run</dd>
<dt>Source</dt><dd><code>project notes (fresh comparison with R 5.3-4, 3 December 2026)</code></dd>
</dl>
<p class="note">Compares emmeans::joint_tests() with the Python joint_tests of regrid()ed grids (140 cases), of the reference grid of emmprep() (12) and of emmeans() results (4) on 26 fits (rma.uni, rma.mv, rma.ls). The case list, R results and tolerances are those of py-regrid-joint-r15 (4 + 4 cases did not match there: the confounded row of joint_tests, and joint_tests of an emmeans() result); <code>metafor</code> for Python was fixed and the suite run again as py-regrid-joint-r16, with column order now counted exactly also for cases with by. The methods belong to the class EmmGrid (joint_tests of an emmeans() result is a method of the table that emmeans() returns). </p>
<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. See <a href="../verification.html#rtype_emmgrid_fresh">this group on the Verification page</a>.</p>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.EmmGrid(...)</code>.</p><div class="same-elsewhere"><ul><li>R <code>metafor</code> has no function of this name: it is a Python-side type. R <code>metafor</code>: <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>.</li><li>Julia: <a href="http://127.0.0.1:8766/reference/index.html">the reference index of the Julia version</a></li></ul></div>
```
