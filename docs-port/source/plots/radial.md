# Radial (Galbraith) plot

```{raw} html
<p class="crumb"><a href="../plots.html">Plots</a> / Radial (Galbraith) plot</p>
<p class="badge-line">Checked against R metafor 5.3-4 by eye, not by numbers: the Python and R figures were put side by side and no values were extracted. <a href="../r-check/plots/radial.html">Details</a></p>
<h2 id="what-it-shows">What it shows</h2><p>Each trial&#x27;s standardised effect against its precision. The slope of the line from the origin is the pooled estimate, and a band of plus or minus 2 around it marks the usual range.</p>
<p class="small">Function: <code>radial</code>. Data: <code>dat.bcg</code>, 13 trials, log risk ratio, random-effects model fitted by REML.</p>
<h2 id="code">Code</h2>
<pre><code># radial: Radial (Galbraith) plot
# Canvas: 9 x 9 in at 200 dpi = 1800 x 1800 px. Output: img/py/radial-py.png
# Run from the folder that holds img/ and scripts/, with the metafor package for Python importable: python scripts/py/radial-py.py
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
r = m.radial(res, draw=False); save(r, &quot;radial&quot;, (9,9))
</code></pre>
<h2 id="figure">Figure</h2>
<figure class="plotfig lesson"><a href="../_static/plots/radial-py.png"><img src="../_static/plots/radial-py.png" alt="Radial (Galbraith) plot of 13 BCG trials with a fitted line, a band of plus or minus 2, and an arc scale of effect sizes (Python version)" loading="lazy"></a><figcaption>Radial (Galbraith) plot. Click for the full-size image.</figcaption></figure>
<h2 id="how-to-read-this">How to read this</h2><p>Look for points well outside the band, which flag trials that do not fit the pooled estimate.</p>
<h2 id="related-reference-pages">Related reference pages</h2><ul><li><a href="../reference/radial.html"><code>radial</code></a></li><li>Wolfgang Viechtbauer's own page on this plot, with his code and discussion: <a href="https://www.metafor-project.org/doku.php/plots:radial_plot">metafor project, radial (galbraith) plot</a>.</li></ul>
```
