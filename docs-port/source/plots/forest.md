# Forest plot

```{raw} html
<p class="crumb"><a href="../plots.html">Plots</a> / Forest plot</p>
<p class="badge-line">Checked against R metafor 5.3-4 by eye, not by numbers: the Python and R figures were put side by side and no values were extracted. <a href="../r-check/plots/forest.html">Details</a></p>
<h2 id="what-it-shows">What it shows</h2><p>One row per trial with its risk ratio and 95% confidence interval, and the random-effects pooled estimate as a diamond at the bottom. Trial counts sit in columns beside the intervals.</p>
<p class="small">Function: <code>forest</code>. Data: <code>dat.bcg</code>, 13 trials, log risk ratio, random-effects model fitted by REML.</p>
<h2 id="figure">Figure</h2>
<figure class="plotfig lesson"><a href="../_static/plots/forest-py.png"><img src="../_static/plots/forest-py.png" alt="Forest plot of 13 BCG trials: risk ratios with 95% confidence intervals, count columns, and a pooled diamond below 1 (Python version)" loading="lazy"></a><figcaption>Forest plot of 13 BCG trials. Click for the full-size image.</figcaption></figure>
<h2 id="code">Code</h2>
<pre><code># forest: Forest plot of 13 BCG trials
# Canvas: 9 x 7 in at 200 dpi = 1800 x 1400 px. Output: img/py/forest-py.png
# Run from the folder that holds img/ and scripts/, with the metafor package for Python importable: python scripts/py/forest-py.py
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
r = m.forest(res, atransf=np.exp, at=np.log([0.05,0.25,1,4]), xlim=(-16,6),
             ilab=np.column_stack([d.tpos,d.tneg,d.cpos,d.cneg]), ilab_lab=[&quot;TB+&quot;,&quot;TB-&quot;,&quot;TB+&quot;,&quot;TB-&quot;],
             ilab_xpos=[-9.5,-8,-6,-4.5], cex=0.75, header=[&quot;Author(s) and Year&quot;, &quot;Risk Ratio [95% CI]&quot;], mlab=&quot;RE Model&quot;, xlab=&quot;Risk Ratio&quot;, draw=False)
save(r, &quot;forest&quot;, (9,7))
</code></pre>
<h2 id="how-to-read-this">How to read this</h2><p>Look at whether the intervals cross the line at 1 (no effect) and how widely the trial estimates spread around the diamond.</p>
<h2 id="related-reference-pages">Related reference pages</h2><ul><li><a href="../reference/forest.html"><code>forest</code></a></li><li><a href="../reference/addpoly.html"><code>addpoly</code></a></li><li>Wolfgang Viechtbauer's own page on this plot, with his code and discussion: <a href="https://www.metafor-project.org/doku.php/plots:forest_plot">metafor project, forest plot</a>.</li></ul>
```
