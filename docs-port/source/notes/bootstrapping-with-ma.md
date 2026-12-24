# Bootstrapping with meta-analytic models

```{raw} html
<p class="crumb"><a href="index.html">Tips and notes</a> / Bootstrapping with meta-analytic models</p>
```

R version of this note: [the <code>metafor</code> project tip](https://www.metafor-project.org/doku.php/tips:bootstrapping_with_ma).

Checked against R <code>metafor</code> 5.3-4: 17 values, largest difference 2.7e-15. [Details](../r-check/notes/bootstrapping-with-ma.md)

## Description

The confidence intervals that `rma` reports rest on large-sample approximations. With few studies, or for a variance component such as tau2 whose
sampling distribution is skewed and bounded at zero, a bootstrap gives another view of the uncertainty. This page shows two ways to bootstrap a random-effects model
fitted by REML, using only the package's own `rma` inside a loop and no bootstrap library:

- **Case resampling (nonparametric).** Draw whole studies with replacement, refit the model, and keep the overall mean and tau2 from each resample. Data: the 48 studies of `dat.bangertdrowns2004` (standardized mean differences with sampling variances).
- **Parametric bootstrap.** Simulate new effect sizes from the fitted model, `mu + sqrt(tau2 + vi) * z` with `z` standard normal and the observed sampling variances `vi` kept, then refit. Data: the 9 trials of `dat.collins1985b`, analysed as log odds ratios for the pre outcome (`pre.xti`, `pre.xci` events out of `pre.nti`, `pre.nci`).

## Code

1. Define a helper that fits a REML random-effects model and returns the overall mean and tau2, or missing values if the fit fails to converge.
2. Case resampling: fit the model once, then for each of the 500 rows of `boot_idx.csv` refit the model on the resampled studies.
3. Summarise the replicates: percentile limits (2.5% and 97.5%), the bootstrap standard error of the mean, and the share of replicates that failed.
4. Compare with the model-based intervals: the Wald interval for the mean and the Q-profile interval for tau2 from `confint`.
5. Parametric bootstrap: fit the model, build each replicate from a row of `boot_z.csv` as `mu + sqrt(tau2 + vi) * z`, refit, and summarise in the same way.

```python
# Bootstrapping a random-effects model: case resampling of studies and a parametric bootstrap
import warnings
import numpy as np
import pandas as pd
import metafor as mf

B = 500   # number of bootstrap replicates; the resamples come from files so that all languages use the same ones

def fit1(y, v):                               # REML fit; NaN if the fit fails
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            fit = mf.rma(y, v, method="REML")
        return [float(fit.beta[0]), float(fit.tau2)]
    except Exception:
        return [np.nan, np.nan]

# A. Nonparametric bootstrap: resample whole studies with replacement (dat.bangertdrowns2004, 48 studies)
dat = pd.DataFrame(mf.load_dataset("dat.bangertdrowns2004"))
yi, vi = dat["yi"].to_numpy(float), dat["vi"].to_numpy(float)
res = mf.rma(yi, vi, method="REML")
idx = np.loadtxt("boot_idx.csv", delimiter=",", dtype=int) - 1      # B x 48 resampled study numbers (0-based here)
boot_np = np.array([fit1(yi[idx[b]], vi[idx[b]]) for b in range(B)])

print(np.nanpercentile(boot_np, [2.5, 97.5], axis=0))               # percentile intervals
print(np.nanstd(boot_np[:, 0], ddof=1), res.se)                     # bootstrap vs model-based standard error
print(mf.confint(res).random[0])                                    # Q-profile interval for tau2, for comparison

# B. Parametric bootstrap: simulate effects from the fitted model, keeping the observed sampling variances (dat.collins1985b)
c = pd.DataFrame(mf.load_dataset("dat.collins1985b"))
dat2 = mf.escalc("OR", ai=c["pre.xti"], bi=c["pre.nti"] - c["pre.xti"], ci=c["pre.xci"], di=c["pre.nci"] - c["pre.xci"], data=c)
yi2, vi2 = np.asarray(dat2["yi"], float), np.asarray(dat2["vi"], float)
res2 = mf.rma(yi2, vi2, method="REML")
z = np.loadtxt("boot_z.csv", delimiter=",")                         # B x 9 standard normal draws
boot_p = np.array([fit1(res2.beta[0] + np.sqrt(res2.tau2 + vi2) * z[b], vi2) for b in range(B)])

print(np.nanpercentile(boot_p, [2.5, 97.5], axis=0))
print(mf.confint(res2).random[0])
```

These snippets run on their own once the package and the two data files are in the working directory. The REML fits in the loop are run with warnings silenced and with a fit that fails counted as a missing replicate.

## Output

What the code above prints:

```text
[[0.11959004 0.00675404]
 [0.33192144 0.10815682]]
0.05375892149966278 [0.04603453]
[0.04994108 0.02741186 0.15252064]
[[-9.23889125e-01  6.97490577e-07]
 [-7.91286431e-02  7.74596332e-01]]
[0.30079577 0.07231321 2.20272742]
```

## Results

### A. Case resampling, 48 studies (dat.bangertdrowns2004): model fitted to the original data

| A. Case resampling, 48 studies (dat.bangertdrowns2004): model fitted to the original data | Python |
|---|---|
| Overall mean | 0.22193 |
| Standard error | 0.0460345 |
| tau2 | 0.0499411 |
| CI lower (Wald) | 0.131704 |
| CI upper (Wald) | 0.312156 |
| tau2, Q-profile CI lower | 0.0274119 |
| tau2, Q-profile CI upper | 0.152521 |

### A. Case resampling, 48 studies (dat.bangertdrowns2004): bootstrap summaries (500 replicates)

| A. Case resampling, 48 studies (dat.bangertdrowns2004): bootstrap summaries (500 replicates) | Python |
|---|---|
| Replicates that converged | 500 |
| Bootstrap mean of overall mean | 0.219636 |
| Bootstrap SD of overall mean | 0.0537589 |
| Percentile limit, 2.5%, overall mean | 0.11959 |
| Percentile limit, 97.5%, overall mean | 0.331921 |
| Bootstrap mean of tau2 | 0.0503415 |
| Bootstrap SD of tau2 | 0.0260974 |
| Percentile limit, 2.5%, tau2 | 0.00675404 |
| Percentile limit, 97.5%, tau2 | 0.108157 |

### B. Parametric bootstrap, 9 studies (dat.collins1985b): model fitted to the original data

| B. Parametric bootstrap, 9 studies (dat.collins1985b): model fitted to the original data | Python |
|---|---|
| Overall mean | -0.518103 |
| Standard error | 0.223636 |
| tau2 | 0.300796 |
| CI lower (Wald) | -0.956422 |
| CI upper (Wald) | -0.0797842 |
| tau2, Q-profile CI lower | 0.0723132 |
| tau2, Q-profile CI upper | 2.20273 |

### B. Parametric bootstrap, 9 studies (dat.collins1985b): bootstrap summaries (500 replicates)

| B. Parametric bootstrap, 9 studies (dat.collins1985b): bootstrap summaries (500 replicates) | Python |
|---|---|
| Replicates that converged | 499 |
| Bootstrap mean of overall mean | -0.522803 |
| Bootstrap SD of overall mean | 0.222587 |
| Percentile limit, 2.5%, overall mean | -0.923889 |
| Percentile limit, 97.5%, overall mean | -0.0791286 |
| Bootstrap mean of tau2 | 0.284548 |
| Bootstrap SD of tau2 | 0.207838 |
| Percentile limit, 2.5%, tau2 | 6.97491e-07 |
| Percentile limit, 97.5%, tau2 | 0.774596 |

### Figure

![Bootstrap distributions from Python](bootstrapping-with-ma_files/hist-py.png)

The figure is drawn from the bootstrap replicates (case resampling): the overall mean on the left, tau2 on the right, with the full-data estimate as the vertical line. Code:

The R version of this note, with its own figure, is at [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/tips:bootstrapping_with_ma).

```python
# Histograms of the case-resampling bootstrap distributions (matplotlib). Canvas 9 x 4 in at 200 dpi.
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
fig, axs = plt.subplots(1, 2, figsize=(9, 4))
for ax, j, title, est in ((axs[0], 0, "Overall mean", res.beta[0]), (axs[1], 1, "Between-study variance (tau2)", res.tau2)):
    ax.hist(boot_np[~np.isnan(boot_np[:, j]), j], bins=25, color="0.8", edgecolor="white")
    ax.axvline(est, color="black", lw=2); ax.set_title(title); ax.set_xlabel("Bootstrap estimate")
fig.tight_layout(); fig.savefig("hist-py.png", dpi=200); plt.close(fig)
```

```r
# Histograms of the case-resampling bootstrap distributions (R base graphics). Canvas 9 x 4 in at 200 dpi.
png("hist-r.png", width = 9, height = 4, units = "in", res = 200)
par(mfrow = c(1, 2), mar = c(4.5, 4, 2, 1))
hist(boot_np[, "mu"], breaks = 25, col = "grey80", border = "white", main = "Overall mean", xlab = "Bootstrap estimate")
abline(v = res$beta[1], lwd = 2)
hist(boot_np[, "tau2"], breaks = 25, col = "grey80", border = "white", main = "Between-study variance (tau2)", xlab = "Bootstrap estimate")
abline(v = res$tau2, lwd = 2)
dev.off()
```

## How to read this

For the mean in the case-resampling part, the percentile interval and the Wald interval are of similar width, with a bootstrap standard error of 0.0538 against a model-based 0.0460. A bootstrap is not a cure for few studies: with 9 studies, resampling noise and the boundary at tau2 = 0 are both large. In the parametric part 3.8 percent of the replicates give a tau2 below 0.0001, so the lower percentile limit sits at the boundary, while the Q-profile interval reflects the likelihood-based view. Resampling studies keeps each study's sampling variance attached to its effect. It makes no assumption about the shape of the random-effects distribution, but it can give a replicate with the same study repeated several times, which can make tau2 estimates unstable. It trusts the fitted model, including normal random effects and known sampling variances.


## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
