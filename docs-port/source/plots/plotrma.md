# Default four-panel plot

```{raw} html
<p class="crumb"><a href="../plots.html">Plots</a> / Default four-panel plot</p>
<p class="badge-line">Checked against R metafor 5.3-4 by eye, not by numbers: the Python and R figures were put side by side and no values were extracted. <a href="../r-check/plots/plotrma.html">Details</a></p>
<h2 id="what-it-shows">What it shows</h2><p>Forest plot, funnel plot, radial plot and a standardised-residual plot of the same random-effects fit, in a 2 by 2 layout.</p>
<p class="small">Function: <code>plot_rma</code>. Data: <code>dat.bcg</code>, 13 trials, log risk ratio, random-effects model fitted by REML.</p>
<h2 id="code">Code</h2>
<pre><code># plotrma: Default four-panel plot of a fitted model
# Canvas: 9 x 9 in at 200 dpi = 1800 x 1800 px. Output: img/py/plotrma-py.png
# Run from the folder that holds img/ and scripts/, with the metafor package for Python importable: python scripts/py/plotrma-py.py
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
r = m.plot_rma(res, draw=False); save(r, &quot;plotrma&quot;, (9,9))
</code></pre>
<h2 id="figure">Figure</h2>
<figure class="plotfig lesson"><a href="../_static/plots/plotrma-py.png"><img src="../_static/plots/plotrma-py.png" alt="Four-panel default plot of the random-effects fit: forest, funnel, radial and standardised residuals (Python version)" loading="lazy"></a><figcaption>Four-panel default plot of the random-effects fit. Click for the full-size image.</figcaption></figure>
<h2 id="how-to-read-this">How to read this</h2><p>Look at whether the four views tell the same story: a pooled effect below zero on the log scale, some spread, and no strong asymmetry or outliers.</p>
<h2 id="related-reference-pages">Related reference pages</h2><ul><li><a href="../reference/plot_rma.html"><code>plot_rma</code></a></li></ul>
```
