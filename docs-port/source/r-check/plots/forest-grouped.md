# Figures checked against R: Forest plot of many estimates per study

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Forest plot of many estimates per study</p>
<p>This page is for readers who want to see the Python figure beside the R figure for the forest plot of many estimates per study. The lesson shows the Python figure only. <a href="../../plots/forest-grouped.html">Back to the lesson: Forest plot of many estimates per study</a>.</p>
<h2 id="what-it-shows">What it shows</h2><p>Forest plot of 100 standardised mean differences from 17 studies (data set <code>dat.assink2016</code>), one row per estimate and one band of rows per study, with alternating grey and black to separate studies. The diamond at the bottom is the pooled estimate from a multilevel random-effects model (effect sizes nested in studies, sampling covariance built with a correlation of 0.6).</p><p>Look at how much the estimates vary within a study compared with between studies.</p>
<p class="small">Function: <code>forest</code> in Python; <code>forest.default</code> in R. Data: <code>dat.assink2016</code>, 100 standardised mean differences from 17 studies, multilevel model (<code>rma_mv</code>) with sampling covariances from <code>vcalc</code> (correlation 0.6).</p>
<p class="small">R's own page for this plot, with its code and discussion: <a href="https://www.metafor-project.org/doku.php/plots:forest_plot_with_grouped_estimates">metafor project, forest plot of many estimates per study</a>.</p>
<h2 id="figure">Figure</h2>
<div class="plotrow"><figure class="plotfig"><a href="../../_static/plots/forest-grouped-py.png"><img src="../../_static/plots/forest-grouped-py.png" alt="A tall forest plot with 100 dots and horizontal lines grouped in 17 blocks, each block labelled with the study number at the left. Most blocks lie to the right of zero; study 11 stretches from about 0.7 to 2.4. A diamond at the bottom, centred near 0.37, summarises all estimates. (Python version)" loading="lazy"></a><figcaption>Python: Forest plot of many estimates per study. Click for the full-size image.</figcaption></figure><figure class="plotfig"><a href="../../_static/plots/forest-grouped-r.png"><img src="../../_static/plots/forest-grouped-r.png" alt="A tall forest plot with 100 dots and horizontal lines grouped in 17 blocks, each block labelled with the study number at the left. Most blocks lie to the right of zero; study 11 stretches from about 0.7 to 2.4. A diamond at the bottom, centred near 0.37, summarises all estimates. (R version)" loading="lazy"></a><figcaption>R (reference, metafor 5.3-4): Forest plot of many estimates per study. Click for the full-size image.</figcaption></figure></div>
<h2 id="code">Code</h2>
<p>Each script is complete. Run it from the folder that holds <code>img/</code> and <code>scripts/</code>, with the package environment active; it writes the image shown above. The Python script on this page imports a small helper, <code>textstyle.py</code>, which sits in the same scripts folder.</p>
<div class="tabs" role="group" aria-label="Script for forest-grouped"><input type="radio" class="t-py" name="tabs-forest-grouped" id="tabs-forest-grouped-py" checked><label for="tabs-forest-grouped-py">Python</label><input type="radio" class="t-r" name="tabs-forest-grouped" id="tabs-forest-grouped-r"><label for="tabs-forest-grouped-r">R</label><div class="tabpanel p-py"><pre><code># forest-grouped: many estimates per study, one band of rows per study.
# Canvas: 9 x 9 in at 200 dpi = 1800 x 1800 px (taller than the other forest plots: 100 estimates). Output: img/py/forest-grouped-py.png
# Run from the folder that holds img/ and scripts/, with the metafor package for Python importable: python scripts/py/forest-grouped-py.py
import os, numpy as np
import matplotlib; matplotlib.use(&quot;Agg&quot;)
import matplotlib.pyplot as plt
import metafor as m
from metafor.plot_render import render
from textstyle import restyle
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), &quot;..&quot;, &quot;..&quot;))
def save(r, pid, size):
    fig, ax = render(r[&quot;trace&quot;], figsize=size); fig.set_size_inches(*size)
    restyle(ax, r[&quot;trace&quot;], cex=0.7)      # bold headers and cex-scaled tick labels, as in R (see textstyle.py)
    os.makedirs(os.path.join(ROOT, &quot;img&quot;, &quot;py&quot;), exist_ok=True)
    fig.savefig(os.path.join(ROOT, &quot;img&quot;, &quot;py&quot;, f&quot;{pid}-py.png&quot;), dpi=200); plt.close(fig)
dat = m.load_dataset(&quot;dat.assink2016&quot;)             # 100 effect sizes (SMD) from 17 studies
yi, vi = np.asarray(dat[&quot;yi&quot;], float), np.asarray(dat[&quot;vi&quot;], float)
study, esid = np.asarray(dat[&quot;study&quot;]), np.asarray(dat[&quot;esid&quot;])
V   = m.vcalc(vi, cluster=study, obs=esid, rho=0.6)
res = m.rma_mv(yi, V, random=&quot;~ 1 | study/esid&quot;, data=dict(study=study, esid=esid))
# one row per estimate, one empty row between studies (rows count upward from the bottom)
nest = np.unique(study, return_inverse=True)[1] + 1
from_top = np.arange(1, len(yi) + 1) + nest - 1
rows = from_top.max() - from_top + 1
cols = [&quot;black&quot; if n % 2 == 1 else &quot;gray45&quot; for n in nest]
r = m.forest(yi, vi, rows=rows, ylim=(-3, rows.max() + 3), xlim=(-4, 5), alim=(-2, 4), slab=float(&quot;nan&quot;), annotate=False,
             header=[&quot;Study&quot;, &quot;&quot;], pch=19, psize=0.7, efac=0, col=cols, colci=cols, xlab=&quot;Standardised Mean Difference&quot;,
             at=np.arange(-2, 5), cex=0.7, draw=False)
tr = r[&quot;trace&quot;]
for s in np.unique(study):
    tr.text(-4, rows[study == s].mean(), str(int(s)), pos=4, cex=0.7)
m.addpoly(res, row=-1, efac=1, mlab=&quot;Pooled estimate (multilevel RE)&quot;, cex=0.7, trace=tr, draw=False)
save(r, &quot;forest-grouped&quot;, (9,9))
</code></pre></div><div class="tabpanel p-r"><pre><code># forest-grouped: many estimates per study, one band of rows per study. R metafor 5.3-4.
# Canvas: 9 x 9 in at 200 dpi = 1800 x 1800 px (taller than the other forest plots: 100 estimates).
# Run from the folder that holds img/ and scripts/ (paths below are relative to it).
Sys.setenv(OPENBLAS_NUM_THREADS=&quot;1&quot;)
.libPaths(c(&quot;path/to/your/R-library&quot;, .libPaths()))   # the folder that holds metafor 5.3-4
library(metafor)
stopifnot(as.character(packageVersion(&quot;metafor&quot;)) == &quot;5.3.4&quot;)
dir.create(&quot;img/r&quot;, showWarnings=FALSE, recursive=TRUE)
dat &lt;- dat.assink2016                      # 100 effect sizes (SMD) from 17 studies
V   &lt;- vcalc(vi, cluster=study, obs=esid, data=dat, rho=0.6)
res &lt;- rma.mv(yi, V, random=~1 | study/esid, data=dat)
# one row per estimate, one empty row between studies (rows count upward from the bottom)
nest &lt;- as.integer(factor(dat$study))
from.top &lt;- seq_len(nrow(dat)) + nest - 1     # position counted from the top, with a gap per study
rows &lt;- max(from.top) - from.top + 1
cols &lt;- ifelse(nest %% 2 == 1, &quot;black&quot;, &quot;gray45&quot;)
png(&quot;img/r/forest-grouped-r.png&quot;, width=9, height=9, units=&quot;in&quot;, res=200)
forest(dat$yi, dat$vi, rows=rows, ylim=c(-3, max(rows) + 3), xlim=c(-4, 5), alim=c(-2, 4), slab=NA, annotate=FALSE,
       header=c(&quot;Study&quot;, &quot;&quot;), pch=19, psize=0.7, efac=0, col=cols, colci=cols, xlab=&quot;Standardised Mean Difference&quot;,
       at=seq(-2, 4, by=1), cex=0.7)
mid &lt;- tapply(rows, nest, mean)
text(-4, mid, names(mid), pos=4, cex=0.7)
addpoly(res, row=-1, efac=1, mlab=&quot;Pooled estimate (multilevel RE)&quot;, cex=0.7)
dev.off()
</code></pre></div></div>
<h2 id="parity-note">Parity note</h2>
<dl class="ev"><dt>Python</dt><dd>Python 3.13.2, matplotlib 3.11.1, numpy 2.3.3, pandas 2.3.3; metafor-py preview build (local commit c3d8df9), figures made 2026-11-30</dd><dt>R (reference)</dt><dd>R metafor 5.3-4, figures made 2026-11-30</dd></dl>
<p>Known differences between the two figures:</p><ul><li>Both fits give the same pooled estimate (0.368, 95% interval 0.179 to 0.557) and the same variance components (0.0807 between studies, 0.1545 within studies), printed separately from each fit and checked against R; the figures themselves do not print these numbers (<code>annotate=FALSE</code>), so they show only the diamond near 0.37.</li><li>The Python figure uses a different font, wider outer margins and a large blank band above the header, and its diamond sits close to both the last estimate of study 17 and the axis.</li><li>In both figures the &quot;Study&quot; header sits directly on the header rule, as R places it.</li><li>Python draws bold text and cex-scaled tick labels only through a small helper in the script (<code>scripts/py/textstyle.py</code>), because the Python renderer ignores R&#x27;s <code>font</code> setting and leaves tick labels at its default size.</li><li>The R figure keeps the interval lines to the axis limit of 4 and none runs off it.</li></ul>
<p class="small">R is the reference. The Python figure is drawn from a recorded list of R graphics calls, so fonts and marker sizes differ a little from R. Axis limits and ticks are set in every script, so shape differences are not caused by automatic choices. Looking alike is not a test; the recorded comparisons are on the <a href="../../verification.html">Verification</a> page.</p>
<h2 id="related-reference-pages">Related reference pages</h2><ul><li><a href="../../reference/forest.html"><code>forest</code></a></li><li><a href="../../reference/addpoly.html"><code>addpoly</code></a></li><li><a href="../../reference/rma_mv.html"><code>rma_mv</code></a></li><li><a href="../../reference/vcalc.html"><code>vcalc</code></a></li></ul>
```
