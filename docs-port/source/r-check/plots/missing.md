# Figures checked against R: Forest plot that keeps trials with missing data

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Forest plot that keeps trials with missing data</p>
<p>This page is for readers who want to see the Python figure beside the R figure for the forest plot that keeps trials with missing data. The lesson shows the Python figure only. <a href="../../plots/missing.html">Back to the lesson: Forest plot that keeps trials with missing data</a>.</p>
<h2 id="what-it-shows">What it shows</h2><p>Risk ratios from the 13 BCG trials after the estimate and sampling variance of two trials were set to missing. With the R default (<code>na.omit</code>) a forest plot drops such trials; with <code>options(na.action=&quot;na.pass&quot;)</code> set before the model is fitted and before <code>forest()</code> is called, the two trials keep their rows, which are left empty (label only, no point or interval). The pooled estimate (diamond) uses the 11 trials with data.</p><p>What to look for: that the empty rows are still listed, so that a reader sees which trials contributed nothing instead of finding them silently missing.</p>
<p class="small">Function: <code>forest</code> in Python; <code>forest.rma</code> in R. Data: <code>dat.bcg</code>, 13 trials, two of them set to missing, log risk ratio, random-effects model fitted by REML on the other 11.</p>
<h2 id="figure">Figure</h2>
<div class="plotrow"><figure class="plotfig missing"><div class="plotmissing" role="note"><strong>Not yet available in Python.</strong> The Python forest function now keeps a row for each study with a missing estimate when the option is set with metafor.set_na_action(&quot;na.pass&quot;) (the counterpart of R&#x27;s options(na.action = &quot;na.pass&quot;)); the Python figure for this page has not been drawn yet.</div><figcaption>Python: no figure for forest plot that keeps trials with missing data.</figcaption></figure><figure class="plotfig"><a href="../../_static/plots/missing-r.png"><img src="../../_static/plots/missing-r.png" alt="A forest plot of 13 rows with study labels on the left and risk ratios with intervals on the right. Two rows, between the second and fourth, and between the seventh and ninth, show a label but no square, interval or numbers. A black diamond at the bottom shows the pooled risk ratio of about 0.46. (R version)" loading="lazy"></a><figcaption>R (reference, metafor 5.3-4): Forest plot that keeps trials with missing data. Click for the full-size image.</figcaption></figure></div>
<h2 id="code">Code</h2>
<p>Only the R script exists for this page. Run it from the folder that holds <code>img/</code> and <code>scripts/</code>, with the package environment active; it writes the image shown above.</p>
<div class="tabs" role="group" aria-label="Script for missing"><input type="radio" class="t-py" name="tabs-missing" id="tabs-missing-py"><label for="tabs-missing-py">Python</label><input type="radio" class="t-r" name="tabs-missing" id="tabs-missing-r" checked><label for="tabs-missing-r">R</label><div class="tabpanel p-py"><pre><code># No script is available for Python.</code></pre></div><div class="tabpanel p-r"><pre><code># missing: Forest plot that keeps studies with missing data as empty rows. R metafor 5.3-4.
# Canvas: 9 x 7 in at 200 dpi = 1800 x 1400 px. Output: img/r/missing-r.png
# Run from the folder that holds img/ and scripts/ (paths below are relative to it).
Sys.setenv(OPENBLAS_NUM_THREADS=&quot;1&quot;)
.libPaths(c(&quot;path/to/your/R-library&quot;, .libPaths()))   # the folder that holds metafor 5.3-4
library(metafor)
stopifnot(as.character(packageVersion(&quot;metafor&quot;)) == &quot;5.3.4&quot;)
dat &lt;- escalc(measure=&quot;RR&quot;, ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg,
              slab=paste0(author, &quot;, &quot;, year))
dat$yi[c(3,8)] &lt;- NA     # trials 3 and 8 lose their estimates (the sampling variances stay)
dat$vi[c(3,8)] &lt;- NA
options(na.action=&quot;na.pass&quot;)      # keep the rows with missing data (the default, na.omit, drops them)
res &lt;- rma(yi, vi, data=dat, method=&quot;REML&quot;)
dir.create(&quot;img/r&quot;, showWarnings=FALSE, recursive=TRUE)
png(&quot;img/r/missing-r.png&quot;, width=9, height=7, units=&quot;in&quot;, res=200)
forest(res, atransf=exp, at=log(c(0.1,0.25,0.5,1,2)), xlim=c(-6,4), cex=0.8, xlab=&quot;Risk Ratio&quot;,
       header=c(&quot;Author(s) and Year&quot;, &quot;Risk Ratio [95% CI]&quot;), mlab=&quot;RE Model&quot;)
dev.off()
</code></pre></div></div>
<h2 id="parity-note">Parity note</h2>
<dl class="ev"><dt>Python</dt><dd>Python 3.13.2, matplotlib 3.11.1, numpy 2.3.3, pandas 2.3.3; metafor-py preview build (local commit c3d8df9)</dd><dt>R (reference)</dt><dd>R metafor 5.3-4, figures made 2026-11-30</dd></dl>
<p>Notes on the figure:</p><ul><li>This figure exists in R only so far. In Python, <code>na_action</code> is no longer a working argument of <code>rma()</code> (it is disregarded with a warning); the option is set with <code>metafor.set_na_action(&quot;na.pass&quot;)</code>, the counterpart of R&#x27;s <code>options(na.action = &quot;na.pass&quot;)</code>.</li><li>With that option set, the Python forest function keeps a row for each study with a missing estimate (checked on a six-study example with one missing estimate: rows 1 to 6, against 1 to 5 under <code>&quot;na.omit&quot;</code>). The Python figure for this page has not been drawn yet, so the two figures are not compared here.</li></ul>
<p class="small">R is the reference. Only the R figure exists for this page; the reason is given in place of the Python figure above.</p>
<h2 id="related-reference-pages">Related reference pages</h2><ul><li><a href="../../reference/forest.html"><code>forest</code></a></li><li><a href="../../reference/rma.html"><code>rma</code></a></li></ul>
```
