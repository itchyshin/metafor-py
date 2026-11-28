# Examples

```{raw} html
<p>Each example shows the R code, the Python code and the real output of each, with a table of the compared numbers and their absolute differences from R. Each table lists where each R number came from (its provenance, for example a saved reference file). We do not ship the datasets: the code loads them from your own R installation, and only results are shown. Each page has a <strong>Reading this</strong> section that says in plain words what the numbers mean.</p><p><strong>New to <code>metafor</code>?</strong> Start with the random-effects (REML) example, then the meta-regression.</p><p><strong>measured</strong> = every row compares with 5.3-4 reference output at full precision, no row is NA, and the page lists nothing under NOT VERIFIED. <strong>partly measured</strong> = the compared numbers agree to the sizes shown, but at least one of those conditions fails; the Reasons column and the top of each page say exactly which (for example R values only at R's printed rounding, a row with no number, or items listed as NOT VERIFIED). <strong>NOT VERIFIED</strong> means we could not compare that item with R's answer, so treat it as unchecked, not as wrong. <strong>R versions.</strong> All 6 pages name R <code>metafor</code> 5.3-4 as the reference, but the R code was run live (only in R <code>metafor</code> 5.0-1) on 5 of them and not run at all on the other 1; the compared R numbers are stored 5.3-4 reference output. Each page says which.</p><table class="ref"><thead><tr><th>Example</th><th>R call</th><th>Status</th><th>Reasons</th></tr></thead><tbody>
<tr><td><a href="escalc-rr-bcg.html">Log risk ratios from 2x2 counts (escalc, measure RR)</a></td><td><code>escalc(measure=&quot;RR&quot;, ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg)</code></td><td><span class="badge ok">measured</span></td><td class="small">no reason recorded</td></tr>
<tr><td><a href="rma-reml-confint-predict-bcg.html">Random-effects meta-analysis with REML, tau^2 confidence interval and back-transformed prediction</a></td><td><code>rma(yi, vi, data=dat) [method REML default]</code></td><td><span class="badge partial">partly measured</span></td><td class="small">the page lists 3 item(s) under NOT VERIFIED (end of the page)</td></tr>
<tr><td><a href="rma-moderators-bcg.html">Mixed-effects meta-regression with moderators (ablat, year), Wald test and prediction at new moderator values</a></td><td><code>rma(yi, vi, mods = ~ ablat + year, data = dat, method = &quot;REML&quot;)</code></td><td><span class="badge partial">partly measured</span></td><td class="small">31 of the 35 rows compare with R&#x27;s printed, rounded text, so agreement there is shown only to R&#x27;s rounding; the page lists 4 item(s) under NOT VERIFIED (end of the page)</td></tr>
<tr><td><a href="escalc-smd-normand.html">Standardized mean differences from group means, SDs and sample sizes (escalc, measure SMD)</a></td><td><code>escalc(measure=&quot;SMD&quot;, m1i, m2i, sd1i, sd2i, n1i, n2i, data=dat.normand</code></td><td><span class="badge partial">partly measured</span></td><td class="small">2 of the 21 rows compare with R&#x27;s printed, rounded text, so agreement there is shown only to R&#x27;s rounding; the page lists 3 item(s) under NOT VERIFIED (end of the page)</td></tr>
<tr><td><a href="leave1out-bcg.html">Leave-one-out sensitivity analysis of the random-effects estimate</a></td><td><code>leave1out(res)</code></td><td><span class="badge partial">partly measured</span></td><td class="small">1 of the 33 rows are NA in R, Python and Julia, so no number was compared there; the page lists 2 item(s) under NOT VERIFIED (end of the page)</td></tr>
<tr><td><a href="regtest-ranktest-bcg.html">Funnel-plot asymmetry tests without a plot: regression test and rank correlation test</a></td><td><code>regtest(res) [model=&quot;rma&quot;, predictor=&quot;sei&quot; default]</code></td><td><span class="badge partial">partly measured</span></td><td class="small">the page lists 3 item(s) under NOT VERIFIED (end of the page)</td></tr></tbody></table><p class="note">metafor for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-or-later</strong>. R's results above are the ground truth; no dataset is bundled and no dataset rows are shown, only results.</p>
```

```{toctree}
:hidden:
:maxdepth: 1

escalc-rr-bcg
rma-reml-confint-predict-bcg
rma-moderators-bcg
escalc-smd-normand
leave1out-bcg
regtest-ranktest-bcg
```
