# Figures checked against R: Forest plot with count columns and heterogeneity

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Forest plot with count columns and heterogeneity</p>
<p>This page is for readers who want to see the Python figure beside the R figure for the forest plot with count columns and heterogeneity. The lesson shows the Python figure only. <a href="../../plots/forest-het.html">Back to the lesson: Forest plot with count columns and heterogeneity</a>.</p>
<h2 id="what-it-shows">What it shows</h2><p>Forest plot of 13 BCG vaccine trials with the trial counts in four columns, TB cases (TB+) and non-cases (TB-) under the group headings Vaccinated and Control, and a line under the pooled row that reports Q, I-squared and tau-squared. Random-effects model fitted by REML; the axis shows risk ratios on a log scale.</p><p>Look at the heterogeneity line under the pooled row: a large Q and an I^2 near 92% say that the trials disagree far more than chance allows.</p>
<p class="small">Function: <code>forest</code> in Python; <code>forest.rma</code> in R. Data: <code>dat.bcg</code>, 13 trials, log risk ratio, random-effects model fitted by REML.</p>
<h2 id="figure">Figure</h2>
<div class="plotrow"><figure class="plotfig"><a href="../../_static/plots/forest-het-py.png"><img src="../../_static/plots/forest-het-py.png" alt="Forest plot of thirteen trials listed by author and year, each with a square and a horizontal interval around a vertical line at 1. Four columns of counts, two headed Vaccinated and two headed Control, sit between the labels and the plot. A diamond at the bottom lies to the left of the line, and a text line below it gives the heterogeneity statistics. (Python version)" loading="lazy"></a><figcaption>Python: Forest plot with count columns and heterogeneity. Click for the full-size image.</figcaption></figure><figure class="plotfig"><a href="../../_static/plots/forest-het-r.png"><img src="../../_static/plots/forest-het-r.png" alt="Forest plot of thirteen trials listed by author and year, each with a square and a horizontal interval around a vertical line at 1. Four columns of counts, two headed Vaccinated and two headed Control, sit between the labels and the plot. A diamond at the bottom lies to the left of the line, and a text line below it gives the heterogeneity statistics. (R version)" loading="lazy"></a><figcaption>R (reference, metafor 5.3-4): Forest plot with count columns and heterogeneity. Click for the full-size image.</figcaption></figure></div>
<h2 id="code">Code</h2>
<p>Each script is complete. Run it from the folder that holds <code>img/</code> and <code>scripts/</code>, with the package environment active; it writes the image shown above. The Python script on this page imports a small helper, <code>textstyle.py</code>, which sits in the same scripts folder.</p>
<div class="tabs" role="group" aria-label="Script for forest-het"><input type="radio" class="t-py" name="tabs-forest-het" id="tabs-forest-het-py" checked><label for="tabs-forest-het-py">Python</label><input type="radio" class="t-r" name="tabs-forest-het" id="tabs-forest-het-r"><label for="tabs-forest-het-r">R</label><div class="tabpanel p-py"><pre><code># forest-het: forest plot with count columns and a heterogeneity line
# Canvas: 9 x 7 in at 200 dpi = 1800 x 1400 px. Output: img/py/forest-het-py.png
# Run from the folder that holds img/ and scripts/, with the metafor package for Python importable: python scripts/py/forest-het-py.py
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
r = m.forest(res, atransf=np.exp, at=np.log([0.05,0.25,1,4]), xlim=(-16,6), ylim=(-3,17), top=4, xlab=&quot;Risk Ratio&quot;,
             ilab=np.column_stack([d.tpos,d.tneg,d.cpos,d.cneg]), ilab_lab=[&quot;TB+&quot;,&quot;TB-&quot;,&quot;TB+&quot;,&quot;TB-&quot;],
             ilab_xpos=[-9.5,-8,-6,-4.5], cex=0.75, header=[&quot;Author(s) and Year&quot;, &quot;Risk Ratio [95% CI]&quot;],
             mlab=&quot;RE Model&quot;, draw=False)
# group headings over the two pairs of count columns (row 16, above the column headers)
r[&quot;trace&quot;].text([-8.75,-5.25], 16, [&quot;Vaccinated&quot;,&quot;Control&quot;], font=2, cex=0.75)
# heterogeneity statistics, written under the pooled row from the fitted model
het = &quot;Q = %.2f, df = %d, p &lt; 0.0001; I2 = %.1f%%; tau2 = %.4f&quot; % (res.QE, res.k - 1, res.I2, res.tau2)
r[&quot;trace&quot;].text(-16, -2.2, het, pos=4, cex=0.75)
save(r, &quot;forest-het&quot;, (9,7))
</code></pre></div><div class="tabpanel p-r"><pre><code># forest-het: forest plot with count columns and a heterogeneity line, R metafor 5.3-4. Canvas: 9 x 7 in at 200 dpi = 1800 x 1400 px.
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
png2(&quot;forest-het&quot;, 7)
forest(res, atransf=exp, at=log(c(0.05,0.25,1,4)), xlim=c(-16,6), ylim=c(-3,17), top=4, xlab=&quot;Risk Ratio&quot;,
       ilab=cbind(tpos,tneg,cpos,cneg), ilab.lab=c(&quot;TB+&quot;,&quot;TB-&quot;,&quot;TB+&quot;,&quot;TB-&quot;),
       ilab.xpos=c(-9.5,-8,-6,-4.5), cex=0.75, header=c(&quot;Author(s) and Year&quot;, &quot;Risk Ratio [95% CI]&quot;), mlab=&quot;RE Model&quot;)
# group headings over the two pairs of count columns (row 16, above the column headers)
text(c(-8.75,-5.25), 16, c(&quot;Vaccinated&quot;,&quot;Control&quot;), font=2, cex=0.75)
# heterogeneity statistics, written under the pooled row from the fitted model
het &lt;- sprintf(&quot;Q = %.2f, df = %d, p &lt; 0.0001; I2 = %.1f%%; tau2 = %.4f&quot;,
               res$QE, res$k - 1, res$I2, res$tau2)
text(-16, -2.2, het, pos=4, cex=0.75)
dev.off()
</code></pre></div></div>
<h2 id="parity-note">Parity note</h2>
<dl class="ev"><dt>Python</dt><dd>Python 3.13.2, matplotlib 3.11.1, numpy 2.3.3, pandas 2.3.3; metafor-py preview build (local commit c3d8df9), figures made 2026-11-30</dd><dt>R (reference)</dt><dd>R metafor 5.3-4, figures made 2026-11-30</dd></dl>
<p>Known differences between the two figures:</p><ul><li>The two figures use the same fit and give the same numbers (pooled risk ratio 0.49 [0.34, 0.70]; Q = 152.23, I-squared = 92.2%, tau-squared = 0.3132).</li><li>The heterogeneity line is plain text in both, so I2 and tau2 are written without superscripts or Greek letters, and its p-value part is the fixed string &quot;p &lt; 0.0001&quot; (the actual value is far smaller).</li><li>Python has wider outer margins and its axis title sits farther below the tick labels.</li><li>Headers and group headings are bold in both.</li><li>Python draws bold text and cex-scaled tick labels only through a small helper in the script (<code>scripts/py/textstyle.py</code>), because the Python renderer ignores R&#x27;s <code>font</code> setting and leaves tick labels at its default size.</li></ul>
<p class="small">R is the reference. The Python figure is drawn from a recorded list of R graphics calls, so fonts and marker sizes differ a little from R. Axis limits and ticks are set in every script, so shape differences are not caused by automatic choices. Looking alike is not a test; the recorded comparisons are on the <a href="../../verification.html">Verification</a> page.</p>
<h2 id="related-reference-pages">Related reference pages</h2><ul><li><a href="../../reference/forest.html"><code>forest</code></a></li><li><a href="../../reference/escalc.html"><code>escalc</code></a></li><li><a href="../../reference/rma.html"><code>rma</code></a></li></ul>
```
