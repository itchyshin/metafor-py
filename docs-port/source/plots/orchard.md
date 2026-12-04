# Orchard-style forest plot of BCG trials by allocation method

```{raw} html
<p class="crumb"><a href="../plots.html">Plots</a> / Orchard-style forest plot of BCG trials by allocation method</p>
<p class="badge-line">Checked against R metafor 5.3-4 by eye, not by numbers: the Python and R figures were put side by side and no values were extracted. <a href="../r-check/plots/orchard.html">Details</a></p>
<h2 id="what-it-shows">What it shows</h2><p>Risk ratios from 13 BCG vaccine trials, grouped by how participants were allocated (random, alternate, systematic). Each grey dot is one trial, placed at its risk ratio and spread up and down inside its group by a fixed offset so that dots do not overlap; the dots are all the same size and carry no interval. Under each group sits the random-effects pooled risk ratio (REML) as a diamond, with the 95% prediction interval drawn as a dotted line. The scale is logarithmic and the dotted vertical line marks a risk ratio of 1 (no effect).</p>
<p class="small">Function: <code>forest</code>. Data: <code>dat.bcg</code>, 13 trials grouped by allocation method, log risk ratio, one random-effects fit (REML) per group.</p>
<h2 id="code">Code</h2>
<pre><code># orchard: Orchard-style forest plot, BCG trials grouped by allocation method
# Canvas: 9 x 7 in at 200 dpi = 1800 x 1400 px. Output: img/py/orchard-py.png
# Run from the folder that holds img/ and scripts/, with the metafor package for Python importable: python scripts/py/orchard-py.py
import os, numpy as np
import matplotlib; matplotlib.use(&quot;Agg&quot;)
import matplotlib.pyplot as plt
import metafor as m
from metafor.plot_render import render
from textstyle import restyle
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), &quot;..&quot;, &quot;..&quot;))
def save(r, pid, size):
    fig, ax = render(r[&quot;trace&quot;], figsize=size); fig.set_size_inches(*size)
    restyle(ax, r[&quot;trace&quot;], cex=0.85)      # bold headers and cex-scaled tick labels, as in R (see textstyle.py)
    os.makedirs(os.path.join(ROOT, &quot;img&quot;, &quot;py&quot;), exist_ok=True)
    fig.savefig(os.path.join(ROOT, &quot;img&quot;, &quot;py&quot;, f&quot;{pid}-py.png&quot;), dpi=200); plt.close(fig)
d   = m.load_dataset(&quot;dat.bcg&quot;)
dat = m.escalc(measure=&quot;RR&quot;, ai=d[&quot;tpos&quot;], bi=d[&quot;tneg&quot;], ci=d[&quot;cpos&quot;], di=d[&quot;cneg&quot;], data=d)
yi, vi = np.asarray(dat[&quot;yi&quot;], float), np.asarray(dat[&quot;vi&quot;], float)
alloc  = np.asarray(d[&quot;alloc&quot;])
levels = [&quot;random&quot;, &quot;alternate&quot;, &quot;systematic&quot;]
fits   = [m.rma(yi[alloc == a], vi[alloc == a], method=&quot;REML&quot;) for a in levels]
base   = dict(random=15, alternate=8.5, systematic=2)
jit    = ((np.arange(1, len(yi) + 1) * 0.618034) % 1 - 0.5) * 3.2       # fixed jitter, no random numbers
rows   = np.array([base[a] for a in alloc]) + jit
r = m.forest(yi, vi, rows=rows, ylim=(-2.5, 19.5), xlim=(-3.5, 1.5), slab=np.nan, annotate=False,
             atransf=np.exp, at=np.log([0.1, 0.25, 0.5, 1, 2]), header=False, top=2, xlab=&quot;Risk Ratio (log scale)&quot;,
             pch=19, efac=0, colci=[None] * len(yi), psize=1, col=&quot;gray40&quot;, cex=0.85, refline=0, draw=False)
tr = r[&quot;trace&quot;]
for a, f in zip(levels, fits):
    m.addpoly(f, row=base[a] - 2.7, efac=1, addpred=True, predstyle=&quot;line&quot;, atransf=np.exp, cex=0.85,
              annotate=False, mlab=&quot;&quot;, col=&quot;black&quot;, border=&quot;black&quot;, trace=tr, draw=False)
tr.text(-3.5, [base[a] + 2.3 for a in levels], levels, pos=4, font=2, cex=0.85)
tr.text(-3.5, [base[a] - 2.7 for a in levels], [f&quot;pooled, k = {f.k}&quot; for f in fits], pos=4, cex=0.8)
save(r, &quot;orchard&quot;, (9, 7))
</code></pre>
<h2 id="figure">Figure</h2>
<figure class="plotfig lesson"><a href="../_static/plots/orchard-py.png"><img src="../_static/plots/orchard-py.png" alt="Three horizontal bands of grey dots on a log risk-ratio axis, labelled random (7 trials), alternate (2) and systematic (4). Most dots lie to the left of 1, meaning fewer cases among vaccinated participants. Below each band a black diamond shows the pooled estimate. All three diamond centres lie to the left of 1, but the systematic diamond (0.32 to 1.32) crosses 1 and the alternate one ends at 1.01. A wide dotted prediction interval reaches past 1 in all three bands; for the alternate group it rests on only two trials. (Python version)" loading="lazy"></a><figcaption>Orchard-style forest plot of BCG trials by allocation method. Click for the full-size image.</figcaption></figure>
<h2 id="how-to-read-this">How to read this</h2><p>What to look for: how far the group diamonds sit from 1, how much the dots scatter around each diamond, and how much wider the prediction interval is than the diamond.</p>
<h2 id="related-reference-pages">Related reference pages</h2><ul><li><a href="../reference/forest.html"><code>forest</code></a></li><li><a href="../reference/addpoly.html"><code>addpoly</code></a></li><li><a href="../reference/rma.html"><code>rma</code></a></li><li>Related page on the same subject: <a href="forest-plot-orchard-style.html">forest plot orchard style</a>, the step-by-step page that builds the orchard-style forest plot.</li><li>Wolfgang Viechtbauer's own page on this plot, with his code and discussion: <a href="https://www.metafor-project.org/doku.php/plots:forest_plot_orchard_style">metafor project, orchard-style forest plot of bcg trials by allocation method</a>.</li></ul>
```
