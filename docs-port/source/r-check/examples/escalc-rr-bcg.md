# Numbers checked against R: Log risk ratios from 2x2 counts (escalc, measure RR)

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Log risk ratios from 2x2 counts (escalc, measure RR)</p>
<p>This page is for readers who want to see how closely the numbers of the worked example <a href="../../examples/escalc-rr-bcg.html">Log risk ratios from 2x2 counts (escalc, measure RR)</a> match R <code>metafor</code> 5.3-4. The lesson shows only the Python code and output. <a href="../../examples/escalc-rr-bcg.html">Back to the lesson</a>.</p>
<p><span class="badge partial">example: partly compared</span> <span class="small">26 compared quantities; largest absolute difference, Python vs R: 4.66e-15.</span></p>
<div class="notice"><p><strong>Why partly compared.</strong></p><ul><li>the page lists 2 item(s) under NOT VERIFIED (end of the page).</li></ul></div>
<p class="note"><strong>R versions.</strong> This page names R <code>metafor</code> 5.3-4 as the reference. R <code>metafor</code> 5.3-4 was not run for this page, and no R call was made here: the R installed on the author&#x27;s machine is <code>metafor</code> 5.0-1. Every R number below is stored 5.3-4 reference output. This status applies to this worked example only; it is not the status of the function's whole group on the Verification page.</p>
<p>Each trial reports vaccinated and control counts with and without tuberculosis. escalc turns the four counts into a log risk ratio (yi) and its sampling variance (vi). The example loads the data the way a user would and shows only the resulting yi and vi.</p>
<p><strong>R function call:</strong> <code>escalc(measure=&quot;RR&quot;, ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg)</code></p>
<h2>Data access</h2>
<p>dat.bcg comes from the R package metadat (version 1.6.0) in your own installation; no data are bundled here, and no rows are printed on this page. In R, export it once with write.csv(metadat::dat.bcg, &#x27;export/dat.bcg.csv&#x27;, row.names = FALSE). Python: load_metadat(&#x27;dat.bcg&#x27;, dir=&#x27;export&#x27;).</p>
<h2>Code</h2>
<div class="tabs" role="group" aria-label="Code in Python and R"><input type="radio" class="t-py" name="tabs-ex-escalc-rr-bcg" id="tabs-ex-escalc-rr-bcg-py" checked><label for="tabs-ex-escalc-rr-bcg-py">Python</label><input type="radio" class="t-r" name="tabs-ex-escalc-rr-bcg" id="tabs-ex-escalc-rr-bcg-r"><label for="tabs-ex-escalc-rr-bcg-r">R</label><div class="tabpanel p-py"><pre><code>from metafor import load_metadat, escalc

bcg = load_metadat(&quot;dat.bcg&quot;, dir=&quot;export&quot;)
dat = escalc(measure=&quot;RR&quot;, ai=bcg[&quot;tpos&quot;], bi=bcg[&quot;tneg&quot;], ci=bcg[&quot;cpos&quot;], di=bcg[&quot;cneg&quot;])

print(&quot;     yi      vi&quot;)
for i, (y, v) in enumerate(zip(dat[&quot;yi&quot;], dat[&quot;vi&quot;]), start=1):
    print(f&quot;{i:&gt;2} {y:8.4f} {v:7.4f}&quot;)
</code></pre></div><div class="tabpanel p-r"><pre><code>library(metafor)
library(metadat)
dat &lt;- escalc(measure=&quot;RR&quot;, ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg)
print(dat[, c(&quot;yi&quot;, &quot;vi&quot;)], digits=4)</code></pre></div></div>
<h2>Output: Python</h2>
<pre class="out">     yi      vi
 1  -0.8893  0.3256
 2  -1.5854  0.1946
 3  -1.3481  0.4154
 4  -1.4416  0.0200
 5  -0.2175  0.0512
 6  -0.7861  0.0069
 7  -1.6209  0.2230
 8   0.0120  0.0040
 9  -0.4694  0.0564
10  -1.3713  0.0730
11  -0.3394  0.0124
12   0.4459  0.5325
13  -0.0173  0.0714
</pre><h2>Reading this</h2>
<p>yi is the log risk ratio of each trial and vi its sampling variance (the uncertainty of that one trial). A negative yi means fewer tuberculosis cases among the vaccinated than among the controls. 11 of the 13 trials are negative; trial 7 has the most negative value (-1.6209), and only trials 8 (0.0120) and 12 (0.4459) are positive. "26 compared quantities" means 26 numbers were checked against R; the largest absolute difference is about 4.66e-15 (far below anything that could change a conclusion). The differences are computed from full-precision values, so they cannot be reproduced from the 15 digits printed in the table.</p>
<h2>R <code>metafor</code> 5.3-4 reference output</h2>
<p>The provenance column says where each R value comes from. Differences are absolute, computed as |value - R|.</p>
<table class="ref"><thead><tr><th>Quantity</th><th>Python</th><th>R</th><th>abs diff (Python vs R)</th><th>R provenance</th></tr></thead><tbody>
<tr><td><code>yi[1]</code></td><td>-0.889311333920205</td><td>-0.889311333920205</td><td>4.44e-16</td><td>5.3-4 reference output, full precision</td></tr>
<tr><td><code>vi[1]</code></td><td>0.325584765003961</td><td>0.325584765003961</td><td>3.33e-16</td><td>5.3-4 reference output, full precision</td></tr>
<tr><td><code>yi[2]</code></td><td>-1.58538865720143</td><td>-1.58538865720143</td><td>6.66e-16</td><td>5.3-4 reference output, full precision</td></tr>
<tr><td><code>vi[2]</code></td><td>0.194581121398144</td><td>0.194581121398144</td><td>1.67e-16</td><td>5.3-4 reference output, full precision</td></tr>
<tr><td><code>yi[3]</code></td><td>-1.34807314829969</td><td>-1.34807314829969</td><td>3.33e-15</td><td>5.3-4 reference output, full precision</td></tr>
<tr><td><code>vi[3]</code></td><td>0.415367965367965</td><td>0.415367965367965</td><td>3.89e-16</td><td>5.3-4 reference output, full precision</td></tr>
<tr><td><code>yi[4]</code></td><td>-1.44155119002131</td><td>-1.44155119002131</td><td>4.66e-15</td><td>5.3-4 reference output, full precision</td></tr>
<tr><td><code>vi[4]</code></td><td>0.0200100319022476</td><td>0.0200100319022476</td><td>2.78e-17</td><td>5.3-4 reference output, full precision</td></tr>
<tr><td><code>yi[5]</code></td><td>-0.217547322211296</td><td>-0.217547322211296</td><td>4.16e-16</td><td>5.3-4 reference output, full precision</td></tr>
<tr><td><code>vi[5]</code></td><td>0.0512101721696309</td><td>0.0512101721696309</td><td>3.47e-17</td><td>5.3-4 reference output, full precision</td></tr>
<tr><td><code>yi[6]</code></td><td>-0.786115585818864</td><td>-0.786115585818864</td><td>0.00e+00</td><td>5.3-4 reference output, full precision</td></tr>
<tr><td><code>vi[6]</code></td><td>0.00690561845590876</td><td>0.00690561845590876</td><td>2.60e-18</td><td>5.3-4 reference output, full precision</td></tr>
<tr><td><code>yi[7]</code></td><td>-1.62089822359839</td><td>-1.62089822359839</td><td>1.78e-15</td><td>5.3-4 reference output, full precision</td></tr>
<tr><td><code>vi[7]</code></td><td>0.223017247572315</td><td>0.223017247572315</td><td>1.67e-16</td><td>5.3-4 reference output, full precision</td></tr>
<tr><td><code>yi[8]</code></td><td>0.0119523335238405</td><td>0.0119523335238405</td><td>8.67e-18</td><td>5.3-4 reference output, full precision</td></tr>
<tr><td><code>vi[8]</code></td><td>0.00396157929781773</td><td>0.00396157929781773</td><td>8.67e-19</td><td>5.3-4 reference output, full precision</td></tr>
<tr><td><code>yi[9]</code></td><td>-0.469417648738149</td><td>-0.469417648738149</td><td>3.89e-16</td><td>5.3-4 reference output, full precision</td></tr>
<tr><td><code>vi[9]</code></td><td>0.056434210463249</td><td>0.056434210463249</td><td>3.47e-17</td><td>5.3-4 reference output, full precision</td></tr>
<tr><td><code>yi[10]</code></td><td>-1.37134480347278</td><td>-1.37134480347278</td><td>4.44e-15</td><td>5.3-4 reference output, full precision</td></tr>
<tr><td><code>vi[10]</code></td><td>0.0730247936130289</td><td>0.0730247936130289</td><td>1.39e-17</td><td>5.3-4 reference output, full precision</td></tr>
<tr><td><code>yi[11]</code></td><td>-0.339358828338391</td><td>-0.339358828338391</td><td>3.89e-16</td><td>5.3-4 reference output, full precision</td></tr>
<tr><td><code>vi[11]</code></td><td>0.0124122139715597</td><td>0.0124122139715597</td><td>1.91e-17</td><td>5.3-4 reference output, full precision</td></tr>
<tr><td><code>yi[12]</code></td><td>0.445913400571379</td><td>0.445913400571379</td><td>2.78e-16</td><td>5.3-4 reference output, full precision</td></tr>
<tr><td><code>vi[12]</code></td><td>0.532505845200153</td><td>0.532505845200153</td><td>2.22e-16</td><td>5.3-4 reference output, full precision</td></tr>
<tr><td><code>yi[13]</code></td><td>-0.0173139482168798</td><td>-0.0173139482168798</td><td>1.39e-17</td><td>5.3-4 reference output, full precision</td></tr>
<tr><td><code>vi[13]</code></td><td>0.0714046596839863</td><td>0.0714046596839863</td><td>0.00e+00</td><td>5.3-4 reference output, full precision</td></tr>
</tbody></table>
<h2>Source</h2>
<p>R <code>metafor</code> 5.3-4 reference output. The printed yi/vi table (4 digits) is the yi/vi columns of the printed escalc result; the full-precision yi and vi values come from the same 5.3-4 run. No R call was made for this page: the locally installed <code>metafor</code> is 5.0-1, not 5.3-4.</p>
<p class="note">Data identity: the page code loads dat.bcg from your own metadat export. That this copy is the one behind the stored 5.3-4 reference output rests on the agreement of all 26 yi and vi values; the two copies were not compared row by row. No R call was made for this page.</p>
<h2 id="not-verified">NOT VERIFIED</h2>
<p class="small"><strong>NOT VERIFIED</strong> (the items in this section) means we could not compare that item with R's answer, so treat it as unchecked, not as wrong.</p><ul><li>A fresh run of R <code>metafor</code> 5.3-4 for this page: no R call was made here (the installed R has <code>metafor</code> 5.0-1), so the R column is the stored 5.3-4 reference output, not a re-run.</li><li>That the CSV export used here (from your own metadat) is identical to the data behind the 5.3-4 reference output, beyond the agreement of all 26 yi and vi values; the two copies were not compared row by row.</li></ul>
<h2>Notes</h2>
<p>All 26 rows compare against R <code>metafor</code> 5.3-4 reference output at full precision. Maximum absolute difference over the 26 values: Python 4.66e-15 (the differences in the table are computed from the full-precision values, so they cannot be reproduced from the 15 digits printed in the table). The printed 4-digit tables match the R text. escalc has no iterative fit, so there is no control argument (threshold, maxiter) to set. The Python block was run exactly as shown and its output is pasted unchanged. The R block is the equivalent call; the R reference printed the full data frame, and only the yi and vi columns are shown here.</p>
<h2>Licence and credit</h2>
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results above are the ground truth; no dataset rows are shown, only results.</p>
```

