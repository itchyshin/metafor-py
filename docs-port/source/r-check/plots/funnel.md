# Figures checked against R: Funnel plot

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Funnel plot</p>
<p>This page is for readers who want to see the Python figure beside the R figure for the funnel plot. The lesson shows the Python figure only. <a href="../../plots/funnel.html">Back to the lesson: Funnel plot</a>.</p>
<h2 id="what-it-shows">What it shows</h2><p>Each trial&#x27;s log risk ratio against its standard error, with shaded bands for the p-value regions around the null effect. The standard error axis runs downward so precise trials sit at the top.</p><p>Look for lopsidedness (small studies missing on one side) and for points outside the funnel.</p>
<p class="small">Function: <code>funnel</code> in Python; <code>funnel.rma</code> in R. Data: <code>dat.bcg</code>, 13 trials, log risk ratio, random-effects model fitted by REML.</p>
<p class="small">Related page on the same subject: <a href="../../plots/funnel-plot-with-limit-estimate.html">funnel plot with limit estimate</a>, the funnel plot with the limit estimate (adjusted for small-study effects); also <a href="../../plots/contour-enhanced-funnel-plot-2.html">the contour-enhanced funnel plot</a>.</p>
<p class="small">R's own page for this plot, with its code and discussion: <a href="https://www.metafor-project.org/doku.php/plots:funnel_plot_variations">metafor project, funnel plot</a>.</p>
<h2 id="figure">Figure</h2>
<div class="plotrow"><figure class="plotfig"><a href="../../_static/plots/funnel-py.png"><img src="../../_static/plots/funnel-py.png" alt="Funnel plot of 13 BCG trials: log risk ratio against standard error with shaded significance regions (Python version)" loading="lazy"></a><figcaption>Python: Funnel plot of 13 BCG trials. Click for the full-size image.</figcaption></figure><figure class="plotfig"><a href="../../_static/plots/funnel-r.png"><img src="../../_static/plots/funnel-r.png" alt="Funnel plot of 13 BCG trials: log risk ratio against standard error with shaded significance regions (R version)" loading="lazy"></a><figcaption>R (reference, metafor 5.3-4): Funnel plot of 13 BCG trials. Click for the full-size image.</figcaption></figure></div>
<h2 id="code">Code</h2>
<p>Each script is complete. Run it from the folder that holds <code>img/</code> and <code>scripts/</code>, with the package environment active; it writes the image shown above.</p>
<div class="tabs" role="group" aria-label="Script for funnel"><input type="radio" class="t-py" name="tabs-funnel" id="tabs-funnel-py" checked><label for="tabs-funnel-py">Python</label><input type="radio" class="t-r" name="tabs-funnel" id="tabs-funnel-r"><label for="tabs-funnel-r">R</label><div class="tabpanel p-py"><pre><code># funnel: Funnel plot with significance contours
# Canvas: 9 x 7.5 in at 200 dpi = 1800 x 1500 px. Output: img/py/funnel-py.png
# Run from the folder that holds img/ and scripts/, with the metafor package for Python importable: python scripts/py/funnel-py.py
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
r = m.funnel(res, level=[90,95,99], shade=[&quot;white&quot;,&quot;gray55&quot;,&quot;gray75&quot;], refline=0, legend=True, yaxis=&quot;sei&quot;, xlab=&quot;Log Risk Ratio&quot;, draw=False)
# Workaround: the recorded legend call stores its plain-text labels under &quot;legend.plain&quot; but the
# renderer reads &quot;legend_plain&quot;, so without this line the legend shows raw expression text.
for c in r[&quot;trace&quot;]:
    if c.get(&quot;fn&quot;) == &quot;legend&quot; and &quot;legend.plain&quot; in c[&quot;args&quot;]:
        c[&quot;args&quot;][&quot;legend_plain&quot;] = c[&quot;args&quot;][&quot;legend.plain&quot;]
save(r, &quot;funnel&quot;, (9,7.5))
</code></pre></div><div class="tabpanel p-r"><pre><code># funnel plot, R metafor 5.3-4. Canvas: 9 x 7.5 in at 200 dpi = 1800 x 1500 px.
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
png2(&quot;funnel&quot;, 7.5)
funnel(res, yaxis=&quot;sei&quot;, level=c(90,95,99), shade=c(&quot;white&quot;,&quot;gray55&quot;,&quot;gray75&quot;), refline=0, legend=TRUE,
       xlab=&quot;Log Risk Ratio&quot;)
dev.off()
</code></pre></div></div>
<h2 id="parity-note">Parity note</h2>
<dl class="ev"><dt>Python</dt><dd>Python 3.13.2, matplotlib 3.11.1, numpy 2.3.3, pandas 2.3.3; metafor-py preview build (local commit c3d8df9), figures made 2026-12-01</dd><dt>R (reference)</dt><dd>R metafor 5.3-4, figures made 2026-11-29</dd></dl>
<p>Known differences between the two figures:</p><ul><li>Python: with the legend turned on, the drawing code stores the legend labels under a different key than it reads. The Python script copies the key before drawing (three lines); the drawing code itself still needs the fix.</li><li>The standard error axis has the same ticks in R and Python (0, 0.182, 0.365, 0.547, 0.73); none of them is a round number, in R as well.</li><li>The x axis label is Log Risk Ratio in both; each script sets it. Without that argument Python would print Observed Outcome.</li><li>Python: the legend writes the p-value ranges with &lt;= (R draws the single symbol ≤), and the Studies entry shows a pale open circle where R shows a black dot like the points in the plot.</li></ul>
<p class="small">R is the reference. The Python figure is drawn from a recorded list of R graphics calls, so fonts and marker sizes differ a little from R. Axis limits and ticks are set in every script, so shape differences are not caused by automatic choices. Looking alike is not a test; the recorded comparisons are on the <a href="../../verification.html">Verification</a> page.</p>
<h2 id="related-reference-pages">Related reference pages</h2><ul><li><a href="../../reference/funnel.html"><code>funnel</code></a></li></ul>
```
