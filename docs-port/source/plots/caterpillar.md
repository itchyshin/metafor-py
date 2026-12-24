# Caterpillar plot of 100 effect sizes

```{raw} html
<p class="crumb"><a href="../plots.html">Plots</a> / Caterpillar plot of 100 effect sizes</p>
<p class="badge-line">Checked against R metafor 5.3-4 by eye, not by numbers: the Python and R figures were put side by side and no values were extracted. <a href="../r-check/plots/caterpillar.html">Details</a></p>
<h2 id="what-it-shows">What it shows</h2><p>One hundred standardised mean differences (17 studies, multilevel data) sorted from smallest to largest, each drawn as a dot with its 95% confidence interval and no row labels. The diamond at the bottom is the random-effects pooled estimate (REML). The 100 estimates are treated as independent here, only so that the picture can be drawn from one simple model; a multilevel model is needed for inference on these data.</p>
<p class="small">Function: <code>forest</code>. Data: <code>dat.assink2016</code>, 100 standardised mean differences from 17 studies, sorted by size, random-effects model fitted by REML.</p>
<h2 id="figure">Figure</h2>
<figure class="plotfig lesson"><a href="../_static/plots/caterpillar-py.png"><img src="../_static/plots/caterpillar-py.png" alt="A long diagonal band of black dots with thin grey horizontal lines, running from the upper left (negative values near minus 0.8) to the lower right (values above 2). A dotted vertical line marks zero. At the bottom a black diamond near 0.55 shows the pooled estimate. A few intervals at both ends are cut off by arrowheads at the edges of the axis. (Python version)" loading="lazy"></a><figcaption>Caterpillar plot of 100 effect sizes. Click for the full-size image.</figcaption></figure>
<h2 id="code">Code</h2>
<pre><code># caterpillar: Caterpillar plot of 100 effect sizes sorted by size, with the pooled estimate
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
</code></pre>
<h2 id="how-to-read-this">How to read this</h2><p>What to look for: the overall shape of the sorted estimates, how many intervals miss zero, the few very wide intervals, and how the pooled diamond sits within the cloud.</p>
<h2 id="related-reference-pages">Related reference pages</h2><ul><li><a href="../reference/forest.html"><code>forest</code></a></li><li><a href="../reference/addpoly.html"><code>addpoly</code></a></li><li><a href="../reference/rma.html"><code>rma</code></a></li><li>Wolfgang Viechtbauer's own page on this plot, with his code and discussion: <a href="https://www.metafor-project.org/doku.php/plots:caterpillar_plot">metafor project, caterpillar plot of 100 effect sizes</a>.</li></ul>
```
