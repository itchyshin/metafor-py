# Examples

```{raw} html
<p>Each example shows the Python code, what it prints, and a plain note on how to read the numbers. The data sets ship with <code>metafor</code> for Python, so every snippet runs as it stands. The comparison with R <code>metafor</code> 5.3-4 for each example is on its own page, linked in the last column.</p><p><strong>New to <code>metafor</code>?</strong> Start with the random-effects (REML) example, then the meta-regression.</p><table class="ref aidx"><thead><tr><th>Example</th><th>What it shows</th><th>Check against R</th></tr></thead><tbody>
<tr><td><a href="escalc-rr-bcg.html">Log risk ratios from 2x2 counts (escalc, measure RR)</a></td><td>Each trial reports vaccinated and control counts with and without tuberculosis.</td><td class="small">26 quantities checked against R; <a href="../r-check/examples/escalc-rr-bcg.html">details</a></td></tr>
<tr><td><a href="rma-reml-confint-predict-bcg.html">Random-effects meta-analysis with REML, tau^2 confidence interval and back-transformed prediction</a></td><td>A random-effects model is fitted to the 13 BCG vaccine trials on the log risk ratio scale with REML, using the fitting control threshold=1e-12 and maxiter=1000 in R and in Python.</td><td class="small">31 quantities checked against R; <a href="../r-check/examples/rma-reml-confint-predict-bcg.html">details</a></td></tr>
<tr><td><a href="rma-moderators-bcg.html">Mixed-effects meta-regression with moderators (ablat, year), Wald test and prediction at new moderator values</a></td><td>This example fits a mixed-effects meta-regression to the BCG vaccine trials, with absolute latitude (ablat) and publication year as moderators, using REML.</td><td class="small">35 quantities checked against R; <a href="../r-check/examples/rma-moderators-bcg.html">details</a></td></tr>
<tr><td><a href="escalc-smd-normand.html">Standardized mean differences from group means, SDs and sample sizes (escalc, measure SMD)</a></td><td>Nine studies report a mean, SD and sample size for a treatment group and a control group (dat.normand1999).</td><td class="small">21 quantities checked against R; <a href="../r-check/examples/escalc-smd-normand.html">details</a></td></tr>
<tr><td><a href="leave1out-bcg.html">Leave-one-out sensitivity analysis of the random-effects estimate</a></td><td>Leave-one-out analysis refits the random-effects model 13 times, each time dropping one BCG vaccine trial, and reports the pooled log risk ratio, its confidence interval, Q, tau2, I2 and H2 for every refit.</td><td class="small">32 quantities checked against R; <a href="../r-check/examples/leave1out-bcg.html">details</a></td></tr>
<tr><td><a href="regtest-ranktest-bcg.html">Funnel-plot asymmetry tests without a plot: regression test and rank correlation test</a></td><td>A funnel plot is only a picture, so asymmetry is often checked with a test.</td><td class="small">13 quantities checked against R; <a href="../r-check/examples/regtest-ranktest-bcg.html">details</a></td></tr></tbody></table><p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```

```{toctree}
:hidden:
:maxdepth: 1

escalc-rr-bcg
rma-reml-confint-predict-bcg
rma-moderators-bcg
escalc-smd-normand
leave1out-bcg
regtest-ranktest-bcg
```
