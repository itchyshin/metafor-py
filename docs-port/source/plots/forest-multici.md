# Forest plot with two interval levels

```{raw} html
<p class="crumb"><a href="../plots.html">Plots</a> / Forest plot with two interval levels</p>
<p class="badge-line">Checked against R metafor 5.3-4 by eye, not by numbers: the Python and R figures were put side by side and no values were extracted. <a href="../r-check/plots/forest-multici.html">Details</a></p>
<h2 id="what-it-shows">What it shows</h2><p>Forest plot of the 13 BCG trials with two interval levels per trial: the thin line is the 95% interval and the thick line is the 80% interval. The pooled estimate at the bottom is shown with a 99% interval, so the right-hand column gives 95% intervals for the trials and the 99% interval for the pooled row, as the row label says. The key, on one line below the pooled row, is drawn by hand.</p>
<p class="small">Function: <code>forest</code>. Data: <code>dat.bcg</code>, 13 trials, log risk ratio, random-effects model fitted by REML.</p>
<h2 id="figure">Figure</h2>
<figure class="plotfig lesson"><a href="../_static/plots/forest-multici-py.png"><img src="../_static/plots/forest-multici-py.png" alt="Forest plot with thirteen squares, each with a thin line and a thicker line on top of it, a short thick segment inside a longer thin one. A diamond at the bottom shows the pooled estimate with a wide 99% interval. A one-line key at the lower left, below the pooled row, explains thin and thick lines. (Python version)" loading="lazy"></a><figcaption>Forest plot with two interval levels. Click for the full-size image.</figcaption></figure>
<h2 id="code">Code</h2>
<pre><code># forest-multici: 95% and 80% study intervals, pooled estimate with a 99% interval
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
</code></pre>
<h2 id="how-to-read-this">How to read this</h2><p>Look at how much shorter the 80% interval is than the 95% interval, and whether the wider 99% interval of the pooled row still lies below 1.</p>
<h2 id="related-reference-pages">Related reference pages</h2><ul><li><a href="../reference/forest.html"><code>forest</code></a></li><li><a href="../reference/addpoly.html"><code>addpoly</code></a></li><li><a href="../reference/rma.html"><code>rma</code></a></li><li>Wolfgang Viechtbauer's own page on this plot, with his code and discussion: <a href="https://www.metafor-project.org/doku.php/plots:forest_plot_with_multiple_cis">metafor project, forest plot with two interval levels</a>.</li></ul>
```
