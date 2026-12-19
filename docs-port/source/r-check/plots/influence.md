# Figures checked against R: Influence diagnostics

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Influence diagnostics</p>
<p>This page is for readers who want to see the Python figure beside the R figure for the influence diagnostics. The lesson shows the Python figure only. <a href="../../plots/influence.html">Back to the lesson: Influence diagnostics</a>.</p>
<h2 id="what-it-shows">What it shows</h2><p>Eight panels with one value per trial: studentised residual, DFFITS, Cook&#x27;s distance, covariance ratio, tau squared without the trial, Q without the trial, hat value and weight.</p><p>Look for trials that stand out in several panels at once, and for points beyond the dotted cut-offs.</p>
<p class="small">Function: <code>plot_infl</code> in Python; <code>plot.infl.rma.uni</code> in R. Data: <code>dat.bcg</code>, 13 trials, log risk ratio, random-effects model fitted by REML.</p>
<p class="small">R's own page for this plot, with its code and discussion: <a href="https://www.metafor-project.org/doku.php/plots:plot_of_influence_diagnostics">metafor project, influence diagnostics</a>.</p>
<h2 id="figure">Figure</h2>
<div class="plotrow"><figure class="plotfig"><a href="../../_static/plots/influence-py.png"><img src="../../_static/plots/mid/influence-py.png" alt="Eight-panel influence diagnostics for the 13 BCG trials: rstudent, dffits, cook.d, cov.r, tau2.del, QE.del, hat and weight (Python version)" loading="lazy"></a><figcaption>Python: Eight-panel influence diagnostics for the 13 BCG trials. Click for the full-size image.</figcaption></figure><figure class="plotfig"><a href="../../_static/plots/influence-r.png"><img src="../../_static/plots/mid/influence-r.png" alt="Eight-panel influence diagnostics for the 13 BCG trials: rstudent, dffits, cook.d, cov.r, tau2.del, QE.del, hat and weight (R version)" loading="lazy"></a><figcaption>R (reference, metafor 5.3-4): Eight-panel influence diagnostics for the 13 BCG trials. Click for the full-size image.</figcaption></figure></div>
<h2 id="code">Code</h2>
<p>Each script is complete. Run it from the folder that holds <code>img/</code> and <code>scripts/</code>, with the package environment active; it writes the image shown above.</p>
<div class="tabs" role="group" aria-label="Script for influence"><input type="radio" class="t-py" name="tabs-influence" id="tabs-influence-py" checked><label for="tabs-influence-py">Python</label><input type="radio" class="t-r" name="tabs-influence" id="tabs-influence-r"><label for="tabs-influence-r">R</label><div class="tabpanel p-py"><pre><code># influence: Leave-one-out influence diagnostics
# Canvas: 9 x 18 in at 200 dpi = 1800 x 3600 px. Output: img/py/influence-py.png
# Run from the folder that holds img/ and scripts/, with the metafor package for Python importable: python scripts/py/influence-py.py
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
r = m.plot_infl(m.influence(res), draw=False); save(r, &quot;influence&quot;, (9,18))
</code></pre></div><div class="tabpanel p-r"><pre><code># influence plot, R metafor 5.3-4. Canvas: 9 x 18 in at 200 dpi = 1800 x 3600 px.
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
inf &lt;- influence(res)
png2(&quot;influence&quot;, 18)
par(mfrow=c(4,2))   # 4 x 2 grid
plot(inf, layout=NULL)
dev.off()
</code></pre></div></div>
<h2 id="parity-note">Parity note</h2>
<dl class="ev"><dt>Python</dt><dd>Python 3.13.2, matplotlib 3.11.1, numpy 2.3.3, pandas 2.3.3; metafor-py preview build (local commit c3d8df9), figures made 2026-12-01</dd><dt>R (reference)</dt><dd>R metafor 5.3-4, figures made 2026-11-29</dd></dl>
<p>Known differences between the two figures:</p><ul><li>R and Python draw the eight panels in a 4 by 2 grid.</li><li>The R script sets its own 4 by 2 grid (layout=NULL with par(mfrow=c(4,2))) to match Python.</li></ul>
<p class="small">R is the reference. The Python figure is drawn from a recorded list of R graphics calls, so fonts and marker sizes differ a little from R. Axis limits and ticks are set in every script, so shape differences are not caused by automatic choices. Looking alike is not a test; the recorded comparisons are on the <a href="../../verification.html">Verification</a> page.</p>
<h2 id="related-reference-pages">Related reference pages</h2><ul><li><a href="../../reference/plot_infl.html"><code>plot_infl</code></a></li><li><a href="../../reference/influence.html"><code>influence</code></a></li></ul>
```
