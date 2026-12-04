# Wald and exact confidence intervals for the BCG odds ratios

```{raw} html
<p class="crumb"><a href="../plots.html">Plots</a> / Wald and exact confidence intervals for the BCG odds ratios</p>
<p class="badge-line">Checked against R metafor 5.3-4 by eye, not by numbers: the Python and R figures were put side by side and no values were extracted. <a href="../r-check/plots/exact-ci.html">Details</a></p>
<h2 id="what-it-shows">What it shows</h2><p>Odds ratios from 13 BCG trials, each drawn twice: a black square with the usual Wald interval (log odds ratio plus or minus 1.96 standard errors) and a red dot with the exact conditional interval, the one behind Fisher&#x27;s exact test, which uses the conditional maximum likelihood estimate. The diamond at the bottom is the random-effects pooled odds ratio from the Wald-based REML fit. The scale is logarithmic.</p>
<p class="small">Function: <code>forest</code>. Data: <code>dat.bcg</code>, 13 trials, log odds ratio, Wald and exact intervals, random-effects model fitted by REML.</p>
<h2 id="code">Code</h2>
<pre><code># exact-ci: Forest plot comparing Wald and exact (conditional) 95% intervals for the BCG odds ratios
# Canvas: 9 x 9 in at 200 dpi = 1800 x 1800 px (26 rows). Output: img/py/exact-ci-py.png
# Run from the folder that holds img/ and scripts/, with the metafor package for Python importable: python scripts/py/exact-ci-py.py
import os, numpy as np
import matplotlib; matplotlib.use(&quot;Agg&quot;)
import matplotlib.pyplot as plt
from scipy.stats.contingency import odds_ratio
import metafor as m
from metafor.plot_render import render
from textstyle import restyle
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), &quot;..&quot;, &quot;..&quot;))
def save(r, pid, size):
    fig, ax = render(r[&quot;trace&quot;], figsize=size); fig.set_size_inches(*size)
    restyle(ax, r[&quot;trace&quot;], cex=0.65)      # bold headers and cex-scaled tick labels, as in R (see textstyle.py)
    os.makedirs(os.path.join(ROOT, &quot;img&quot;, &quot;py&quot;), exist_ok=True)
    fig.savefig(os.path.join(ROOT, &quot;img&quot;, &quot;py&quot;, f&quot;{pid}-py.png&quot;), dpi=200); plt.close(fig)
d   = m.load_dataset(&quot;dat.bcg&quot;)
dat = m.escalc(measure=&quot;OR&quot;, ai=d[&quot;tpos&quot;], bi=d[&quot;tneg&quot;], ci=d[&quot;cpos&quot;], di=d[&quot;cneg&quot;], data=d)
yi, vi = np.asarray(dat[&quot;yi&quot;], float), np.asarray(dat[&quot;vi&quot;], float)
k = len(yi)
# exact conditional estimate and interval for each trial&#x27;s odds ratio (conditional MLE, as in Fisher&#x27;s exact test)
ex = []
for i in range(k):
    t = [[int(d[&quot;tpos&quot;][i]), int(d[&quot;tneg&quot;][i])], [int(d[&quot;cpos&quot;][i]), int(d[&quot;cneg&quot;][i])]]
    o = odds_ratio(t, kind=&quot;conditional&quot;); ci = o.confidence_interval(0.95)
    ex.append(np.log([o.statistic, ci.low, ci.high]))
ex = np.array(ex)
res = m.rma(yi, vi, method=&quot;REML&quot;)                                      # Wald-based random-effects fit
rw = 3 * np.arange(k, 0, -1) + 2                                        # Wald row of each trial
re = rw - 1                                                             # exact row of each trial
lab = [f&quot;{a}, {int(y)}&quot; for a, y in zip(d[&quot;author&quot;], d[&quot;year&quot;])]
slab = [f&quot;{s} (Wald)&quot; for s in lab] + [f&quot;{s} (exact)&quot; for s in lab]
z = 1.959963984540054
colr = [&quot;black&quot;] * k + [&quot;firebrick&quot;] * k
r = m.forest(np.concatenate([yi, ex[:, 0]]), ci_lb=np.concatenate([yi - z * np.sqrt(vi), ex[:, 1]]),
             ci_ub=np.concatenate([yi + z * np.sqrt(vi), ex[:, 2]]), rows=np.concatenate([rw, re]), slab=slab,
             ylim=(0, 45), xlim=(-9, 6), atransf=np.exp, at=np.log([0.05, 0.25, 1, 4, 16]),
             pch=[15] * k + [19] * k, psize=1, col=colr, colci=colr, cex=0.65,
             header=[&quot;Author(s) and Year&quot;, &quot;Odds Ratio [95% CI]&quot;], xlab=&quot;Odds Ratio (log scale)&quot;, refline=0, draw=False)
m.addpoly(res, row=1.5, mlab=&quot;RE Model (Wald)&quot;, atransf=np.exp, cex=0.65, trace=r[&quot;trace&quot;], draw=False)
save(r, &quot;exact-ci&quot;, (9, 9))
</code></pre>
<h2 id="figure">Figure</h2>
<figure class="plotfig lesson"><a href="../_static/plots/exact-ci-py.png"><img src="../_static/plots/exact-ci-py.png" alt="Thirteen pairs of horizontal intervals on a log odds-ratio axis. In each pair the upper black interval (Wald) and the lower red interval (exact) are centred on nearly the same point, and the red one is a little wider, clearly so for the trials with few events and for one small trial whose red interval extends from 0.30 to about 10. The red interval of Rosenthal et al, 1960 runs past the left end of the axis and ends in an arrow. A black diamond at the bottom, left of the dotted line at 1, shows the pooled odds ratio of about 0.47. (Python version)" loading="lazy"></a><figcaption>Wald and exact confidence intervals for the BCG odds ratios. Click for the full-size image.</figcaption></figure>
<h2 id="how-to-read-this">How to read this</h2><p>What to look for: that the two kinds of interval nearly coincide when events are plentiful, and that the exact interval is wider (and not symmetric on the log scale) for small trials.</p>
<h2 id="related-reference-pages">Related reference pages</h2><ul><li><a href="../reference/forest.html"><code>forest</code></a></li><li><a href="../reference/addpoly.html"><code>addpoly</code></a></li><li><a href="../reference/escalc.html"><code>escalc</code></a></li><li><a href="../reference/rma.html"><code>rma</code></a></li><li>Wolfgang Viechtbauer's own page on this plot, with his code and discussion: <a href="https://www.metafor-project.org/doku.php/tips:forest_plot_with_exact_cis">metafor project, wald and exact confidence intervals for the bcg odds ratios</a>.</li></ul>
```
