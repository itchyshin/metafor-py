# GOSH plot

```{raw} html
<p class="crumb"><a href="../plots.html">Plots</a> / GOSH plot</p>
<p class="badge-line">Checked against R metafor 5.3-4 by eye, not by numbers: the Python and R figures were put side by side and no values were extracted. <a href="../r-check/plots/gosh.html">Details</a></p>
<h2 id="what-it-shows">What it shows</h2><p>For every possible subset of the 13 trials (8191 subsets, equal-effects model), the pooled estimate (horizontal) against I squared (vertical), with histograms on the margins.</p>
<p class="small">Function: <code>plot_gosh</code>. Data: <code>dat.bcg</code>, 13 trials, log risk ratio, random-effects model fitted by REML.</p>
<h2 id="figure">Figure</h2>
<figure class="plotfig lesson"><a href="../_static/plots/gosh-py.png"><img src="../_static/plots/gosh-py.png" alt="GOSH plot: pooled estimate against I squared for all subsets of the 13 BCG trials, with marginal histograms (Python version)" loading="lazy"></a><figcaption>GOSH plot. Click for the full-size image.</figcaption></figure>
<h2 id="code">Code</h2>
<pre><code># gosh: GOSH plot, all subsets of the 13 trials
# Canvas: 9 x 9 in at 200 dpi = 1800 x 1800 px. Output: img/py/gosh-py.png
# Run from the folder that holds img/ and scripts/, with the metafor package for Python importable: python scripts/py/gosh-py.py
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
res_ee = m.rma(dat[&quot;yi&quot;], dat[&quot;vi&quot;], method=&quot;EE&quot;)
sav = m.gosh(res_ee, progbar=False, seed=1234)   # 8191 subsets, full enumeration
r = m.plot_gosh(sav, breaks=40, draw=False); save(r, &quot;gosh&quot;, (9,9))
</code></pre>
<h2 id="how-to-read-this">How to read this</h2><p>Look for separate clusters: they show that a few trials pull the estimate and the heterogeneity in different directions.</p>
<h2 id="related-reference-pages">Related reference pages</h2><ul><li><a href="../reference/plot_gosh.html"><code>plot_gosh</code></a></li><li><a href="../reference/gosh.html"><code>gosh</code></a></li><li>Related page on the same subject: <a href="gosh-plot.html">gosh plot</a>, the step-by-step page on the same plot, with the data typed in and each step explained.</li><li>Wolfgang Viechtbauer's own page on this plot, with his code and discussion: <a href="https://www.metafor-project.org/doku.php/plots:gosh_plot">metafor project, gosh plot</a>.</li></ul>
```
