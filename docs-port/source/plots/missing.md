# Forest plot that keeps trials with missing data

```{raw} html
<p class="crumb"><a href="../plots.html">Plots</a> / Forest plot that keeps trials with missing data</p>
<p class="badge-line">Checked against R metafor 5.3-4 by eye, not by numbers: the Python and R figures were put side by side and no values were extracted. <a href="../r-check/plots/missing.html">Details</a></p>
<h2 id="what-it-shows">What it shows</h2><p>Risk ratios from the 13 BCG trials after the estimate and sampling variance of two trials were set to missing. With the R default (<code>na.omit</code>) a forest plot drops such trials; with <code>options(na.action=&quot;na.pass&quot;)</code> set before the model is fitted and before <code>forest()</code> is called, the two trials keep their rows, which are left empty (label only, no point or interval). The pooled estimate (diamond) uses the 11 trials with data.</p>
<p class="small">Function: <code>forest</code>. Data: <code>dat.bcg</code>, 13 trials, two of them set to missing, log risk ratio, random-effects model fitted by REML on the other 11.</p>
<h2 id="code">Code</h2>
<pre><code># No Python script is available for this figure yet.</code></pre>
<h2 id="figure">Figure</h2>
<div class="plotmissing" role="note"><strong>Not yet available in Python.</strong> The Python forest function now keeps a row for each study with a missing estimate when the option is set with metafor.set_na_action(&quot;na.pass&quot;) (the counterpart of R&#x27;s options(na.action = &quot;na.pass&quot;)); the Python figure for this page has not been drawn yet.</div>
<h2 id="how-to-read-this">How to read this</h2><p>What to look for: that the empty rows are still listed, so that a reader sees which trials contributed nothing instead of finding them silently missing.</p>
<h2 id="related-reference-pages">Related reference pages</h2><ul><li><a href="../reference/forest.html"><code>forest</code></a></li><li><a href="../reference/rma.html"><code>rma</code></a></li></ul>
```
