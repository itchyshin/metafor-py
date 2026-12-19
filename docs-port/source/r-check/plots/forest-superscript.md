# Figures checked against R: Forest plot with superscript reference numbers

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Forest plot with superscript reference numbers</p>
<p>This page is for readers who want to see the Python figure beside the R figure for the forest plot with superscript reference numbers. The lesson shows the Python figure only. <a href="../../plots/forest-superscript.html">Back to the lesson: Forest plot with superscript reference numbers</a>.</p>
<h2 id="what-it-shows">What it shows</h2><p>Forest plot of the 13 BCG trials with the trial number written as a superscript after each author name, for example a reference number that points to a reference list. The pooled row keeps its plain label, RE Model. The labels give the author names only, without the year.</p><p>Look at the study labels: each author name carries a raised number, as a reference number in a paper would.</p>
<p class="small">Function: <code>forest</code> in Python; <code>forest.rma</code> in R. Data: <code>dat.bcg</code>, 13 trials, log risk ratio, random-effects model fitted by REML.</p>
<p class="small">R's own page for this plot, with its code and discussion: <a href="https://www.metafor-project.org/doku.php/plots:forest_plot_with_superscripts">metafor project, forest plot with superscript reference numbers</a>.</p>
<h2 id="figure">Figure</h2>
<div class="plotrow"><figure class="plotfig"><a href="../../_static/plots/forest-superscript-py.png"><img src="../../_static/plots/forest-superscript-py.png" alt="Forest plot with thirteen study labels of the form author name followed by a small raised number, squares with horizontal intervals, and a diamond at the bottom left of the line at 1. (Python version)" loading="lazy"></a><figcaption>Python: Forest plot with superscript reference numbers. Click for the full-size image.</figcaption></figure><figure class="plotfig"><a href="../../_static/plots/forest-superscript-r.png"><img src="../../_static/plots/forest-superscript-r.png" alt="Forest plot with thirteen study labels of the form author name followed by a small raised number, squares with horizontal intervals, and a diamond at the bottom left of the line at 1. (R version)" loading="lazy"></a><figcaption>R (reference, metafor 5.3-4): Forest plot with superscript reference numbers. Click for the full-size image.</figcaption></figure></div>
<h2 id="code">Code</h2>
<p>Each script is complete. Run it from the folder that holds <code>img/</code> and <code>scripts/</code>, with the package environment active; it writes the image shown above. The Python script on this page imports a small helper, <code>textstyle.py</code>, which sits in the same scripts folder.</p>
<div class="tabs" role="group" aria-label="Script for forest-superscript"><input type="radio" class="t-py" name="tabs-forest-superscript" id="tabs-forest-superscript-py" checked><label for="tabs-forest-superscript-py">Python</label><input type="radio" class="t-r" name="tabs-forest-superscript" id="tabs-forest-superscript-r"><label for="tabs-forest-superscript-r">R</label><div class="tabpanel p-py"><pre><code># forest-superscript: reference numbers as superscripts on study labels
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
</code></pre></div><div class="tabpanel p-r"><pre><code># forest-superscript: reference numbers as superscripts on study labels, R metafor 5.3-4. Canvas: 9 x 7 in at 200 dpi = 1800 x 1400 px.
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
png2(&quot;forest-superscript&quot;, 7)
slab.ref &lt;- mapply(function(x, y) as.expression(bquote(.(x)^.(y))), dat$author, dat$trial)
forest(res, atransf=exp, at=log(c(0.05,0.25,1,4)), xlim=c(-8,5), xlab=&quot;Risk Ratio&quot;,
       slab=slab.ref, cex=0.75, header=c(&quot;Trial (reference number)&quot;, &quot;Risk Ratio [95% CI]&quot;), mlab=&quot;RE Model&quot;)
dev.off()
</code></pre></div></div>
<h2 id="parity-note">Parity note</h2>
<dl class="ev"><dt>Python</dt><dd>Python 3.13.2, matplotlib 3.11.1, numpy 2.3.3, pandas 2.3.3; metafor-py preview build (local commit c3d8df9), figures made 2026-11-30</dd><dt>R (reference)</dt><dd>R metafor 5.3-4, figures made 2026-11-30</dd></dl>
<p>Known differences between the two figures:</p><ul><li>The main difference is how the superscript is made. R uses plotmath expressions as study labels (true superscripts). Python passes the label as a matplotlib mathtext string (<code>Aronson$^{1}$</code>), which also draws a true superscript.</li><li>Other differences, as in the other forest plots: Python has wider outer margins and its axis title sits farther below the tick labels.</li><li>Python draws bold text and cex-scaled tick labels only through a small helper in the script (<code>scripts/py/textstyle.py</code>), because the Python renderer ignores R&#x27;s <code>font</code> setting and leaves tick labels at its default size.</li><li>All numbers match.</li></ul>
<p class="small">R is the reference. The Python figure is drawn from a recorded list of R graphics calls, so fonts and marker sizes differ a little from R. Axis limits and ticks are set in every script, so shape differences are not caused by automatic choices. Looking alike is not a test; the recorded comparisons are on the <a href="../../verification.html">Verification</a> page.</p>
<h2 id="related-reference-pages">Related reference pages</h2><ul><li><a href="../../reference/forest.html"><code>forest</code></a></li><li><a href="../../reference/rma.html"><code>rma</code></a></li></ul>
```
