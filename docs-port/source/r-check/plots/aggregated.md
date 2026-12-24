# Figures checked against R: Forest plot with one aggregated estimate per study

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Forest plot with one aggregated estimate per study</p>
<p>This page is for readers who want to see the Python figure beside the R figure for the forest plot with one aggregated estimate per study. The lesson shows the Python figure only. <a href="../../plots/aggregated.html">Back to the lesson: Forest plot with one aggregated estimate per study</a>.</p>
<h2 id="what-it-shows">What it shows</h2><p>Standardised mean differences from 17 studies that contributed 1 to 22 estimates each (100 in all). A multilevel model with a random effect for study and for estimate was fitted, assuming a correlation of 0.6 between sampling errors within a study. The estimates of each study were then combined into one using the model&#x27;s marginal covariance matrix, and the 17 aggregated estimates are drawn in a plain forest plot, with the number of estimates per study in the middle column. The equal-effects pooled estimate of the aggregated data (diamond) equals the pooled estimate of the multilevel model.</p><p>What to look for: the spread of the study estimates around the pooled value, the wide intervals of several small studies, for example Studies 4, 5 and 8 (one estimate each) and Study 15 (three estimates), and that the pooled value matches the multilevel result.</p>
<p class="small">Function: <code>aggregate</code> in Python; <code>aggregate.escalc</code> in R. Data: <code>dat.assink2016</code>, 100 standardised mean differences from 17 studies, aggregated to one estimate per study after a multilevel fit (<code>rma_mv</code>, sampling correlation 0.6).</p>
<p class="small">R's own page for this plot, with its code and discussion: <a href="https://www.metafor-project.org/doku.php/tips:forest_plot_with_aggregated_values">metafor project, forest plot with one aggregated estimate per study</a>.</p>
<h2 id="figure">Figure</h2>
<div class="plotrow"><figure class="plotfig"><a href="../../_static/plots/aggregated-py.png"><img src="../../_static/plots/aggregated-py.png" alt="A forest plot with 17 rows labelled Study 1 to Study 17, a column of counts between the labels and the intervals, one square and horizontal interval per study, and a black diamond labelled Pooled Estimate near 0.37 at the bottom. The intervals are wide and most cross zero; a few studies (3, 5, 7 and 11) lie clearly to the right of zero. (Python version)" loading="lazy"></a><figcaption>Python: Forest plot with one aggregated estimate per study. Click for the full-size image.</figcaption></figure><figure class="plotfig"><a href="../../_static/plots/aggregated-r.png"><img src="../../_static/plots/aggregated-r.png" alt="A forest plot with 17 rows labelled Study 1 to Study 17, a column of counts between the labels and the intervals, one square and horizontal interval per study, and a black diamond labelled Pooled Estimate near 0.37 at the bottom. The intervals are wide and most cross zero; a few studies (3, 5, 7 and 11) lie clearly to the right of zero. (R version)" loading="lazy"></a><figcaption>R (reference, metafor 5.3-4): Forest plot with one aggregated estimate per study. Click for the full-size image.</figcaption></figure></div>
<h2 id="code">Code</h2>
<p>Each script is complete. Run it from the folder that holds <code>img/</code> and <code>scripts/</code>, with the package environment active; it writes the image shown above. The Python script on this page imports a small helper, <code>textstyle.py</code>, which sits in the same scripts folder.</p>
<div class="tabs" role="group" aria-label="Script for aggregated"><input type="radio" class="t-py" name="tabs-aggregated" id="tabs-aggregated-py" checked><label for="tabs-aggregated-py">Python</label><input type="radio" class="t-r" name="tabs-aggregated" id="tabs-aggregated-r"><label for="tabs-aggregated-r">R</label><div class="tabpanel p-py"><pre><code># aggregated: Forest plot of one aggregated estimate per study (multilevel data)
# Data: dat.assink2016 (100 estimates, 17 studies). Canvas: 9 x 7 in at 200 dpi = 1800 x 1400 px.
# Output: img/py/aggregated-py.png
# Run from the folder that holds img/ and scripts/, with the metafor package for Python importable: python scripts/py/aggregated-py.py
import os, numpy as np
import matplotlib; matplotlib.use(&quot;Agg&quot;)
import matplotlib.pyplot as plt
import metafor as m
from metafor.plot_render import render
from textstyle import restyle
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), &quot;..&quot;, &quot;..&quot;))
def save(r, pid, size):
    fig, ax = render(r[&quot;trace&quot;], figsize=size); fig.set_size_inches(*size)
    restyle(ax, r[&quot;trace&quot;], cex=0.8)      # bold headers and cex-scaled tick labels, as in R (see textstyle.py)
    os.makedirs(os.path.join(ROOT, &quot;img&quot;, &quot;py&quot;), exist_ok=True)
    fig.savefig(os.path.join(ROOT, &quot;img&quot;, &quot;py&quot;, f&quot;{pid}-py.png&quot;), dpi=200); plt.close(fig)
d   = m.load_dataset(&quot;dat.assink2016&quot;)
dat = m.escalc(yi=d[&quot;yi&quot;], vi=d[&quot;vi&quot;], data=d)
V   = m.vcalc(dat[&quot;vi&quot;], cluster=d[&quot;study&quot;], obs=d[&quot;esid&quot;], rho=0.6)       # assumed correlation 0.6 within a study
res = m.rma_mv(dat[&quot;yi&quot;], V, random=&quot;~ 1 | study/esid&quot;, data=d)             # multilevel model
agg = m.aggregate(dat, cluster=d[&quot;study&quot;], V=m.vcov(res, type=&quot;obs&quot;))       # one estimate per study
slab = [f&quot;Study {int(s)}&quot; for s in agg[&quot;study&quot;]]
res_agg = m.rma(agg[&quot;yi&quot;], agg[&quot;vi&quot;], method=&quot;EE&quot;, slab=slab)               # reproduces the multilevel pooled estimate
ki = np.unique(np.asarray(d[&quot;study&quot;]), return_counts=True)[1]               # number of estimates per study
r = m.forest(res_agg, xlim=(-4, 5), at=[-1, 0, 1, 2, 3], mlab=&quot;Pooled Estimate&quot;, ilab=ki, ilab_lab=[&quot;Estimates&quot;],
             ilab_xpos=[-2], cex=0.8, header=[&quot;Study&quot;, &quot;SMD [95% CI]&quot;], xlab=&quot;Standardised Mean Difference&quot;, draw=False)
save(r, &quot;aggregated&quot;, (9, 7))
</code></pre></div><div class="tabpanel p-r"><pre><code># aggregated: Forest plot of one aggregated estimate per study (multilevel data). R metafor 5.3-4.
# Data: dat.assink2016 (100 estimates, 17 studies). Canvas: 9 x 7 in at 200 dpi = 1800 x 1400 px.
# Output: img/r/aggregated-r.png
# Run from the folder that holds img/ and scripts/ (paths below are relative to it).
Sys.setenv(OPENBLAS_NUM_THREADS=&quot;1&quot;)
.libPaths(c(&quot;path/to/your/R-library&quot;, .libPaths()))   # the folder that holds metafor 5.3-4
library(metafor)
stopifnot(as.character(packageVersion(&quot;metafor&quot;)) == &quot;5.3.4&quot;)
dat &lt;- escalc(yi=yi, vi=vi, data=dat.assink2016)
V   &lt;- vcalc(vi, cluster=study, obs=esid, data=dat, rho=0.6)                    # assumed correlation 0.6 within a study
res &lt;- rma.mv(yi, V, random=~ 1 | study/esid, data=dat)                         # multilevel model
agg &lt;- aggregate(dat, cluster=study, V=vcov(res, type=&quot;obs&quot;))                   # one estimate per study
agg$slab &lt;- paste(&quot;Study&quot;, agg$study)
res.agg &lt;- rma(yi, vi, data=agg, method=&quot;EE&quot;, slab=slab)                        # reproduces the multilevel pooled estimate
ki &lt;- as.vector(table(dat$study))                                               # number of estimates per study
dir.create(&quot;img/r&quot;, showWarnings=FALSE, recursive=TRUE)
png(&quot;img/r/aggregated-r.png&quot;, width=9, height=7, units=&quot;in&quot;, res=200)
forest(res.agg, xlim=c(-4,5), at=seq(-1,3,by=1), mlab=&quot;Pooled Estimate&quot;, ilab=ki, ilab.lab=&quot;Estimates&quot;,
       ilab.xpos=-2, cex=0.8, header=c(&quot;Study&quot;, &quot;SMD [95% CI]&quot;), xlab=&quot;Standardised Mean Difference&quot;)
dev.off()
</code></pre></div></div>
<h2 id="parity-note">Parity note</h2>
<dl class="ev"><dt>Python</dt><dd>Python 3.13.2, matplotlib 3.11.1, numpy 2.3.3, pandas 2.3.3; metafor-py preview build (local commit c3d8df9), figures made 2026-11-30</dd><dt>R (reference)</dt><dd>R metafor 5.3-4, figures made 2026-11-30</dd></dl>
<p>Known differences between the two figures:</p><ul><li>The aggregated estimates, their intervals and the pooled value (0.37, 95% CI 0.18 to 0.56) agree in R and Python.</li><li>The differences are fonts, line weights and margins; the x axis title sits farther from the ticks in Python.</li><li>The column headers are bold in both. Python draws bold text and cex-scaled tick labels only through a small helper in the script (<code>scripts/py/textstyle.py</code>), because the Python renderer ignores R&#x27;s <code>font</code> setting and leaves tick labels at its default size.</li><li>Both take the marginal covariance with <code>vcov(res, type=&quot;obs&quot;)</code>; the multilevel model is written as a formula in R and as the string <code>&quot;~ 1 | study/esid&quot;</code> in Python.</li></ul>
<p class="small">R is the reference. The Python figure is drawn from a recorded list of R graphics calls, so fonts and marker sizes differ a little from R. Axis limits and ticks are set in every script, so shape differences are not caused by automatic choices. Looking alike is not a test; the recorded comparisons are on the <a href="../../verification.html">Verification</a> page.</p>
<h2 id="related-reference-pages">Related reference pages</h2><ul><li><a href="../../reference/aggregate.html"><code>aggregate</code></a></li><li><a href="../../reference/vcalc.html"><code>vcalc</code></a></li><li><a href="../../reference/rma_mv.html"><code>rma_mv</code></a></li><li><a href="../../reference/vcov.html"><code>vcov</code></a></li><li><a href="../../reference/forest.html"><code>forest</code></a></li></ul>
```
