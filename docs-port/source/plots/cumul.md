# Cumulative meta-analysis plots

```{raw} html
<p class="crumb"><a href="../plots.html">Plots</a> / Cumulative meta-analysis plots</p>
<p class="badge-line">Checked against R metafor 5.3-4 by eye, not by numbers: the Python and R figures were put side by side and no values were extracted. <a href="../r-check/plots/cumul.html">Details</a></p>
<h2 id="what-it-shows">What it shows</h2><p>The pooled estimate after each trial is added, oldest first. The forest version shows the estimate and interval at each step. The second figure plots the pooled risk ratio against the between-trial variance tau squared along the same path; later steps are darker.</p>
<p class="small">Function: <code>cumul</code>. Data: <code>dat.bcg</code>, 13 trials, log risk ratio, random-effects model fitted by REML.</p>
<h2 id="code">Code</h2>
<h3 id="code-cumul-forest">Cumul forest</h3>
<pre><code># cumul-forest: Cumulative forest plot, trials added in order of year
# Canvas: 9 x 7 in at 200 dpi = 1800 x 1400 px. Output: img/py/cumul-forest-py.png
# Run from the folder that holds img/ and scripts/, with the metafor package for Python importable: python scripts/py/cumul-forest-py.py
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
cu = m.cumul(res, order=np.asarray(d[&quot;year&quot;]))
r = m.forest(cu, xlim=(-4,2), at=np.log([0.125,0.25,0.5,1,2]), atransf=np.exp, digits=(2,3),
             cex=0.85, header=[&quot;Author(s) and Year&quot;, &quot;Risk Ratio [95% CI]&quot;], xlab=&quot;Risk Ratio (log scale)&quot;, draw=False)
save(r, &quot;cumul-forest&quot;, (9,7))
</code></pre>
<h3 id="code-cumul-plot">Cumul plot</h3>
<pre><code># cumul-plot: Cumulative estimate against amount of heterogeneity
# Canvas: 9 x 7.5 in at 200 dpi = 1800 x 1500 px. Output: img/py/cumul-plot-py.png
# Run from the folder that holds img/ and scripts/, with the metafor package for Python importable: python scripts/py/cumul-plot-py.py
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
cu = m.cumul(res, order=np.asarray(d[&quot;year&quot;]))
r = m.plot_cumul(cu, transf=np.exp, xlim=(0.25,0.55), lwd=3, cex=1.3, draw=False); save(r, &quot;cumul-plot&quot;, (9,7.5))
</code></pre>
<h2 id="figure">Figure</h2>
<h3 id="fig-cumul-forest">Cumul forest</h3>
<figure class="plotfig lesson"><a href="../_static/plots/cumul-forest-py.png"><img src="../_static/plots/cumul-forest-py.png" alt="Cumulative forest plot of the BCG trials, trials added in order of year, pooled risk ratio after each addition (Python version)" loading="lazy"></a><figcaption>Cumulative meta-analysis plots. Click for the full-size image.</figcaption></figure>
<h3 id="fig-cumul-plot">Cumul plot</h3>
<figure class="plotfig lesson"><a href="../_static/plots/cumul-plot-py.png"><img src="../_static/plots/cumul-plot-py.png" alt="Path of the cumulative pooled risk ratio against tau squared as BCG trials are added in order of year (Python version)" loading="lazy"></a><figcaption>Cumulative meta-analysis plots. Click for the full-size image.</figcaption></figure>
<h2 id="how-to-read-this">How to read this</h2><p>Look at where the estimate settles, whether later trials move it or only narrow the interval, and whether the path in the second figure stabilises.</p>
<h2 id="related-reference-pages">Related reference pages</h2><ul><li><a href="../reference/cumul.html"><code>cumul</code></a></li><li><a href="../reference/plot_cumul.html"><code>plot_cumul</code></a></li><li><a href="../reference/forest.html"><code>forest</code></a></li><li>Wolfgang Viechtbauer's own page on this plot, with his code and discussion: <a href="https://www.metafor-project.org/doku.php/plots:cumulative_forest_plot">metafor project, cumulative meta-analysis plots</a>.</li></ul>
```
