# Figures checked against R: Orchard-style forest plot of BCG trials by allocation method

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Orchard-style forest plot of BCG trials by allocation method</p>
<p>This page is for readers who want to see the Python figure beside the R figure for the orchard-style forest plot of bcg trials by allocation method. The lesson shows the Python figure only. <a href="../../plots/orchard.html">Back to the lesson: Orchard-style forest plot of BCG trials by allocation method</a>.</p>
<h2 id="what-it-shows">What it shows</h2><p>Risk ratios from 13 BCG vaccine trials, grouped by how participants were allocated (random, alternate, systematic). Each grey dot is one trial, placed at its risk ratio and spread up and down inside its group by a fixed offset so that dots do not overlap; the dots are all the same size and carry no interval. Under each group sits the random-effects pooled risk ratio (REML) as a diamond, with the 95% prediction interval drawn as a dotted line. The scale is logarithmic and the dotted vertical line marks a risk ratio of 1 (no effect).</p><p>What to look for: how far the group diamonds sit from 1, how much the dots scatter around each diamond, and how much wider the prediction interval is than the diamond.</p>
<p class="small">Function: <code>forest</code> in Python; <code>forest.default</code> in R. Data: <code>dat.bcg</code>, 13 trials grouped by allocation method, log risk ratio, one random-effects fit (REML) per group.</p>
<p class="small">Related page on the same subject: <a href="../../plots/forest-plot-orchard-style.html">forest plot orchard style</a>, the step-by-step page that builds the orchard-style forest plot.</p>
<p class="small">R's own page for this plot, with its code and discussion: <a href="https://www.metafor-project.org/doku.php/plots:forest_plot_orchard_style">metafor project, orchard-style forest plot of bcg trials by allocation method</a>.</p>
<h2 id="figure">Figure</h2>
<div class="plotrow"><figure class="plotfig"><a href="../../_static/plots/orchard-py.png"><img src="../../_static/plots/orchard-py.png" alt="Three horizontal bands of grey dots on a log risk-ratio axis, labelled random (7 trials), alternate (2) and systematic (4). Most dots lie to the left of 1, meaning fewer cases among vaccinated participants. Below each band a black diamond shows the pooled estimate. All three diamond centres lie to the left of 1, but the systematic diamond (0.32 to 1.32) crosses 1 and the alternate one ends at 1.01. A wide dotted prediction interval reaches past 1 in all three bands; for the alternate group it rests on only two trials. (Python version)" loading="lazy"></a><figcaption>Python: Orchard-style forest plot of BCG trials by allocation method. Click for the full-size image.</figcaption></figure><figure class="plotfig"><a href="../../_static/plots/orchard-r.png"><img src="../../_static/plots/orchard-r.png" alt="Three horizontal bands of grey dots on a log risk-ratio axis, labelled random (7 trials), alternate (2) and systematic (4). Most dots lie to the left of 1, meaning fewer cases among vaccinated participants. Below each band a black diamond shows the pooled estimate. All three diamond centres lie to the left of 1, but the systematic diamond (0.32 to 1.32) crosses 1 and the alternate one ends at 1.01. A wide dotted prediction interval reaches past 1 in all three bands; for the alternate group it rests on only two trials. (R version)" loading="lazy"></a><figcaption>R (reference, metafor 5.3-4): Orchard-style forest plot of BCG trials by allocation method. Click for the full-size image.</figcaption></figure></div>
<h2 id="code">Code</h2>
<p>Each script is complete. Run it from the folder that holds <code>img/</code> and <code>scripts/</code>, with the package environment active; it writes the image shown above. The Python script on this page imports a small helper, <code>textstyle.py</code>, which sits in the same scripts folder.</p>
<div class="tabs" role="group" aria-label="Script for orchard"><input type="radio" class="t-py" name="tabs-orchard" id="tabs-orchard-py" checked><label for="tabs-orchard-py">Python</label><input type="radio" class="t-r" name="tabs-orchard" id="tabs-orchard-r"><label for="tabs-orchard-r">R</label><div class="tabpanel p-py"><pre><code># orchard: Orchard-style forest plot, BCG trials grouped by allocation method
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
</code></pre></div><div class="tabpanel p-r"><pre><code># orchard: Orchard-style forest plot, BCG trials grouped by allocation method. R metafor 5.3-4.
# Canvas: 9 x 7 in at 200 dpi = 1800 x 1400 px. Output: img/r/orchard-r.png
# Run from the folder that holds img/ and scripts/ (paths below are relative to it).
Sys.setenv(OPENBLAS_NUM_THREADS=&quot;1&quot;)
.libPaths(c(&quot;path/to/your/R-library&quot;, .libPaths()))   # the folder that holds metafor 5.3-4
library(metafor)
stopifnot(as.character(packageVersion(&quot;metafor&quot;)) == &quot;5.3.4&quot;)
dat &lt;- escalc(measure=&quot;RR&quot;, ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg,
              slab=paste0(author, &quot;, &quot;, year))
alloc &lt;- c(&quot;random&quot;,&quot;alternate&quot;,&quot;systematic&quot;)
fits  &lt;- lapply(alloc, function(a) rma(yi, vi, data=dat, subset=(alloc == a), method=&quot;REML&quot;))
# one band of rows per allocation method; a fixed (non-random) jitter spreads the points inside the band
base  &lt;- c(random=15, alternate=8.5, systematic=2)
jit   &lt;- ((seq_len(nrow(dat)) * 0.618034) %% 1 - 0.5) * 3.2
rows  &lt;- base[as.character(dat$alloc)] + jit
dir.create(&quot;img/r&quot;, showWarnings=FALSE, recursive=TRUE)
png(&quot;img/r/orchard-r.png&quot;, width=9, height=7, units=&quot;in&quot;, res=200)
forest(dat$yi, dat$vi, rows=rows, ylim=c(-2.5, 19.5), xlim=c(-3.5,1.5), slab=NA, annotate=FALSE,
       atransf=exp, at=log(c(0.1,0.25,0.5,1,2)), header=FALSE, top=2, xlab=&quot;Risk Ratio (log scale)&quot;,
       pch=19, efac=0, colci=NA, psize=1, col=&quot;gray40&quot;, cex=0.85, refline=0)
for (g in seq_along(alloc))
  addpoly(fits[[g]], row=base[g]-2.7, efac=1, addpred=TRUE, predstyle=&quot;line&quot;, atransf=exp, cex=0.85, annotate=FALSE,
          mlab=&quot;&quot;, col=&quot;black&quot;, border=&quot;black&quot;)
text(-3.5, base+2.3, alloc, pos=4, font=2, cex=0.85)
text(-3.5, base-2.7, sprintf(&quot;pooled, k = %d&quot;, sapply(fits, function(f) f$k)), pos=4, cex=0.8)
dev.off()
</code></pre></div></div>
<h2 id="parity-note">Parity note</h2>
<dl class="ev"><dt>Python</dt><dd>Python 3.13.2, matplotlib 3.11.1, numpy 2.3.3, pandas 2.3.3; metafor-py preview build (local commit c3d8df9), figures made 2026-11-30</dd><dt>R (reference)</dt><dd>R metafor 5.3-4, figures made 2026-11-30</dd></dl>
<p>Known differences between the two figures:</p><ul><li>The two figures use the same fits (one REML fit per group), the same fixed offsets and the same axis limits, and the pooled values agree.</li><li>The differences are the shape of the arrow heads and cap ticks, line widths, fonts (R uses a Helvetica-like face, Python uses DejaVu) and the size of the margins: the Python figure leaves more space to the left of the band labels and leaves a blank band at the top while its axis title sits close to the bottom edge.</li><li>The band labels are bold in both. Python draws bold text and cex-scaled tick labels only through a small helper in the script (<code>scripts/py/textstyle.py</code>), because the Python renderer ignores R&#x27;s <code>font</code> setting and leaves tick labels at its default size.</li><li>The rule at the top is drawn one row higher than the default (<code>top=2</code>) so that it clears the first band label. Python needs <code>slab=np.nan</code> and <code>colci=[None]*k</code> to mean R&#x27;s <code>NA</code>.</li><li>This recipe fits each group separately; a single multilevel model with group-specific variances, as used for large data sets, was not tried.</li></ul>
<p class="small">R is the reference. The Python figure is drawn from a recorded list of R graphics calls, so fonts and marker sizes differ a little from R. Axis limits and ticks are set in every script, so shape differences are not caused by automatic choices. Looking alike is not a test; the recorded comparisons are on the <a href="../../verification.html">Verification</a> page.</p>
<h2 id="related-reference-pages">Related reference pages</h2><ul><li><a href="../../reference/forest.html"><code>forest</code></a></li><li><a href="../../reference/addpoly.html"><code>addpoly</code></a></li><li><a href="../../reference/rma.html"><code>rma</code></a></li></ul>
```
