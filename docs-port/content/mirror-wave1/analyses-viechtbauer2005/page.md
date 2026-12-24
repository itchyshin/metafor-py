# Eight estimators of the between-study variance in the random-effects model

## Description

In a random-effects meta-analysis each study estimates its own true effect, and the true effects vary around an overall mean with
variance tau2 (the between-study variance). The size of tau2 is the main thing that distinguishes a random-effects analysis from an
equal-effects one: it enters the weights of every study, so the choice of estimator for tau2 changes the pooled estimate, its standard
error and the confidence interval. Several estimators are in common use. Viechtbauer (2005, Journal of Educational and Behavioral
Statistics) compared the main ones for bias and efficiency; this page does not repeat that comparison, which needs a simulation study, but
shows how to compute the estimators in metafor and what they give on two small data sets.

`rma` selects the estimator with the `method` argument. This page uses `HS` (Hunter-Schmidt), `HE` (Hedges), `DL` (DerSimonian-Laird), `ML`
(maximum likelihood), `REML` (restricted maximum likelihood), `EB` (empirical Bayes) and `SJ` (Sidik-Jonkman), and adds `PM` (Paule-Mandel).
HS, HE, DL and SJ are non-iterative formulas; ML, REML, EB and PM are found by an iterative search. Every estimate is truncated at zero when the
raw value would be negative.

The data are invented for this page: set A has 12 studies and set B has 8. The effect sizes and sampling variances are written into the code,
so nothing needs to be downloaded. The same code is run in R metafor 5.3-4, metafor for Python and metafor for Julia.

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

1. Type in the effect sizes `yi` and the sampling variances `vi` of the two data sets.
2. Fit the random-effects model once per estimator by changing only `method`.
3. Collect tau2, the pooled mean and its standard error for each fit.
4. Compute HS, HE and DL directly from their formulas and compare them with `rma`.
5. Draw a forest plot of data set A.
6. Compare the numbers across languages.

### R

```r
# Eight between-study variance estimators on two small made-up data sets
library(metafor)

# Data set A: 12 studies with clear heterogeneity (invented effect sizes and sampling variances)
yiA <- c(0.31, -0.12, 0.58, 0.07, 0.44, -0.25, 0.19, 0.71, 0.02, 0.36, -0.08, 0.52)
viA <- c(0.045, 0.032, 0.060, 0.025, 0.071, 0.040, 0.018, 0.085, 0.022, 0.050, 0.030, 0.065)
# Data set B: 8 studies with mild heterogeneity
yiB <- c(-0.10, 0.52, 0.05, 0.60, 0.15, -0.20, 0.50, 0.28)
viB <- c(0.030, 0.040, 0.025, 0.050, 0.035, 0.045, 0.020, 0.040)

methods <- c("HS", "HE", "DL", "ML", "REML", "EB", "SJ", "PM")
fitA <- lapply(methods, function(m) rma(yiA, viA, method = m))
fitB <- lapply(methods, function(m) rma(yiB, viB, method = m))
names(fitA) <- names(fitB) <- methods

# tau^2 and the pooled mean under each estimator
tab <- function(fits) data.frame(tau2 = sapply(fits, function(f) f$tau2), mu = sapply(fits, coef),
                                 se = sapply(fits, function(f) f$se))
tab(fitA)
tab(fitB)

# Equal-effects model and Cochran's Q for reference
ee <- rma(yiA, viA, method = "EE")
ee$QE; ee$QEp

# Three of the estimators written out by hand for data set A (wi = 1/vi, k studies)
wi <- 1 / viA; k <- length(yiA)
Q <- sum(wi * (yiA - sum(wi * yiA) / sum(wi))^2)
hand <- c(HS = (Q - k) / sum(wi),                          # Hunter-Schmidt
          HE = var(yiA) - mean(viA),                       # Hedges: variance of the estimates minus mean sampling variance
          DL = (Q - (k - 1)) / (sum(wi) - sum(wi^2) / sum(wi)))   # DerSimonian-Laird
pmax(hand, 0)

# Forest plot of data set A under the REML model
png("forest-R.png", width = 700, height = 520, res = 110)
forest(fitA$REML, header = TRUE, xlab = "Effect size")
dev.off()
```

### Python

```python
# Eight between-study variance estimators on two small made-up data sets
import numpy as np
import metafor as mf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# Data set A: 12 studies with clear heterogeneity (invented effect sizes and sampling variances)
yiA = np.array([0.31, -0.12, 0.58, 0.07, 0.44, -0.25, 0.19, 0.71, 0.02, 0.36, -0.08, 0.52])
viA = np.array([0.045, 0.032, 0.060, 0.025, 0.071, 0.040, 0.018, 0.085, 0.022, 0.050, 0.030, 0.065])
# Data set B: 8 studies with mild heterogeneity
yiB = np.array([-0.10, 0.52, 0.05, 0.60, 0.15, -0.20, 0.50, 0.28])
viB = np.array([0.030, 0.040, 0.025, 0.050, 0.035, 0.045, 0.020, 0.040])

methods = ["HS", "HE", "DL", "ML", "REML", "EB", "SJ", "PM"]
fitA = {m: mf.rma_uni(yiA, viA, method=m) for m in methods}
fitB = {m: mf.rma_uni(yiB, viB, method=m) for m in methods}

# tau^2 and the pooled mean under each estimator
for name, fits in (("A", fitA), ("B", fitB)):
    print(name)
    for m, f in fits.items():
        print(m, float(f.tau2), float(f.beta[0]), float(f.se[0]))

# Equal-effects model and Cochran's Q for reference
ee = mf.rma_uni(yiA, viA, method="EE")
print(ee.QE, ee.QEp)

# Three of the estimators written out by hand for data set A (wi = 1/vi, k studies)
wi = 1 / viA; k = len(yiA)
Q = np.sum(wi * (yiA - np.sum(wi * yiA) / np.sum(wi)) ** 2)
hand = dict(HS=(Q - k) / np.sum(wi),                                   # Hunter-Schmidt
            HE=np.var(yiA, ddof=1) - np.mean(viA),                     # Hedges: variance of the estimates minus mean sampling variance
            DL=(Q - (k - 1)) / (np.sum(wi) - np.sum(wi ** 2) / np.sum(wi)))   # DerSimonian-Laird
print({m: float(max(v, 0.0)) for m, v in hand.items()})

# Forest plot of data set A under the REML model
fig = plt.figure(figsize=(7, 5.2))
mf.forest(fitA["REML"], xlab="Effect size")
plt.savefig("forest-Python.png", dpi=110)
```

### Julia

```julia
# Eight between-study variance estimators on two small made-up data sets
using Metafor, CairoMakie

# Data set A: 12 studies with clear heterogeneity (invented effect sizes and sampling variances)
yiA = [0.31, -0.12, 0.58, 0.07, 0.44, -0.25, 0.19, 0.71, 0.02, 0.36, -0.08, 0.52]
viA = [0.045, 0.032, 0.060, 0.025, 0.071, 0.040, 0.018, 0.085, 0.022, 0.050, 0.030, 0.065]
# Data set B: 8 studies with mild heterogeneity
yiB = [-0.10, 0.52, 0.05, 0.60, 0.15, -0.20, 0.50, 0.28]
viB = [0.030, 0.040, 0.025, 0.050, 0.035, 0.045, 0.020, 0.040]

methods = ["HS", "HE", "DL", "ML", "REML", "EB", "SJ", "PM"]
fitA = Dict(m => rma_uni(yiA, viA; method = m) for m in methods)
fitB = Dict(m => rma_uni(yiB, viB; method = m) for m in methods)

# tau^2 and the pooled mean under each estimator
for (name, fits) in (("A", fitA), ("B", fitB))
    println(name)
    for m in methods
        f = fits[m]
        println(m, " ", f.tau2, " ", f.beta[1], " ", f.se[1])
    end
end

# Equal-effects model and Cochran's Q for reference
ee = rma_uni(yiA, viA; method = "EE")
println(ee.QE, " ", ee.QEp)

# Three of the estimators written out by hand for data set A (wi = 1/vi, k studies)
using Statistics
wi = 1 ./ viA; k = length(yiA)
Q = sum(wi .* (yiA .- sum(wi .* yiA) / sum(wi)) .^ 2)
hand = Dict("HS" => (Q - k) / sum(wi),                                  # Hunter-Schmidt
            "HE" => var(yiA) - mean(viA),                               # Hedges: variance of the estimates minus mean sampling variance
            "DL" => (Q - (k - 1)) / (sum(wi) - sum(wi .^ 2) / sum(wi))) # DerSimonian-Laird
println(Dict(m => max(v, 0.0) for (m, v) in hand))

# Forest plot of data set A under the REML model
forest(fitA["REML"]; xlab = "Effect size", file = "forest-Julia.png")
```

These snippets run on their own once the package is installed. The scripts that produced the saved results (`analyses-viechtbauer2005.R`, `analyses-viechtbauer2005.py`, `analyses-viechtbauer2005.jl`)
run these snippets and additionally write the numbers to a results file.

## Results

### Data set A (12 studies)

| Data set A: tau2 by estimator | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| HS (Hunter-Schmidt) | 0.0261807 | 0.0261807 | 0.0261807 | 4.5e-17 | ok |
| HE (Hedges) | 0.0479038 | 0.0479038 | 0.0479038 | 3.5e-17 | ok |
| DL (DerSimonian-Laird) | 0.0325396 | 0.0325396 | 0.0325396 | 6.9e-18 | ok |
| ML (maximum likelihood) | 0.0240822 | 0.0240822 | 0.0240822 | 1.4e-17 | ok |
| REML (restricted maximum likelihood) | 0.0326146 | 0.0326146 | 0.0326146 | 3.5e-17 | ok |
| EB (empirical Bayes) | 0.0419803 | 0.0419803 | 0.0419803 | 6.9e-17 | ok |
| SJ (Sidik-Jonkman) | 0.058 | 0.058 | 0.058 | 2.1e-17 | ok |
| PM (Paule-Mandel) | 0.0419794 | 0.0419794 | 0.0419794 | 6.2e-17 | ok |

| Data set A: pooled mean by estimator | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| HS | 0.171632 | 0.171632 | 0.171632 | 2.2e-16 | ok |
| HE | 0.183713 | 0.183713 | 0.183713 | 2.2e-16 | ok |
| DL | 0.175787 | 0.175787 | 0.175787 | 3.9e-16 | ok |
| ML | 0.170115 | 0.170115 | 0.170115 | 5.3e-16 | ok |
| REML | 0.175832 | 0.175832 | 0.175832 | 8.3e-17 | ok |
| EB | 0.180954 | 0.180954 | 0.180954 | 3.6e-16 | ok |
| SJ | 0.187749 | 0.187749 | 0.187749 | 5.6e-17 | ok |
| PM | 0.180954 | 0.180954 | 0.180954 | 5.8e-16 | ok |

| Data set A: standard error of the pooled mean | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| HS | 0.0741134 | 0.0741134 | 0.0741134 | 1.4e-17 | ok |
| HE | 0.086079 | 0.086079 | 0.086079 | 2.8e-17 | ok |
| DL | 0.0778482 | 0.0778482 | 0.0778482 | 0 | ok |
| ML | 0.0728278 | 0.0728278 | 0.0728278 | 2.8e-17 | ok |
| REML | 0.0778909 | 0.0778909 | 0.0778909 | 4.2e-17 | ok |
| EB | 0.0830203 | 0.0830203 | 0.0830203 | 1.4e-17 | ok |
| SJ | 0.091021 | 0.091021 | 0.091021 | 1.4e-17 | ok |
| PM | 0.0830198 | 0.0830198 | 0.0830198 | 4.2e-17 | ok |

### Data set B (8 studies)

| Data set B: tau2 by estimator | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| HS (Hunter-Schmidt) | 0.0399958 | 0.0399958 | 0.0399958 | 5.6e-17 | ok |
| HE (Hedges) | 0.0542036 | 0.0542036 | 0.0542036 | 4.9e-17 | ok |
| DL (DerSimonian-Laird) | 0.0510979 | 0.0510979 | 0.0510979 | 2.8e-17 | ok |
| ML (maximum likelihood) | 0.0397853 | 0.0397853 | 0.0397853 | 4.2e-17 | ok |
| REML (restricted maximum likelihood) | 0.050729 | 0.050729 | 0.050729 | 6.2e-17 | ok |
| EB (empirical Bayes) | 0.0522532 | 0.0522532 | 0.0522532 | 6.9e-18 | ok |
| SJ (Sidik-Jonkman) | 0.0606191 | 0.0606191 | 0.0606191 | 4.2e-17 | ok |
| PM (Paule-Mandel) | 0.0522624 | 0.0522624 | 0.0522624 | 2.8e-17 | ok |

| Data set B: pooled mean by estimator | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| HS | 0.223046 | 0.223046 | 0.223046 | 4.2e-16 | ok |
| HE | 0.223069 | 0.223069 | 0.223069 | 2.8e-16 | ok |
| DL | 0.223055 | 0.223055 | 0.223055 | 3.6e-16 | ok |
| ML | 0.223047 | 0.223047 | 0.223047 | 1.4e-16 | ok |
| REML | 0.223054 | 0.223054 | 0.223054 | 4.7e-16 | ok |
| EB | 0.22306 | 0.22306 | 0.22306 | 1.9e-16 | ok |
| SJ | 0.223106 | 0.223106 | 0.223106 | 3.1e-16 | ok |
| PM | 0.22306 | 0.22306 | 0.22306 | 5.6e-17 | ok |

### The formulas written out

| Hand calculation against rma | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| HS by formula | 0.0261807 | 0.0261807 | 0.0261807 | 4.5e-17 | ok |
| HE by formula | 0.0479038 | 0.0479038 | 0.0479038 | 2.8e-17 | ok |
| DL by formula | 0.0325396 | 0.0325396 | 0.0325396 | 1.4e-17 | ok |

### Equal-effects model for reference

| Equal-effects model, data set A | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Q statistic (11 df) | 20.6584 | 20.6584 | 20.6584 | 1.8e-14 | ok |
| p value of the Q test | 0.0370881 | 0.0370881 | 0.0370881 | 4.2e-17 | ok |
| Pooled mean | 0.144848 | 0.144848 | 0.144848 | 1.9e-16 | ok |
| Standard error | 0.0549886 | 0.0549886 | 0.0549886 | 2.8e-17 | ok |

### Figures

Forest plot of data set A from the REML fit, drawn by each language's own `forest` function.

![R forest plot](forest-R.png)
![Python forest plot](forest-Python.png)
![Julia forest plot](forest-Julia.png)

## Compared with R

The tables above set R beside Python and Julia for 47 quantities. The largest absolute difference from R is 1.8e-14 (row: Q statistic (11 df)); no quantity differs by more than 1e-6.
The tolerance for the check column is 1e-6. The non-iterative estimators (HS, HE, DL, SJ) agree to rounding error, and the iterative ones (ML,
REML, EB, PM) agree to the convergence tolerance of the optimiser or root finder. Every value was produced by the scripts in this folder and written to
`results_R.json`, `results_Python.json` and `results_Julia.json`.

## How to read it

- **Spread of the estimators.** On data set A, tau2 runs from 0.0241 (ML) to 0.0580 (SJ); on data set B from 0.0398 (ML) to
  0.0606 (SJ). Q-based estimators (DL, HS, HE) and likelihood-based ones (ML, REML) can disagree by a factor of two with a dozen studies; the
  data cannot say which is closer to the truth, but the simulation literature can (see the credit line).
- **ML is below REML.** ML does not correct for estimating the mean, so it gives a smaller tau2 than REML on both data sets here (0.0241 against 0.0326 on A).
  The difference matters most when k is small.
- **Effect on the pooled mean.** The pooled mean moves little (0.170 to 0.188 on data set A) because the weights stay nearly proportional;
  the standard error moves more, since it grows with tau2.
- **Hand calculations.** HS, HE and DL are simple enough to write out, and the formulas reproduce `rma` to within 0 (after truncating at zero). This is a useful
  check when you doubt what a function does.
- **Heterogeneity statistics.** Under REML the I2 of data set A is 46.8 percent. I2 is computed from the estimated tau2, so it changes with the estimator too.
- **Nothing here is a simulation.** Two data sets say nothing about bias or efficiency; the comparison of estimators in the literature rests on many simulated data sets.
- **Credit.** Inspired by the topic of Viechtbauer (2005), "Bias and efficiency of meta-analytic variance estimators in the random-effects model", Journal of Educational and Behavioral Statistics, 30(3), 261-293; see the original wiki page at https://www.metafor-project.org/doku.php/analyses:viechtbauer2005 for the R version. The code and the data on this page were written for this project.
