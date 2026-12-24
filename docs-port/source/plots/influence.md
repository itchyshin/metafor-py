# Influence diagnostics

```{raw} html
<p class="crumb"><a href="../plots.html">Plots</a> / Influence diagnostics</p>
<p class="badge-line">Checked against R metafor 5.3-4 by eye, not by numbers: the Python and R figures were put side by side and no values were extracted. <a href="../r-check/plots/influence.html">Details</a></p>
<h2 id="what-it-shows">What it shows</h2><p>Eight panels with one value per trial: studentised residual, DFFITS, Cook&#x27;s distance, covariance ratio, tau squared without the trial, Q without the trial, hat value and weight.</p>
<p class="small">Function: <code>plot_infl</code>. Data: <code>dat.bcg</code>, 13 trials, log risk ratio, random-effects model fitted by REML.</p>
<h2 id="figure">Figure</h2>
<figure class="plotfig lesson"><a href="../_static/plots/influence-py.png"><img src="../_static/plots/mid/influence-py.png" alt="Eight-panel influence diagnostics for the 13 BCG trials: rstudent, dffits, cook.d, cov.r, tau2.del, QE.del, hat and weight (Python version)" loading="lazy"></a><figcaption>Eight-panel influence diagnostics for the 13 BCG trials. Click for the full-size image.</figcaption></figure>
<h2 id="code">Code</h2>
<pre><code># influence: Leave-one-out influence diagnostics
# Canvas: 9 x 18 in at 200 dpi = 1800 x 3600 px. Output: img/py/influence-py.png
# Run from the folder that holds img/ and scripts/, with the metafor package for Python importable: python scripts/py/influence-py.py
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
r = m.plot_infl(m.influence(res), draw=False); save(r, &quot;influence&quot;, (9,18))
</code></pre>
<h2 id="how-to-read-this">How to read this</h2><p>Look for trials that stand out in several panels at once, and for points beyond the dotted cut-offs.</p>
<h2 id="related-reference-pages">Related reference pages</h2><ul><li><a href="../reference/plot_infl.html"><code>plot_infl</code></a></li><li><a href="../reference/influence.html"><code>influence</code></a></li><li>Wolfgang Viechtbauer's own page on this plot, with his code and discussion: <a href="https://www.metafor-project.org/doku.php/plots:plot_of_influence_diagnostics">metafor project, influence diagnostics</a>.</li></ul>
```
