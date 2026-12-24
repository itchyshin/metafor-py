# Figures checked against R: Forest plot

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Forest plot</p>
<p>This page is for readers who want to see the Python figure beside the R figure for the forest plot. The lesson shows the Python figure only. <a href="../../plots/forest.html">Back to the lesson: Forest plot</a>.</p>
<h2 id="what-it-shows">What it shows</h2><p>One row per trial with its risk ratio and 95% confidence interval, and the random-effects pooled estimate as a diamond at the bottom. Trial counts sit in columns beside the intervals.</p><p>Look at whether the intervals cross the line at 1 (no effect) and how widely the trial estimates spread around the diamond.</p>
<p class="small">Function: <code>forest</code> in Python; <code>forest.rma</code> in R. Data: <code>dat.bcg</code>, 13 trials, log risk ratio, random-effects model fitted by REML.</p>
<p class="small">R's own page for this plot, with its code and discussion: <a href="https://www.metafor-project.org/doku.php/plots:forest_plot">metafor project, forest plot</a>.</p>
<h2 id="figure">Figure</h2>
<div class="plotrow"><figure class="plotfig"><a href="../../_static/plots/forest-py.png"><img src="../../_static/plots/forest-py.png" alt="Forest plot of 13 BCG trials: risk ratios with 95% confidence intervals, count columns, and a pooled diamond below 1 (Python version)" loading="lazy"></a><figcaption>Python: Forest plot of 13 BCG trials. Click for the full-size image.</figcaption></figure><figure class="plotfig"><a href="../../_static/plots/forest-r.png"><img src="../../_static/plots/forest-r.png" alt="Forest plot of 13 BCG trials: risk ratios with 95% confidence intervals, count columns, and a pooled diamond below 1 (R version)" loading="lazy"></a><figcaption>R (reference, metafor 5.3-4): Forest plot of 13 BCG trials. Click for the full-size image.</figcaption></figure></div>
<h2 id="code">Code</h2>
<p>Each script is complete. Run it from the folder that holds <code>img/</code> and <code>scripts/</code>, with the package environment active; it writes the image shown above.</p>
<div class="tabs" role="group" aria-label="Script for forest"><input type="radio" class="t-py" name="tabs-forest" id="tabs-forest-py" checked><label for="tabs-forest-py">Python</label><input type="radio" class="t-r" name="tabs-forest" id="tabs-forest-r"><label for="tabs-forest-r">R</label><div class="tabpanel p-py"><pre><code># forest: Forest plot of 13 BCG trials
# Canvas: 9 x 7 in at 200 dpi = 1800 x 1400 px. Output: img/py/forest-py.png
# Run from the folder that holds img/ and scripts/, with the metafor package for Python importable: python scripts/py/forest-py.py
import os, numpy as np
import matplotlib; matplotlib.use(&quot;Agg&quot;)
import matplotlib.pyplot as plt
import metafor as m
from metafor.plot_render import render
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), &quot;..&quot;, &quot;..&quot;))
d   = m.load_dataset(&quot;dat.bcg&quot;)
dat = m.escalc(measure=&quot;RR&quot;, ai=d[&quot;tpos&quot;], bi=d[&quot;tneg&quot;], ci=d[&quot;cpos&quot;], di=d[&quot;cneg&quot;], data=d)
slab = [f&quot;{a}, {int(y)}&quot; for a, y in zip(d[&quot;author&quot;], d[&quot;year&quot;])]
res = m.rma(dat[&quot;yi&quot;], dat[&quot;vi&quot;], method=&quot;REML&quot;, slab=slab)
def save(r, pid, size):
    fig, ax = render(r[&quot;trace&quot;], figsize=size); fig.set_size_inches(*size)
    os.makedirs(os.path.join(ROOT, &quot;img&quot;, &quot;py&quot;), exist_ok=True)
    fig.savefig(os.path.join(ROOT, &quot;img&quot;, &quot;py&quot;, f&quot;{pid}-py.png&quot;), dpi=200); plt.close(fig)
r = m.forest(res, atransf=np.exp, at=np.log([0.05,0.25,1,4]), xlim=(-16,6),
             ilab=np.column_stack([d.tpos,d.tneg,d.cpos,d.cneg]), ilab_lab=[&quot;TB+&quot;,&quot;TB-&quot;,&quot;TB+&quot;,&quot;TB-&quot;],
             ilab_xpos=[-9.5,-8,-6,-4.5], cex=0.75, header=[&quot;Author(s) and Year&quot;, &quot;Risk Ratio [95% CI]&quot;], mlab=&quot;RE Model&quot;, xlab=&quot;Risk Ratio&quot;, draw=False)
save(r, &quot;forest&quot;, (9,7))
</code></pre></div><div class="tabpanel p-r"><pre><code># forest plot, R metafor 5.3-4. Canvas: 9 x 7 in at 200 dpi = 1800 x 1400 px.
# Run from the folder that holds img/ and scripts/ (paths below are relative to it).
Sys.setenv(OPENBLAS_NUM_THREADS=&quot;1&quot;)
.libPaths(c(&quot;path/to/your/R-library&quot;, .libPaths()))   # the folder that holds metafor 5.3-4
library(metafor)
stopifnot(as.character(packageVersion(&quot;metafor&quot;)) == &quot;5.3.4&quot;)
dat &lt;- escalc(measure=&quot;RR&quot;, ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg,
              slab=paste0(author, &quot;, &quot;, year))
res &lt;- rma(yi, vi, data=dat, method=&quot;REML&quot;)
dir.create(&quot;img/r&quot;, showWarnings=FALSE, recursive=TRUE)
png2 &lt;- function(id, h) png(sprintf(&quot;img/r/%s-r.png&quot;, id), width=9, height=h, units=&quot;in&quot;, res=200)
png2(&quot;forest&quot;, 7)
forest(res, atransf=exp, at=log(c(0.05,0.25,1,4)), xlim=c(-16,6), xlab=&quot;Risk Ratio&quot;,
       ilab=cbind(tpos,tneg,cpos,cneg), ilab.lab=c(&quot;TB+&quot;,&quot;TB-&quot;,&quot;TB+&quot;,&quot;TB-&quot;),
       ilab.xpos=c(-9.5,-8,-6,-4.5), cex=0.75, header=c(&quot;Author(s) and Year&quot;, &quot;Risk Ratio [95% CI]&quot;), mlab=&quot;RE Model&quot;)
dev.off()
</code></pre></div></div>
<h2 id="parity-note">Parity note</h2>
<dl class="ev"><dt>Python</dt><dd>Python 3.13.2, matplotlib 3.11.1, numpy 2.3.3, pandas 2.3.3; metafor-py preview build (local commit c3d8df9), figures made 2026-12-01</dd><dt>R (reference)</dt><dd>R metafor 5.3-4, figures made 2026-11-29</dd></dl>
<p>Known differences between the two figures:</p><ul><li>Both scripts set the x label to Risk Ratio and the last header to Risk Ratio [95% CI], and the figures show these. Without those arguments the default in Python is Observed Outcome (x label) and Estimate [95% CI] (header).</li><li>R draws the column headers in bold, Python in a plain weight, and Python uses smaller type for the row text.</li></ul>
<p class="small">R is the reference. The Python figure is drawn from a recorded list of R graphics calls, so fonts and marker sizes differ a little from R. Axis limits and ticks are set in every script, so shape differences are not caused by automatic choices. Looking alike is not a test; the recorded comparisons are on the <a href="../../verification.html">Verification</a> page.</p>
<h2 id="related-reference-pages">Related reference pages</h2><ul><li><a href="../../reference/forest.html"><code>forest</code></a></li><li><a href="../../reference/addpoly.html"><code>addpoly</code></a></li></ul>
```
