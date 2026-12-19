# Figures checked against R: Forest plot with subgroups

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Forest plot with subgroups</p>
<p>This page is for readers who want to see the Python figure beside the R figure for the forest plot with subgroups. The lesson shows the Python figure only. <a href="../../plots/forest-subgroups.html">Back to the lesson: Forest plot with subgroups</a>.</p>
<h2 id="what-it-shows">What it shows</h2><p>Forest plot of the BCG trials grouped by method of allocation (systematic, random, alternate). Each group has its own random-effects summary diamond, below them sits the overall summary, and the last line reports the test for differences between groups (QM, two degrees of freedom for three groups).</p><p>Look at how far apart the group diamonds sit and at the test line: here the groups do not differ clearly (p = 0.41).</p>
<p class="small">Function: <code>forest</code> in Python; <code>forest.rma</code> in R. Data: <code>dat.bcg</code>, 13 trials grouped by allocation method, one random-effects fit (REML) per group and a meta-regression on the group for the test.</p>
<p class="small">R's own page for this plot, with its code and discussion: <a href="https://www.metafor-project.org/doku.php/plots:forest_plot_with_subgroups">metafor project, forest plot with subgroups</a>.</p>
<h2 id="figure">Figure</h2>
<div class="plotrow"><figure class="plotfig"><a href="../../_static/plots/forest-subgroups-py.png"><img src="../../_static/plots/forest-subgroups-py.png" alt="Forest plot with three labelled blocks of trials. Each block ends in a diamond for that group. Below the blocks a separate diamond marks all trials together, and a line of text reports a test of subgroup differences that is not significant. (Python version)" loading="lazy"></a><figcaption>Python: Forest plot with subgroups. Click for the full-size image.</figcaption></figure><figure class="plotfig"><a href="../../_static/plots/forest-subgroups-r.png"><img src="../../_static/plots/forest-subgroups-r.png" alt="Forest plot with three labelled blocks of trials. Each block ends in a diamond for that group. Below the blocks a separate diamond marks all trials together, and a line of text reports a test of subgroup differences that is not significant. (R version)" loading="lazy"></a><figcaption>R (reference, metafor 5.3-4): Forest plot with subgroups. Click for the full-size image.</figcaption></figure></div>
<h2 id="code">Code</h2>
<p>Each script is complete. Run it from the folder that holds <code>img/</code> and <code>scripts/</code>, with the package environment active; it writes the image shown above. The Python script on this page imports a small helper, <code>textstyle.py</code>, which sits in the same scripts folder.</p>
<div class="tabs" role="group" aria-label="Script for forest-subgroups"><input type="radio" class="t-py" name="tabs-forest-subgroups" id="tabs-forest-subgroups-py" checked><label for="tabs-forest-subgroups-py">Python</label><input type="radio" class="t-r" name="tabs-forest-subgroups" id="tabs-forest-subgroups-r"><label for="tabs-forest-subgroups-r">R</label><div class="tabpanel p-py"><pre><code># forest-subgroups: forest plot by allocation method with subgroup summaries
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
</code></pre></div><div class="tabpanel p-r"><pre><code># forest-subgroups: forest plot by allocation method with subgroup summaries, R metafor 5.3-4. Canvas: 9 x 9 in at 200 dpi = 1800 x 1800 px.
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
png2(&quot;forest-subgroups&quot;, 9)
# groups sorted alphabetically (alternate, random, systematic); rows count upward from the bottom
rows &lt;- c(3:4, 8:14, 18:21)
forest(res, atransf=exp, at=log(c(0.05,0.25,1,4)), xlim=c(-8,5), ylim=c(-3,25), xlab=&quot;Risk Ratio&quot;, addfit=FALSE,
       order=alloc, rows=rows, cex=0.75, header=c(&quot;Author(s) and Year&quot;, &quot;Risk Ratio [95% CI]&quot;),
       psize=1)
grp &lt;- sort(unique(dat$alloc))
poly.rows &lt;- c(2, 7, 17); head.rows &lt;- c(5, 15, 22)
for (i in seq_along(grp)) {
  fit &lt;- rma(yi, vi, data=dat, subset=(alloc == grp[i]), method=&quot;REML&quot;)
  addpoly(fit, row=poly.rows[i], mlab=sprintf(&quot;RE Model (k = %d)&quot;, fit$k), cex=0.75)
  text(-8, head.rows[i], paste0(toupper(substring(grp[i], 1, 1)), substring(grp[i], 2), &quot; allocation&quot;),
       pos=4, font=4, cex=0.75)
}
addpoly(res, row=-0.5, mlab=&quot;All trials (RE Model)&quot;, cex=0.75)
mod &lt;- rma(yi, vi, mods=~alloc, data=dat, method=&quot;REML&quot;)
text(-8, -1.9, sprintf(&quot;Test for subgroup differences: QM(df = %d) = %.2f, p = %.2f&quot;, mod$QMdf[1], mod$QM, mod$QMp),
     pos=4, cex=0.75)
dev.off()
</code></pre></div></div>
<h2 id="parity-note">Parity note</h2>
<dl class="ev"><dt>Python</dt><dd>Python 3.13.2, matplotlib 3.11.1, numpy 2.3.3, pandas 2.3.3; metafor-py preview build (local commit c3d8df9), figures made 2026-11-30</dd><dt>R (reference)</dt><dd>R metafor 5.3-4, figures made 2026-11-30</dd></dl>
<p>Known differences between the two figures:</p><ul><li>The two figures show the same estimates (group summaries 0.65, 0.38 and 0.58; all trials 0.49; QM = 1.77 on 2 degrees of freedom, p = 0.41), and both read the degrees of freedom from the fitted model.</li><li>The group headings are bold italic in both R and Python.</li><li>Python draws bold text and cex-scaled tick labels only through a small helper in the script (<code>scripts/py/textstyle.py</code>), because the Python renderer ignores R&#x27;s <code>font</code> setting and leaves tick labels at its default size.</li><li>Python uses the same row layout but wider outer margins and leaves more blank space below the axis title.</li><li>R takes the subgroup fits with <code>subset=</code>, Python the same through a logical mask; the subgroup test uses <code>mods=~alloc</code> in R and two indicator columns in Python (same test, same result).</li></ul>
<p class="small">R is the reference. The Python figure is drawn from a recorded list of R graphics calls, so fonts and marker sizes differ a little from R. Axis limits and ticks are set in every script, so shape differences are not caused by automatic choices. Looking alike is not a test; the recorded comparisons are on the <a href="../../verification.html">Verification</a> page.</p>
<h2 id="related-reference-pages">Related reference pages</h2><ul><li><a href="../../reference/forest.html"><code>forest</code></a></li><li><a href="../../reference/addpoly.html"><code>addpoly</code></a></li><li><a href="../../reference/rma.html"><code>rma</code></a></li></ul>
```
