# Forest plot with count columns and heterogeneity

```{raw} html
<p class="crumb"><a href="../plots.html">Plots</a> / Forest plot with count columns and heterogeneity</p>
<p class="badge-line">Checked against R metafor 5.3-4 by eye, not by numbers: the Python and R figures were put side by side and no values were extracted. <a href="../r-check/plots/forest-het.html">Details</a></p>
<h2 id="what-it-shows">What it shows</h2><p>Forest plot of 13 BCG vaccine trials with the trial counts in four columns, TB cases (TB+) and non-cases (TB-) under the group headings Vaccinated and Control, and a line under the pooled row that reports Q, I-squared and tau-squared. Random-effects model fitted by REML; the axis shows risk ratios on a log scale.</p>
<p class="small">Function: <code>forest</code>. Data: <code>dat.bcg</code>, 13 trials, log risk ratio, random-effects model fitted by REML.</p>
<h2 id="figure">Figure</h2>
<figure class="plotfig lesson"><a href="../_static/plots/forest-het-py.png"><img src="../_static/plots/forest-het-py.png" alt="Forest plot of thirteen trials listed by author and year, each with a square and a horizontal interval around a vertical line at 1. Four columns of counts, two headed Vaccinated and two headed Control, sit between the labels and the plot. A diamond at the bottom lies to the left of the line, and a text line below it gives the heterogeneity statistics. (Python version)" loading="lazy"></a><figcaption>Forest plot with count columns and heterogeneity. Click for the full-size image.</figcaption></figure>
<h2 id="code">Code</h2>
<pre><code># forest-het: forest plot with count columns and a heterogeneity line
# Canvas: 9 x 7 in at 200 dpi = 1800 x 1400 px. Output: img/py/forest-het-py.png
# Run from the folder that holds img/ and scripts/, with the metafor package for Python importable: python scripts/py/forest-het-py.py
import os, numpy as np
import matplotlib; matplotlib.use(&quot;Agg&quot;)
import matplotlib.pyplot as plt
import metafor as m
from metafor.plot_render import render
from textstyle import restyle
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), &quot;..&quot;, &quot;..&quot;))
d   = m.load_dataset(&quot;dat.bcg&quot;)
dat = m.escalc(measure=&quot;RR&quot;, ai=d[&quot;tpos&quot;], bi=d[&quot;tneg&quot;], ci=d[&quot;cpos&quot;], di=d[&quot;cneg&quot;], data=d)
slab = [f&quot;{a}, {int(y)}&quot; for a, y in zip(d[&quot;author&quot;], d[&quot;year&quot;])]
res = m.rma(dat[&quot;yi&quot;], dat[&quot;vi&quot;], method=&quot;REML&quot;, slab=slab)
def save(r, pid, size):
    fig, ax = render(r[&quot;trace&quot;], figsize=size); fig.set_size_inches(*size)
    restyle(ax, r[&quot;trace&quot;], cex=0.75)      # bold headers and cex-scaled tick labels, as in R (see textstyle.py)
    os.makedirs(os.path.join(ROOT, &quot;img&quot;, &quot;py&quot;), exist_ok=True)
    fig.savefig(os.path.join(ROOT, &quot;img&quot;, &quot;py&quot;, f&quot;{pid}-py.png&quot;), dpi=200); plt.close(fig)
r = m.forest(res, atransf=np.exp, at=np.log([0.05,0.25,1,4]), xlim=(-16,6), ylim=(-3,17), top=4, xlab=&quot;Risk Ratio&quot;,
             ilab=np.column_stack([d.tpos,d.tneg,d.cpos,d.cneg]), ilab_lab=[&quot;TB+&quot;,&quot;TB-&quot;,&quot;TB+&quot;,&quot;TB-&quot;],
             ilab_xpos=[-9.5,-8,-6,-4.5], cex=0.75, header=[&quot;Author(s) and Year&quot;, &quot;Risk Ratio [95% CI]&quot;],
             mlab=&quot;RE Model&quot;, draw=False)
# group headings over the two pairs of count columns (row 16, above the column headers)
r[&quot;trace&quot;].text([-8.75,-5.25], 16, [&quot;Vaccinated&quot;,&quot;Control&quot;], font=2, cex=0.75)
# heterogeneity statistics, written under the pooled row from the fitted model
het = &quot;Q = %.2f, df = %d, p &lt; 0.0001; I2 = %.1f%%; tau2 = %.4f&quot; % (res.QE, res.k - 1, res.I2, res.tau2)
r[&quot;trace&quot;].text(-16, -2.2, het, pos=4, cex=0.75)
save(r, &quot;forest-het&quot;, (9,7))
</code></pre>
<h2 id="how-to-read-this">How to read this</h2><p>Look at the heterogeneity line under the pooled row: a large Q and an I^2 near 92% say that the trials disagree far more than chance allows.</p>
<h2 id="related-reference-pages">Related reference pages</h2><ul><li><a href="../reference/forest.html"><code>forest</code></a></li><li><a href="../reference/escalc.html"><code>escalc</code></a></li><li><a href="../reference/rma.html"><code>rma</code></a></li></ul>
```
