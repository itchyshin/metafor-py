# Standardized mean differences from group means, SDs and sample sizes (escalc, measure SMD)

```{raw} html
<p class="crumb"><a href="index.html">Examples</a></p>
<p><span class="badge partial">partly measured</span> <span class="small">21 compared quantities; largest absolute difference, Python vs R: 2.22e-05. The rows compared with R's printed, rounded text (95% prediction interval lower, 95% prediction interval upper) agree only to that rounding; the other rows are full precision.</span></p>
<div class="notice"><p><strong>Why partly measured.</strong></p><ul><li>2 of the 21 rows compare with R&#x27;s printed, rounded text, so agreement there is shown only to R&#x27;s rounding.</li><li>the page lists 3 item(s) under NOT VERIFIED (end of the page).</li></ul></div>
<p class="note"><strong>R versions.</strong> This page names R <code>metafor</code> 5.3-4 as the reference. The R output block on this page is from a live run of R <code>metafor</code> 5.0-1 (the installed version), shown as a cross-check. The R numbers compared in the table are stored 5.3-4 reference output. This status applies to this worked example only; it is not the status of the function's whole group on the Verification page.</p>
<p>Nine studies report a mean, SD and sample size for a treatment group and a control group (dat.normand1999). escalc with measure SMD turns each study into a standardized mean difference (yi) and its sampling variance (vi); summary then adds standard errors, z values, p values and confidence limits. A REML random-effects model, fitted with the convergence control used for the reference output (threshold 1e-12, maxiter 1000), pools the nine effects, giving tau^2, I^2, Q and a prediction interval.</p>
<p><strong>R function call:</strong> <code>escalc(measure=&quot;SMD&quot;, m1i, m2i, sd1i, sd2i, n1i, n2i, data=dat.normand1999); summary(); rma(yi, vi, control=list(threshold=1e-12, maxiter=1000)); predict()</code></p>
<h2>Data access</h2>
<p>The data come from your own installation of the R package metadat (dat.normand1999); no data are bundled with this page and no rows are shown here. In R, export them once with write.csv(metadat::dat.normand1999, &quot;export/dat.normand1999.csv&quot;, row.names = FALSE). Then load them with load_metadat(&quot;dat.normand1999&quot;, dir=&quot;export&quot;) in Python or read_metadat(&quot;dat.normand1999&quot;; dir=&quot;export&quot;) in Julia.</p>
<h2>R code</h2>
<pre class="code">library(metafor)
dat &lt;- escalc(measure = &quot;SMD&quot;, m1i = m1i, m2i = m2i, sd1i = sd1i, sd2i = sd2i,
              n1i = n1i, n2i = n2i, data = dat.normand1999, append = FALSE)
dat
summary(dat)
res &lt;- rma(yi, vi, data = dat, method = &quot;REML&quot;,
           control = list(threshold = 1e-12, maxiter = 1000))
res
predict(res)</pre>
<h2>Python code</h2>
<pre class="code">from metafor import load_metadat, escalc, summary_escalc, rma, predict

dat = load_metadat(&quot;dat.normand1999&quot;, dir=&quot;export&quot;)   # CSV exported from R (see data access)
e = escalc(&quot;SMD&quot;, m1i=&quot;m1i&quot;, m2i=&quot;m2i&quot;, sd1i=&quot;sd1i&quot;, sd2i=&quot;sd2i&quot;,
           n1i=&quot;n1i&quot;, n2i=&quot;n2i&quot;, data=dat, append=False)   # only yi and vi
print(e)
print(summary_escalc(e))   # adds sei, zi, pval, ci.lb, ci.ub
res = rma(e[&quot;yi&quot;], e[&quot;vi&quot;], method=&quot;REML&quot;,
          control={&quot;threshold&quot;: 1e-12, &quot;maxiter&quot;: 1000})
print(res)
print(predict(res))</pre>
<h2>Output: R (R 5.0-1 live run (cross-check, not the 5.3-4 reference))</h2>
<pre class="out">
       yi     vi 
1 -0.3552 0.0131 
2 -0.3479 0.0645 
3 -2.3176 0.0458 
4 -1.8880 0.1606 
5 -0.3840 0.2054 
6  0.1721 0.0369 
7  0.2721 0.0603 
8 -0.4246 0.0149 
9  0.2896 0.0363 


       yi     vi    sei       zi   pval   ci.lb   ci.ub 
1 -0.3552 0.0131 0.1143  -3.1073 0.0019 -0.5792 -0.1311 
2 -0.3479 0.0645 0.2539  -1.3703 0.1706 -0.8456  0.1497 
3 -2.3176 0.0458 0.2140 -10.8279 &lt;.0001 -2.7371 -1.8981 
4 -1.8880 0.1606 0.4008  -4.7109 &lt;.0001 -2.6735 -1.1025 
5 -0.3840 0.2054 0.4532  -0.8471 0.3969 -1.2723  0.5044 
6  0.1721 0.0369 0.1921   0.8960 0.3702 -0.2044  0.5487 
7  0.2721 0.0603 0.2455   1.1082 0.2678 -0.2091  0.7532 
8 -0.4246 0.0149 0.1219  -3.4828 0.0005 -0.6635 -0.1856 
9  0.2896 0.0363 0.1905   1.5204 0.1284 -0.0837  0.6628 


Random-Effects Model (k = 9; tau^2 estimator: REML)

tau^2 (estimated amount of total heterogeneity): 0.7908 (SE = 0.4281)
tau (square root of estimated tau^2 value):      0.8893
I^2 (total heterogeneity / total variability):   95.49%
H^2 (total variability / sampling variability):  22.20

Test for Heterogeneity:
Q(df = 8) = 123.7293, p-val &lt; .0001

Model Results:

estimate      se     zval    pval    ci.lb   ci.ub    
 -0.5371  0.3087  -1.7401  0.0818  -1.1421  0.0679  . 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


    pred     se   ci.lb  ci.ub   pi.lb  pi.ub 
 -0.5371 0.3087 -1.1421 0.0679 -2.3821 1.3079 </pre><p class="small">The R output above was produced by an older R <code>metafor</code> (5.0-1) and is shown for display only; the numbers compared with Python come from the 5.3-4 reference file (see Source below).</p>
<h2>Output: Python</h2>
<pre class="out">
       yi     vi 
1 -0.3552 0.0131 
2 -0.3479 0.0645 
3 -2.3176 0.0458 
4 -1.8880 0.1606 
5 -0.3840 0.2054 
6  0.1721 0.0369 
7  0.2721 0.0603 
8 -0.4246 0.0149 
9  0.2896 0.0363 


       yi     vi    sei       zi   pval   ci.lb   ci.ub 
1 -0.3552 0.0131 0.1143  -3.1073 0.0019 -0.5792 -0.1311 
2 -0.3479 0.0645 0.2539  -1.3703 0.1706 -0.8456  0.1497 
3 -2.3176 0.0458 0.2140 -10.8279 &lt;.0001 -2.7371 -1.8981 
4 -1.8880 0.1606 0.4008  -4.7109 &lt;.0001 -2.6735 -1.1025 
5 -0.3840 0.2054 0.4532  -0.8471 0.3969 -1.2723  0.5044 
6  0.1721 0.0369 0.1921   0.8960 0.3702 -0.2044  0.5487 
7  0.2721 0.0603 0.2455   1.1082 0.2678 -0.2091  0.7532 
8 -0.4246 0.0149 0.1219  -3.4828 0.0005 -0.6635 -0.1856 
9  0.2896 0.0363 0.1905   1.5204 0.1284 -0.0837  0.6628 


Random-Effects Model (k = 9; tau^2 estimator: REML)

tau^2 (estimated amount of total heterogeneity): 0.7908 (SE = 0.4281)
tau (square root of estimated tau^2 value):      0.8893
I^2 (total heterogeneity / total variability):   95.49%
H^2 (total variability / sampling variability):  22.20

Test for Heterogeneity:
Q(df = 8) = 123.7293, p-val &lt; .0001

Model Results:

estimate      se     zval    pval    ci.lb   ci.ub    
 -0.5371  0.3087  -1.7401  0.0818  -1.1421  0.0679  . 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


    pred     se   ci.lb  ci.ub   pi.lb  pi.ub 
 -0.5371 0.3087 -1.1421 0.0679 -2.3821 1.3079 </pre><h2>Reading this</h2>
<p>yi is the standardized mean difference of each study (measure SMD gives Hedges' g, a bias-corrected version) and vi its sampling variance (the uncertainty of that one study). In the second table sei = standard error, zi = z statistic, and ci.lb and ci.ub are the lower and upper 95% confidence limits. Here yi is the effect size (SMD); this page does not say which direction is better. Studies 3 and 4 have very large negative values (-2.3176 and -1.8880, p < .0001); studies 1, 2, 5 and 8 are about -0.35 to -0.42 (studies 1 and 8 are individually significant); studies 6, 7 and 9 are positive (0.1721, 0.2721, 0.2896). The pooled estimate hides a lot of variation: tau^2 = 0.7908, I^2 = 95.49%, and Q = 123.7293 on 8 degrees of freedom (p < .0001) says the studies differ far more than chance alone would. The pooled estimate is -0.5371 (95% CI -1.1421 to 0.0679, p = 0.0818), which is not significant at the 0.05 level. The 95% prediction interval, where a new study's true effect is expected to fall, is -2.3821 to 1.3079.</p>
<h2>Output: Julia</h2>
<pre class="out">
       yi     vi 
1 -0.3552 0.0131 
2 -0.3479 0.0645 
3 -2.3176 0.0458 
4 -1.8880 0.1606 
5 -0.3840 0.2054 
6  0.1721 0.0369 
7  0.2721 0.0603 
8 -0.4246 0.0149 
9  0.2896 0.0363 



       yi     vi    sei       zi   pval   ci.lb   ci.ub 
1 -0.3552 0.0131 0.1143  -3.1073 0.0019 -0.5792 -0.1311 
2 -0.3479 0.0645 0.2539  -1.3703 0.1706 -0.8456  0.1497 
3 -2.3176 0.0458 0.2140 -10.8279 &lt;.0001 -2.7371 -1.8981 
4 -1.8880 0.1606 0.4008  -4.7109 &lt;.0001 -2.6735 -1.1025 
5 -0.3840 0.2054 0.4532  -0.8471 0.3969 -1.2723  0.5044 
6  0.1721 0.0369 0.1921   0.8960 0.3702 -0.2044  0.5487 
7  0.2721 0.0603 0.2455   1.1082 0.2678 -0.2091  0.7532 
8 -0.4246 0.0149 0.1219  -3.4828 0.0005 -0.6635 -0.1856 
9  0.2896 0.0363 0.1905   1.5204 0.1284 -0.0837  0.6628 



Random-Effects Model (k = 9; tau^2 estimator: REML)

tau^2 (estimated amount of total heterogeneity): 0.7908 (SE = 0.4281)
tau (square root of estimated tau^2 value):      0.8893
I^2 (total heterogeneity / total variability):   95.49%
H^2 (total variability / sampling variability):  22.20

Test for Heterogeneity:
Q(df = 8) = 123.7293, p-val &lt; .0001

Model Results:

estimate      se     zval    pval    ci.lb   ci.ub    
 -0.5371  0.3087  -1.7401  0.0818  -1.1421  0.0679  . 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1



    pred     se   ci.lb  ci.ub   pi.lb  pi.ub 
 -0.5371 0.3087 -1.1421 0.0679 -2.3821 1.3079 </pre>
<h2>R <code>metafor</code> 5.3-4 reference output</h2>
<p>The provenance column says where each R value comes from. Differences are absolute, computed as |value - R|.</p>
<table class="ref"><thead><tr><th>Quantity</th><th>R</th><th>Python</th><th>abs diff (Python vs R)</th><th>Julia</th><th>abs diff (Julia vs R)</th><th>R provenance</th><th>max_rel_diff_python</th><th>max_rel_diff_julia</th></tr></thead><tbody>
<tr><td><code>yi (effect size, 9 studies), max over studies; R metafor 5.3-4</code></td><td>[-0.355169640940107, -0.347940022739103, -2.31756916016386, -1.88798225293685, -0.383964141169701, 0.172148669069591, 0.272052073852928, -0.424596271894213, 0.289556230080755]</td><td>[-0.355169640940107, -0.347940022739099, -2.3175691601638, -1.88798225293685, -0.383964141169701, 0.172148669069591, 0.272052073852932, -0.424596271894261, 0.289556230080755]</td><td>6.35e-14</td><td>[-0.355169640940107, -0.347940022739094, -2.3175691601638, -1.88798225293685, -0.383964141169701, 0.172148669069591, 0.272052073852932, -0.424596271894261, 0.289556230080755]</td><td>6.35e-14</td><td>5.3-4 reference output, full precision</td><td>1.13e-13</td><td>1.13e-13</td></tr>
<tr><td><code>vi (sampling variance, 9 studies), max over studies; R metafor 5.3-4</code></td><td>[0.0130646755415297, 0.0644688760988567, 0.0458121102801849, 0.160617735936173, 0.205433278392224, 0.0369105700003619, 0.0602671258364327, 0.0148630384193326, 0.0362717341580545]</td><td>[0.0130646755415297, 0.0644688760988567, 0.0458121102801839, 0.160617735936173, 0.205433278392224, 0.0369105700003619, 0.0602671258364327, 0.0148630384193327, 0.0362717341580545]</td><td>1.03e-15</td><td>[0.0130646755415297, 0.0644688760988567, 0.0458121102801839, 0.160617735936174, 0.205433278392224, 0.0369105700003619, 0.0602671258364327, 0.0148630384193327, 0.0362717341580545]</td><td>1.03e-15</td><td>5.3-4 reference output, full precision</td><td>2.26e-14</td><td>2.26e-14</td></tr>
<tr><td><code>sei, max over studies; R metafor 5.3-4</code></td><td>[0.114300811639855, 0.253907219469744, 0.214037637531778, 0.400771426047533, 0.453247480293299, 0.192121237765016, 0.245493637058952, 0.121914061614453, 0.1904513957892]</td><td>[0.114300811639855, 0.253907219469744, 0.214037637531776, 0.400771426047533, 0.453247480293299, 0.192121237765016, 0.245493637058952, 0.121914061614453, 0.1904513957892]</td><td>2.16e-15</td><td>[0.114300811639855, 0.253907219469744, 0.214037637531776, 0.400771426047534, 0.453247480293299, 0.192121237765016, 0.245493637058952, 0.121914061614453, 0.1904513957892]</td><td>2.16e-15</td><td>5.3-4 reference output, full precision</td><td>1.01e-14</td><td>1.01e-14</td></tr>
<tr><td><code>zi, max over studies; R metafor 5.3-4</code></td><td>[-3.10732387499743, -1.37034316497867, -10.8278580668775, -4.71087041198622, -0.847140156016391, 0.896041848742128, 1.10818380921049, -3.48275060539757, 1.52036811744477]</td><td>[-3.10732387499743, -1.37034316497865, -10.8278580668773, -4.71087041198622, -0.847140156016391, 0.896041848742128, 1.10818380921051, -3.48275060539796, 1.52036811744477]</td><td>3.88e-13</td><td>[-3.10732387499743, -1.37034316497863, -10.8278580668773, -4.71087041198623, -0.847140156016391, 0.896041848742128, 1.10818380921051, -3.48275060539796, 1.52036811744477]</td><td>3.88e-13</td><td>5.3-4 reference output, full precision</td><td>1.11e-13</td><td>1.11e-13</td></tr>
<tr><td><code>pval (per study), max over studies; R metafor 5.3-4</code></td><td>[0.001887894421473, 0.170579804652289, 2.5402793644058e-27, 2.46661046939928e-06, 0.396917004972758, 0.370230412843529, 0.267782441719059, 0.00049629046871766, 0.128418482829033]</td><td>[0.001887894421473, 0.170579804652295, 2.54027936441086e-27, 2.46661046939927e-06, 0.396917004972758, 0.370230412843529, 0.267782441719053, 0.000496290468716941, 0.128418482829033]</td><td>6.38e-15</td><td>[0.001887894421473, 0.170579804652301, 2.54027936441086e-27, 2.46661046939914e-06, 0.396917004972758, 0.370230412843529, 0.267782441719052, 0.000496290468716941, 0.128418482829033]</td><td>1.19e-14</td><td>5.3-4 reference output, full precision</td><td>1.99e-12</td><td>1.99e-12</td></tr>
<tr><td><code>ci.lb (per study), max over studies; R metafor 5.3-4</code></td><td>[-0.57919511515792, -0.845589028314509, -2.73707522106219, -2.67347981402277, -1.27231287862809, -0.204402037615097, -0.209106613216366, -0.663543441867537, -0.0837216464714604]</td><td>[-0.57919511515792, -0.845589028314504, -2.73707522106212, -2.67347981402277, -1.27231287862809, -0.204402037615097, -0.209106613216363, -0.663543441867586, -0.0837216464714605]</td><td>7.37e-14</td><td>[-0.57919511515792, -0.8455890283145, -2.73707522106212, -2.67347981402278, -1.2723128786281, -0.204402037615098, -0.209106613216364, -0.663543441867587, -0.0837216464714614]</td><td>7.28e-14</td><td>5.3-4 reference output, full precision</td><td>7.43e-14</td><td>7.51e-14</td></tr>
<tr><td><code>ci.ub (per study), max over studies; R metafor 5.3-4</code></td><td>[-0.131144166722294, 0.149708982836302, -1.89806309926554, -1.10248469185092, 0.504384596288692, 0.548699375754279, 0.753210760922222, -0.185649101920888, 0.662834106632971]</td><td>[-0.131144166722294, 0.149708982836307, -1.89806309926548, -1.10248469185092, 0.504384596288692, 0.54869937575428, 0.753210760922226, -0.185649101920935, 0.662834106632971]</td><td>6.28e-14</td><td>[-0.131144166722293, 0.149708982836313, -1.89806309926548, -1.10248469185093, 0.504384596288695, 0.54869937575428, 0.753210760922227, -0.185649101920935, 0.662834106632972]</td><td>6.37e-14</td><td>5.3-4 reference output, full precision</td><td>2.56e-13</td><td>2.53e-13</td></tr>
<tr><td><code>tau2 (rma REML, control threshold 1e-12, maxiter 1000); R metafor 5.3-4</code></td><td>0.79084291375084</td><td>0.790842913750809</td><td>3.09e-14</td><td>0.790842913750811</td><td>2.90e-14</td><td>5.3-4 reference output, full precision</td><td>3.90e-14</td><td>3.66e-14</td></tr>
<tr><td><code>se of tau2 (rma REML, control threshold 1e-12, maxiter 1000); R metafor 5.3-4</code></td><td>0.42809548324993</td><td>0.428095483249914</td><td>1.55e-14</td><td>0.428095483249915</td><td>1.47e-14</td><td>5.3-4 reference output, full precision</td><td>3.63e-14</td><td>3.42e-14</td></tr>
<tr><td><code>I2 (%) (rma REML, control threshold 1e-12, maxiter 1000); R metafor 5.3-4</code></td><td>95.4949370734214</td><td>95.4949370734213</td><td>9.95e-14</td><td>95.4949370734213</td><td>9.95e-14</td><td>5.3-4 reference output, full precision</td><td>1.04e-15</td><td>1.04e-15</td></tr>
<tr><td><code>H2 (rma REML, control threshold 1e-12, maxiter 1000); R metafor 5.3-4</code></td><td>22.1972482137884</td><td>22.1972482137876</td><td>8.38e-13</td><td>22.1972482137876</td><td>7.89e-13</td><td>5.3-4 reference output, full precision</td><td>3.78e-14</td><td>3.55e-14</td></tr>
<tr><td><code>Q (df = 8) (rma REML, control threshold 1e-12, maxiter 1000); R metafor 5.3-4</code></td><td>123.729274359725</td><td>123.729274359722</td><td>3.08e-12</td><td>123.729274359722</td><td>3.00e-12</td><td>5.3-4 reference output, full precision</td><td>2.49e-14</td><td>2.42e-14</td></tr>
<tr><td><code>Q p-value (rma REML, control threshold 1e-12, maxiter 1000); R metafor 5.3-4</code></td><td>5.62251323202387e-23</td><td>5.62251323203318e-23</td><td>9.31e-35</td><td>5.62251323203294e-23</td><td>9.07e-35</td><td>5.3-4 reference output, full precision</td><td>1.66e-12</td><td>1.61e-12</td></tr>
<tr><td><code>pooled estimate (rma REML, control threshold 1e-12, maxiter 1000); R metafor 5.3-4</code></td><td>-0.537108258432971</td><td>-0.537108258432968</td><td>2.55e-15</td><td>-0.537108258432969</td><td>2.44e-15</td><td>5.3-4 reference output, full precision</td><td>4.75e-15</td><td>4.55e-15</td></tr>
<tr><td><code>se of pooled estimate (rma REML, control threshold 1e-12, maxiter 1000); R metafor 5.3-4</code></td><td>0.308661490278702</td><td>0.308661490278697</td><td>5.38e-15</td><td>0.308661490278697</td><td>5.05e-15</td><td>5.3-4 reference output, full precision</td><td>1.74e-14</td><td>1.64e-14</td></tr>
<tr><td><code>z (rma REML, control threshold 1e-12, maxiter 1000); R metafor 5.3-4</code></td><td>-1.74012073209391</td><td>-1.74012073209393</td><td>1.84e-14</td><td>-1.74012073209393</td><td>1.69e-14</td><td>5.3-4 reference output, full precision</td><td>1.06e-14</td><td>9.70e-15</td></tr>
<tr><td><code>pooled p-value (rma REML, control threshold 1e-12, maxiter 1000); R metafor 5.3-4</code></td><td>0.0818378205773684</td><td>0.0818378205773646</td><td>3.75e-15</td><td>0.0818378205773649</td><td>3.47e-15</td><td>5.3-4 reference output, full precision</td><td>4.58e-14</td><td>4.24e-14</td></tr>
<tr><td><code>pooled ci_lb (rma REML, control threshold 1e-12, maxiter 1000); R metafor 5.3-4</code></td><td>-1.14207366279369</td><td>-1.14207366279367</td><td>1.60e-14</td><td>-1.14207366279368</td><td>1.38e-14</td><td>5.3-4 reference output, full precision</td><td>1.40e-14</td><td>1.21e-14</td></tr>
<tr><td><code>pooled ci_ub (rma REML, control threshold 1e-12, maxiter 1000); R metafor 5.3-4</code></td><td>0.0678571459277446</td><td>0.067857145927737</td><td>7.65e-15</td><td>0.0678571459277389</td><td>5.65e-15</td><td>5.3-4 reference output, full precision</td><td>1.13e-13</td><td>8.32e-14</td></tr>
<tr><td><code>95% prediction interval lower (predict, same model); R metafor 5.3-4 printed text, 4 decimals</code></td><td>-2.3821</td><td>-2.3820943362354</td><td>5.66e-06</td><td>-2.38209433623541</td><td>5.66e-06</td><td>5.3-4 reference output, printed text (rounded)</td><td>2.38e-06</td><td>2.38e-06</td></tr>
<tr><td><code>95% prediction interval upper (predict, same model); R metafor 5.3-4 printed text, 4 decimals</code></td><td>1.3079</td><td>1.30787781936946</td><td>2.22e-05</td><td>1.30787781936947</td><td>2.22e-05</td><td>5.3-4 reference output, printed text (rounded)</td><td>1.70e-05</td><td>1.70e-05</td></tr>
</tbody></table>
<h2>Source</h2>
<p>Reference values are real R <code>metafor</code> 5.3-4 output (R 4.6.0). Per-study quantities (yi, vi, sei, zi, pval, ci.lb, ci.ub) and the rma quantities (tau2, se of tau2, I2, H2, Q, Q p-value, pooled estimate, se, z, p, ci.lb, ci.ub) are the 5.3-4 reference values at full precision; the rma reference was fitted with control = list(threshold = 1e-12, maxiter = 1000), the same control used in the R, Python and Julia code above. The 95% prediction interval has no full-precision 5.3-4 value; only the 4-decimal text printed by 5.3-4 (-2.3821, 1.3079) is available, so those two rows are compared after rounding and the differences shown (about 6e-6 and 2e-5) are within the 5e-5 rounding of the printed reference. The R output block on this page comes from a live run of R <code>metafor</code> 5.0-1 (the version installed locally, not 5.3-4) and is a cross-check only: with the same control its tau^2 agrees with the 5.3-4 reference to the digits printed above.</p>
<h2 id="not-verified">NOT VERIFIED</h2>
<p class="small"><strong>NOT VERIFIED</strong> (the list near the end of this page) means we could not compare that item with R's answer, so treat it as unchecked, not as wrong.</p><ul><li>The 95% prediction interval is verified only to the 4 decimals printed by R <code>metafor</code> 5.3-4 (-2.3821 and 1.3079), not at full precision.</li><li>The Julia ni attribute was not inspected.</li><li>The R output block is from R <code>metafor</code> 5.0-1, not 5.3-4, so the console text of the R block is not a 5.3-4 result.</li></ul>
<h2>Notes</h2>
<p>Both rma fits use control threshold 1e-12 and maxiter 1000, the same as the R <code>metafor</code> 5.3-4 reference fit. With this control the largest absolute differences from the reference are 3.1e-14 for tau^2, 1.8e-14 for z and 1.6e-14 for the pooled confidence limits (smaller for the pooled estimate, its se and p), and 9.9e-14, 8.4e-13 and 3.1e-12 for I^2, H^2 and Q (Q = 123.7). A live R 5.0-1 fit with the same control also gives tau^2 = 0.79084291375084. Per-study rows report the maximum over the nine studies: the largest absolute difference is 3.9e-13 (zi), and the largest relative differences are 2.6e-13 (ci.ub) and 2.0e-12 (pval); differences of this size are at the 15 significant digits of the reference values. The code blocks are the exact scripts that were run, and each output block is the exact standard output of the run; the printed tables contain only computed columns. Python and Julia emit a warning on standard error that abs(yi) &gt; 2 for some studies (not part of the output block); the R 5.0-1 run with append = FALSE printed no such warning.</p>
<h2>Licence and credit</h2>
<p class="note">metafor for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-or-later</strong>. R's results above are the ground truth; no dataset is bundled and no dataset rows are shown, only results.</p>
```

