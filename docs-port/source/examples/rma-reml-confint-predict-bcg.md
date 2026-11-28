# Random-effects meta-analysis with REML, tau^2 confidence interval and back-transformed prediction

```{raw} html
<p class="crumb"><a href="index.html">Examples</a></p>
<p><span class="badge partial">partly measured</span> <span class="small">31 compared quantities; largest absolute difference, Python vs R: 2.56e-13.</span></p>
<div class="notice"><p><strong>Why partly measured.</strong></p><ul><li>the page lists 3 item(s) under NOT VERIFIED (end of the page).</li></ul></div>
<p class="note"><strong>R versions.</strong> This page names R <code>metafor</code> 5.3-4 as the reference. R <code>metafor</code> 5.3-4 was not re-run for this page: the installed R is <code>metafor</code> 5.0-1. The R column is stored 5.3-4 reference output; a live 5.0-1 run was used only as a cross-check and is not in the table. This status applies to this worked example only; it is not the status of the function's whole group on the Verification page.</p>
<p>A random-effects model is fitted to the 13 BCG vaccine trials on the log risk ratio scale with REML, using the fitting control threshold=1e-12 and maxiter=1000 in all three languages. The confidence interval for tau^2 (and the derived tau, I^2 and H^2) is then computed, and the pooled effect is back-transformed to a risk ratio with a prediction interval. The Python and Julia text output is identical to the R <code>metafor</code> 5.3-4 reference output, and the numbers agree to within 2.6e-13 (Python) and 2.8e-13 (Julia).</p>
<p><strong>R function call:</strong> <code>rma(yi, vi, data=dat) [method REML default]; summary(); confint(res); predict(res, transf=exp)</code></p>
<h2>Data access</h2>
<p>The BCG data (dat.bcg) are not bundled. They come from your own installation of the R package metadat. Export them once in R with write.csv(metadat::dat.bcg, &quot;export/dat.bcg.csv&quot;, row.names = FALSE, na = &quot;NA&quot;), then read them with load_metadat (Python) or read_metadat (Julia), pointing dir at the folder that holds the CSV. No data rows are shown on this page.</p>
<h2>R code</h2>
<pre class="code">library(metafor)
library(metadat)

dat &lt;- escalc(measure=&quot;RR&quot;, ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg)
res &lt;- rma(yi, vi, data=dat, method=&quot;REML&quot;,
           control=list(threshold=1e-12, maxiter=1000))
summary(res)
confint(res)
predict(res, transf=exp)</pre>
<h2>Python code</h2>
<pre class="code">import numpy as np
from metafor import load_metadat, escalc, rma, confint, predict

bcg = load_metadat(&quot;dat.bcg&quot;, dir=&quot;export&quot;)
dat = escalc(&quot;RR&quot;, ai=&quot;tpos&quot;, bi=&quot;tneg&quot;, ci=&quot;cpos&quot;, di=&quot;cneg&quot;, data=bcg)
res = rma(dat[&quot;yi&quot;], dat[&quot;vi&quot;], method=&quot;REML&quot;, control={&quot;threshold&quot;: 1e-12, &quot;maxiter&quot;: 1000})
print(res.summary())
print(confint(res))
print(predict(res, transf=np.exp))</pre>
<h2>Output: R</h2>
<pre class="out">Random-Effects Model (k = 13; tau^2 estimator: REML)

  logLik  deviance       AIC       BIC      AICc   
-12.2024   24.4047   28.4047   29.3746   29.7381   

tau^2 (estimated amount of total heterogeneity): 0.3132 (SE = 0.1664)
tau (square root of estimated tau^2 value):      0.5597
I^2 (total heterogeneity / total variability):   92.22%
H^2 (total variability / sampling variability):  12.86

Test for Heterogeneity:
Q(df = 12) = 152.2330, p-val &lt; .0001

Model Results:

estimate      se     zval    pval    ci.lb    ci.ub      
 -0.7145  0.1798  -3.9744  &lt;.0001  -1.0669  -0.3622  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1

       estimate   ci.lb   ci.ub 
tau^2    0.3132  0.1197  1.1115 
tau      0.5597  0.3460  1.0543 
I^2(%)  92.2214 81.9177 97.6781 
H^2     12.8558  5.5303 43.0680 

   pred  ci.lb  ci.ub  pi.lb  pi.ub 
 0.4894 0.3441 0.6962 0.1546 1.5490 </pre>
<h2>Output: Python</h2>
<pre class="out">Random-Effects Model (k = 13; tau^2 estimator: REML)

  logLik  deviance       AIC       BIC      AICc   
-12.2024   24.4047   28.4047   29.3746   29.7381   

tau^2 (estimated amount of total heterogeneity): 0.3132 (SE = 0.1664)
tau (square root of estimated tau^2 value):      0.5597
I^2 (total heterogeneity / total variability):   92.22%
H^2 (total variability / sampling variability):  12.86

Test for Heterogeneity:
Q(df = 12) = 152.2330, p-val &lt; .0001

Model Results:

estimate      se     zval    pval    ci.lb    ci.ub      
 -0.7145  0.1798  -3.9744  &lt;.0001  -1.0669  -0.3622  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


       estimate   ci.lb   ci.ub 
tau^2    0.3132  0.1197  1.1115 
tau      0.5597  0.3460  1.0543 
I^2(%)  92.2214 81.9177 97.6781 
H^2     12.8558  5.5303 43.0680 


   pred  ci.lb  ci.ub  pi.lb  pi.ub 
 0.4894 0.3441 0.6962 0.1546 1.5490 </pre><h2>Reading this</h2>
<p>Studies differ far more than chance alone would explain: I^2 = 92.22% means an estimated 92% of the total variability is due to between-study heterogeneity rather than sampling error, and Q (which tests whether the studies share one true effect) is 152.2330 on 12 degrees of freedom, p < .0001. tau^2 = 0.3132 is the between-study variance on the log risk ratio scale. The pooled effect is -0.7145 (95% CI -1.0669 to -0.3622, p < .0001), a clear benefit of vaccination on average. confint adds a 95% confidence interval for each heterogeneity measure (for tau^2: 0.1197 to 1.1115). predict(res, transf=exp) converts to a risk ratio: pred = 0.4894, about 51% fewer cases on average, with 95% confidence interval (ci) 0.3441 to 0.6962. The prediction interval (pi), the range where a new trial's true effect is expected to fall, is 0.1546 to 1.5490; it includes 1, and its upper limit 1.5490 means up to about 55% higher risk, so in a new setting the true effect could range from strongly protective to clearly harmful. The average (0.4894) hides a wide range of true effects, as the high I^2 above already shows. The fit control settings (threshold, maxiter) set how strictly the fitting routine must converge and how many steps it may take; they are used here so the languages can be compared closely, and the defaults are usually fine.</p>
<h2>Output: Julia</h2>
<pre class="out">Random-Effects Model (k = 13; tau^2 estimator: REML)

  logLik  deviance       AIC       BIC      AICc   
-12.2024   24.4047   28.4047   29.3746   29.7381   

tau^2 (estimated amount of total heterogeneity): 0.3132 (SE = 0.1664)
tau (square root of estimated tau^2 value):      0.5597
I^2 (total heterogeneity / total variability):   92.22%
H^2 (total variability / sampling variability):  12.86

Test for Heterogeneity:
Q(df = 12) = 152.2330, p-val &lt; .0001

Model Results:

estimate      se     zval    pval    ci.lb    ci.ub      
 -0.7145  0.1798  -3.9744  &lt;.0001  -1.0669  -0.3622  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1



       estimate   ci.lb   ci.ub 
tau^2    0.3132  0.1197  1.1115 
tau      0.5597  0.3460  1.0543 
I^2(%)  92.2214 81.9177 97.6781 
H^2     12.8558  5.5303 43.0680 



   pred  ci.lb  ci.ub  pi.lb  pi.ub 
 0.4894 0.3441 0.6962 0.1546 1.5490 </pre>
<h2>R <code>metafor</code> 5.3-4 reference output</h2>
<p>The provenance column says where each R value comes from. Differences are absolute, computed as |value - R|.</p>
<table class="ref"><thead><tr><th>Quantity</th><th>R</th><th>Python</th><th>abs diff (Python vs R)</th><th>Julia</th><th>abs diff (Julia vs R)</th><th>R provenance</th></tr></thead><tbody>
<tr><td><code>estimate</code></td><td>-0.71453234215814</td><td>-0.71453234215814</td><td>1.11e-16</td><td>-0.71453234215814</td><td>0.00e+00</td><td>5.3-4 reference output, full precision</td></tr>
<tr><td><code>se</code></td><td>0.179781516105207</td><td>0.179781516105207</td><td>8.33e-17</td><td>0.179781516105207</td><td>8.33e-17</td><td>5.3-4 reference output, full precision</td></tr>
<tr><td><code>zval</code></td><td>-3.97444830613176</td><td>-3.97444830613176</td><td>2.66e-15</td><td>-3.97444830613176</td><td>3.11e-15</td><td>5.3-4 reference output, full precision</td></tr>
<tr><td><code>pval</code></td><td>7.05425810164229e-05</td><td>7.05425810164234e-05</td><td>5.42e-19</td><td>7.05425810164232e-05</td><td>3.39e-19</td><td>5.3-4 reference output, full precision</td></tr>
<tr><td><code>ci_lb</code></td><td>-1.06689763881035</td><td>-1.06689763881035</td><td>3.33e-15</td><td>-1.06689763881035</td><td>4.22e-15</td><td>5.3-4 reference output, full precision</td></tr>
<tr><td><code>ci_ub</code></td><td>-0.362167045505927</td><td>-0.362167045505927</td><td>4.44e-16</td><td>-0.362167045505926</td><td>1.17e-15</td><td>5.3-4 reference output, full precision</td></tr>
<tr><td><code>tau2</code></td><td>0.313243258136486</td><td>0.313243258136486</td><td>0.00e+00</td><td>0.313243258136486</td><td>5.55e-17</td><td>5.3-4 reference output, full precision</td></tr>
<tr><td><code>se_tau2</code></td><td>0.166425752836973</td><td>0.166425752836973</td><td>1.67e-16</td><td>0.166425752836973</td><td>1.39e-16</td><td>5.3-4 reference output, full precision</td></tr>
<tr><td><code>I2</code></td><td>92.2213845212691</td><td>92.2213845212691</td><td>2.84e-14</td><td>92.2213845212691</td><td>2.84e-14</td><td>5.3-4 reference output, full precision</td></tr>
<tr><td><code>H2</code></td><td>12.8557582353094</td><td>12.8557582353094</td><td>4.09e-14</td><td>12.8557582353094</td><td>4.26e-14</td><td>5.3-4 reference output, full precision</td></tr>
<tr><td><code>QE</code></td><td>152.233008082373</td><td>152.233008082373</td><td>2.56e-13</td><td>152.233008082373</td><td>2.84e-13</td><td>5.3-4 reference output, full precision</td></tr>
<tr><td><code>QEp</code></td><td>1.996764590846e-26</td><td>1.99676459084599e-26</td><td>8.04e-41</td><td>1.99676459084598e-26</td><td>2.47e-40</td><td>5.3-4 reference output, full precision</td></tr>
<tr><td><code>logLik</code></td><td>-12.2023714154936</td><td>-12.2023714154936</td><td>2.84e-14</td><td>-12.2023714154936</td><td>3.02e-14</td><td>5.3-4 reference output, full precision</td></tr>
<tr><td><code>AIC</code></td><td>28.4047428309871</td><td>28.4047428309871</td><td>4.26e-14</td><td>28.4047428309871</td><td>3.91e-14</td><td>5.3-4 reference output, full precision</td></tr>
<tr><td><code>confint tau2 estimate</code></td><td>0.313243258136486</td><td>0.313243258136486</td><td>0.00e+00</td><td>0.313243258136486</td><td>5.55e-17</td><td>5.3-4 reference output, full precision</td></tr>
<tr><td><code>confint tau2 ci_lb</code></td><td>0.119695312816638</td><td>0.119695312816638</td><td>2.08e-16</td><td>0.119695312816638</td><td>1.25e-16</td><td>5.3-4 reference output, full precision</td></tr>
<tr><td><code>confint tau2 ci_ub</code></td><td>1.11148626221544</td><td>1.11148626221544</td><td>0.00e+00</td><td>1.11148626221544</td><td>6.66e-16</td><td>5.3-4 reference output, full precision</td></tr>
<tr><td><code>confint tau estimate</code></td><td>0.559681389842905</td><td>0.559681389842905</td><td>1.11e-16</td><td>0.559681389842905</td><td>1.11e-16</td><td>5.3-4 reference output, full precision</td></tr>
<tr><td><code>confint tau ci_lb</code></td><td>0.345970103934774</td><td>0.345970103934773</td><td>7.77e-16</td><td>0.345970103934773</td><td>6.66e-16</td><td>5.3-4 reference output, full precision</td></tr>
<tr><td><code>confint tau ci_ub</code></td><td>1.05427048816489</td><td>1.05427048816489</td><td>2.00e-15</td><td>1.05427048816489</td><td>1.78e-15</td><td>5.3-4 reference output, full precision</td></tr>
<tr><td><code>confint I2_pct estimate</code></td><td>92.2213845212691</td><td>92.2213845212691</td><td>2.84e-14</td><td>92.2213845212691</td><td>2.84e-14</td><td>5.3-4 reference output, full precision</td></tr>
<tr><td><code>confint I2_pct ci_lb</code></td><td>81.917722721505</td><td>81.9177227215049</td><td>7.11e-14</td><td>81.9177227215049</td><td>8.53e-14</td><td>5.3-4 reference output, full precision</td></tr>
<tr><td><code>confint I2_pct ci_ub</code></td><td>97.6780896050687</td><td>97.6780896050687</td><td>2.84e-14</td><td>97.6780896050687</td><td>4.26e-14</td><td>5.3-4 reference output, full precision</td></tr>
<tr><td><code>confint H2 estimate</code></td><td>12.8557582353094</td><td>12.8557582353094</td><td>4.09e-14</td><td>12.8557582353094</td><td>4.26e-14</td><td>5.3-4 reference output, full precision</td></tr>
<tr><td><code>confint H2 ci_lb</code></td><td>5.5302768816032</td><td>5.53027688160319</td><td>7.99e-15</td><td>5.53027688160319</td><td>5.33e-15</td><td>5.3-4 reference output, full precision</td></tr>
<tr><td><code>confint H2 ci_ub</code></td><td>43.0679841126931</td><td>43.0679841126931</td><td>1.42e-14</td><td>43.0679841126931</td><td>7.11e-15</td><td>5.3-4 reference output, full precision</td></tr>
<tr><td><code>predict exp pred</code></td><td>0.48942093982603</td><td>0.48942093982603</td><td>0.00e+00</td><td>0.48942093982603</td><td>5.55e-17</td><td>5.3-4 reference output, full precision</td></tr>
<tr><td><code>predict exp ci_lb</code></td><td>0.344074306106776</td><td>0.344074306106776</td><td>2.22e-16</td><td>0.344074306106776</td><td>1.11e-16</td><td>5.3-4 reference output, full precision</td></tr>
<tr><td><code>predict exp ci_ub</code></td><td>0.696166066715427</td><td>0.696166066715428</td><td>7.77e-16</td><td>0.696166066715428</td><td>1.22e-15</td><td>5.3-4 reference output, full precision</td></tr>
<tr><td><code>predict exp pi_lb</code></td><td>0.154634313400906</td><td>0.154634313400906</td><td>3.05e-16</td><td>0.154634313400905</td><td>7.77e-16</td><td>5.3-4 reference output, full precision</td></tr>
<tr><td><code>predict exp pi_ub</code></td><td>1.54902783911343</td><td>1.54902783911343</td><td>4.22e-15</td><td>1.54902783911344</td><td>8.44e-15</td><td>5.3-4 reference output, full precision</td></tr>
</tbody></table>
<h2>Source</h2>
<p>R <code>metafor</code> 5.3-4 reference output, generated with control=list(threshold=1e-12, maxiter=1000). The fit quantities (estimate, se, zval, pval, ci_lb, ci_ub, tau2, se_tau2, I2, H2, QE, QEp, logLik, AIC) are full-precision values of the 5.3-4 REML fit. The confint() and predict(transf=exp) rows are full-precision 5.3-4 values for the same fit and control. The R output text blocks are the 5.3-4 printed text of summary() and confint() for this fit (control as above) and of predict(transf=exp) (printed to 4 decimals; that print was produced with R&#x27;s default control, and its 4-decimal values agree with the full-precision values above).</p>
<h2 id="not-verified">NOT VERIFIED</h2>
<p class="small"><strong>NOT VERIFIED</strong> (the list near the end of this page) means we could not compare that item with R's answer, so treat it as unchecked, not as wrong.</p><ul><li>A fresh run of R <code>metafor</code> 5.3-4 for this page: the installed R has <code>metafor</code> 5.0-1, so the R column is the stored 5.3-4 reference output, not a re-run.</li><li>The printed predict(transf=exp) text was produced by R 5.3-4 with its default control rather than threshold=1e-12; only its 4-decimal agreement with the full-precision values was checked.</li><li>That the CSV export used here (from the installed metadat) is identical to the data behind the 5.3-4 reference output beyond the agreement of all computed quantities listed in the table.</li></ul>
<h2>Notes</h2>
<p>Every comparison row has an R 5.3-4 full-precision counterpart (field R provenance). Python and Julia use the same control as the R reference (threshold=1e-12, maxiter=1000); with that control the largest absolute differences are 2.6e-13 (Python) and 2.8e-13 (Julia), both in Q (QE). As a cross-check only, a live R 5.0-1 run with the same control gave the same printed text and the same estimate and tau^2 (-0.71453234215814 and 0.313243258136486 to 15 significant digits); this run is not part of the table. The Julia code is shown as typed in the REPL, where the last three expressions display their values.</p>
<h2>Licence and credit</h2>
<p class="note">metafor for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-or-later</strong>. R's results above are the ground truth; no dataset is bundled and no dataset rows are shown, only results.</p>
```

