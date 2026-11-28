# Mixed-effects meta-regression with moderators (ablat, year), Wald test and prediction at new moderator values

```{raw} html
<p class="crumb"><a href="index.html">Examples</a></p>
<p><span class="badge partial">partly measured</span> <span class="small">35 compared quantities; largest absolute difference, Python vs R: 2.20e-03. The rows compared with R's printed, rounded text (se: intercept, z: intercept, p-value: intercept, ci lower: intercept, ci upper: intercept, se: ablat, z: ablat, p-value: ablat, ci lower: ablat, ci upper: ablat, se: year, z: year, p-value: year, ci lower: year, ci upper: year, se of tau2, I2, H2, R2, QE, QE p-value, QM, QM p-value, anova btt=2: QM, anova btt=2: p-value, prediction at, prediction se, prediction ci lower, prediction ci upper, prediction interval lower, prediction interval upper) agree only to that rounding; the other rows are full precision.</span></p>
<div class="notice"><p><strong>Why partly measured.</strong></p><ul><li>31 of the 35 rows compare with R&#x27;s printed, rounded text, so agreement there is shown only to R&#x27;s rounding.</li><li>the page lists 4 item(s) under NOT VERIFIED (end of the page).</li></ul></div>
<p class="note"><strong>R versions.</strong> This page names R <code>metafor</code> 5.3-4 as the reference. The R code was run live only in R <code>metafor</code> 5.0-1. The R values in the main table are stored 5.3-4 reference output; the extra column in the table holds the live 5.0-1 values as a cross-check. This status applies to this worked example only; it is not the status of the function's whole group on the Verification page.</p>
<p>This example fits a mixed-effects meta-regression to the BCG vaccine trials, with absolute latitude (ablat) and publication year as moderators, using REML. It then runs a Wald test of the latitude coefficient alone and predicts the effect at latitude 30 and year 1950. The printed output from <code>metafor</code> for Python and <code>metafor</code> for Julia equals the R <code>metafor</code> 5.3-4 reference text line by line (blank lines ignored).</p>
<p><strong>R function call:</strong> <code>rma(yi, vi, mods = ~ ablat + year, data = dat, method = &quot;REML&quot;); anova(res, btt = 2); predict(res, newmods = c(30, 1950))</code></p>
<h2>Data access</h2>
<p>The dat.bcg data set is not bundled. It comes from your own installation of the R package metadat: export it once with write.csv(metadat::dat.bcg, &#x27;export/dat.bcg.csv&#x27;, row.names = FALSE), then load it with load_metadat(&quot;dat.bcg&quot;, dir=&quot;export&quot;) in Python or read_metadat(&quot;dat.bcg&quot;; dir = &quot;export&quot;) in Julia. In R, library(metadat) provides dat.bcg directly. No data rows are printed on this page.</p>
<h2>R code</h2>
<pre class="code">library(metafor)
library(metadat)

dat &lt;- escalc(measure = &quot;RR&quot;, ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg)
res &lt;- rma(yi, vi, mods = ~ ablat + year, data = dat, method = &quot;REML&quot;)
print(res)
print(anova(res, btt = 2))
print(predict(res, newmods = c(30, 1950)))</pre>
<h2>Python code</h2>
<pre class="code">from metafor import load_metadat, escalc, rma, anova, predict

bcg = load_metadat(&quot;dat.bcg&quot;, dir=&quot;export&quot;)
dat = escalc(measure=&quot;RR&quot;, ai=&quot;tpos&quot;, bi=&quot;tneg&quot;, ci=&quot;cpos&quot;, di=&quot;cneg&quot;, data=bcg)
res = rma(yi=&quot;yi&quot;, vi=&quot;vi&quot;, mods=&quot;~ ablat + year&quot;, data=dat, method=&quot;REML&quot;)
print(res)
print(anova(res, btt=2))
print(predict(res, newmods=[30, 1950]))</pre>
<h2>Output: R</h2>
<pre class="out">Mixed-Effects Model (k = 13; tau^2 estimator: REML)

tau^2 (estimated amount of residual heterogeneity):     0.1108 (SE = 0.0845)
tau (square root of estimated tau^2 value):             0.3328
I^2 (residual heterogeneity / unaccounted variability): 71.98%
H^2 (unaccounted variability / sampling variability):   3.57
R^2 (amount of heterogeneity accounted for):            64.63%

Test for Residual Heterogeneity:
QE(df = 10) = 28.3251, p-val = 0.0016

Test of Moderators (coefficients 2:3):
QM(df = 2) = 12.2043, p-val = 0.0022

Model Results:

         estimate       se     zval    pval     ci.lb    ci.ub     
intrcpt   -3.5455  29.0959  -0.1219  0.9030  -60.5724  53.4814     
ablat     -0.0280   0.0102  -2.7371  0.0062   -0.0481  -0.0080  ** 
year       0.0019   0.0147   0.1299  0.8966   -0.0269   0.0307     

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1

Test of Moderators (coefficient 2):
QM(df = 1) = 7.4915, p-val = 0.0062

    pred     se   ci.lb   ci.ub   pi.lb  pi.ub 
 -0.6661 0.3048 -1.2634 -0.0688 -1.5506 0.2184 </pre>
<h2>Output: Python</h2>
<pre class="out">Mixed-Effects Model (k = 13; tau^2 estimator: REML)

tau^2 (estimated amount of residual heterogeneity):     0.1108 (SE = 0.0845)
tau (square root of estimated tau^2 value):             0.3328
I^2 (residual heterogeneity / unaccounted variability): 71.98%
H^2 (unaccounted variability / sampling variability):   3.57
R^2 (amount of heterogeneity accounted for):            64.63%

Test for Residual Heterogeneity:
QE(df = 10) = 28.3251, p-val = 0.0016

Test of Moderators (coefficients 2:3):
QM(df = 2) = 12.2043, p-val = 0.0022

Model Results:

         estimate       se     zval    pval     ci.lb    ci.ub     
intrcpt   -3.5455  29.0959  -0.1219  0.9030  -60.5724  53.4814     
ablat     -0.0280   0.0102  -2.7371  0.0062   -0.0481  -0.0080  ** 
year       0.0019   0.0147   0.1299  0.8966   -0.0269   0.0307     

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


Test of Moderators (coefficient 2):
QM(df = 1) = 7.4915, p-val = 0.0062


    pred     se   ci.lb   ci.ub   pi.lb  pi.ub 
 -0.6661 0.3048 -1.2634 -0.0688 -1.5506 0.2184 </pre><h2>Reading this</h2>
<p>The formula <code>~ ablat + year</code> means the effect size depends on absolute latitude (ablat) and publication year. QM tests whether the moderators together explain anything: QM(df = 2) = 12.2043, p = 0.0022, so yes. Individually, latitude is clearly related to the vaccine effect (coefficient -0.0280 per degree, p = 0.0062); year is not (p = 0.8966). QE tests whether differences between trials remain after the moderators are included: QE(df = 10) = 28.3251, p = 0.0016, so some remain, although R^2 = 64.63% of the heterogeneity is accounted for. The intercept (-3.5455) is the predicted effect at latitude 0 and year 0, which has no real meaning here; ignore it. <code>btt=2</code> in anova means test only the second coefficient (latitude): QM(df = 1) = 7.4915, p = 0.0062. <code>newmods</code> lists values in the formula's order, so latitude 30 and year 1950 give a predicted log risk ratio of -0.6661 (95% CI -1.2634 to -0.0688), about 49% fewer cases. On the comparison table: R printed some of its numbers only to 4 decimals (2 for I2, H2, R2), so those rows can differ from the exact value by R's rounding alone; this explains why the largest difference here is larger than in the other examples.</p>
<h2>Output: Julia</h2>
<pre class="out">
Mixed-Effects Model (k = 13; tau^2 estimator: REML)

tau^2 (estimated amount of residual heterogeneity):     0.1108 (SE = 0.0845)
tau (square root of estimated tau^2 value):             0.3328
I^2 (residual heterogeneity / unaccounted variability): 71.98%
H^2 (unaccounted variability / sampling variability):   3.57
R^2 (amount of heterogeneity accounted for):            64.63%

Test for Residual Heterogeneity:
QE(df = 10) = 28.3251, p-val = 0.0016

Test of Moderators (coefficients 2:3):
QM(df = 2) = 12.2043, p-val = 0.0022

Model Results:

         estimate       se     zval    pval     ci.lb    ci.ub     
intrcpt   -3.5455  29.0959  -0.1219  0.9030  -60.5724  53.4814     
ablat     -0.0280   0.0102  -2.7371  0.0062   -0.0481  -0.0080  ** 
year       0.0019   0.0147   0.1299  0.8966   -0.0269   0.0307     

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1



Test of Moderators (coefficient 2):
QM(df = 1) = 7.4915, p-val = 0.0062



    pred     se   ci.lb   ci.ub   pi.lb  pi.ub 
 -0.6661 0.3048 -1.2634 -0.0688 -1.5506 0.2184 </pre>
<h2>R <code>metafor</code> 5.3-4 reference output</h2>
<p>The provenance column says where each R value comes from. Differences are absolute, computed as |value - R|.</p>
<table class="ref"><thead><tr><th>Quantity</th><th>R</th><th>Python</th><th>abs diff (Python vs R)</th><th>Julia</th><th>abs diff (Julia vs R)</th><th>R provenance</th><th>r_precision</th><th>rel_diff_python</th><th>rel_diff_julia</th><th>r_5_0_1_live</th></tr></thead><tbody>
<tr><td><code>estimate: intercept</code></td><td>-3.54550507892356</td><td>-3.54550507887573</td><td>4.78e-11</td><td>-3.54550507889119</td><td>3.24e-11</td><td>5.3-4 reference output, full precision</td><td>full</td><td>1.35e-11</td><td>9.13e-12</td><td>-3.54550507892356</td></tr>
<tr><td><code>se: intercept</code></td><td>29.0959</td><td>29.0958798260088</td><td>2.02e-05</td><td>29.095879826043</td><td>2.02e-05</td><td>5.3-4 reference output, printed text (rounded)</td><td>4 dp printed</td><td>6.93e-07</td><td>6.93e-07</td><td>29.0958798260536</td></tr>
<tr><td><code>z: intercept</code></td><td>-0.1219</td><td>-0.121855915685574</td><td>4.41e-05</td><td>-0.121855915685962</td><td>4.41e-05</td><td>5.3-4 reference output, printed text (rounded)</td><td>4 dp printed</td><td>3.62e-04</td><td>3.62e-04</td><td>-0.12185591568703</td></tr>
<tr><td><code>p-value: intercept</code></td><td>0.903</td><td>0.903013129547036</td><td>1.31e-05</td><td>0.903013129546729</td><td>1.31e-05</td><td>5.3-4 reference output, printed text (rounded)</td><td>4 dp printed</td><td>1.45e-05</td><td>1.45e-05</td><td>0.903013129545883</td></tr>
<tr><td><code>ci lower: intercept</code></td><td>-60.5724</td><td>-60.5723816363585</td><td>1.84e-05</td><td>-60.5723816364412</td><td>1.84e-05</td><td>5.3-4 reference output, printed text (rounded)</td><td>4 dp printed</td><td>3.03e-07</td><td>3.03e-07</td><td>-60.5723816364942</td></tr>
<tr><td><code>ci upper: intercept</code></td><td>53.4814</td><td>53.481371478607</td><td>2.85e-05</td><td>53.4813714786588</td><td>2.85e-05</td><td>5.3-4 reference output, printed text (rounded)</td><td>4 dp printed</td><td>5.33e-07</td><td>5.33e-07</td><td>53.4813714786471</td></tr>
<tr><td><code>estimate: ablat</code></td><td>-0.0280112752129696</td><td>-0.0280112752129833</td><td>1.37e-14</td><td>-0.0280112752129778</td><td>8.16e-15</td><td>5.3-4 reference output, full precision</td><td>full</td><td>4.90e-13</td><td>2.91e-13</td><td>-0.0280112752129696</td></tr>
<tr><td><code>se: ablat</code></td><td>0.0102</td><td>0.0102340409464985</td><td>3.40e-05</td><td>0.0102340409465116</td><td>3.40e-05</td><td>5.3-4 reference output, printed text (rounded)</td><td>4 dp printed</td><td>3.34e-03</td><td>3.34e-03</td><td>0.0102340409465153</td></tr>
<tr><td><code>z: ablat</code></td><td>-2.7371</td><td>-2.73706890166071</td><td>3.11e-05</td><td>-2.73706890165667</td><td>3.11e-05</td><td>5.3-4 reference output, printed text (rounded)</td><td>4 dp printed</td><td>1.14e-05</td><td>1.14e-05</td><td>-2.73706890165488</td></tr>
<tr><td><code>p-value: ablat</code></td><td>0.0062</td><td>0.00619893080330634</td><td>1.07e-06</td><td>0.00619893080338259</td><td>1.07e-06</td><td>5.3-4 reference output, printed text (rounded)</td><td>4 dp printed</td><td>1.72e-04</td><td>1.72e-04</td><td>0.00619893080341623</td></tr>
<tr><td><code>ci lower: ablat</code></td><td>-0.0481</td><td>-0.0480696268844285</td><td>3.04e-05</td><td>-0.0480696268844487</td><td>3.04e-05</td><td>5.3-4 reference output, printed text (rounded)</td><td>4 dp printed</td><td>6.31e-04</td><td>6.31e-04</td><td>-0.0480696268844477</td></tr>
<tr><td><code>ci upper: ablat</code></td><td>-0.008</td><td>-0.00795292354153811</td><td>4.71e-05</td><td>-0.00795292354150683</td><td>4.71e-05</td><td>5.3-4 reference output, printed text (rounded)</td><td>4 dp printed</td><td>5.88e-03</td><td>5.88e-03</td><td>-0.00795292354149148</td></tr>
<tr><td><code>estimate: year</code></td><td>0.00190755659626466</td><td>0.00190755659623846</td><td>2.62e-14</td><td>0.00190755659624836</td><td>1.63e-14</td><td>5.3-4 reference output, full precision</td><td>full</td><td>1.37e-11</td><td>8.55e-12</td><td>0.00190755659626466</td></tr>
<tr><td><code>se: year</code></td><td>0.0147</td><td>0.0146838158163892</td><td>1.62e-05</td><td>0.0146838158164065</td><td>1.62e-05</td><td>5.3-4 reference output, printed text (rounded)</td><td>4 dp printed</td><td>1.10e-03</td><td>1.10e-03</td><td>0.0146838158164118</td></tr>
<tr><td><code>z: year</code></td><td>0.1299</td><td>0.129908779849265</td><td>8.78e-06</td><td>0.129908779849786</td><td>8.78e-06</td><td>5.3-4 reference output, printed text (rounded)</td><td>4 dp printed</td><td>6.76e-05</td><td>6.76e-05</td><td>0.129908779850849</td></tr>
<tr><td><code>p-value: year</code></td><td>0.8966</td><td>0.896638597842137</td><td>3.86e-05</td><td>0.896638597841724</td><td>3.86e-05</td><td>5.3-4 reference output, printed text (rounded)</td><td>4 dp printed</td><td>4.30e-05</td><td>4.30e-05</td><td>0.896638597840883</td></tr>
<tr><td><code>ci lower: year</code></td><td>-0.0269</td><td>-0.026872193559504</td><td>2.78e-05</td><td>-0.026872193559528</td><td>2.78e-05</td><td>5.3-4 reference output, printed text (rounded)</td><td>4 dp printed</td><td>1.03e-03</td><td>1.03e-03</td><td>-0.0268721935595221</td></tr>
<tr><td><code>ci upper: year</code></td><td>0.0307</td><td>0.0306873067519809</td><td>1.27e-05</td><td>0.0306873067520248</td><td>1.27e-05</td><td>5.3-4 reference output, printed text (rounded)</td><td>4 dp printed</td><td>4.13e-04</td><td>4.13e-04</td><td>0.0306873067520515</td></tr>
<tr><td><code>tau2</code></td><td>0.110787351545892</td><td>0.110787351545436</td><td>4.56e-13</td><td>0.110787351545794</td><td>9.84e-14</td><td>5.3-4 reference output, full precision</td><td>full</td><td>4.12e-12</td><td>8.88e-13</td><td>0.110787351545892</td></tr>
<tr><td><code>se of tau2</code></td><td>0.0845</td><td>0.0844622246322643</td><td>3.78e-05</td><td>0.0844622246324525</td><td>3.78e-05</td><td>5.3-4 reference output, printed text (rounded)</td><td>4 dp printed</td><td>4.47e-04</td><td>4.47e-04</td><td>0.0844622246325035</td></tr>
<tr><td><code>I2 (%)</code></td><td>71.98</td><td>71.9778010787323</td><td>2.20e-03</td><td>71.9778010788074</td><td>2.20e-03</td><td>5.3-4 reference output, printed text (rounded)</td><td>2 dp printed</td><td>3.05e-05</td><td>3.05e-05</td><td>71.9778010785549</td></tr>
<tr><td><code>H2</code></td><td>3.57</td><td>3.56859931945256</td><td>1.40e-03</td><td>3.56859931946212</td><td>1.40e-03</td><td>5.3-4 reference output, printed text (rounded)</td><td>2 dp printed</td><td>3.92e-04</td><td>3.92e-04</td><td>3.56859931942996</td></tr>
<tr><td><code>R2 (%)</code></td><td>64.63</td><td>64.6321749398763</td><td>2.17e-03</td><td>64.6321749397621</td><td>2.17e-03</td><td>5.3-4 reference output, printed text (rounded)</td><td>2 dp printed</td><td>3.37e-05</td><td>3.37e-05</td><td>64.6321749397307</td></tr>
<tr><td><code>QE (df=10)</code></td><td>28.3251</td><td>28.325143657253</td><td>4.37e-05</td><td>28.3251436571639</td><td>4.37e-05</td><td>5.3-4 reference output, printed text (rounded)</td><td>4 dp printed</td><td>1.54e-06</td><td>1.54e-06</td><td>28.3251436564197</td></tr>
<tr><td><code>QE p-value</code></td><td>0.0016</td><td>0.0016009744216486</td><td>9.74e-07</td><td>0.00160097442170141</td><td>9.74e-07</td><td>5.3-4 reference output, printed text (rounded)</td><td>4 dp printed</td><td>6.09e-04</td><td>6.09e-04</td><td>0.00160097442214224</td></tr>
<tr><td><code>QM (df=2)</code></td><td>12.2043</td><td>12.2042505150283</td><td>4.95e-05</td><td>12.2042505149977</td><td>4.95e-05</td><td>5.3-4 reference output, printed text (rounded)</td><td>4 dp printed</td><td>4.05e-06</td><td>4.05e-06</td><td>12.2042505149887</td></tr>
<tr><td><code>QM p-value</code></td><td>0.0022</td><td>0.00223810610962757</td><td>3.81e-05</td><td>0.00223810610966173</td><td>3.81e-05</td><td>5.3-4 reference output, printed text (rounded)</td><td>4 dp printed</td><td>1.73e-02</td><td>1.73e-02</td><td>0.00223810610967185</td></tr>
<tr><td><code>anova btt=2: QM (df=1)</code></td><td>7.4915</td><td>7.49154617243818</td><td>4.62e-05</td><td>7.49154617241603</td><td>4.62e-05</td><td>5.3-4 reference output, printed text (rounded)</td><td>4 dp printed</td><td>6.16e-06</td><td>6.16e-06</td><td>7.49154617240626</td></tr>
<tr><td><code>anova btt=2: p-value</code></td><td>0.0062</td><td>0.00619893080330634</td><td>1.07e-06</td><td>0.00619893080338259</td><td>1.07e-06</td><td>5.3-4 reference output, printed text (rounded)</td><td>4 dp printed</td><td>1.72e-04</td><td>1.72e-04</td><td>0.00619893080341623</td></tr>
<tr><td><code>prediction at (ablat=30, year=1950)</code></td><td>-0.6661</td><td>-0.666107972600236</td><td>7.97e-06</td><td>-0.666107972596229</td><td>7.97e-06</td><td>5.3-4 reference output, printed text (rounded)</td><td>4 dp printed</td><td>1.20e-05</td><td>1.20e-05</td><td>-0.666107972596565</td></tr>
<tr><td><code>prediction se</code></td><td>0.3048</td><td>0.304758894902294</td><td>4.11e-05</td><td>0.304758894902619</td><td>4.11e-05</td><td>5.3-4 reference output, printed text (rounded)</td><td>4 dp printed</td><td>1.35e-04</td><td>1.35e-04</td><td>0.304758894902708</td></tr>
<tr><td><code>prediction ci lower</code></td><td>-1.2634</td><td>-1.26342443057696</td><td>2.44e-05</td><td>-1.26342443057359</td><td>2.44e-05</td><td>5.3-4 reference output, printed text (rounded)</td><td>4 dp printed</td><td>1.93e-05</td><td>1.93e-05</td><td>-1.2634244305741</td></tr>
<tr><td><code>prediction ci upper</code></td><td>-0.0688</td><td>-0.0687915146235115</td><td>8.49e-06</td><td>-0.0687915146188668</td><td>8.49e-06</td><td>5.3-4 reference output, printed text (rounded)</td><td>4 dp printed</td><td>1.23e-04</td><td>1.23e-04</td><td>-0.0687915146190301</td></tr>
<tr><td><code>prediction interval lower</code></td><td>-1.5506</td><td>-1.55062592029006</td><td>2.59e-05</td><td>-1.55062592028726</td><td>2.59e-05</td><td>5.3-4 reference output, printed text (rounded)</td><td>4 dp printed</td><td>1.67e-05</td><td>1.67e-05</td><td>-1.55062592028792</td></tr>
<tr><td><code>prediction interval upper</code></td><td>0.2184</td><td>0.218409975089587</td><td>9.98e-06</td><td>0.218409975094802</td><td>9.98e-06</td><td>5.3-4 reference output, printed text (rounded)</td><td>4 dp printed</td><td>4.57e-05</td><td>4.57e-05</td><td>0.218409975094795</td></tr>
</tbody></table>
<h2>Source</h2>
<p>R <code>metafor</code> 5.3-4 reference output. Every row uses the printed text of the R output (4 decimal places; 2 for I2, H2 and R2), so those rows can differ from the exact value by up to 5e-5 (5e-3 for I2, H2, R2) through R&#x27;s rounding alone. The three coefficient estimates and tau2 use full-precision R 5.3-4 values. The column the R 5.0-1 cross-check holds a live run of R 5.0-1 (the installed version, not 5.3-4) at full precision, shown only as a cross-check.</p>
<h2 id="not-verified">NOT VERIFIED</h2>
<p class="small"><strong>NOT VERIFIED</strong> (the list near the end of this page) means we could not compare that item with R's answer, so treat it as unchecked, not as wrong.</p><ul><li>All rows other than the three coefficient estimates and tau2 have R 5.3-4 values only at printed precision (4 dp; 2 dp for I2, H2, R2), so agreement beyond that rounding is NOT VERIFIED against R 5.3-4</li><li>Full-precision standard errors, test statistics, p-values, confidence and prediction intervals were not compared against R 5.3-4; the R 5.0-1 values in the R 5.0-1 cross-check are a cross-check only and are NOT R 5.3-4</li><li>The R code on this page was run live only with R 5.0-1, not 5.3-4; the R 5.3-4 numbers come from stored reference output</li><li>Only the default optimiser control was compared with R; other control settings were not compared with R</li></ul>
<h2>Notes</h2>
<p>The reference output for this model was produced with R&#x27;s default control settings, so the Python, Julia and R code on this page all use the default control. Against the full-precision R 5.3-4 values, Python differs by 4.8e-11 for the intercept, at most 2.6e-14 for the two slopes and 4.6e-13 for tau2; Julia differs by 3.2e-11, at most 1.6e-14 and 9.8e-14. Live R 5.0-1 with default control reproduces the R 5.3-4 coefficients to within 3.1e-15 and tau2 to within 4.2e-17. Refitting with the tighter control used in the other examples changes the intercept and tau2 in both languages, and then the printed intercept and QM no longer match the R 5.3-4 text, so that control is not used here. Julia takes moderators as a NamedTuple of Float64 vectors rather than a formula string. Differences in rows with printed R values reflect R&#x27;s rounding of the printed text.</p>
<h2>Licence and credit</h2>
<p class="note">metafor for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-or-later</strong>. R's results above are the ground truth; no dataset is bundled and no dataset rows are shown, only results.</p>
```

