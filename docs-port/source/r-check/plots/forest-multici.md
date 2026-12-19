# Figures checked against R: Forest plot with two interval levels

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Forest plot with two interval levels</p>
<p>This page is for readers who want to see the Python figure beside the R figure for the forest plot with two interval levels. The lesson shows the Python figure only. <a href="../../plots/forest-multici.html">Back to the lesson: Forest plot with two interval levels</a>.</p>
<h2 id="what-it-shows">What it shows</h2><p>Forest plot of the 13 BCG trials with two interval levels per trial: the thin line is the 95% interval and the thick line is the 80% interval. The pooled estimate at the bottom is shown with a 99% interval, so the right-hand column gives 95% intervals for the trials and the 99% interval for the pooled row, as the row label says. The key, on one line below the pooled row, is drawn by hand.</p><p>Look at how much shorter the 80% interval is than the 95% interval, and whether the wider 99% interval of the pooled row still lies below 1.</p>
<p class="small">Function: <code>forest</code> in Python; <code>forest.rma</code> in R. Data: <code>dat.bcg</code>, 13 trials, log risk ratio, random-effects model fitted by REML.</p>
<p class="small">R's own page for this plot, with its code and discussion: <a href="https://www.metafor-project.org/doku.php/plots:forest_plot_with_multiple_cis">metafor project, forest plot with two interval levels</a>.</p>
<h2 id="figure">Figure</h2>
<div class="plotrow"><figure class="plotfig"><a href="../../_static/plots/forest-multici-py.png"><img src="../../_static/plots/forest-multici-py.png" alt="Forest plot with thirteen squares, each with a thin line and a thicker line on top of it, a short thick segment inside a longer thin one. A diamond at the bottom shows the pooled estimate with a wide 99% interval. A one-line key at the lower left, below the pooled row, explains thin and thick lines. (Python version)" loading="lazy"></a><figcaption>Python: Forest plot with two interval levels. Click for the full-size image.</figcaption></figure><figure class="plotfig"><a href="../../_static/plots/forest-multici-r.png"><img src="../../_static/plots/forest-multici-r.png" alt="Forest plot with thirteen squares, each with a thin line and a thicker line on top of it, a short thick segment inside a longer thin one. A diamond at the bottom shows the pooled estimate with a wide 99% interval. A one-line key at the lower left, below the pooled row, explains thin and thick lines. (R version)" loading="lazy"></a><figcaption>R (reference, metafor 5.3-4): Forest plot with two interval levels. Click for the full-size image.</figcaption></figure></div>
<h2 id="code">Code</h2>
<p>Each script is complete. Run it from the folder that holds <code>img/</code> and <code>scripts/</code>, with the package environment active; it writes the image shown above. The Python script on this page imports a small helper, <code>textstyle.py</code>, which sits in the same scripts folder.</p>
<div class="tabs" role="group" aria-label="Script for forest-multici"><input type="radio" class="t-py" name="tabs-forest-multici" id="tabs-forest-multici-py" checked><label for="tabs-forest-multici-py">Python</label><input type="radio" class="t-r" name="tabs-forest-multici" id="tabs-forest-multici-r"><label for="tabs-forest-multici-r">R</label><div class="tabpanel p-py"><pre><code># forest-multici: 95% and 80% study intervals, pooled estimate with a 99% interval
# Canvas: 9 x 7 in at 200 dpi = 1800 x 1400 px. Output: img/py/forest-multici-py.png
# Run from the folder that holds img/ and scripts/, with the metafor package for Python importable: python scripts/py/forest-multici-py.py
import os, numpy as np
import matplotlib; matplotlib.use(&quot;Agg&quot;)
import matplotlib.pyplot as plt
import metafor as m
from metafor.plot_render import render
from textstyle import restyle
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), &quot;..&quot;, &quot;..&quot;))
d   = m.load_dataset(&quot;dat.bcg&quot;)
dat = m.escalc(measure=&quot;RR&quot;, ai=d[&quot;tpos&quot;], bi=d[&quot;tneg&quot;], ci=d[&quot;cpos&quot;], di=d[&quot;cneg&quot;], data=d)
slab = [f&quot;{a}, {int(y)}&quot; for a, y in zip(d[&quot;author&quot;], d[&quot;year&quot;])]
res = m.rma(dat[&quot;yi&quot;], dat[&quot;vi&quot;], method=&quot;REML&quot;, slab=slab)
def save(r, pid, size):
    fig, ax = render(r[&quot;trace&quot;], figsize=size); fig.set_size_inches(*size)
    restyle(ax, r[&quot;trace&quot;], cex=0.75)      # bold headers and cex-scaled tick labels, as in R (see textstyle.py)
    os.makedirs(os.path.join(ROOT, &quot;img&quot;, &quot;py&quot;), exist_ok=True)
    fig.savefig(os.path.join(ROOT, &quot;img&quot;, &quot;py&quot;, f&quot;{pid}-py.png&quot;), dpi=200); plt.close(fig)
r = m.forest(res, atransf=np.exp, at=np.log([0.05,0.25,1,4]), xlim=(-8,5), ylim=(-2.5,16), xlab=&quot;Risk Ratio&quot;,
             addfit=False, psize=1, efac=0.8, cex=0.75, header=[&quot;Author(s) and Year&quot;, &quot;Risk Ratio [95% CI]&quot;], draw=False)
tr = r[&quot;trace&quot;]
# thicker, shorter segments for the 80% interval of every trial (rows run from k down to 1)
z80 = 1.2815515655446004
yi, se = np.asarray(dat[&quot;yi&quot;]), np.sqrt(np.asarray(dat[&quot;vi&quot;])); rr = np.arange(res.k, 0, -1)
tr.segments(yi - z80*se, rr, yi + z80*se, rr, lwd=3)
tr.points(yi, rr, pch=15, cex=1.0)
m.addpoly(res, row=-1, level=99, mlab=&quot;RE Model (99% CI)&quot;, cex=0.75, trace=tr, draw=False)
# key drawn by hand (same primitives in both languages)
tr.segments(-7.9, -2, -7.4, -2, lwd=1); tr.text(-7.4, -2, &quot;95% CI of trial&quot;, pos=4, cex=0.75)
tr.segments(-5.4, -2, -4.9, -2, lwd=3); tr.text(-4.9, -2, &quot;80% CI of trial&quot;, pos=4, cex=0.75)
save(r, &quot;forest-multici&quot;, (9,7))
</code></pre></div><div class="tabpanel p-r"><pre><code># forest-multici: 95% and 80% study intervals, pooled estimate with a 99% interval, R metafor 5.3-4. Canvas: 9 x 7 in at 200 dpi = 1800 x 1400 px.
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
png2(&quot;forest-multici&quot;, 7)
forest(res, atransf=exp, at=log(c(0.05,0.25,1,4)), xlim=c(-8,5), ylim=c(-2.5,16), xlab=&quot;Risk Ratio&quot;,
       addfit=FALSE, psize=1, efac=0.8, cex=0.75, header=c(&quot;Author(s) and Year&quot;, &quot;Risk Ratio [95% CI]&quot;))
# thicker, shorter segments for the 80% interval of every trial (rows run from k down to 1)
z80 &lt;- qnorm(0.90)
segments(dat$yi - z80*sqrt(dat$vi), res$k:1, dat$yi + z80*sqrt(dat$vi), res$k:1, lwd=3)
points(dat$yi, res$k:1, pch=15, cex=1.0)
addpoly(res, row=-1, level=99, mlab=&quot;RE Model (99% CI)&quot;, cex=0.75)
# key drawn by hand (same primitives in both languages)
segments(-7.9, -2, -7.4, -2, lwd=1); text(-7.4, -2, &quot;95% CI of trial&quot;, pos=4, cex=0.75)
segments(-5.4, -2, -4.9, -2, lwd=3); text(-4.9, -2, &quot;80% CI of trial&quot;, pos=4, cex=0.75)
dev.off()
</code></pre></div></div>
<h2 id="parity-note">Parity note</h2>
<dl class="ev"><dt>Python</dt><dd>Python 3.13.2, matplotlib 3.11.1, numpy 2.3.3, pandas 2.3.3; metafor-py preview build (local commit c3d8df9), figures made 2026-11-30</dd><dt>R (reference)</dt><dd>R metafor 5.3-4, figures made 2026-11-30</dd></dl>
<p>Known differences between the two figures:</p><ul><li>Both figures give the same intervals (pooled 0.49 [0.31, 0.78] at 99%).</li><li>The 80% segments are added with line primitives after one forest call, the same in R and Python. For Comstock &amp; Webster, 1969 the 80% interval ends almost exactly at the axis limit, so in both figures the thick line covers most of the arrowhead of the 95% interval.</li><li>Python has wider outer margins and its axis title sits farther below the tick labels; the arrowhead is drawn with a slightly different size in each. The key is placed at the same data coordinates in both.</li><li>Python draws bold text and cex-scaled tick labels only through a small helper in the script (<code>scripts/py/textstyle.py</code>), because the Python renderer ignores R&#x27;s <code>font</code> setting and leaves tick labels at its default size.</li></ul>
<p class="small">R is the reference. The Python figure is drawn from a recorded list of R graphics calls, so fonts and marker sizes differ a little from R. Axis limits and ticks are set in every script, so shape differences are not caused by automatic choices. Looking alike is not a test; the recorded comparisons are on the <a href="../../verification.html">Verification</a> page.</p>
<h2 id="related-reference-pages">Related reference pages</h2><ul><li><a href="../../reference/forest.html"><code>forest</code></a></li><li><a href="../../reference/addpoly.html"><code>addpoly</code></a></li><li><a href="../../reference/rma.html"><code>rma</code></a></li></ul>
```
