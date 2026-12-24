# Numbers checked against R: Funnel-plot asymmetry tests without a plot: regression test and rank correlation test

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Funnel-plot asymmetry tests without a plot: regression test and rank correlation test</p>
<p>This page is for readers who want to see how closely the numbers of the worked example <a href="../../examples/regtest-ranktest-bcg.html">Funnel-plot asymmetry tests without a plot: regression test and rank correlation test</a> match R <code>metafor</code> 5.3-4. The lesson shows only the Python code and output. <a href="../../examples/regtest-ranktest-bcg.html">Back to the lesson</a>.</p>
<p><span class="badge partial">example: partly compared</span> <span class="small">13 compared quantities; largest absolute difference, Python vs R: 5.22e-15.</span></p>
<div class="notice"><p><strong>Why partly compared.</strong></p><ul><li>the page lists 3 item(s) under NOT VERIFIED (end of the page).</li></ul></div>
<p class="note"><strong>R versions.</strong> This page names R <code>metafor</code> 5.3-4 as the reference. The R output block lists stored 5.3-4 reference values, not console output. The R code was also run live, but only in R <code>metafor</code> 5.0-1 (the only version installed), as a cross-check; no number from that run is in the table. This status applies to this worked example only; it is not the status of the function's whole group on the Verification page.</p>
<p>A funnel plot is only a picture, so asymmetry is often checked with a test. The regression test regresses the effect sizes on their standard errors, and the rank correlation test asks whether effect size and sampling variance are correlated. Both are run here on the BCG vaccine trials, using log risk ratios from a REML random-effects model fitted with control = list(threshold = 1e-12, maxiter = 1000).</p>
<p><strong>R function call:</strong> <code>regtest(res) [model=&quot;rma&quot;, predictor=&quot;sei&quot; default]; ranktest(res)</code></p>
<h2>Data access</h2>
<p>The data are the BCG vaccine trials, dat.bcg, from the R package metadat (1.6.0). No rows are shown or bundled here. In R, dat.bcg is available after library(metadat). For Python, export it once with write.csv(metadat::dat.bcg, &quot;export/dat.bcg.csv&quot;, row.names = FALSE), then load it with load_metadat(&quot;dat.bcg&quot;, dir=&quot;export&quot;).</p>
<h2>Code</h2>
<div class="tabs" role="group" aria-label="Code in Python and R"><input type="radio" class="t-py" name="tabs-ex-regtest-ranktest-bcg" id="tabs-ex-regtest-ranktest-bcg-py" checked><label for="tabs-ex-regtest-ranktest-bcg-py">Python</label><input type="radio" class="t-r" name="tabs-ex-regtest-ranktest-bcg" id="tabs-ex-regtest-ranktest-bcg-r"><label for="tabs-ex-regtest-ranktest-bcg-r">R</label><div class="tabpanel p-py"><pre><code>from metafor import load_metadat, escalc, rma_uni, regtest, ranktest

bcg = load_metadat(&quot;dat.bcg&quot;, dir=&quot;export&quot;)
dat = escalc(measure=&quot;RR&quot;, ai=&quot;tpos&quot;, bi=&quot;tneg&quot;, ci=&quot;cpos&quot;, di=&quot;cneg&quot;, data=bcg)
ctl = dict(threshold=1e-12, maxiter=1000)
res = rma_uni(dat[&quot;yi&quot;], dat[&quot;vi&quot;], method=&quot;REML&quot;, control=ctl)

rt = regtest(res)                      # model=&quot;rma&quot;, predictor=&quot;sei&quot; (defaults)
rl = regtest(res, model=&quot;lm&quot;)          # classical Egger regression test
rk = ranktest(res)                     # Begg and Mazumdar rank correlation test
rn = ranktest(dat[&quot;yi&quot;], dat[&quot;vi&quot;], exact=False)

print(&quot;regtest, model = rma:&quot;, rt.zval, rt.pval, rt.est, rt.ci_lb, rt.ci_ub)
print(&quot;regtest, model = lm:&quot;, rl.zval, rl.pval, rl.dfs, rl.est, rl.ci_lb, rl.ci_ub)
print(&quot;ranktest:&quot;, rk.tau, rk.pval)
print(&quot;ranktest, exact = False:&quot;, rn.tau, rn.pval)</code></pre></div><div class="tabpanel p-r"><pre><code>library(metafor)
library(metadat)
dat &lt;- escalc(measure = &quot;RR&quot;, ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg)
res &lt;- rma(yi, vi, data = dat, method = &quot;REML&quot;,
           control = list(threshold = 1e-12, maxiter = 1000))

rt &lt;- regtest(res)                      # model = &quot;rma&quot;, predictor = &quot;sei&quot; (defaults)
rl &lt;- regtest(res, model = &quot;lm&quot;)        # classical Egger regression test
rk &lt;- ranktest(res)                     # Begg and Mazumdar rank correlation test
rn &lt;- ranktest(dat$yi, dat$vi, exact = FALSE)

print(c(rt$zval, rt$pval, rt$est, rt$ci.lb, rt$ci.ub), digits = 15)
print(c(rl$zval, rl$pval, rl$dfs, rl$est, rl$ci.lb, rl$ci.ub), digits = 15)
print(c(rk$tau, rk$pval), digits = 15)
print(c(rn$tau, rn$pval), digits = 15)</code></pre></div></div>
<h2>Output: Python</h2>
<pre class="out">regtest, model = rma: -0.8033291930908062 0.4217844888553176 -0.5104318741030354 -1.1182239890087824 0.09736024080271155
regtest, model = lm: -1.4012820022893318 0.18870699508197886 11 -0.19092864235982027 -0.675332350276082 0.2934750655564415
ranktest: 0.02564102564102564 0.9523619079608663
ranktest, exact = False: 0.02564102564102564 0.9028849408697099</pre><h2>Reading this</h2>
<p>If small studies with weak results are missing from the literature (publication bias), the funnel plot looks lopsided. These two tests check for that; a small p-value (below .05) suggests asymmetry. Neither test is significant here: p = 0.4218 for the regression test and p = 0.9524 for the rank test, so these tests give no evidence of funnel asymmetry. With only 13 trials these tests have little power, so a non-significant result does not rule asymmetry out. (The regression test is also shown with an ordinary linear model, model = lm, p = 0.1887.)</p>
<h2>R <code>metafor</code> 5.3-4 reference output</h2>
<p>The provenance column says where each R value comes from. Differences are absolute, computed as |value - R|.</p>
<table class="ref"><thead><tr><th>Quantity</th><th>Python</th><th>R</th><th>abs diff (Python vs R)</th><th>R provenance</th><th>relative diff (Python vs R)</th></tr></thead><tbody>
<tr><td><code>regtest, model = rma: z value</code></td><td>-0.803329193090806</td><td>-0.803329193090801</td><td>5.22e-15</td><td>5.3-4 reference output, full precision</td><td>6.50e-15</td></tr>
<tr><td><code>regtest, model = rma: p value</code></td><td>0.421784488855318</td><td>0.421784488855321</td><td>3.39e-15</td><td>5.3-4 reference output, full precision</td><td>8.03e-15</td></tr>
<tr><td><code>regtest, model = rma: intercept estimate</code></td><td>-0.510431874103035</td><td>-0.510431874103036</td><td>6.66e-16</td><td>5.3-4 reference output, full precision</td><td>1.31e-15</td></tr>
<tr><td><code>regtest, model = rma: intercept CI lower</code></td><td>-1.11822398900878</td><td>-1.11822398900878</td><td>2.44e-15</td><td>5.3-4 reference output, full precision</td><td>2.18e-15</td></tr>
<tr><td><code>regtest, model = rma: intercept CI upper</code></td><td>0.0973602408027116</td><td>0.0973602408027106</td><td>9.58e-16</td><td>5.3-4 reference output, full precision</td><td>9.84e-15</td></tr>
<tr><td><code>regtest, model = lm: t value (reported as zval)</code></td><td>-1.40128200228933</td><td>-1.40128200228933</td><td>1.78e-15</td><td>5.3-4 reference output, full precision</td><td>1.27e-15</td></tr>
<tr><td><code>regtest, model = lm: p value</code></td><td>0.188706995081979</td><td>0.188706995081979</td><td>1.39e-16</td><td>5.3-4 reference output, full precision</td><td>7.35e-16</td></tr>
<tr><td><code>regtest, model = lm: intercept estimate</code></td><td>-0.19092864235982</td><td>-0.19092864235982</td><td>2.78e-16</td><td>5.3-4 reference output, full precision</td><td>1.45e-15</td></tr>
<tr><td><code>regtest, model = lm: intercept CI lower</code></td><td>-0.675332350276082</td><td>-0.675332350276082</td><td>0.00e+00</td><td>5.3-4 reference output, full precision</td><td>0.00e+00</td></tr>
<tr><td><code>regtest, model = lm: intercept CI upper</code></td><td>0.293475065556441</td><td>0.293475065556441</td><td>5.00e-16</td><td>5.3-4 reference output, full precision</td><td>1.70e-15</td></tr>
<tr><td><code>ranktest: Kendall tau</code></td><td>0.0256410256410256</td><td>0.0256410256410256</td><td>4.16e-17</td><td>5.3-4 reference output, full precision</td><td>1.62e-15</td></tr>
<tr><td><code>ranktest: p value (exact)</code></td><td>0.952361907960866</td><td>0.952361907960866</td><td>3.33e-16</td><td>5.3-4 reference output, full precision</td><td>3.50e-16</td></tr>
<tr><td><code>ranktest, exact = FALSE: p value</code></td><td>0.90288494086971</td><td>0.90288494086971</td><td>1.11e-16</td><td>5.3-4 reference output, full precision</td><td>1.23e-16</td></tr>
</tbody></table>
<h2>Source</h2>
<p>R <code>metafor</code> 5.3-4 reference output (stored full-precision values, 15 significant digits) for the four calls regtest(res), regtest(res, model = &quot;lm&quot;), ranktest(res) and ranktest(yi, vi, exact = FALSE). These were produced by fitting rma() with control = list(threshold = 1e-12, maxiter = 1000), as in the R code above. The R output block lists those stored values; it is not a console transcript. As a cross-check, the R code above was also run as written in R 5.0-1 (the only R <code>metafor</code> available here); its printed values match the 5.3-4 reference values to the digits printed.</p>
<h2 id="not-verified">NOT VERIFIED</h2>
<p class="small"><strong>NOT VERIFIED</strong> (the items in this section) means we could not compare that item with R's answer, so treat it as unchecked, not as wrong.</p><ul><li>R&#x27;s formatted print() text of regtest() and ranktest() was not captured from 5.3-4; the R output block restates the stored reference values only.</li><li>The R code block was run live only in <code>metafor</code> 5.0-1 (cross-check), not in 5.3-4.</li><li>The BCG data used for the reference output are the 13 trials stored with it; the page code loads dat.bcg from your own metadat export, and the match of those two copies was not separately checked row by row on this page.</li></ul>
<h2>Notes</h2>
<p>With the same control (threshold = 1e-12, maxiter = 1000) used in the R reference fit, Python agrees with R <code>metafor</code> 5.3-4 for all 13 compared quantities. The largest absolute difference is 5.2e-15 and the largest relative difference is 9.8e-15. The reference values carry 15 significant digits, so differences of this size are at the limit of what can be compared. regtest and ranktest return a result object in Python, whose fields can be read either as rt.zval or as rt[&quot;zval&quot;] (both are used on this site), not R&#x27;s formatted text.</p>
<h2>Licence and credit</h2>
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results above are the ground truth; no dataset rows are shown, only results.</p>
```

