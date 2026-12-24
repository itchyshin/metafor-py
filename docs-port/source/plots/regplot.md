# Bubble plot of a meta-regression

```{raw} html
<p class="crumb"><a href="../plots.html">Plots</a> / Bubble plot of a meta-regression</p>
<p class="badge-line">Checked against R metafor 5.3-4 by eye, not by numbers: the Python and R figures were put side by side and no values were extracted. <a href="../r-check/plots/regplot.html">Details</a></p>
<h2 id="what-it-shows">What it shows</h2><p>The fitted meta-regression line of log risk ratio on absolute latitude, with its confidence band and one bubble per trial sized by weight.</p>
<p class="small">Function: <code>regplot</code>. Data: <code>dat.bcg</code>, 13 trials, log risk ratio, random-effects model fitted by REML.</p>
<h2 id="figure">Figure</h2>
<figure class="plotfig lesson"><a href="../_static/plots/regplot-py.png"><img src="../_static/plots/regplot-py.png" alt="Bubble plot of the meta-regression of log risk ratio on absolute latitude, with confidence band and weighted bubbles (Python version)" loading="lazy"></a><figcaption>Bubble plot of a meta-regression. Click for the full-size image.</figcaption></figure>
<h2 id="code">Code</h2>
<pre><code># regplot: Meta-regression of log risk ratio on absolute latitude
# Canvas: 9 x 7.5 in at 200 dpi = 1800 x 1500 px. Output: img/py/regplot-py.png
# Run from the folder that holds img/ and scripts/, with the metafor package for Python importable: python scripts/py/regplot-py.py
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
res_mod = m.rma(dat[&quot;yi&quot;], dat[&quot;vi&quot;], mods=np.asarray(d[&quot;ablat&quot;]), method=&quot;REML&quot;)
# mod=2: design-matrix columns count the intercept as column 1, so ablat is column 2
r = m.regplot(res_mod, mod=2, xlab=&quot;Absolute Latitude&quot;, ylab=&quot;Risk Ratio (log scale)&quot;, xlim=(10,60), predlim=(10,60), refline=0,
              atransf=np.exp, at=np.log(np.arange(0.2,1.61,0.2)), digits=1, draw=False)
save(r, &quot;regplot&quot;, (9,7.5))
</code></pre>
<h2 id="how-to-read-this">How to read this</h2><p>Look for a clear slope (stronger effect away from the equator) and for bubbles far from the line.</p>
<h2 id="related-reference-pages">Related reference pages</h2><ul><li><a href="../reference/regplot.html"><code>regplot</code></a></li><li><a href="../reference/points_regplot.html"><code>points_regplot</code></a></li><li>Wolfgang Viechtbauer's own page on this plot, with his code and discussion: <a href="https://www.metafor-project.org/doku.php/plots:meta_analytic_scatterplot">metafor project, bubble plot of a meta-regression</a>.</li></ul>
```
