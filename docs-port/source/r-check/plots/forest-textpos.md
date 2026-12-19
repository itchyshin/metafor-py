# Figures checked against R: Forest plot with the annotation column moved

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Forest plot with the annotation column moved</p>
<p>This page is for readers who want to see the Python figure beside the R figure for the forest plot with the annotation column moved. The lesson shows the Python figure only. <a href="../../plots/forest-textpos.html">Back to the lesson: Forest plot with the annotation column moved</a>.</p>
<h2 id="what-it-shows">What it shows</h2><p>Forest plot of the 13 BCG trials with the annotation column (risk ratio and interval) moved from the right edge to a position next to the count columns, so the plot panel takes the right edge of the figure. The <code>textpos</code> argument sets where the study labels and the annotation column are placed; the right plot limit is lowered to match, and the panel keeps about the same width as in a forest plot with the column on the right. The count columns are TB cases (TB+) and non-cases (TB-) under the group headings Vaccinated and Control.</p><p>Look at the layout: all text sits on the left and the plot panel takes the right edge.</p>
<p class="small">Function: <code>forest</code> in Python; <code>forest.rma</code> in R. Data: <code>dat.bcg</code>, 13 trials, log risk ratio, random-effects model fitted by REML.</p>
<p class="small">R's own page for this plot, with its code and discussion: <a href="https://www.metafor-project.org/doku.php/plots:forest_plot_with_textpos">metafor project, forest plot with the annotation column moved</a>.</p>
<h2 id="figure">Figure</h2>
<div class="plotrow"><figure class="plotfig"><a href="../../_static/plots/forest-textpos-py.png"><img src="../../_static/plots/forest-textpos-py.png" alt="Forest plot with study labels on the left, four columns of counts headed Vaccinated and Control, then a column of risk ratios with intervals, and the plot panel with squares and intervals on the right. A diamond at the bottom lies left of the vertical line at 1. (Python version)" loading="lazy"></a><figcaption>Python: Forest plot with the annotation column moved. Click for the full-size image.</figcaption></figure><figure class="plotfig"><a href="../../_static/plots/forest-textpos-r.png"><img src="../../_static/plots/forest-textpos-r.png" alt="Forest plot with study labels on the left, four columns of counts headed Vaccinated and Control, then a column of risk ratios with intervals, and the plot panel with squares and intervals on the right. A diamond at the bottom lies left of the vertical line at 1. (R version)" loading="lazy"></a><figcaption>R (reference, metafor 5.3-4): Forest plot with the annotation column moved. Click for the full-size image.</figcaption></figure></div>
<h2 id="code">Code</h2>
<p>Each script is complete. Run it from the folder that holds <code>img/</code> and <code>scripts/</code>, with the package environment active; it writes the image shown above. The Python script on this page imports a small helper, <code>textstyle.py</code>, which sits in the same scripts folder.</p>
<div class="tabs" role="group" aria-label="Script for forest-textpos"><input type="radio" class="t-py" name="tabs-forest-textpos" id="tabs-forest-textpos-py" checked><label for="tabs-forest-textpos-py">Python</label><input type="radio" class="t-r" name="tabs-forest-textpos" id="tabs-forest-textpos-r"><label for="tabs-forest-textpos-r">R</label><div class="tabpanel p-py"><pre><code># forest-textpos: forest plot with the annotation column moved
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
</code></pre></div><div class="tabpanel p-r"><pre><code># forest-textpos: forest plot with the annotation column moved, R metafor 5.3-4. Canvas: 9 x 7 in at 200 dpi = 1800 x 1400 px.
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
png2(&quot;forest-textpos&quot;, 7)
forest(res, atransf=exp, at=log(c(0.05,0.25,1,4)), xlim=c(-20,2), top=4, xlab=&quot;Risk Ratio&quot;,
       ilab=cbind(tpos,tneg,cpos,cneg), ilab.lab=c(&quot;TB+&quot;,&quot;TB-&quot;,&quot;TB+&quot;,&quot;TB-&quot;),
       ilab.xpos=c(-14,-12.5,-10.5,-9), textpos=c(-20,-4), cex=0.75,
       header=c(&quot;Author(s) and Year&quot;, &quot;Risk Ratio [95% CI]&quot;), mlab=&quot;RE Model&quot;)
# group headings over the two pairs of count columns (row k + 3, above the column headers)
text(c(-13.25,-9.75), res$k + 3, c(&quot;Vaccinated&quot;,&quot;Control&quot;), font=2, cex=0.75)
dev.off()
</code></pre></div></div>
<h2 id="parity-note">Parity note</h2>
<dl class="ev"><dt>Python</dt><dd>Python 3.13.2, matplotlib 3.11.1, numpy 2.3.3, pandas 2.3.3; metafor-py preview build (local commit c3d8df9), figures made 2026-11-30</dd><dt>R (reference)</dt><dd>R metafor 5.3-4, figures made 2026-11-30</dd></dl>
<p>Known differences between the two figures:</p><ul><li>Same fit and same numbers in both.</li><li>The annotation column is right-aligned at x = -4 in both, so the numbers end just left of the plot panel.</li><li>Python has wider outer margins and its axis title sits farther below the tick labels. Headers and group headings are bold in both.</li><li>Python draws bold text and cex-scaled tick labels only through a small helper in the script (<code>scripts/py/textstyle.py</code>), because the Python renderer ignores R&#x27;s <code>font</code> setting and leaves tick labels at its default size.</li></ul>
<p class="small">R is the reference. The Python figure is drawn from a recorded list of R graphics calls, so fonts and marker sizes differ a little from R. Axis limits and ticks are set in every script, so shape differences are not caused by automatic choices. Looking alike is not a test; the recorded comparisons are on the <a href="../../verification.html">Verification</a> page.</p>
<h2 id="related-reference-pages">Related reference pages</h2><ul><li><a href="../../reference/forest.html"><code>forest</code></a></li><li><a href="../../reference/rma.html"><code>rma</code></a></li></ul>
```
