# Forest plot of many estimates per study

```{raw} html
<p class="crumb"><a href="../plots.html">Plots</a> / Forest plot of many estimates per study</p>
<p class="badge-line">Checked against R metafor 5.3-4 by eye, not by numbers: the Python and R figures were put side by side and no values were extracted. <a href="../r-check/plots/forest-grouped.html">Details</a></p>
<h2 id="what-it-shows">What it shows</h2><p>Forest plot of 100 standardised mean differences from 17 studies (data set <code>dat.assink2016</code>), one row per estimate and one band of rows per study, with alternating grey and black to separate studies. The diamond at the bottom is the pooled estimate from a multilevel random-effects model (effect sizes nested in studies, sampling covariance built with a correlation of 0.6).</p>
<p class="small">Function: <code>forest</code>. Data: <code>dat.assink2016</code>, 100 standardised mean differences from 17 studies, multilevel model (<code>rma_mv</code>) with sampling covariances from <code>vcalc</code> (correlation 0.6).</p>
<h2 id="figure">Figure</h2>
<figure class="plotfig lesson"><a href="../_static/plots/forest-grouped-py.png"><img src="../_static/plots/forest-grouped-py.png" alt="A tall forest plot with 100 dots and horizontal lines grouped in 17 blocks, each block labelled with the study number at the left. Most blocks lie to the right of zero; study 11 stretches from about 0.7 to 2.4. A diamond at the bottom, centred near 0.37, summarises all estimates. (Python version)" loading="lazy"></a><figcaption>Forest plot of many estimates per study. Click for the full-size image.</figcaption></figure>
<h2 id="code">Code</h2>
<pre><code># forest-grouped: many estimates per study, one band of rows per study.
# Canvas: 9 x 9 in at 200 dpi = 1800 x 1800 px (taller than the other forest plots: 100 estimates). Output: img/py/forest-grouped-py.png
# Run from the folder that holds img/ and scripts/, with the metafor package for Python importable: python scripts/py/forest-grouped-py.py
import os, numpy as np
import matplotlib; matplotlib.use(&quot;Agg&quot;)
import matplotlib.pyplot as plt
import metafor as m
from metafor.plot_render import render
from textstyle import restyle
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), &quot;..&quot;, &quot;..&quot;))
def save(r, pid, size):
    fig, ax = render(r[&quot;trace&quot;], figsize=size); fig.set_size_inches(*size)
    restyle(ax, r[&quot;trace&quot;], cex=0.7)      # bold headers and cex-scaled tick labels, as in R (see textstyle.py)
    os.makedirs(os.path.join(ROOT, &quot;img&quot;, &quot;py&quot;), exist_ok=True)
    fig.savefig(os.path.join(ROOT, &quot;img&quot;, &quot;py&quot;, f&quot;{pid}-py.png&quot;), dpi=200); plt.close(fig)
dat = m.load_dataset(&quot;dat.assink2016&quot;)             # 100 effect sizes (SMD) from 17 studies
yi, vi = np.asarray(dat[&quot;yi&quot;], float), np.asarray(dat[&quot;vi&quot;], float)
study, esid = np.asarray(dat[&quot;study&quot;]), np.asarray(dat[&quot;esid&quot;])
V   = m.vcalc(vi, cluster=study, obs=esid, rho=0.6)
res = m.rma_mv(yi, V, random=&quot;~ 1 | study/esid&quot;, data=dict(study=study, esid=esid))
# one row per estimate, one empty row between studies (rows count upward from the bottom)
nest = np.unique(study, return_inverse=True)[1] + 1
from_top = np.arange(1, len(yi) + 1) + nest - 1
rows = from_top.max() - from_top + 1
cols = [&quot;black&quot; if n % 2 == 1 else &quot;gray45&quot; for n in nest]
r = m.forest(yi, vi, rows=rows, ylim=(-3, rows.max() + 3), xlim=(-4, 5), alim=(-2, 4), slab=float(&quot;nan&quot;), annotate=False,
             header=[&quot;Study&quot;, &quot;&quot;], pch=19, psize=0.7, efac=0, col=cols, colci=cols, xlab=&quot;Standardised Mean Difference&quot;,
             at=np.arange(-2, 5), cex=0.7, draw=False)
tr = r[&quot;trace&quot;]
for s in np.unique(study):
    tr.text(-4, rows[study == s].mean(), str(int(s)), pos=4, cex=0.7)
m.addpoly(res, row=-1, efac=1, mlab=&quot;Pooled estimate (multilevel RE)&quot;, cex=0.7, trace=tr, draw=False)
save(r, &quot;forest-grouped&quot;, (9,9))
</code></pre>
<h2 id="how-to-read-this">How to read this</h2><p>Look at how much the estimates vary within a study compared with between studies.</p>
<h2 id="related-reference-pages">Related reference pages</h2><ul><li><a href="../reference/forest.html"><code>forest</code></a></li><li><a href="../reference/addpoly.html"><code>addpoly</code></a></li><li><a href="../reference/rma_mv.html"><code>rma_mv</code></a></li><li><a href="../reference/vcalc.html"><code>vcalc</code></a></li><li>Wolfgang Viechtbauer's own page on this plot, with his code and discussion: <a href="https://www.metafor-project.org/doku.php/plots:forest_plot_with_grouped_estimates">metafor project, forest plot of many estimates per study</a>.</li></ul>
```
