# Numbers checked against R: Henmi and Copas (2010): a confidence interval that allows for the estimated weights

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Henmi and Copas (2010): a confidence interval that allows for the estimated weights</p>
```

This page is for readers who want to see how closely the numbers of [Henmi and Copas (2010): a confidence interval that allows for the estimated weights](../../analyses/henmi2010.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Henmi and Copas (2010): a confidence interval that allows for the estimated weights](../../analyses/henmi2010.md)

```{raw} html
<p class="count-line" data-n="33" data-big="2.8e-14" data-bad="0"><strong>Values listed on this page: 33</strong> (Python beside R, in the tables below). Largest difference 2.8e-14; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

```r
# Henmi and Copas confidence interval for a random-effects meta-analysis (16 trials of P6 acupuncture point stimulation)
library(metafor)

# Log odds ratios of postoperative nausea, treated versus control
dat <- escalc(measure = "OR", ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = dat.lee2004,
              slab = paste(study, year))

# Usual random-effects model (REML) and the Henmi-Copas interval
res <- rma(yi, vi, data = dat, method = "REML")
res
hc_res <- hc(res)
hc_res

# On the odds ratio scale
hc(res, transf = exp)

# The same comparison when the usual model uses the DerSimonian-Laird estimate of tau^2
res_dl <- rma(yi, vi, data = dat, method = "DL")
hc_dl <- hc(res_dl)

# The fixed-effect estimate (weights 1/vi), for comparison with the centre of the Henmi-Copas interval
res_fe <- rma(yi, vi, data = dat, method = "FE")

# Fewer studies: the first 8 trials only
res8 <- rma(yi, vi, data = dat[1:8, ])
hc8 <- hc(res8)

# Forest plot of the 16 trials with the usual random-effects summary
png("forest_R.png", width = 8, height = 5.5, units = "in", res = 200)
forest(res, atransf = exp, at = log(c(0.05, 0.25, 1, 4)), xlim = c(-8, 5), alim = log(c(0.05, 6)),
       xlab = "Odds ratio (log scale)", header = c("Trial", "Odds ratio [95% CI]"), mlab = "Random effects (REML)")
dev.off()
```

## Python beside R

### Usual random-effects model, REML (16 trials)

| Usual random-effects model, REML (16 trials) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Estimate (log odds ratio) | -0.682016 | -0.682016 | 0 | ok |
| Standard error | 0.201322 | 0.201322 | 2.8e-17 | ok |
| z value | -3.38769 | -3.38769 | 0 | ok |
| p value | 0.000704838 | 0.000704838 | 2.2e-19 | ok |
| CI lower | -1.0766 | -1.0766 | 1.3e-15 | ok |
| CI upper | -0.287433 | -0.287433 | 2.8e-16 | ok |
| tau^2 | 0.352603 | 0.352603 | 5.6e-16 | ok |
| I^2 (percent) | 62.346 | 62.346 | 1.4e-14 | ok |
| Q statistic (15 df) | 38.4231 | 38.4231 | 2.8e-14 | ok |

### Henmi-Copas interval, from the REML model (16 trials)

| Henmi-Copas interval, from the REML model (16 trials) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Estimate | -0.51446 | -0.51446 | 3.3e-16 | ok |
| Standard error | 0.217794 | 0.217794 | 4.4e-16 | ok |
| CI lower | -0.999383 | -0.999383 | 2.2e-16 | ok |
| CI upper | -0.0295373 | -0.0295373 | 2.0e-16 | ok |
| tau^2 (DerSimonian-Laird) | 0.332538 | 0.332538 | 1.1e-16 | ok |
| Odds ratio scale, estimate | 0.597823 | 0.597823 | 2.2e-16 | ok |
| Odds ratio scale, CI lower | 0.368106 | 0.368106 | 5.6e-17 | ok |
| Odds ratio scale, CI upper | 0.970895 | 0.970895 | 3.3e-16 | ok |

### Other fits used for comparison (16 trials)

| Other fits used for comparison (16 trials) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Fixed-effect estimate | -0.51446 | -0.51446 | 6.7e-16 | ok |
| Fixed-effect standard error | 0.11276 | 0.11276 | 8.3e-17 | ok |
| DL model: estimate | -0.678724 | -0.678724 | 1.1e-16 | ok |
| DL model: standard error | 0.197774 | 0.197774 | 4.7e-16 | ok |
| DL model: CI lower | -1.06635 | -1.06635 | 4.4e-15 | ok |
| DL model: CI upper | -0.291095 | -0.291095 | 3.3e-16 | ok |
| Henmi-Copas from the DL model: CI lower | -0.999383 | -0.999383 | 2.2e-16 | ok |
| Henmi-Copas from the DL model: CI upper | -0.0295373 | -0.0295373 | 2.0e-16 | ok |

### First 8 trials only

| First 8 trials only | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Usual REML model: estimate | -0.391686 | -0.391686 | 0 | ok |
| Usual REML model: CI lower | -0.837847 | -0.837847 | 2.2e-16 | ok |
| Usual REML model: CI upper | 0.0544754 | 0.0544754 | 2.0e-16 | ok |
| Usual REML model: tau^2 | 0.183604 | 0.183604 | 7.2e-16 | ok |
| Henmi-Copas: estimate | -0.307808 | -0.307808 | 2.8e-16 | ok |
| Henmi-Copas: CI lower | -0.888633 | -0.888633 | 2.2e-16 | ok |
| Henmi-Copas: CI upper | 0.273016 | 0.273016 | 3.3e-16 | ok |
| Henmi-Copas: tau^2 | 0.184262 | 0.184262 | 3.1e-16 | ok |

## Figures drawn in R

The lesson shows the Python figure. The same figure drawn by R:

![Forest plot of the 16 trials, R](../../analyses/henmi2010_files/forest_R.png)

## Summary of the check

The tables set the R 5.3-4 value beside the Python value for 33 quantities. The largest absolute difference from R in any of them is 2.8e-14;
no quantity differs by more than 1e-6. The tolerance for the check column is 1e-6.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
