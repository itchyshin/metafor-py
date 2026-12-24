# Figures checked against R: Bubble plot of a meta-regression

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Bubble plot of a meta-regression</p>
<p>This page is for readers who want to see the Python figure beside the R figure for the bubble plot of a meta-regression. The lesson shows the Python figure only. <a href="../../plots/regplot.html">Back to the lesson: Bubble plot of a meta-regression</a>.</p>
<h2 id="what-it-shows">What it shows</h2><p>The fitted meta-regression line of log risk ratio on absolute latitude, with its confidence band and one bubble per trial sized by weight.</p><p>Look for a clear slope (stronger effect away from the equator) and for bubbles far from the line.</p>
<p class="small">Function: <code>regplot</code> in Python; <code>regplot.rma</code> in R. Data: <code>dat.bcg</code>, 13 trials, log risk ratio, random-effects model fitted by REML.</p>
<p class="small">R's own page for this plot, with its code and discussion: <a href="https://www.metafor-project.org/doku.php/plots:meta_analytic_scatterplot">metafor project, bubble plot of a meta-regression</a>.</p>
<h2 id="figure">Figure</h2>
<div class="plotrow"><figure class="plotfig"><a href="../../_static/plots/regplot-py.png"><img src="../../_static/plots/regplot-py.png" alt="Bubble plot of the meta-regression of log risk ratio on absolute latitude, with confidence band and weighted bubbles (Python version)" loading="lazy"></a><figcaption>Python: Bubble plot of a meta-regression. Click for the full-size image.</figcaption></figure><figure class="plotfig"><a href="../../_static/plots/regplot-r.png"><img src="../../_static/plots/regplot-r.png" alt="Bubble plot of the meta-regression of log risk ratio on absolute latitude, with confidence band and weighted bubbles (R version)" loading="lazy"></a><figcaption>R (reference, metafor 5.3-4): Bubble plot of a meta-regression. Click for the full-size image.</figcaption></figure></div>
<h2 id="code">Code</h2>
<p>Each script is complete. Run it from the folder that holds <code>img/</code> and <code>scripts/</code>, with the package environment active; it writes the image shown above.</p>
<div class="tabs" role="group" aria-label="Script for regplot"><input type="radio" class="t-py" name="tabs-regplot" id="tabs-regplot-py" checked><label for="tabs-regplot-py">Python</label><input type="radio" class="t-r" name="tabs-regplot" id="tabs-regplot-r"><label for="tabs-regplot-r">R</label><div class="tabpanel p-py"><pre><code># regplot: Meta-regression of log risk ratio on absolute latitude
# Canvas: 9 x 7.5 in at 200 dpi = 1800 x 1500 px. Output: img/py/regplot-py.png
# Run from the folder that holds img/ and scripts/, with the metafor package for Python importable: python scripts/py/regplot-py.py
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
res_mod = m.rma(dat[&quot;yi&quot;], dat[&quot;vi&quot;], mods=np.asarray(d[&quot;ablat&quot;]), method=&quot;REML&quot;)
# mod=2: design-matrix columns count the intercept as column 1, so ablat is column 2
r = m.regplot(res_mod, mod=2, xlab=&quot;Absolute Latitude&quot;, ylab=&quot;Risk Ratio (log scale)&quot;, xlim=(10,60), predlim=(10,60), refline=0,
              atransf=np.exp, at=np.log(np.arange(0.2,1.61,0.2)), digits=1, draw=False)
save(r, &quot;regplot&quot;, (9,7.5))
</code></pre></div><div class="tabpanel p-r"><pre><code># regplot plot, R metafor 5.3-4. Canvas: 9 x 7.5 in at 200 dpi = 1800 x 1500 px.
# Run from the folder that holds img/ and scripts/ (paths below are relative to it).
Sys.setenv(OPENBLAS_NUM_THREADS=&quot;1&quot;)
.libPaths(c(&quot;path/to/your/R-library&quot;, .libPaths()))   # the folder that holds metafor 5.3-4
library(metafor)
stopifnot(as.character(packageVersion(&quot;metafor&quot;)) == &quot;5.3.4&quot;)
dat &lt;- escalc(measure=&quot;RR&quot;, ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg,
              slab=paste0(author, &quot;, &quot;, year))
res &lt;- rma(yi, vi, data=dat, method=&quot;REML&quot;)
dir.create(&quot;img/r&quot;, showWarnings=FALSE, recursive=TRUE)
png2 &lt;- function(id, h) png(sprintf(&quot;img/r/%s-r.png&quot;, id), width=9, height=h, units=&quot;in&quot;, res=200)
res.mod &lt;- rma(yi, vi, mods=~ablat, data=dat, method=&quot;REML&quot;)
png2(&quot;regplot&quot;, 7.5)
regplot(res.mod, mod=&quot;ablat&quot;, xlab=&quot;Absolute Latitude&quot;, ylab=&quot;Risk Ratio (log scale)&quot;, xlim=c(10,60), predlim=c(10,60),
        refline=0, atransf=exp, at=log(seq(0.2,1.6,by=0.2)), digits=1, las=1, bty=&quot;l&quot;)
dev.off()
</code></pre></div></div>
<h2 id="parity-note">Parity note</h2>
<dl class="ev"><dt>Python</dt><dd>Python 3.13.2, matplotlib 3.11.1, numpy 2.3.3, pandas 2.3.3; metafor-py preview build (local commit c3d8df9), figures made 2026-12-01</dd><dt>R (reference)</dt><dd>R metafor 5.3-4, figures made 2026-11-29</dd></dl>
<p>Known differences between the two figures:</p><ul><li>The y label is Risk Ratio (log scale) in both, set in each script. The tick at 1 reads 1 in Python and 1.0 in R.</li><li>The moderator is chosen differently. R takes the name (mod=&quot;ablat&quot;). Python counts the intercept as column 1, so its script uses mod=2; mod=1 would draw the intercept as a flat line with no bubbles.</li></ul>
<p class="small">R is the reference. The Python figure is drawn from a recorded list of R graphics calls, so fonts and marker sizes differ a little from R. Axis limits and ticks are set in every script, so shape differences are not caused by automatic choices. Looking alike is not a test; the recorded comparisons are on the <a href="../../verification.html">Verification</a> page.</p>
<h2 id="related-reference-pages">Related reference pages</h2><ul><li><a href="../../reference/regplot.html"><code>regplot</code></a></li><li><a href="../../reference/points_regplot.html"><code>points_regplot</code></a></li></ul>
```
