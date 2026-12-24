# Funnel plot

```{raw} html
<p class="crumb"><a href="../plots.html">Plots</a> / Funnel plot</p>
<p class="badge-line">Checked against R metafor 5.3-4 by eye, not by numbers: the Python and R figures were put side by side and no values were extracted. <a href="../r-check/plots/funnel.html">Details</a></p>
<h2 id="what-it-shows">What it shows</h2><p>Each trial&#x27;s log risk ratio against its standard error, with shaded bands for the p-value regions around the null effect. The standard error axis runs downward so precise trials sit at the top.</p>
<p class="small">Function: <code>funnel</code>. Data: <code>dat.bcg</code>, 13 trials, log risk ratio, random-effects model fitted by REML.</p>
<h2 id="figure">Figure</h2>
<figure class="plotfig lesson"><a href="../_static/plots/funnel-py.png"><img src="../_static/plots/funnel-py.png" alt="Funnel plot of 13 BCG trials: log risk ratio against standard error with shaded significance regions (Python version)" loading="lazy"></a><figcaption>Funnel plot of 13 BCG trials. Click for the full-size image.</figcaption></figure>
<h2 id="code">Code</h2>
<pre><code># funnel: Funnel plot with significance contours
# Canvas: 9 x 7.5 in at 200 dpi = 1800 x 1500 px. Output: img/py/funnel-py.png
# Run from the folder that holds img/ and scripts/, with the metafor package for Python importable: python scripts/py/funnel-py.py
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
r = m.funnel(res, level=[90,95,99], shade=[&quot;white&quot;,&quot;gray55&quot;,&quot;gray75&quot;], refline=0, legend=True, yaxis=&quot;sei&quot;, xlab=&quot;Log Risk Ratio&quot;, draw=False)
# Workaround: the recorded legend call stores its plain-text labels under &quot;legend.plain&quot; but the
# renderer reads &quot;legend_plain&quot;, so without this line the legend shows raw expression text.
for c in r[&quot;trace&quot;]:
    if c.get(&quot;fn&quot;) == &quot;legend&quot; and &quot;legend.plain&quot; in c[&quot;args&quot;]:
        c[&quot;args&quot;][&quot;legend_plain&quot;] = c[&quot;args&quot;][&quot;legend.plain&quot;]
save(r, &quot;funnel&quot;, (9,7.5))
</code></pre>
<h2 id="how-to-read-this">How to read this</h2><p>Look for lopsidedness (small studies missing on one side) and for points outside the funnel.</p>
<h2 id="related-reference-pages">Related reference pages</h2><ul><li><a href="../reference/funnel.html"><code>funnel</code></a></li><li>Related page on the same subject: <a href="funnel-plot-with-limit-estimate.html">funnel plot with limit estimate</a>, the funnel plot with the limit estimate (adjusted for small-study effects).</li><li>Wolfgang Viechtbauer's own page on this plot, with his code and discussion: <a href="https://www.metafor-project.org/doku.php/plots:funnel_plot_variations">metafor project, funnel plot</a>.</li></ul>
```
