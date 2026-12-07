# Forest plot with one aggregated estimate per study

```{raw} html
<p class="crumb"><a href="../plots.html">Plots</a> / Forest plot with one aggregated estimate per study</p>
<p class="badge-line">Checked against R metafor 5.3-4 by eye, not by numbers: the Python and R figures were put side by side and no values were extracted. <a href="../r-check/plots/aggregated.html">Details</a></p>
<h2 id="what-it-shows">What it shows</h2><p>Standardised mean differences from 17 studies that contributed 1 to 22 estimates each (100 in all). A multilevel model with a random effect for study and for estimate was fitted, assuming a correlation of 0.6 between sampling errors within a study. The estimates of each study were then combined into one using the model&#x27;s marginal covariance matrix, and the 17 aggregated estimates are drawn in a plain forest plot, with the number of estimates per study in the middle column. The equal-effects pooled estimate of the aggregated data (diamond) equals the pooled estimate of the multilevel model.</p>
<p class="small">Function: <code>aggregate</code>. Data: <code>dat.assink2016</code>, 100 standardised mean differences from 17 studies, aggregated to one estimate per study after a multilevel fit (<code>rma_mv</code>, sampling correlation 0.6).</p>
<h2 id="figure">Figure</h2>
<figure class="plotfig lesson"><a href="../_static/plots/aggregated-py.png"><img src="../_static/plots/aggregated-py.png" alt="A forest plot with 17 rows labelled Study 1 to Study 17, a column of counts between the labels and the intervals, one square and horizontal interval per study, and a black diamond labelled Pooled Estimate near 0.37 at the bottom. The intervals are wide and most cross zero; a few studies (3, 5, 7 and 11) lie clearly to the right of zero. (Python version)" loading="lazy"></a><figcaption>Forest plot with one aggregated estimate per study. Click for the full-size image.</figcaption></figure>
<h2 id="code">Code</h2>
<pre><code># aggregated: Forest plot of one aggregated estimate per study (multilevel data)
# Data: dat.assink2016 (100 estimates, 17 studies). Canvas: 9 x 7 in at 200 dpi = 1800 x 1400 px.
# Output: img/py/aggregated-py.png
# Run from the folder that holds img/ and scripts/, with the metafor package for Python importable: python scripts/py/aggregated-py.py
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
dat = m.escalc(yi=d[&quot;yi&quot;], vi=d[&quot;vi&quot;], data=d)
V   = m.vcalc(dat[&quot;vi&quot;], cluster=d[&quot;study&quot;], obs=d[&quot;esid&quot;], rho=0.6)       # assumed correlation 0.6 within a study
res = m.rma_mv(dat[&quot;yi&quot;], V, random=&quot;~ 1 | study/esid&quot;, data=d)             # multilevel model
agg = m.aggregate(dat, cluster=d[&quot;study&quot;], V=m.vcov(res, type=&quot;obs&quot;))       # one estimate per study
slab = [f&quot;Study {int(s)}&quot; for s in agg[&quot;study&quot;]]
res_agg = m.rma(agg[&quot;yi&quot;], agg[&quot;vi&quot;], method=&quot;EE&quot;, slab=slab)               # reproduces the multilevel pooled estimate
ki = np.unique(np.asarray(d[&quot;study&quot;]), return_counts=True)[1]               # number of estimates per study
r = m.forest(res_agg, xlim=(-4, 5), at=[-1, 0, 1, 2, 3], mlab=&quot;Pooled Estimate&quot;, ilab=ki, ilab_lab=[&quot;Estimates&quot;],
             ilab_xpos=[-2], cex=0.8, header=[&quot;Study&quot;, &quot;SMD [95% CI]&quot;], xlab=&quot;Standardised Mean Difference&quot;, draw=False)
save(r, &quot;aggregated&quot;, (9, 7))
</code></pre>
<h2 id="how-to-read-this">How to read this</h2><p>What to look for: the spread of the study estimates around the pooled value, the wide intervals of several small studies, for example Studies 4, 5 and 8 (one estimate each) and Study 15 (three estimates), and that the pooled value matches the multilevel result.</p>
<h2 id="related-reference-pages">Related reference pages</h2><ul><li><a href="../reference/aggregate.html"><code>aggregate</code></a></li><li><a href="../reference/vcalc.html"><code>vcalc</code></a></li><li><a href="../reference/rma_mv.html"><code>rma_mv</code></a></li><li><a href="../reference/vcov.html"><code>vcov</code></a></li><li><a href="../reference/forest.html"><code>forest</code></a></li><li>Wolfgang Viechtbauer's own page on this plot, with his code and discussion: <a href="https://www.metafor-project.org/doku.php/tips:forest_plot_with_aggregated_values">metafor project, forest plot with one aggregated estimate per study</a>.</li></ul>
```
