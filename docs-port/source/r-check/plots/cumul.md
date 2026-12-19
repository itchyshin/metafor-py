# Figures checked against R: Cumulative meta-analysis plots

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Cumulative meta-analysis plots</p>
<p>This page is for readers who want to see the Python figure beside the R figure for the cumulative meta-analysis plots. The lesson shows the Python figure only. <a href="../../plots/cumul.html">Back to the lesson: Cumulative meta-analysis plots</a>.</p>
<h2 id="what-it-shows">What it shows</h2><p>The pooled estimate after each trial is added, oldest first. The forest version shows the estimate and interval at each step. The second figure plots the pooled risk ratio against the between-trial variance tau squared along the same path; later steps are darker.</p><p>Look at where the estimate settles, whether later trials move it or only narrow the interval, and whether the path in the second figure stabilises.</p>
<p class="small">Function: <code>cumul</code> in Python; <code>cumul.rma.uni</code> in R. Data: <code>dat.bcg</code>, 13 trials, log risk ratio, random-effects model fitted by REML.</p>
<p class="small">R's own page for this plot, with its code and discussion: <a href="https://www.metafor-project.org/doku.php/plots:cumulative_forest_plot">metafor project, cumulative meta-analysis plots</a>.</p>
<h2 id="figure">Figure</h2>
<h3 id="fig-cumul-forest">Cumul forest</h3>
<div class="plotrow"><figure class="plotfig"><a href="../../_static/plots/cumul-forest-py.png"><img src="../../_static/plots/cumul-forest-py.png" alt="Cumulative forest plot of the BCG trials, trials added in order of year, pooled risk ratio after each addition (Python version)" loading="lazy"></a><figcaption>Python: Cumulative meta-analysis plots. Click for the full-size image.</figcaption></figure><figure class="plotfig"><a href="../../_static/plots/cumul-forest-r.png"><img src="../../_static/plots/cumul-forest-r.png" alt="Cumulative forest plot of the BCG trials, trials added in order of year, pooled risk ratio after each addition (R version)" loading="lazy"></a><figcaption>R (reference, metafor 5.3-4): Cumulative meta-analysis plots. Click for the full-size image.</figcaption></figure></div>
<h3 id="fig-cumul-plot">Cumul plot</h3>
<div class="plotrow"><figure class="plotfig"><a href="../../_static/plots/cumul-plot-py.png"><img src="../../_static/plots/cumul-plot-py.png" alt="Path of the cumulative pooled risk ratio against tau squared as BCG trials are added in order of year (Python version)" loading="lazy"></a><figcaption>Python: Cumulative meta-analysis plots. Click for the full-size image.</figcaption></figure><figure class="plotfig"><a href="../../_static/plots/cumul-plot-r.png"><img src="../../_static/plots/cumul-plot-r.png" alt="Path of the cumulative pooled risk ratio against tau squared as BCG trials are added in order of year (R version)" loading="lazy"></a><figcaption>R (reference, metafor 5.3-4): Cumulative meta-analysis plots. Click for the full-size image.</figcaption></figure></div>
<h2 id="code">Code</h2>
<p>Each script is complete. Run it from the folder that holds <code>img/</code> and <code>scripts/</code>, with the package environment active; it writes the image shown above.</p>
<h3 id="code-cumul-forest">Cumul forest</h3>
<div class="tabs" role="group" aria-label="Script for cumul-forest"><input type="radio" class="t-py" name="tabs-cumul-forest" id="tabs-cumul-forest-py" checked><label for="tabs-cumul-forest-py">Python</label><input type="radio" class="t-r" name="tabs-cumul-forest" id="tabs-cumul-forest-r"><label for="tabs-cumul-forest-r">R</label><div class="tabpanel p-py"><pre><code># cumul-forest: Cumulative forest plot, trials added in order of year
# Canvas: 9 x 7 in at 200 dpi = 1800 x 1400 px. Output: img/py/cumul-forest-py.png
# Run from the folder that holds img/ and scripts/, with the metafor package for Python importable: python scripts/py/cumul-forest-py.py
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
cu = m.cumul(res, order=np.asarray(d[&quot;year&quot;]))
r = m.forest(cu, xlim=(-4,2), at=np.log([0.125,0.25,0.5,1,2]), atransf=np.exp, digits=(2,3),
             cex=0.85, header=[&quot;Author(s) and Year&quot;, &quot;Risk Ratio [95% CI]&quot;], xlab=&quot;Risk Ratio (log scale)&quot;, draw=False)
save(r, &quot;cumul-forest&quot;, (9,7))
</code></pre></div><div class="tabpanel p-r"><pre><code># cumul-forest plot, R metafor 5.3-4. Canvas: 9 x 7 in at 200 dpi = 1800 x 1400 px.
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
cu &lt;- cumul(res, order=year)
png2(&quot;cumul-forest&quot;, 7)
forest(cu, xlim=c(-4,2), at=log(c(0.125,0.25,0.5,1,2)), atransf=exp, digits=c(2L,3L),
       cex=0.85, header=c(&quot;Author(s) and Year&quot;, &quot;Risk Ratio [95% CI]&quot;),
       xlab=&quot;Risk Ratio (log scale)&quot;)
dev.off()
</code></pre></div></div>
<h3 id="code-cumul-plot">Cumul plot</h3>
<div class="tabs" role="group" aria-label="Script for cumul-plot"><input type="radio" class="t-py" name="tabs-cumul-plot" id="tabs-cumul-plot-py" checked><label for="tabs-cumul-plot-py">Python</label><input type="radio" class="t-r" name="tabs-cumul-plot" id="tabs-cumul-plot-r"><label for="tabs-cumul-plot-r">R</label><div class="tabpanel p-py"><pre><code># cumul-plot: Cumulative estimate against amount of heterogeneity
# Canvas: 9 x 7.5 in at 200 dpi = 1800 x 1500 px. Output: img/py/cumul-plot-py.png
# Run from the folder that holds img/ and scripts/, with the metafor package for Python importable: python scripts/py/cumul-plot-py.py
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
cu = m.cumul(res, order=np.asarray(d[&quot;year&quot;]))
r = m.plot_cumul(cu, transf=np.exp, xlim=(0.25,0.55), lwd=3, cex=1.3, draw=False); save(r, &quot;cumul-plot&quot;, (9,7.5))
</code></pre></div><div class="tabpanel p-r"><pre><code># cumul-plot plot, R metafor 5.3-4. Canvas: 9 x 7.5 in at 200 dpi = 1800 x 1500 px.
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
cu &lt;- cumul(res, order=year)
png2(&quot;cumul-plot&quot;, 7.5)
plot(cu, transf=exp, xlim=c(0.25,0.55), lwd=3, cex=1.3)
dev.off()
</code></pre></div></div>
<h2 id="parity-note">Parity note</h2>
<dl class="ev"><dt>Python</dt><dd>Python 3.13.2, matplotlib 3.11.1, numpy 2.3.3, pandas 2.3.3; metafor-py preview build (local commit c3d8df9), figures made 2026-12-01</dd><dt>R (reference)</dt><dd>R metafor 5.3-4, figures made 2026-11-29</dd></dl>
<p>Known differences between the two figures:</p><ul><li>In the forest figure both scripts set the x label to Risk Ratio (log scale) and the header to Author(s) and Year with Risk Ratio [95% CI]; the figures show these labels. Without them Python prints Overall Estimate and Estimate.</li><li>Second figure: the x label is Risk Ratio in R and Overall Estimate in Python; the scripts do not set it for this figure.</li><li>Second figure: the first point (tau squared = 0) sits far to the left of the later path in both. This is how R draws it.</li></ul>
<p class="small">R is the reference. The Python figure is drawn from a recorded list of R graphics calls, so fonts and marker sizes differ a little from R. Axis limits and ticks are set in every script, so shape differences are not caused by automatic choices. Looking alike is not a test; the recorded comparisons are on the <a href="../../verification.html">Verification</a> page.</p>
<h2 id="related-reference-pages">Related reference pages</h2><ul><li><a href="../../reference/cumul.html"><code>cumul</code></a></li><li><a href="../../reference/plot_cumul.html"><code>plot_cumul</code></a></li><li><a href="../../reference/forest.html"><code>forest</code></a></li></ul>
```
