# Forest plot with subgroups

```{raw} html
<p class="crumb"><a href="../plots.html">Plots</a> / Forest plot with subgroups</p>
<p class="badge-line">Checked against R metafor 5.3-4 by eye, not by numbers: the Python and R figures were put side by side and no values were extracted. <a href="../r-check/plots/forest-subgroups.html">Details</a></p>
<h2 id="what-it-shows">What it shows</h2><p>Forest plot of the BCG trials grouped by method of allocation (systematic, random, alternate). Each group has its own random-effects summary diamond, below them sits the overall summary, and the last line reports the test for differences between groups (QM, two degrees of freedom for three groups).</p>
<p class="small">Function: <code>forest</code>. Data: <code>dat.bcg</code>, 13 trials grouped by allocation method, one random-effects fit (REML) per group and a meta-regression on the group for the test.</p>
<h2 id="code">Code</h2>
<pre><code># forest-subgroups: forest plot by allocation method with subgroup summaries
# Canvas: 9 x 9 in at 200 dpi = 1800 x 1800 px. Output: img/py/forest-subgroups-py.png
# Run from the folder that holds img/ and scripts/, with the metafor package for Python importable: python scripts/py/forest-subgroups-py.py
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
# groups sorted alphabetically (alternate, random, systematic); rows count upward from the bottom
alloc = np.asarray(d[&quot;alloc&quot;]); grp = sorted(set(alloc)); code = np.array([grp.index(a) for a in alloc], float)
rows = list(range(3,5)) + list(range(8,15)) + list(range(18,22))
r = m.forest(res, atransf=np.exp, at=np.log([0.05,0.25,1,4]), xlim=(-8,5), ylim=(-3,25), xlab=&quot;Risk Ratio&quot;, addfit=False,
             order=code, rows=rows, cex=0.75, header=[&quot;Author(s) and Year&quot;, &quot;Risk Ratio [95% CI]&quot;], psize=1, draw=False)
tr = r[&quot;trace&quot;]
poly_rows = [2, 7, 17]; head_rows = [5, 15, 22]
for i, g in enumerate(grp):
    fit = m.rma(dat[&quot;yi&quot;], dat[&quot;vi&quot;], method=&quot;REML&quot;, slab=slab, subset=(alloc == g))
    m.addpoly(fit, row=poly_rows[i], mlab=&quot;RE Model (k = %d)&quot; % fit.k, cex=0.75, trace=tr, draw=False)
    tr.text(-8, head_rows[i], g[0].upper() + g[1:] + &quot; allocation&quot;, pos=4, font=4, cex=0.75)
m.addpoly(res, row=-0.5, mlab=&quot;All trials (RE Model)&quot;, cex=0.75, trace=tr, draw=False)
mod = m.rma(dat[&quot;yi&quot;], dat[&quot;vi&quot;], mods=np.column_stack([(code == 1), (code == 2)]).astype(float), method=&quot;REML&quot;)
tr.text(-8, -1.9, &quot;Test for subgroup differences: QM(df = %d) = %.2f, p = %.2f&quot; % (int(np.atleast_1d(mod.QMdf)[0]), mod.QM, mod.QMp), pos=4, cex=0.75)
save(r, &quot;forest-subgroups&quot;, (9,9))
</code></pre>
<h2 id="figure">Figure</h2>
<figure class="plotfig lesson"><a href="../_static/plots/forest-subgroups-py.png"><img src="../_static/plots/forest-subgroups-py.png" alt="Forest plot with three labelled blocks of trials. Each block ends in a diamond for that group. Below the blocks a separate diamond marks all trials together, and a line of text reports a test of subgroup differences that is not significant. (Python version)" loading="lazy"></a><figcaption>Forest plot with subgroups. Click for the full-size image.</figcaption></figure>
<h2 id="how-to-read-this">How to read this</h2><p>Look at how far apart the group diamonds sit and at the test line: here the groups do not differ clearly (p = 0.41).</p>
<h2 id="related-reference-pages">Related reference pages</h2><ul><li><a href="../reference/forest.html"><code>forest</code></a></li><li><a href="../reference/addpoly.html"><code>addpoly</code></a></li><li><a href="../reference/rma.html"><code>rma</code></a></li><li>Wolfgang Viechtbauer's own page on this plot, with his code and discussion: <a href="https://www.metafor-project.org/doku.php/plots:forest_plot_with_subgroups">metafor project, forest plot with subgroups</a>.</li></ul>
```
