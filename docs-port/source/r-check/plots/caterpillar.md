# Figures checked against R: Caterpillar plot of 100 effect sizes

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Caterpillar plot of 100 effect sizes</p>
<p>This page is for readers who want to see the Python figure beside the R figure for the caterpillar plot of 100 effect sizes. The lesson shows the Python figure only. <a href="../../plots/caterpillar.html">Back to the lesson: Caterpillar plot of 100 effect sizes</a>.</p>
<h2 id="what-it-shows">What it shows</h2><p>One hundred standardised mean differences (17 studies, multilevel data) sorted from smallest to largest, each drawn as a dot with its 95% confidence interval and no row labels. The diamond at the bottom is the random-effects pooled estimate (REML). The 100 estimates are treated as independent here, only so that the picture can be drawn from one simple model; a multilevel model is needed for inference on these data.</p><p>What to look for: the overall shape of the sorted estimates, how many intervals miss zero, the few very wide intervals, and how the pooled diamond sits within the cloud.</p>
<p class="small">Function: <code>forest</code> in Python; <code>forest.default</code> in R. Data: <code>dat.assink2016</code>, 100 standardised mean differences from 17 studies, sorted by size, random-effects model fitted by REML.</p>
<p class="small">R's own page for this plot, with its code and discussion: <a href="https://www.metafor-project.org/doku.php/plots:caterpillar_plot">metafor project, caterpillar plot of 100 effect sizes</a>.</p>
<h2 id="figure">Figure</h2>
<div class="plotrow"><figure class="plotfig"><a href="../../_static/plots/caterpillar-py.png"><img src="../../_static/plots/caterpillar-py.png" alt="A long diagonal band of black dots with thin grey horizontal lines, running from the upper left (negative values near minus 0.8) to the lower right (values above 2). A dotted vertical line marks zero. At the bottom a black diamond near 0.55 shows the pooled estimate. A few intervals at both ends are cut off by arrowheads at the edges of the axis. (Python version)" loading="lazy"></a><figcaption>Python: Caterpillar plot of 100 effect sizes. Click for the full-size image.</figcaption></figure><figure class="plotfig"><a href="../../_static/plots/caterpillar-r.png"><img src="../../_static/plots/caterpillar-r.png" alt="A long diagonal band of black dots with thin grey horizontal lines, running from the upper left (negative values near minus 0.8) to the lower right (values above 2). A dotted vertical line marks zero. At the bottom a black diamond near 0.55 shows the pooled estimate. A few intervals at both ends are cut off by arrowheads at the edges of the axis. (R version)" loading="lazy"></a><figcaption>R (reference, metafor 5.3-4): Caterpillar plot of 100 effect sizes. Click for the full-size image.</figcaption></figure></div>
<h2 id="code">Code</h2>
<p>Each script is complete. Run it from the folder that holds <code>img/</code> and <code>scripts/</code>, with the package environment active; it writes the image shown above. The Python script on this page imports a small helper, <code>textstyle.py</code>, which sits in the same scripts folder.</p>
<div class="tabs" role="group" aria-label="Script for caterpillar"><input type="radio" class="t-py" name="tabs-caterpillar" id="tabs-caterpillar-py" checked><label for="tabs-caterpillar-py">Python</label><input type="radio" class="t-r" name="tabs-caterpillar" id="tabs-caterpillar-r"><label for="tabs-caterpillar-r">R</label><div class="tabpanel p-py"><pre><code># caterpillar: Caterpillar plot of 100 effect sizes sorted by size, with the pooled estimate
# Data: dat.assink2016 (100 estimates from 17 studies). Estimates are treated as independent here, only for display.
# Canvas: 9 x 7.5 in at 200 dpi = 1800 x 1500 px. Output: img/py/caterpillar-py.png
# Run from the folder that holds img/ and scripts/, with the metafor package for Python importable: python scripts/py/caterpillar-py.py
import os, numpy as np
import matplotlib; matplotlib.use(&quot;Agg&quot;)
import matplotlib.pyplot as plt
import metafor as m
from metafor.plot_render import render
from textstyle import restyle
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), &quot;..&quot;, &quot;..&quot;))
def save(r, pid, size):
    fig, ax = render(r[&quot;trace&quot;], figsize=size); fig.set_size_inches(*size)
    restyle(ax, r[&quot;trace&quot;], cex=0.8)      # bold headers and cex-scaled tick labels, as in R (see textstyle.py)
    os.makedirs(os.path.join(ROOT, &quot;img&quot;, &quot;py&quot;), exist_ok=True)
    fig.savefig(os.path.join(ROOT, &quot;img&quot;, &quot;py&quot;, f&quot;{pid}-py.png&quot;), dpi=200); plt.close(fig)
d   = m.load_dataset(&quot;dat.assink2016&quot;)
yi, vi = np.asarray(d[&quot;yi&quot;], float), np.asarray(d[&quot;vi&quot;], float)
res = m.rma(yi, vi, method=&quot;REML&quot;)
r = m.forest(yi, vi, order=&quot;obs&quot;, header=False, xlim=(-2.5, 3.5), ylim=(-3, 104), slab=np.nan, annotate=False,
             at=[-1, 0, 1, 2, 3], efac=(0, 1), pch=19, colci=&quot;gray40&quot;, psize=1.2, xlab=&quot;Standardised Mean Difference&quot;,
             cex=0.8, refline=0, lty=(&quot;solid&quot;, &quot;blank&quot;), draw=False)
m.addpoly(res, row=-1.5, mlab=&quot;Pooled estimate&quot;, annotate=False, efac=1.5, cex=0.85, trace=r[&quot;trace&quot;], draw=False)
save(r, &quot;caterpillar&quot;, (9, 7.5))
</code></pre></div><div class="tabpanel p-r"><pre><code># caterpillar: Caterpillar plot of 100 effect sizes sorted by size, with the pooled estimate. R metafor 5.3-4.
# Data: dat.assink2016 (100 estimates from 17 studies). The estimates are treated as independent here, only for display.
# Canvas: 9 x 7.5 in at 200 dpi = 1800 x 1500 px. Output: img/r/caterpillar-r.png
# Run from the folder that holds img/ and scripts/ (paths below are relative to it).
Sys.setenv(OPENBLAS_NUM_THREADS=&quot;1&quot;)
.libPaths(c(&quot;path/to/your/R-library&quot;, .libPaths()))   # the folder that holds metafor 5.3-4
library(metafor)
stopifnot(as.character(packageVersion(&quot;metafor&quot;)) == &quot;5.3.4&quot;)
dat &lt;- dat.assink2016
res &lt;- rma(yi, vi, data=dat, method=&quot;REML&quot;)
dir.create(&quot;img/r&quot;, showWarnings=FALSE, recursive=TRUE)
png(&quot;img/r/caterpillar-r.png&quot;, width=9, height=7.5, units=&quot;in&quot;, res=200)
forest(dat$yi, dat$vi, order=&quot;obs&quot;, header=FALSE, xlim=c(-2.5,3.5), ylim=c(-3,104), slab=NA, annotate=FALSE,
       at=c(-1,0,1,2,3), efac=c(0,1), pch=19, colci=&quot;gray40&quot;, psize=1.2, xlab=&quot;Standardised Mean Difference&quot;,
       cex=0.8, refline=0, lty=c(&quot;solid&quot;,&quot;blank&quot;))
addpoly(res, row=-1.5, mlab=&quot;Pooled estimate&quot;, annotate=FALSE, efac=1.5, cex=0.85)
dev.off()
</code></pre></div></div>
<h2 id="parity-note">Parity note</h2>
<dl class="ev"><dt>Python</dt><dd>Python 3.13.2, matplotlib 3.11.1, numpy 2.3.3, pandas 2.3.3; metafor-py preview build (local commit c3d8df9), figures made 2026-11-30</dd><dt>R (reference)</dt><dd>R metafor 5.3-4, figures made 2026-11-30</dd></dl>
<p>Known differences between the two figures:</p><ul><li>Same data, same sort order (by estimate), same axis range and ticks, and the same pooled value in both.</li><li>The differences are the size of the arrowheads at the clipped intervals, and the fonts, margins and position of the pooled-estimate label.</li><li>Python draws bold text and cex-scaled tick labels only through a small helper in the script (<code>scripts/py/textstyle.py</code>), because the Python renderer ignores R&#x27;s <code>font</code> setting and leaves tick labels at its default size.</li><li>The row labels are hidden in both (<code>slab=NA</code> in R, <code>np.nan</code> in Python).</li></ul>
<p class="small">R is the reference. The Python figure is drawn from a recorded list of R graphics calls, so fonts and marker sizes differ a little from R. Axis limits and ticks are set in every script, so shape differences are not caused by automatic choices. Looking alike is not a test; the recorded comparisons are on the <a href="../../verification.html">Verification</a> page.</p>
<h2 id="related-reference-pages">Related reference pages</h2><ul><li><a href="../../reference/forest.html"><code>forest</code></a></li><li><a href="../../reference/addpoly.html"><code>addpoly</code></a></li><li><a href="../../reference/rma.html"><code>rma</code></a></li></ul>
```
