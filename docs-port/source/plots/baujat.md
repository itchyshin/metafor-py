# Baujat plot

```{raw} html
<p class="crumb"><a href="../plots.html">Plots</a> / Baujat plot</p>
<p class="badge-line">Checked against R metafor 5.3-4 by eye, not by numbers: the Python and R figures were put side by side and no values were extracted. <a href="../r-check/plots/baujat.html">Details</a></p>
<h2 id="what-it-shows">What it shows</h2><p>Each trial&#x27;s contribution to heterogeneity (horizontal axis) against its influence on the pooled result (vertical axis).</p>
<p class="small">Function: <code>baujat</code>. Data: <code>dat.bcg</code>, 13 trials, log risk ratio, random-effects model fitted by REML.</p>
<h2 id="figure">Figure</h2>
<figure class="plotfig lesson"><a href="../_static/plots/baujat-py.png"><img src="../_static/plots/baujat-py.png" alt="Baujat plot of 13 BCG trials: squared Pearson residual against influence on the overall result, points labelled by trial number (Python version)" loading="lazy"></a><figcaption>Baujat plot of 13 BCG trials. Click for the full-size image.</figcaption></figure>
<h2 id="code">Code</h2>
<pre><code># baujat: Baujat plot
# Canvas: 9 x 7.5 in at 200 dpi = 1800 x 1500 px. Output: img/py/baujat-py.png
# Run from the folder that holds img/ and scripts/, with the metafor package for Python importable: python scripts/py/baujat-py.py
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
r = m.baujat(res, draw=False); save(r, &quot;baujat&quot;, (9,7.5))
</code></pre>
<h2 id="how-to-read-this">How to read this</h2><p>Look at the upper right corner: trials there drive both the heterogeneity and the result.</p>
<h2 id="related-reference-pages">Related reference pages</h2><ul><li><a href="../reference/baujat.html"><code>baujat</code></a></li><li>Wolfgang Viechtbauer's own page on this plot, with his code and discussion: <a href="https://www.metafor-project.org/doku.php/plots:baujat_plot">metafor project, baujat plot</a>.</li></ul>
```
