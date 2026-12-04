# Forest plot with the annotation column moved

```{raw} html
<p class="crumb"><a href="../plots.html">Plots</a> / Forest plot with the annotation column moved</p>
<p class="badge-line">Checked against R metafor 5.3-4 by eye, not by numbers: the Python and R figures were put side by side and no values were extracted. <a href="../r-check/plots/forest-textpos.html">Details</a></p>
<h2 id="what-it-shows">What it shows</h2><p>Forest plot of the 13 BCG trials with the annotation column (risk ratio and interval) moved from the right edge to a position next to the count columns, so the plot panel takes the right edge of the figure. The <code>textpos</code> argument sets where the study labels and the annotation column are placed; the right plot limit is lowered to match, and the panel keeps about the same width as in a forest plot with the column on the right. The count columns are TB cases (TB+) and non-cases (TB-) under the group headings Vaccinated and Control.</p>
<p class="small">Function: <code>forest</code>. Data: <code>dat.bcg</code>, 13 trials, log risk ratio, random-effects model fitted by REML.</p>
<h2 id="code">Code</h2>
<pre><code># forest-textpos: forest plot with the annotation column moved
# Canvas: 9 x 7 in at 200 dpi = 1800 x 1400 px. Output: img/py/forest-textpos-py.png
# Run from the folder that holds img/ and scripts/, with the metafor package for Python importable: python scripts/py/forest-textpos-py.py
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
r = m.forest(res, atransf=np.exp, at=np.log([0.05,0.25,1,4]), xlim=(-20,2), top=4, xlab=&quot;Risk Ratio&quot;,
             ilab=np.column_stack([d.tpos,d.tneg,d.cpos,d.cneg]), ilab_lab=[&quot;TB+&quot;,&quot;TB-&quot;,&quot;TB+&quot;,&quot;TB-&quot;],
             ilab_xpos=[-14,-12.5,-10.5,-9], textpos=(-20,-4), cex=0.75,
             header=[&quot;Author(s) and Year&quot;, &quot;Risk Ratio [95% CI]&quot;], mlab=&quot;RE Model&quot;, draw=False)
# group headings over the two pairs of count columns (row k + 3, above the column headers)
r[&quot;trace&quot;].text([-13.25,-9.75], res.k + 3, [&quot;Vaccinated&quot;,&quot;Control&quot;], font=2, cex=0.75)
save(r, &quot;forest-textpos&quot;, (9,7))
</code></pre>
<h2 id="figure">Figure</h2>
<figure class="plotfig lesson"><a href="../_static/plots/forest-textpos-py.png"><img src="../_static/plots/forest-textpos-py.png" alt="Forest plot with study labels on the left, four columns of counts headed Vaccinated and Control, then a column of risk ratios with intervals, and the plot panel with squares and intervals on the right. A diamond at the bottom lies left of the vertical line at 1. (Python version)" loading="lazy"></a><figcaption>Forest plot with the annotation column moved. Click for the full-size image.</figcaption></figure>
<h2 id="how-to-read-this">How to read this</h2><p>Look at the layout: all text sits on the left and the plot panel takes the right edge.</p>
<h2 id="related-reference-pages">Related reference pages</h2><ul><li><a href="../reference/forest.html"><code>forest</code></a></li><li><a href="../reference/rma.html"><code>rma</code></a></li><li>Wolfgang Viechtbauer's own page on this plot, with his code and discussion: <a href="https://www.metafor-project.org/doku.php/plots:forest_plot_with_textpos">metafor project, forest plot with the annotation column moved</a>.</li></ul>
```
