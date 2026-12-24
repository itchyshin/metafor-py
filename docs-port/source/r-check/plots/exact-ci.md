# Figures checked against R: Wald and exact confidence intervals for the BCG odds ratios

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Wald and exact confidence intervals for the BCG odds ratios</p>
<p>This page is for readers who want to see the Python figure beside the R figure for the wald and exact confidence intervals for the bcg odds ratios. The lesson shows the Python figure only. <a href="../../plots/exact-ci.html">Back to the lesson: Wald and exact confidence intervals for the BCG odds ratios</a>.</p>
<h2 id="what-it-shows">What it shows</h2><p>Odds ratios from 13 BCG trials, each drawn twice: a black square with the usual Wald interval (log odds ratio plus or minus 1.96 standard errors) and a red dot with the exact conditional interval, the one behind Fisher&#x27;s exact test, which uses the conditional maximum likelihood estimate. The diamond at the bottom is the random-effects pooled odds ratio from the Wald-based REML fit. The scale is logarithmic.</p><p>What to look for: that the two kinds of interval nearly coincide when events are plentiful, and that the exact interval is wider (and not symmetric on the log scale) for small trials.</p>
<p class="small">Function: <code>forest</code> in Python; <code>forest.default</code> in R. Data: <code>dat.bcg</code>, 13 trials, log odds ratio, Wald and exact intervals, random-effects model fitted by REML.</p>
<p class="small">R's own page for this plot, with its code and discussion: <a href="https://www.metafor-project.org/doku.php/tips:forest_plot_with_exact_cis">metafor project, wald and exact confidence intervals for the bcg odds ratios</a>.</p>
<h2 id="figure">Figure</h2>
<div class="plotrow"><figure class="plotfig"><a href="../../_static/plots/exact-ci-py.png"><img src="../../_static/plots/exact-ci-py.png" alt="Thirteen pairs of horizontal intervals on a log odds-ratio axis. In each pair the upper black interval (Wald) and the lower red interval (exact) are centred on nearly the same point, and the red one is a little wider, clearly so for the trials with few events and for one small trial whose red interval extends from 0.30 to about 10. The red interval of Rosenthal et al, 1960 runs past the left end of the axis and ends in an arrow. A black diamond at the bottom, left of the dotted line at 1, shows the pooled odds ratio of about 0.47. (Python version)" loading="lazy"></a><figcaption>Python: Wald and exact confidence intervals for the BCG odds ratios. Click for the full-size image.</figcaption></figure><figure class="plotfig"><a href="../../_static/plots/exact-ci-r.png"><img src="../../_static/plots/mid/exact-ci-r.png" alt="Thirteen pairs of horizontal intervals on a log odds-ratio axis. In each pair the upper black interval (Wald) and the lower red interval (exact) are centred on nearly the same point, and the red one is a little wider, clearly so for the trials with few events and for one small trial whose red interval extends from 0.30 to about 10. The red interval of Rosenthal et al, 1960 runs past the left end of the axis and ends in an arrow. A black diamond at the bottom, left of the dotted line at 1, shows the pooled odds ratio of about 0.47. (R version)" loading="lazy"></a><figcaption>R (reference, metafor 5.3-4): Wald and exact confidence intervals for the BCG odds ratios. Click for the full-size image.</figcaption></figure></div>
<h2 id="code">Code</h2>
<p>Each script is complete. Run it from the folder that holds <code>img/</code> and <code>scripts/</code>, with the package environment active; it writes the image shown above. The Python script on this page imports a small helper, <code>textstyle.py</code>, which sits in the same scripts folder.</p>
<div class="tabs" role="group" aria-label="Script for exact-ci"><input type="radio" class="t-py" name="tabs-exact-ci" id="tabs-exact-ci-py" checked><label for="tabs-exact-ci-py">Python</label><input type="radio" class="t-r" name="tabs-exact-ci" id="tabs-exact-ci-r"><label for="tabs-exact-ci-r">R</label><div class="tabpanel p-py"><pre><code># exact-ci: Forest plot comparing Wald and exact (conditional) 95% intervals for the BCG odds ratios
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
</code></pre></div><div class="tabpanel p-r"><pre><code># exact-ci: Forest plot comparing Wald and exact (conditional) 95% intervals for the BCG odds ratios. R metafor 5.3-4.
# Canvas: 9 x 9 in at 200 dpi = 1800 x 1800 px (26 rows). Output: img/r/exact-ci-r.png
# Run from the folder that holds img/ and scripts/ (paths below are relative to it).
Sys.setenv(OPENBLAS_NUM_THREADS=&quot;1&quot;)
.libPaths(c(&quot;path/to/your/R-library&quot;, .libPaths()))   # the folder that holds metafor 5.3-4
library(metafor)
stopifnot(as.character(packageVersion(&quot;metafor&quot;)) == &quot;5.3.4&quot;)
dat &lt;- escalc(measure=&quot;OR&quot;, ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg,
              slab=paste0(author, &quot;, &quot;, year))
k &lt;- nrow(dat)
# (An exact pooled estimate would need rma.glmm(model=&quot;CM.EL&quot;), which needs the BiasedUrn package; it is not installed here, so only the Wald pooled estimate is drawn.)
# exact conditional estimate and interval for each trial&#x27;s odds ratio (Fisher&#x27;s exact test)
ex &lt;- t(sapply(seq_len(k), function(i) {
  ft &lt;- fisher.test(matrix(c(dat$tpos[i], dat$cpos[i], dat$tneg[i], dat$cneg[i]), nrow=2))
  log(c(ft$estimate, ft$conf.int))
}))
res.w &lt;- rma(yi, vi, data=dat, method=&quot;REML&quot;)                        # Wald-based random-effects fit
rw &lt;- 3*(k:1) + 2                                                    # Wald row of each trial
re &lt;- rw - 1                                                         # exact row of each trial
lab &lt;- paste0(dat.bcg$author, &quot;, &quot;, dat.bcg$year)
slab &lt;- c(paste0(lab, &quot; (Wald)&quot;), paste0(lab, &quot; (exact)&quot;))
dir.create(&quot;img/r&quot;, showWarnings=FALSE, recursive=TRUE)
png(&quot;img/r/exact-ci-r.png&quot;, width=9, height=9, units=&quot;in&quot;, res=200)
forest(c(dat$yi, ex[,1]), ci.lb=c(dat$yi - qnorm(0.975)*sqrt(dat$vi), ex[,2]),
       ci.ub=c(dat$yi + qnorm(0.975)*sqrt(dat$vi), ex[,3]), rows=c(rw, re), slab=slab, ylim=c(0, 45),
       xlim=c(-9,6), atransf=exp, at=log(c(0.05,0.25,1,4,16)), pch=c(rep(15,k), rep(19,k)), psize=1,
       col=c(rep(&quot;black&quot;,k), rep(&quot;firebrick&quot;,k)), colci=c(rep(&quot;black&quot;,k), rep(&quot;firebrick&quot;,k)), cex=0.65,
       header=c(&quot;Author(s) and Year&quot;, &quot;Odds Ratio [95% CI]&quot;), xlab=&quot;Odds Ratio (log scale)&quot;, refline=0)
addpoly(res.w, row=1.5, mlab=&quot;RE Model (Wald)&quot;, atransf=exp, cex=0.65)
dev.off()
</code></pre></div></div>
<h2 id="parity-note">Parity note</h2>
<dl class="ev"><dt>Python</dt><dd>Python 3.13.2, matplotlib 3.11.1, numpy 2.3.3, pandas 2.3.3; metafor-py preview build (local commit c3d8df9), figures made 2026-11-30</dd><dt>R (reference)</dt><dd>R metafor 5.3-4, figures made 2026-11-30</dd></dl>
<p>Known differences between the two figures:</p><ul><li>Both figures compute the same 13 exact intervals, each by its own route (R <code>fisher.test</code>; Python <code>scipy.stats.contingency.odds_ratio</code> with <code>kind=&quot;conditional&quot;</code>), and they agree to the two decimals printed.</li><li>The Python script needs SciPy, which the package itself does not wrap; fonts, line weights and margins differ.</li><li>In the R figure the &quot;(exact)&quot; row labels and their numbers are red like their dots and intervals; in Python all row text is black, because its renderer applies <code>col</code> to points and lines but not to the text columns, so there only the marker colour and the &quot;(exact)&quot; suffix tell the rows apart.</li><li>Headers are bold in both. Python draws bold text and cex-scaled tick labels only through a small helper in the script (<code>scripts/py/textstyle.py</code>), because the Python renderer ignores R&#x27;s <code>font</code> setting and leaves tick labels at its default size.</li><li>This figure is 9 x 9 in (26 rows), not the 9 x 7 in used for other forest plots.</li><li>An exact pooled estimate from <code>rma.glmm(model=&quot;CM.EL&quot;)</code> is not drawn in either figure, because that R model needs the BiasedUrn package, which is not installed in the R library used here.</li></ul>
<p class="small">R is the reference. The Python figure is drawn from a recorded list of R graphics calls, so fonts and marker sizes differ a little from R. Axis limits and ticks are set in every script, so shape differences are not caused by automatic choices. Looking alike is not a test; the recorded comparisons are on the <a href="../../verification.html">Verification</a> page.</p>
<h2 id="related-reference-pages">Related reference pages</h2><ul><li><a href="../../reference/forest.html"><code>forest</code></a></li><li><a href="../../reference/addpoly.html"><code>addpoly</code></a></li><li><a href="../../reference/escalc.html"><code>escalc</code></a></li><li><a href="../../reference/rma.html"><code>rma</code></a></li></ul>
```
