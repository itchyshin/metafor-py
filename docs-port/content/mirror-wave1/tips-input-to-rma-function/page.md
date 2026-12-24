# Giving effect sizes to rma(): variances or standard errors

## Description

`rma()` needs two things for each study: the observed effect size and a measure of how precise it is. The first argument (`yi`) takes
the effect sizes. The second argument (`vi`) takes the **sampling variances**, not the standard errors. A standard error is the square
root of a sampling variance, so the two are easy to mix up, and a column of standard errors put in the second place is accepted
without an error: the model is fitted, the output looks ordinary, and the numbers are wrong.

This page shows the forms of input that are right, the one that is wrong, and how far apart the answers are. The data are six
invented studies with a standardized mean difference (`d`), its standard error (`se`) and its sampling variance (`var`, which is
`se` squared). They were made up for this page and come from no publication.

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

1. Type in the six studies with the columns `d`, `se` and `var`.
2. Fit the random-effects model with the variances as the second argument.
3. Fit it again with the arguments named (`yi`, `vi`), with the standard errors passed through `sei`, and with the standard errors squared by hand. All of these must give the same answer.
4. Fit it once more with the standard errors in the place of the variances, and compare.

### R

```r
# Giving effect sizes to rma(): sampling variances or standard errors (6 invented studies)
library(metafor)

# Our own made-up data: a standardized mean difference, its standard error and its sampling variance (se squared)
dat <- data.frame(study = 1:6,
                  d   = c(0.42, 0.15, 0.61, 0.28, -0.05, 0.37),
                  se  = c(0.21, 0.12, 0.30, 0.17, 0.25, 0.10),
                  var = c(0.0441, 0.0144, 0.0900, 0.0289, 0.0625, 0.0100))

# Right: the second argument is the sampling variance
fit_var <- rma(d, var, data = dat)

# Right: say by name which argument each column is
fit_named <- rma(yi = d, vi = var, data = dat)

# Right: hand over standard errors through sei
fit_sei <- rma(d, sei = se, data = dat)

# Right: square the standard errors yourself
fit_sq <- rma(d, se^2, data = dat)

# Wrong: standard errors in the place of the variances (no error is raised, only a warning about the name)
fit_wrong <- rma(d, se, data = dat)

fit_var
fit_wrong
```

### Python

```python
# Giving effect sizes to rma(): sampling variances or standard errors (6 invented studies)
import pandas as pd
import metafor as mf

# Our own made-up data: a standardized mean difference, its standard error and its sampling variance (se squared)
dat = pd.DataFrame({"study": [1, 2, 3, 4, 5, 6],
                    "d":   [0.42, 0.15, 0.61, 0.28, -0.05, 0.37],
                    "se":  [0.21, 0.12, 0.30, 0.17, 0.25, 0.10],
                    "var": [0.0441, 0.0144, 0.0900, 0.0289, 0.0625, 0.0100]})

# Right: the second argument is the sampling variance
fit_var = mf.rma("d", "var", data=dat)

# Right: say by name which argument each column is
fit_named = mf.rma(yi="d", vi="var", data=dat)

# Right: hand over standard errors through sei
fit_sei = mf.rma("d", sei="se", data=dat)

# Right: square the standard errors yourself
fit_sq = mf.rma("d", dat["se"] ** 2, data=dat)

# Wrong: standard errors in the place of the variances (no error is raised, only a warning about the name)
fit_wrong = mf.rma("d", "se", data=dat)

print(fit_var)
print(fit_wrong)
```

### Julia

```julia
# Giving effect sizes to rma(): sampling variances or standard errors (6 invented studies)
using Metafor

# Our own made-up data: a standardized mean difference, its standard error and its sampling variance (se squared)
dat = (study = 1:6,
       d   = [0.42, 0.15, 0.61, 0.28, -0.05, 0.37],
       se  = [0.21, 0.12, 0.30, 0.17, 0.25, 0.10],
       var = [0.0441, 0.0144, 0.0900, 0.0289, 0.0625, 0.0100])

# Right: the second argument is the sampling variance
fit_var = rma(:d, :var; data = dat)

# Right: hand over standard errors through sei
fit_sei = rma(:d; sei = :se, data = dat)

# Right: square the standard errors yourself
fit_sq = rma(:d, dat.se .^ 2; data = dat)

# Wrong: standard errors in the place of the variances (no error is raised, only a warning about the name)
fit_wrong = rma(:d, :se; data = dat)

println(fit_var)
println(fit_wrong)
```

In Python the column names are given as strings and in Julia as symbols, both with `data`; plain vectors work as well.

## Results

### Right against wrong (R 5.3-4 values)

| Quantity | Variances given (right) | Standard errors given as variances (wrong) |
|---|---|---|
| Pooled estimate | 0.2849 | 0.2873 |
| Standard error | 0.0662 | 0.1660 |
| 95% confidence interval | 0.1552 to 0.4147 | -0.0380 to 0.6125 |
| p value | 0.00002 | 0.08346 |
| tau^2 | 0.0017 | 0.0000 |
| Q statistic (5 df) | 5.3712 | 1.1119 |
| Weight of study 2 (percent) | 27.17 | 22.95 |

### Correct input: sampling variances as the second argument

| Correct input: sampling variances as the second argument | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Pooled estimate | 0.284948 | 0.284948 | 0.284948 | 3.3e-16 | ok |
| Standard error | 0.0661767 | 0.0661767 | 0.0661767 | 2.8e-17 | ok |
| z value | 4.30586 | 4.30586 | 4.30586 | 4.4e-15 | ok |
| p value | 1.66337e-05 | 1.66337e-05 | 1.66337e-05 | 1.2e-19 | ok |
| CI lower | 0.155244 | 0.155244 | 0.155244 | 5.6e-16 | ok |
| CI upper | 0.414652 | 0.414652 | 0.414652 | 3.9e-16 | ok |
| tau^2 | 0.00171786 | 0.00171786 | 0.00171786 | 5.6e-18 | ok |
| I^2 (percent) | 6.04304 | 6.04304 | 6.04304 | 8.0e-15 | ok |
| Q statistic (5 df) | 5.37119 | 5.37119 | 5.37119 | 2.7e-15 | ok |
| p value of Q | 0.372277 | 0.372277 | 0.372277 | 2.8e-16 | ok |
| Weight of study 1 (percent) | 9.55819 | 9.55819 | 9.55819 | 5.3e-15 | ok |
| Weight of study 2 (percent) | 27.1708 | 27.1708 | 27.1708 | 1.1e-14 | ok |

### Correct input: standard errors through sei

| Correct input: standard errors through sei | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Pooled estimate | 0.284948 | 0.284948 | 0.284948 | 3.3e-16 | ok |
| Standard error | 0.0661767 | 0.0661767 | 0.0661767 | 2.8e-17 | ok |
| z value | 4.30586 | 4.30586 | 4.30586 | 5.3e-15 | ok |
| p value | 1.66337e-05 | 1.66337e-05 | 1.66337e-05 | 1.1e-19 | ok |
| CI lower | 0.155244 | 0.155244 | 0.155244 | 5.8e-16 | ok |
| CI upper | 0.414652 | 0.414652 | 0.414652 | 3.3e-16 | ok |
| tau^2 | 0.00171786 | 0.00171786 | 0.00171786 | 1.1e-17 | ok |
| I^2 (percent) | 6.04304 | 6.04304 | 6.04304 | 2.3e-14 | ok |
| Q statistic (5 df) | 5.37119 | 5.37119 | 5.37119 | 2.7e-15 | ok |
| p value of Q | 0.372277 | 0.372277 | 0.372277 | 2.8e-16 | ok |
| Weight of study 1 (percent) | 9.55819 | 9.55819 | 9.55819 | 7.1e-15 | ok |
| Weight of study 2 (percent) | 27.1708 | 27.1708 | 27.1708 | 1.1e-14 | ok |

### Wrong input: standard errors where variances belong

| Wrong input: standard errors where variances belong | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Pooled estimate | 0.287252 | 0.287252 | 0.287252 | 1.7e-16 | ok |
| Standard error | 0.165952 | 0.165952 | 0.165952 | 3.3e-16 | ok |
| z value | 1.73094 | 1.73094 | 1.73094 | 2.4e-15 | ok |
| p value | 0.0834625 | 0.0834625 | 0.0834625 | 8.3e-17 | ok |
| CI lower | -0.0380069 | -0.0380069 | -0.0380069 | 8.4e-16 | ok |
| CI upper | 0.612511 | 0.612511 | 0.612511 | 1.0e-15 | ok |
| tau^2 | 0 | 0 | 0 | 0 | ok |
| I^2 (percent) | 0 | 0 | 0 | 0 | ok |
| Q statistic (5 df) | 1.11186 | 1.11186 | 1.11186 | 1.8e-15 | ok |
| p value of Q | 0.953049 | 0.953049 | 0.953049 | 3.3e-16 | ok |
| Weight of study 1 (percent) | 13.1142 | 13.1142 | 13.1142 | 1.8e-14 | ok |
| Weight of study 2 (percent) | 22.9499 | 22.9499 | 22.9499 | 2.1e-14 | ok |

### Do the correct forms agree with each other?

Within each language, the correct forms (variances by position, variances by name, `sei`, squared standard errors) were compared on the
twelve quantities of the tables above. The largest difference between any two correct forms is 1.1e-14 in R, 2.3e-14 in Python
and 2.0e-14 in Julia (three forms in Julia, see the note below).

## Compared with R

The three tables set the R 5.3-4 value beside the Python and Julia value for 36 quantities. The largest absolute difference from R is
2.3e-14; no quantity differs by more than 1e-6. The tolerance of the check column is 1e-6. Every value was produced by the scripts in this folder
(`input.R`, `input.py`, `input.jl`) and written to `results_R.json`, `results_Python.json` and `results_Julia.json`.

## Not yet available

- **Julia: `yi` and `vi` by keyword.** In Julia the effect sizes and the variances are the first and second positional arguments of
  `rma`; `rma(; yi = ..., vi = ...)` is not accepted, so the named form of step 3 is shown for R and Python only. `sei` is a keyword in all three.
- **Julia: the warning about the name.** R and Python warn when the name of the variable given as `vi` starts or ends with `se` or `std`
  (here: "'se' sounds like this variable may contain standard errors"). Julia `rma` does not give this warning yet, so the wrong fit
  passes silently there.

## How to read it

- **What goes wrong.** With standard errors in the place of variances, each study is treated as far less precise than it is
  (a standard error of 0.10 is read as a variance of 0.10, when the true variance is 0.01). Here the standard error of the pooled estimate grows
  from 0.0662 to 0.1660, the confidence interval widens to include zero, and the p value moves from 0.00002 to 0.08346.
- **The estimate itself may hardly move.** The pooled estimate is 0.2849 with the right input and 0.2873 with the wrong one. A plausible
  estimate is therefore no sign that the input was right; look at the standard error and the heterogeneity statistics.
- **The weights change too.** Taking the square root compresses the differences in precision between studies, so precise studies lose
  weight: study 2 has 27.17 percent of the weight with the right input and 22.95 percent with the wrong one.
- **Heterogeneity is hidden.** The Q statistic falls from 5.3712 to 1.1119, because the inflated variances make the studies look more
  consistent than they are. With other data the wrong input can hide real heterogeneity completely.
- **The warning depends on the name only.** It is triggered by a variable name that looks like a standard error. A column of
  standard errors called `x2` gives no warning in any language, and a column of variances called `sev` would give a false one.
- **Why variances.** The sampling variance is the quantity that enters the model (the weights are one over the variance plus tau^2), and
  the multivariate function `rma.mv` takes a whole variance-covariance matrix in the same place, so using variances keeps the functions consistent.
- **Good habit.** Name the arguments (`yi =`, `vi =` or `sei =`) where the language allows it, and keep the word "se" or "var" in your
  column names so that a mismatch can be seen in the call.

Inspired by the tip "Specifying Inputs to the rma() Function" on the metafor project website
(https://www.metafor-project.org/doku.php/tips:input_to_rma_function); see the original for the R version.
