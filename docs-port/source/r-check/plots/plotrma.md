# Figures checked against R: Default four-panel plot

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Default four-panel plot</p>
<p>This page is for readers who want to see the Python figure beside the R figure for the default four-panel plot. The lesson shows the Python figure only. <a href="../../plots/plotrma.html">Back to the lesson: Default four-panel plot</a>.</p>
<h2 id="what-it-shows">What it shows</h2><p>Forest plot, funnel plot, radial plot and a standardised-residual plot of the same random-effects fit, in a 2 by 2 layout.</p><p>Look at whether the four views tell the same story: a pooled effect below zero on the log scale, some spread, and no strong asymmetry or outliers.</p>
<p class="small">Function: <code>plot_rma</code> in Python; <code>plot.rma.uni</code> in R. Data: <code>dat.bcg</code>, 13 trials, log risk ratio, random-effects model fitted by REML.</p>
<h2 id="figure">Figure</h2>
<div class="plotrow"><figure class="plotfig"><a href="../../_static/plots/plotrma-py.png"><img src="../../_static/plots/plotrma-py.png" alt="Four-panel default plot of the random-effects fit: forest, funnel, radial and standardised residuals (Python version)" loading="lazy"></a><figcaption>Python: Four-panel default plot of the random-effects fit. Click for the full-size image.</figcaption></figure><figure class="plotfig"><a href="../../_static/plots/plotrma-r.png"><img src="../../_static/plots/mid/plotrma-r.png" alt="Four-panel default plot of the random-effects fit: forest, funnel, radial and standardised residuals (R version)" loading="lazy"></a><figcaption>R (reference, metafor 5.3-4): Four-panel default plot of the random-effects fit. Click for the full-size image.</figcaption></figure></div>
<h2 id="code">Code</h2>
<p>Each script is complete. Run it from the folder that holds <code>img/</code> and <code>scripts/</code>, with the package environment active; it writes the image shown above.</p>
<div class="tabs" role="group" aria-label="Script for plotrma"><input type="radio" class="t-py" name="tabs-plotrma" id="tabs-plotrma-py" checked><label for="tabs-plotrma-py">Python</label><input type="radio" class="t-r" name="tabs-plotrma" id="tabs-plotrma-r"><label for="tabs-plotrma-r">R</label><div class="tabpanel p-py"><pre><code># plotrma: Default four-panel plot of a fitted model
# Canvas: 9 x 9 in at 200 dpi = 1800 x 1800 px. Output: img/py/plotrma-py.png
# Run from the folder that holds img/ and scripts/, with the metafor package for Python importable: python scripts/py/plotrma-py.py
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
r = m.plot_rma(res, draw=False); save(r, &quot;plotrma&quot;, (9,9))
</code></pre></div><div class="tabpanel p-r"><pre><code># plotrma plot, R metafor 5.3-4. Canvas: 9 x 9 in at 200 dpi = 1800 x 1800 px.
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
png2(&quot;plotrma&quot;, 9)
plot(res)
dev.off()
</code></pre></div></div>
<h2 id="parity-note">Parity note</h2>
<dl class="ev"><dt>Python</dt><dd>Python 3.13.2, matplotlib 3.11.1, numpy 2.3.3, pandas 2.3.3; metafor-py preview build (local commit c3d8df9), figures made 2026-12-01</dd><dt>R (reference)</dt><dd>R metafor 5.3-4, figures made 2026-11-29</dd></dl>
<p>Known differences between the two figures:</p><ul><li>In both the fourth panel is the standardised residuals by study, not a normal quantile plot. The R default is the residual plot; a quantile panel needs qqplot=True in Python.</li><li>The forest panel is on the log scale (no back-transformation), so it differs from the stand-alone forest page on purpose.</li><li>Python&#x27;s forest panel uses a smaller font. The forest header reads Study in both.</li><li>Labels differ. R: forest header Log[RR] [95% CI], forest x label Log Risk Ratio. Python: header Estimate [95% CI], x label Observed Outcome. The residual panel x label is Study in both.</li><li>The residual axis of the R panel shows labels 1 to 10 and 12 and leaves out 11, as base R thins axis labels that would overlap; Python labels all 13 studies.</li><li>Python: in the forest panel the interval line of the second-to-last row runs through its annotation text. The function takes no option to move it.</li></ul>
<p class="small">R is the reference. The Python figure is drawn from a recorded list of R graphics calls, so fonts and marker sizes differ a little from R. Axis limits and ticks are set in every script, so shape differences are not caused by automatic choices. Looking alike is not a test; the recorded comparisons are on the <a href="../../verification.html">Verification</a> page.</p>
<h2 id="related-reference-pages">Related reference pages</h2><ul><li><a href="../../reference/plot_rma.html"><code>plot_rma</code></a></li></ul>
```
