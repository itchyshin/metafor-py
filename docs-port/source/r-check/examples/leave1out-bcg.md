# Numbers checked against R: Leave-one-out sensitivity analysis of the random-effects estimate

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Leave-one-out sensitivity analysis of the random-effects estimate</p>
<p>This page is for readers who want to see how closely the numbers of the worked example <a href="../../examples/leave1out-bcg.html">Leave-one-out sensitivity analysis of the random-effects estimate</a> match R <code>metafor</code> 5.3-4. The lesson shows only the Python code and output. <a href="../../examples/leave1out-bcg.html">Back to the lesson</a>.</p>
<p><span class="badge partial">example: partly compared</span> <span class="small">33 rows, 32 numeric comparisons (1 row NA in R and Python, so no number was compared); largest absolute difference, Python vs R: 4.26e-13.</span></p>
<div class="notice"><p><strong>Why partly compared.</strong></p><ul><li>1 of the 33 rows are NA in R and Python, so no number was compared there.</li><li>the page lists 2 item(s) under NOT VERIFIED (end of the page).</li></ul></div>
<p class="note"><strong>R versions.</strong> This page names R <code>metafor</code> 5.3-4 as the reference. R <code>metafor</code> 5.3-4 was not run for this page. The R table shown is stored 5.3-4 printed text. The R code was also run live, but only in R <code>metafor</code> 5.0-1, and no number from that run is used in the table. This status applies to this worked example only; it is not the status of the function's whole group on the Verification page.</p>
<p>Leave-one-out analysis refits the random-effects model 13 times, each time dropping one BCG vaccine trial, and reports the pooled log risk ratio, its confidence interval, Q, tau2, I2 and H2 for every refit. It shows whether any single trial drives the result; here dropping trial 4 gives the smallest tau2 (0.2628), dropping trial 8 gives the smallest I2 (87.03%), H2 (7.71) and Q (67.99), and the pooled estimate stays between -0.63 and -0.79. The same call can back-transform to risk ratios or drop whole groups (here the three allocation methods) at a time.</p>
<p><strong>R function call:</strong> <code>leave1out(res); leave1out(res, transf=exp); leave1out(res, cluster=alloc)</code></p>
<h2>Data access</h2>
<p>The data are dat.bcg from the R package metadat; the example page ships no dataset rows. In R, load them with data(dat.bcg, package = &quot;metadat&quot;) (or library(metadat)). In Python, first write your own metadat copy to a CSV file once in R, write.csv(metadat::dat.bcg, &quot;metadat-csv/dat.bcg.csv&quot;, row.names = FALSE), then read it with load_metadat as shown. Effect sizes come from escalc(RR), followed by rma (REML, default control settings).</p>
<h2>Code</h2>
<div class="tabs" role="group" aria-label="Code in Python and R"><input type="radio" class="t-py" name="tabs-ex-leave1out-bcg" id="tabs-ex-leave1out-bcg-py" checked><label for="tabs-ex-leave1out-bcg-py">Python</label><input type="radio" class="t-r" name="tabs-ex-leave1out-bcg" id="tabs-ex-leave1out-bcg-r"><label for="tabs-ex-leave1out-bcg-r">R</label><div class="tabpanel p-py"><pre><code>import numpy as np
from metafor import escalc, rma, leave1out, load_metadat

bcg = load_metadat(&quot;dat.bcg&quot;, dir=&quot;metadat-csv&quot;)       # CSV written in R: write.csv(metadat::dat.bcg, &quot;metadat-csv/dat.bcg.csv&quot;, row.names = FALSE)
dat = escalc(&quot;RR&quot;, ai=bcg[&quot;tpos&quot;], bi=bcg[&quot;tneg&quot;], ci=bcg[&quot;cpos&quot;], di=bcg[&quot;cneg&quot;], data=bcg)
res = rma(dat[&quot;yi&quot;], dat[&quot;vi&quot;])                        # random-effects model, REML
l1o = leave1out(res)                                   # also res.leave1out()
print(l1o)
l1o_rr = leave1out(res, transf=np.exp)                 # back-transform to risk ratios
print(l1o_rr)
l1o_grp = leave1out(res, cluster=bcg[&quot;alloc&quot;])         # leave out whole allocation groups
print(l1o_grp)</code></pre></div><div class="tabpanel p-r"><pre><code>library(metafor)
library(metadat)
dat &lt;- dat.bcg                      # metadat::dat.bcg
dat &lt;- escalc(measure = &quot;RR&quot;, ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat)
res &lt;- rma(yi, vi, data = dat)      # random-effects model, REML, default control
leave1out(res)
leave1out(res, transf = exp)        # back-transform to risk ratios
leave1out(res, cluster = dat$alloc) # leave out whole allocation groups</code></pre></div></div>
<h2>Output: Python</h2>
<pre class="out">
    estimate     se    zval   pval   ci.lb   ci.ub        Q     Qp   tau2 
-1   -0.7071 0.1900 -3.7223 0.0002 -1.0794 -0.3348 151.5826 0.0000 0.3362 
-2   -0.6540 0.1807 -3.6195 0.0003 -1.0082 -0.2999 145.3176 0.0000 0.2926 
-3   -0.6856 0.1857 -3.6916 0.0002 -1.0495 -0.3216 150.1970 0.0000 0.3207 
-4   -0.6284 0.1766 -3.5580 0.0004 -0.9746 -0.2822  96.5626 0.0000 0.2628 
-5   -0.7642 0.1918 -3.9845 0.0001 -1.1401 -0.3883 151.3200 0.0000 0.3278 
-6   -0.7109 0.2003 -3.5499 0.0004 -1.1034 -0.3184 128.1867 0.0000 0.3596 
-7   -0.6552 0.1805 -3.6307 0.0003 -1.0090 -0.3015 145.8296 0.0000 0.2930 
-8   -0.7948 0.1799 -4.4184 0.0000 -1.1473 -0.4422  67.9858 0.0000 0.2732 
-9   -0.7412 0.1967 -3.7686 0.0002 -1.1267 -0.3557 152.2051 0.0000 0.3495 
-10  -0.6530 0.1843 -3.5439 0.0004 -1.0142 -0.2919 139.8271 0.0000 0.2987 
-11  -0.7579 0.1958 -3.8708 0.0001 -1.1416 -0.3741 151.4655 0.0000 0.3405 
-12  -0.7598 0.1821 -4.1727 0.0000 -1.1167 -0.4029 150.7868 0.0000 0.3082 
-13  -0.7775 0.1855 -4.1908 0.0000 -1.1412 -0.4139 149.7884 0.0000 0.3037 
         I2      H2 
-1  93.2259 14.7622 
-2  92.2540 12.9098 
-3  92.9354 14.1551 
-4  90.4125 10.4302 
-5  92.7634 13.8187 
-6  90.9118 11.0033 
-7  92.2777 12.9495 
-8  87.0314  7.7109 
-9  93.2133 14.7346 
-10 92.2322 12.8737 
-11 91.8110 12.2114 
-12 92.6782 13.6579 
-13 92.3444 13.0623 


    estimate    zval   pval  ci.lb  ci.ub        Q     Qp   tau2      I2 
-1    0.4931 -3.7223 0.0002 0.3398 0.7155 151.5826 0.0000 0.3362 93.2259 
-2    0.5199 -3.6195 0.0003 0.3649 0.7409 145.3176 0.0000 0.2926 92.2540 
-3    0.5038 -3.6916 0.0002 0.3501 0.7250 150.1970 0.0000 0.3207 92.9354 
-4    0.5334 -3.5580 0.0004 0.3774 0.7541  96.5626 0.0000 0.2628 90.4125 
-5    0.4657 -3.9845 0.0001 0.3198 0.6782 151.3200 0.0000 0.3278 92.7634 
-6    0.4912 -3.5499 0.0004 0.3318 0.7273 128.1867 0.0000 0.3596 90.9118 
-7    0.5193 -3.6307 0.0003 0.3646 0.7397 145.8296 0.0000 0.2930 92.2777 
-8    0.4517 -4.4184 0.0000 0.3175 0.6426  67.9858 0.0000 0.2732 87.0314 
-9    0.4765 -3.7686 0.0002 0.3241 0.7007 152.2051 0.0000 0.3495 93.2133 
-10   0.5205 -3.5439 0.0004 0.3627 0.7469 139.8271 0.0000 0.2987 92.2322 
-11   0.4687 -3.8708 0.0001 0.3193 0.6879 151.4655 0.0000 0.3405 91.8110 
-12   0.4678 -4.1727 0.0000 0.3274 0.6684 150.7868 0.0000 0.3082 92.6782 
-13   0.4595 -4.1908 0.0000 0.3194 0.6611 149.7884 0.0000 0.3037 92.3444 
         H2 
-1  14.7622 
-2  12.9098 
-3  14.1551 
-4  10.4302 
-5  13.8187 
-6  11.0033 
-7  12.9495 
-8   7.7109 
-9  14.7346 
-10 12.8737 
-11 12.2114 
-12 13.6579 
-13 13.0623 


            estimate     se    zval   pval   ci.lb   ci.ub        Q     Qp 
-alternate   -0.7659 0.2159 -3.5482 0.0004 -1.1890 -0.3428 127.9750 0.0000 
-random      -0.4813 0.2170 -2.2180 0.0266 -0.9066 -0.0560  28.2980 0.0000 
-systematic  -0.8380 0.2169 -3.8635 0.0001 -1.2631 -0.4129 135.6025 0.0000 
              tau2      I2      H2 
-alternate  0.3817 91.4543 11.7018 
-random     0.2116 87.8973  8.2626 
-systematic 0.3177 92.7783 13.8471 </pre><h2>Reading this</h2>
<p>Each row refits the model without one trial: row -8 means trial 8 is left out. The pooled log risk ratio stays between -0.6284 and -0.7948, a range of about 0.17, which is roughly one standard error (about 0.18); every refit still has a confidence interval entirely below 0. So dropping any one trial does not reverse the conclusion that vaccination is protective on average, although it does move the estimate a little. Without trial 8, I2 falls only from 92.22% to 87.03% and Q remains highly significant, so the trials still differ a great deal. In the second table the estimates are back-transformed to risk ratios (for example 0.4931 when trial 1 is left out, about 51% fewer cases); no standard-error column is shown there, because the standard error is not meaningful after exp(). In the third table, <code>cluster=alloc</code> drops all trials with one allocation method at a time; alloc records how trials assigned people to vaccine or control (alternate, random, systematic). Leaving out the random-allocation trials moves the estimate most (to -0.4813, p = 0.0266), so the result is more sensitive to groups of trials than to any single one.</p>
<h2>R <code>metafor</code> 5.3-4 reference output</h2>
<p>The provenance column says where each R value comes from. Differences are absolute, computed as |value - R|.</p>
<table class="ref"><thead><tr><th>Quantity</th><th>Python</th><th>R</th><th>abs diff (Python vs R)</th><th>R provenance</th><th>Note</th></tr></thead><tbody>
<tr><td><code>leave1out(res): estimate</code></td><td>[-0.707083788031436, -0.654031200397814, -0.685554417972832, -0.628409407862505, -0.764170094987222, -0.710876564850935, -0.655247599791984, -0.794767610948287, -0.741197299313848, -0.653032925763431, -0.757858625204249, -0.759812097339422, -0.777536180774624]</td><td>[-0.707083788031437, -0.654031200397814, -0.685554417972832, -0.628409407862505, -0.764170094987222, -0.710876564850935, -0.655247599791984, -0.794767610948287, -0.741197299313848, -0.653032925763431, -0.757858625204249, -0.759812097339422, -0.777536180774624]</td><td>5.55e-16</td><td>5.3-4 reference output, full precision</td><td>abs_diff = max over rows</td></tr>
<tr><td><code>leave1out(res): se</code></td><td>[0.189961024702717, 0.180695386623819, 0.185706227113709, 0.176618945949925, 0.191787644314985, 0.200254073054524, 0.180473369240703, 0.179877712551241, 0.19667491774175, 0.184267511663668, 0.195786860992938, 0.18209097901272, 0.185535967620234]</td><td>[0.189961024702717, 0.180695386623819, 0.185706227113709, 0.176618945949925, 0.191787644314985, 0.200254073054524, 0.180473369240703, 0.179877712551241, 0.19667491774175, 0.184267511663668, 0.195786860992938, 0.18209097901272, 0.185535967620234]</td><td>4.16e-16</td><td>5.3-4 reference output, full precision</td><td>abs_diff = max over rows</td></tr>
<tr><td><code>leave1out(res): zval</code></td><td>[-3.72225717953459, -3.61952351201645, -3.69160705393613, -3.55799546012846, -3.9844594667015, -3.54987318863363, -3.63071627990754, -4.41837735023391, -3.76864171509201, -3.54393956844315, -3.87083495470916, -4.17270587186171, -4.19075713861656]</td><td>[-3.72225717953459, -3.61952351201645, -3.69160705393613, -3.55799546012846, -3.9844594667015, -3.54987318863364, -3.63071627990754, -4.41837735023391, -3.76864171509201, -3.54393956844315, -3.87083495470917, -4.1727058718617, -4.19075713861656]</td><td>6.22e-15</td><td>5.3-4 reference output, full precision</td><td>abs_diff = max over rows</td></tr>
<tr><td><code>leave1out(res): pval</code></td><td>[0.000197449759023197, 0.000295145993900124, 0.000222841564094089, 0.00037369577085265, 6.76338997925888e-05, 0.000385416759786792, 0.000282635747526643, 9.94446866333384e-06, 0.000164138287927316, 0.000394195588545335, 0.000108463211048239, 3.01003410882703e-05, 2.78025128634946e-05]</td><td>[0.000197449759023197, 0.000295145993900123, 0.000222841564094088, 0.000373695770852647, 6.76338997925884e-05, 0.000385416759786791, 0.000282635747526644, 9.94446866333384e-06, 0.000164138287927317, 0.000394195588545336, 0.000108463211048239, 3.01003410882706e-05, 2.78025128634946e-05]</td><td>2.66e-18</td><td>5.3-4 reference output, full precision</td><td>abs_diff = max over rows</td></tr>
<tr><td><code>leave1out(res): ci.lb</code></td><td>[-1.07940055491509, -1.00818765035304, -1.04953193482052, -0.974576180911784, -1.14006697052437, -1.10336733579525, -1.00896890367236, -1.14732144917017, -1.12667305475005, -1.01419061214503, -1.14159382139656, -1.11670385811399, -1.14117999514707]</td><td>[-1.07940055491509, -1.00818765035304, -1.04953193482052, -0.974576180911784, -1.14006697052437, -1.10336733579525, -1.00896890367236, -1.14732144917017, -1.12667305475005, -1.01419061214503, -1.14159382139656, -1.11670385811399, -1.14117999514707]</td><td>4.88e-15</td><td>5.3-4 reference output, full precision</td><td>abs_diff = max over rows</td></tr>
<tr><td><code>leave1out(res): ci.ub</code></td><td>[-0.334767021147787, -0.299874750442589, -0.321576901125147, -0.282242634813226, -0.388273219450073, -0.318385793906616, -0.301526295911608, -0.442213772726407, -0.355721543877641, -0.291875239381828, -0.37412342901194, -0.402920336564853, -0.413892366402177]</td><td>[-0.334767021147788, -0.299874750442589, -0.321576901125147, -0.282242634813226, -0.388273219450073, -0.318385793906616, -0.301526295911608, -0.442213772726407, -0.355721543877641, -0.291875239381828, -0.37412342901194, -0.402920336564852, -0.413892366402177]</td><td>6.66e-16</td><td>5.3-4 reference output, full precision</td><td>abs_diff = max over rows</td></tr>
<tr><td><code>leave1out(res): Q</code></td><td>[151.582572747109, 145.317607670209, 150.197044457953, 96.5625949713915, 151.320008931121, 128.186664682906, 145.829638145065, 67.9858114990849, 152.205060685431, 139.827073316802, 151.465504507947, 150.786834541142, 149.788423825434]</td><td>[151.582572747109, 145.317607670209, 150.197044457953, 96.5625949713915, 151.320008931121, 128.186664682906, 145.829638145065, 67.9858114990849, 152.205060685431, 139.827073316802, 151.465504507947, 150.786834541142, 149.788423825434]</td><td>3.98e-13</td><td>5.3-4 reference output, full precision</td><td>abs_diff = max over rows</td></tr>
<tr><td><code>leave1out(res): Qp</code></td><td>[7.07785997678075e-27, 1.34580182821306e-25, 1.3585193346892e-26, 8.53820954599924e-16, 8.00894046719933e-27, 4.05046165694701e-22, 1.05820901593556e-25, 2.94472385491558e-10, 5.27996084906947e-27, 1.76627012059252e-24, 7.47883021509019e-27, 1.02931559101989e-26, 1.64643996639222e-26]</td><td>[7.0778599767808e-27, 1.34580182821309e-25, 1.35851933468922e-26, 8.53820954599923e-16, 8.00894046719966e-27, 4.05046165694706e-22, 1.05820901593556e-25, 2.94472385491558e-10, 5.27996084906948e-27, 1.76627012059254e-24, 7.47883021509028e-27, 1.0293155910199e-26, 1.64643996639217e-26]</td><td>2.58e-25</td><td>5.3-4 reference output, full precision</td><td>abs_diff = max over rows</td></tr>
<tr><td><code>leave1out(res): tau2</code></td><td>[0.336156745300306, 0.292583085554123, 0.320738056887219, 0.262758356241501, 0.327803258618395, 0.359554181152191, 0.29302586988829, 0.273183034116211, 0.349452009922899, 0.298724600913035, 0.340488265334648, 0.308162202718279, 0.303733326561131]</td><td>[0.336156745300306, 0.292583085554123, 0.320738056887219, 0.262758356241501, 0.327803258618395, 0.359554181152191, 0.29302586988829, 0.273183034116211, 0.349452009922899, 0.298724600913035, 0.340488265334648, 0.308162202718279, 0.303733326561131]</td><td>5.00e-16</td><td>5.3-4 reference output, full precision</td><td>abs_diff = max over rows</td></tr>
<tr><td><code>leave1out(res): I2</code></td><td>[93.2259349111223, 92.2539555054861, 92.9354144023304, 90.4124708002877, 92.7634357348045, 90.911810088948, 92.2777177244936, 87.031367066562, 93.2132620377894, 92.2322332510751, 91.8109514233007, 92.6782056989328, 92.3443996196025]</td><td>[93.2259349111223, 92.2539555054861, 92.9354144023304, 90.4124708002877, 92.7634357348045, 90.911810088948, 92.2777177244936, 87.031367066562, 93.2132620377894, 92.2322332510751, 91.8109514233007, 92.6782056989328, 92.3443996196025]</td><td>4.26e-14</td><td>5.3-4 reference output, full precision</td><td>abs_diff = max over rows</td></tr>
<tr><td><code>leave1out(res): H2</code></td><td>[14.762184698253, 12.9098148184954, 14.1551119478242, 10.4302159520933, 13.8187123523456, 11.0032911920549, 12.9495395832889, 7.71091297851162, 14.7346192761253, 12.8737130287597, 12.21143079851, 13.6578543302458, 13.0623328061969]</td><td>[14.762184698253, 12.9098148184954, 14.1551119478242, 10.4302159520933, 13.8187123523456, 11.0032911920549, 12.9495395832889, 7.71091297851161, 14.7346192761253, 12.8737130287597, 12.21143079851, 13.6578543302458, 13.0623328061969]</td><td>4.62e-14</td><td>5.3-4 reference output, full precision</td><td>abs_diff = max over rows</td></tr>
<tr><td><code>leave1out(res, transf=exp): estimate</code></td><td>[0.493080028730482, 0.519945541696442, 0.503810830350753, 0.533439611419616, 0.465720274228172, 0.491213428264455, 0.519313464761458, 0.45168618965224, 0.476543009198429, 0.520464849304658, 0.468668949114223, 0.46775431103237, 0.459536833347404]</td><td>[0.493080028730481, 0.519945541696442, 0.503810830350753, 0.533439611419616, 0.465720274228172, 0.491213428264455, 0.519313464761458, 0.45168618965224, 0.476543009198429, 0.520464849304658, 0.468668949114223, 0.46775431103237, 0.459536833347403]</td><td>5.55e-16</td><td>5.3-4 reference output, full precision</td><td>abs_diff = max over rows</td></tr>
<tr><td><code>leave1out(res, transf=exp): se</code> <em>(NA in R and Python; no numeric comparison)</em></td><td>[NA, NA, NA, NA, NA, NA, NA, NA, NA, NA, NA, NA, NA]</td><td>[NA, NA, NA, NA, NA, NA, NA, NA, NA, NA, NA, NA, NA]</td><td>none (NA)</td><td>5.3-4 reference output, full precision</td><td>abs_diff = max over rows; se is NA for transf=exp in all three (not defined after back-transformation)</td></tr>
<tr><td><code>leave1out(res, transf=exp): zval</code></td><td>[-3.72225717953459, -3.61952351201645, -3.69160705393613, -3.55799546012846, -3.9844594667015, -3.54987318863363, -3.63071627990754, -4.41837735023391, -3.76864171509201, -3.54393956844315, -3.87083495470916, -4.17270587186171, -4.19075713861656]</td><td>[-3.72225717953459, -3.61952351201645, -3.69160705393613, -3.55799546012846, -3.9844594667015, -3.54987318863364, -3.63071627990754, -4.41837735023391, -3.76864171509201, -3.54393956844315, -3.87083495470917, -4.1727058718617, -4.19075713861656]</td><td>6.22e-15</td><td>5.3-4 reference output, full precision</td><td>abs_diff = max over rows</td></tr>
<tr><td><code>leave1out(res, transf=exp): pval</code></td><td>[0.000197449759023197, 0.000295145993900124, 0.000222841564094089, 0.00037369577085265, 6.76338997925888e-05, 0.000385416759786792, 0.000282635747526643, 9.94446866333384e-06, 0.000164138287927316, 0.000394195588545335, 0.000108463211048239, 3.01003410882703e-05, 2.78025128634946e-05]</td><td>[0.000197449759023197, 0.000295145993900123, 0.000222841564094088, 0.000373695770852647, 6.76338997925884e-05, 0.000385416759786791, 0.000282635747526644, 9.94446866333384e-06, 0.000164138287927317, 0.000394195588545336, 0.000108463211048239, 3.01003410882706e-05, 2.78025128634946e-05]</td><td>2.66e-18</td><td>5.3-4 reference output, full precision</td><td>abs_diff = max over rows</td></tr>
<tr><td><code>leave1out(res, transf=exp): ci.lb</code></td><td>[0.339799155540018, 0.364879670230965, 0.350101581125541, 0.377352248763452, 0.319797604085895, 0.331752080070583, 0.364594718101836, 0.317486033951829, 0.32410976012177, 0.362695872696332, 0.31930969341338, 0.327357033511456, 0.319441859491239]</td><td>[0.339799155540018, 0.364879670230965, 0.350101581125541, 0.377352248763452, 0.319797604085895, 0.331752080070583, 0.364594718101836, 0.317486033951829, 0.32410976012177, 0.362695872696332, 0.319309693413379, 0.327357033511456, 0.319441859491239]</td><td>5.00e-16</td><td>5.3-4 reference output, full precision</td><td>abs_diff = max over rows</td></tr>
<tr><td><code>leave1out(res, transf=exp): ci.ub</code></td><td>[0.71550476441434, 0.740911013646998, 0.725004874193063, 0.754090693679394, 0.678227013135806, 0.727322137832512, 0.739688375318765, 0.642612247798953, 0.70066769828398, 0.746861709089584, 0.687892000758867, 0.668365341481841, 0.661072101005444]</td><td>[0.71550476441434, 0.740911013646998, 0.725004874193063, 0.754090693679394, 0.678227013135805, 0.727322137832512, 0.739688375318765, 0.642612247798953, 0.70066769828398, 0.746861709089584, 0.687892000758867, 0.668365341481842, 0.661072101005444]</td><td>6.66e-16</td><td>5.3-4 reference output, full precision</td><td>abs_diff = max over rows</td></tr>
<tr><td><code>leave1out(res, transf=exp): Q</code></td><td>[151.582572747109, 145.317607670209, 150.197044457953, 96.5625949713915, 151.320008931121, 128.186664682906, 145.829638145065, 67.9858114990849, 152.205060685431, 139.827073316802, 151.465504507947, 150.786834541142, 149.788423825434]</td><td>[151.582572747109, 145.317607670209, 150.197044457953, 96.5625949713915, 151.320008931121, 128.186664682906, 145.829638145065, 67.9858114990849, 152.205060685431, 139.827073316802, 151.465504507947, 150.786834541142, 149.788423825434]</td><td>3.98e-13</td><td>5.3-4 reference output, full precision</td><td>abs_diff = max over rows</td></tr>
<tr><td><code>leave1out(res, transf=exp): Qp</code></td><td>[7.07785997678075e-27, 1.34580182821306e-25, 1.3585193346892e-26, 8.53820954599924e-16, 8.00894046719933e-27, 4.05046165694701e-22, 1.05820901593556e-25, 2.94472385491558e-10, 5.27996084906947e-27, 1.76627012059252e-24, 7.47883021509019e-27, 1.02931559101989e-26, 1.64643996639222e-26]</td><td>[7.0778599767808e-27, 1.34580182821309e-25, 1.35851933468922e-26, 8.53820954599923e-16, 8.00894046719966e-27, 4.05046165694706e-22, 1.05820901593556e-25, 2.94472385491558e-10, 5.27996084906948e-27, 1.76627012059254e-24, 7.47883021509028e-27, 1.0293155910199e-26, 1.64643996639217e-26]</td><td>2.58e-25</td><td>5.3-4 reference output, full precision</td><td>abs_diff = max over rows</td></tr>
<tr><td><code>leave1out(res, transf=exp): tau2</code></td><td>[0.336156745300306, 0.292583085554123, 0.320738056887219, 0.262758356241501, 0.327803258618395, 0.359554181152191, 0.29302586988829, 0.273183034116211, 0.349452009922899, 0.298724600913035, 0.340488265334648, 0.308162202718279, 0.303733326561131]</td><td>[0.336156745300306, 0.292583085554123, 0.320738056887219, 0.262758356241501, 0.327803258618395, 0.359554181152191, 0.29302586988829, 0.273183034116211, 0.349452009922899, 0.298724600913035, 0.340488265334648, 0.308162202718279, 0.303733326561131]</td><td>5.00e-16</td><td>5.3-4 reference output, full precision</td><td>abs_diff = max over rows</td></tr>
<tr><td><code>leave1out(res, transf=exp): I2</code></td><td>[93.2259349111223, 92.2539555054861, 92.9354144023304, 90.4124708002877, 92.7634357348045, 90.911810088948, 92.2777177244936, 87.031367066562, 93.2132620377894, 92.2322332510751, 91.8109514233007, 92.6782056989328, 92.3443996196025]</td><td>[93.2259349111223, 92.2539555054861, 92.9354144023304, 90.4124708002877, 92.7634357348045, 90.911810088948, 92.2777177244936, 87.031367066562, 93.2132620377894, 92.2322332510751, 91.8109514233007, 92.6782056989328, 92.3443996196025]</td><td>4.26e-14</td><td>5.3-4 reference output, full precision</td><td>abs_diff = max over rows</td></tr>
<tr><td><code>leave1out(res, transf=exp): H2</code></td><td>[14.762184698253, 12.9098148184954, 14.1551119478242, 10.4302159520933, 13.8187123523456, 11.0032911920549, 12.9495395832889, 7.71091297851162, 14.7346192761253, 12.8737130287597, 12.21143079851, 13.6578543302458, 13.0623328061969]</td><td>[14.762184698253, 12.9098148184954, 14.1551119478242, 10.4302159520933, 13.8187123523456, 11.0032911920549, 12.9495395832889, 7.71091297851161, 14.7346192761253, 12.8737130287597, 12.21143079851, 13.6578543302458, 13.0623328061969]</td><td>4.62e-14</td><td>5.3-4 reference output, full precision</td><td>abs_diff = max over rows</td></tr>
<tr><td><code>leave1out(res, cluster=alloc): estimate</code></td><td>[-0.765925955210862, -0.481270577586633, -0.838014142507007]</td><td>[-0.765925955210862, -0.481270577586633, -0.838014142507007]</td><td>3.33e-16</td><td>5.3-4 reference output, full precision</td><td>abs_diff = max over rows</td></tr>
<tr><td><code>leave1out(res, cluster=alloc): se</code></td><td>[0.215861391629267, 0.216988573797142, 0.216904871359022]</td><td>[0.215861391629267, 0.216988573797142, 0.216904871359022]</td><td>3.61e-16</td><td>5.3-4 reference output, full precision</td><td>abs_diff = max over rows</td></tr>
<tr><td><code>leave1out(res, cluster=alloc): zval</code></td><td>[-3.54823041503553, -2.2179535501098, -3.86351001365904]</td><td>[-3.54823041503553, -2.2179535501098, -3.86351001365904]</td><td>3.55e-15</td><td>5.3-4 reference output, full precision</td><td>abs_diff = max over rows</td></tr>
<tr><td><code>leave1out(res, cluster=alloc): pval</code></td><td>[0.000387828785443404, 0.0265579996940741, 0.000111769309306028]</td><td>[0.000387828785443404, 0.0265579996940741, 0.000111769309306028]</td><td>4.86e-17</td><td>5.3-4 reference output, full precision</td><td>abs_diff = max over rows</td></tr>
<tr><td><code>leave1out(res, cluster=alloc): ci.lb</code></td><td>[-1.18900650845692, -0.906560367285743, -1.26313987844198]</td><td>[-1.18900650845692, -0.906560367285743, -1.26313987844198]</td><td>3.55e-15</td><td>5.3-4 reference output, full precision</td><td>abs_diff = max over rows</td></tr>
<tr><td><code>leave1out(res, cluster=alloc): ci.ub</code></td><td>[-0.342845401964802, -0.0559807878875228, -0.412888406572031]</td><td>[-0.342845401964802, -0.0559807878875228, -0.412888406572031]</td><td>3.89e-16</td><td>5.3-4 reference output, full precision</td><td>abs_diff = max over rows</td></tr>
<tr><td><code>leave1out(res, cluster=alloc): Q</code></td><td>[127.975010945287, 28.298019840136, 135.602492504637]</td><td>[127.975010945287, 28.298019840136, 135.602492504637]</td><td>4.26e-13</td><td>5.3-4 reference output, full precision</td><td>abs_diff = max over rows</td></tr>
<tr><td><code>leave1out(res, cluster=alloc): Qp</code></td><td>[1.20869603360193e-22, 3.18271854992693e-05, 1.94629367007891e-25]</td><td>[1.20869603360194e-22, 3.18271854992695e-05, 1.94629367007894e-25]</td><td>2.30e-19</td><td>5.3-4 reference output, full precision</td><td>abs_diff = max over rows</td></tr>
<tr><td><code>leave1out(res, cluster=alloc): tau2</code></td><td>[0.381664566203503, 0.211573115258124, 0.31768609446985]</td><td>[0.381664566203503, 0.211573115258124, 0.31768609446985]</td><td>4.44e-16</td><td>5.3-4 reference output, full precision</td><td>abs_diff = max over rows</td></tr>
<tr><td><code>leave1out(res, cluster=alloc): I2</code></td><td>[91.4543257059124, 87.897258594507, 92.7782907315108]</td><td>[91.4543257059124, 87.897258594507, 92.7782907315108]</td><td>1.42e-14</td><td>5.3-4 reference output, full precision</td><td>abs_diff = max over rows</td></tr>
<tr><td><code>leave1out(res, cluster=alloc): H2</code></td><td>[11.7018267439921, 8.26259081720227, 13.8471373302625]</td><td>[11.7018267439921, 8.26259081720227, 13.8471373302625]</td><td>2.49e-14</td><td>5.3-4 reference output, full precision</td><td>abs_diff = max over rows</td></tr>
</tbody></table>
<h2>Source</h2>
<p>R <code>metafor</code> 5.3-4 reference output. Numeric comparison rows: full-precision values from the 5.3-4 reference run for leave1out(res) (case REML/na.omit/l1o), leave1out(res, transf=exp) (REML/na.omit/l1o-exp) and leave1out(res, cluster=alloc) (REML/na.omit/l1o-cluster). The R printed table shown above is the 5.3-4 printed text for leave1out(res), rounded to 4 decimals. That reference run called rma(yi, vi, data) with R&#x27;s default control settings (no control argument), exactly as in the code on this page, so no control argument is needed in the Python code. As a cross-check only, the printed text for the transf=exp and cluster variants was also reproduced with a local R install running <code>metafor</code> 5.0-1 (R 5.0-1, not 5.3-4); no number from that run is used in the comparison.</p>
<h2 id="not-verified">NOT VERIFIED</h2>
<p class="small"><strong>NOT VERIFIED</strong> (the items in this section) means we could not compare that item with R's answer, so treat it as unchecked, not as wrong.</p><ul><li>The printed text for leave1out(res, transf=exp) and leave1out(res, cluster=alloc) was not compared with a <code>metafor</code> 5.3-4 text; only the numeric values were. Their printed text matches a live R 5.0-1 run only.</li><li>influence(), cooks_distance, rstudent, hatvalues and dfbetas for this model were not run in this example (reference values exist; covered by the test suites, not re-measured here).</li></ul>
<h2>Notes</h2>
<p>Comparison values are full-precision vectors, one entry per left-out trial (13) or allocation group (3: alternate, random, systematic); every row carries R provenance and all rows are 5.3-4 full precision. The R and Python values were both computed with default rma() control settings, and the Python numbers were recomputed from the code shown on this page. Largest absolute difference vs R <code>metafor</code> 5.3-4: Python 4.26e-13, in the Q row of the cluster=alloc table (Q from 28.3 to 135.6; Python&#x27;s largest difference in the Q row of the main table is 3.98e-13). These differences are at the level of floating-point rounding. With transf=exp the se is NA in R 5.3-4, and Python&#x27;s printed table has no se column, so the se row for transf=exp in the comparison table is all NA and no numeric comparison was made for it. Row labels follow R: -1 ... -13, or -alternate, -random, -systematic for cluster. Python str() reproduces the R 5.3-4 printed text exactly for the main table.</p>
<h2>Licence and credit</h2>
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results above are the ground truth; no dataset rows are shown, only results.</p>
```

