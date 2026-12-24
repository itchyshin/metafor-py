# Forest plot with superscript reference numbers

```{raw} html
<p class="crumb"><a href="../plots.html">Plots</a> / Forest plot with superscript reference numbers</p>
<p class="badge-line">Checked against R metafor 5.3-4 by eye, not by numbers: the Python and R figures were put side by side and no values were extracted. <a href="../r-check/plots/forest-superscript.html">Details</a></p>
<h2 id="what-it-shows">What it shows</h2><p>Forest plot of the 13 BCG trials with the trial number written as a superscript after each author name, for example a reference number that points to a reference list. The pooled row keeps its plain label, RE Model. The labels give the author names only, without the year.</p>
<p class="small">Function: <code>forest</code>. Data: <code>dat.bcg</code>, 13 trials, log risk ratio, random-effects model fitted by REML.</p>
<h2 id="figure">Figure</h2>
<figure class="plotfig lesson"><a href="../_static/plots/forest-superscript-py.png"><img src="../_static/plots/forest-superscript-py.png" alt="Forest plot with thirteen study labels of the form author name followed by a small raised number, squares with horizontal intervals, and a diamond at the bottom left of the line at 1. (Python version)" loading="lazy"></a><figcaption>Forest plot with superscript reference numbers. Click for the full-size image.</figcaption></figure>
<h2 id="code">Code</h2>
<pre><code># forest-superscript: reference numbers as superscripts on study labels
# Canvas: 9 x 7 in at 200 dpi = 1800 x 1400 px. Output: img/py/forest-superscript-py.png
# Run from the folder that holds img/ and scripts/, with the metafor package for Python importable: python scripts/py/forest-superscript-py.py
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
# matplotlib mathtext stands in for R&#x27;s plotmath: &quot;Aronson$^{1}$&quot;
slab_ref = [r&quot;%s$^{%d}$&quot; % (a, t) for a, t in zip(d[&quot;author&quot;], d[&quot;trial&quot;])]
res_ref = m.rma(dat[&quot;yi&quot;], dat[&quot;vi&quot;], method=&quot;REML&quot;, slab=slab_ref)
r = m.forest(res_ref, atransf=np.exp, at=np.log([0.05,0.25,1,4]), xlim=(-8,5), xlab=&quot;Risk Ratio&quot;,
             cex=0.75, header=[&quot;Trial (reference number)&quot;, &quot;Risk Ratio [95% CI]&quot;], mlab=&quot;RE Model&quot;, draw=False)
save(r, &quot;forest-superscript&quot;, (9,7))
</code></pre>
<h2 id="how-to-read-this">How to read this</h2><p>Look at the study labels: each author name carries a raised number, as a reference number in a paper would.</p>
<h2 id="related-reference-pages">Related reference pages</h2><ul><li><a href="../reference/forest.html"><code>forest</code></a></li><li><a href="../reference/rma.html"><code>rma</code></a></li><li>Wolfgang Viechtbauer's own page on this plot, with his code and discussion: <a href="https://www.metafor-project.org/doku.php/plots:forest_plot_with_superscripts">metafor project, forest plot with superscript reference numbers</a>.</li></ul>
```
