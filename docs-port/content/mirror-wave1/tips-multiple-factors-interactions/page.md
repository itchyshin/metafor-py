# Models with multiple factors and their interactions

## Description

A meta-regression often has two or more categorical moderators, and the question is whether the effect of one depends on the level of the other: an interaction. This page shows how to
build such models in R metafor 5.3-4, metafor for Python and metafor for Julia: a model with main effects only, a model with the interaction, a cell-means model that gives one estimate for each
combination of the factors, all pairwise comparisons between those cells (using the `pairmat` helper to build the contrast matrix), predictions for each combination, and a factor crossed with a continuous
moderator.

The data are the 19 trials of the teacher-expectancy experiments (`dat.raudenbush1985`, standardised mean differences, from the companion data packages: Python `metadat.load("dat.raudenbush1985")`, Julia `Metadat.dat_raudenbush1985()`). The
data have two natural factors, the setting of testing (group or individual) and whether the tester was aware of the expectancy manipulation (aware or blind), but every individual-setting trial has a blind tester,
so that pair of factors has an empty cell and its interaction cannot be estimated. For the interaction examples this page therefore builds its own two-level factor from the number of weeks of prior contact between teachers and students
(`weeks`): "short" for fewer than three weeks and "long" for three or more. The cut at three weeks is a choice made for this illustration, not something the original studies defined. Crossed with the tester factor,
it fills all four cells.

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

1. Load the data, create the contact factor and a combined cell label, and count the trials in each combination.
2. Fit the main-effects model and the model with the interaction (REML).
3. Test the interaction two ways: a Wald test of its coefficient, and a likelihood ratio test of the nested models fitted by ML.
4. Fit the cell-means model and compare all pairs of cells with a contrast matrix from `pairmat`, with Holm adjustment.
5. Predict the effect in each combination from the interaction model.
6. Cross the tester factor with weeks as a continuous moderator.
7. Compare the numbers across languages.

### R

```r
# Two factors and their interaction in a meta-regression: the teacher-expectancy trials
library(metafor)
dat <- dat.raudenbush1985
dat$contact <- ifelse(dat$weeks >= 3, "long", "short")   # prior contact: three weeks or more, or less
dat$cell <- paste(dat$contact, dat$tester, sep = "/")      # the four combinations of the two factors

table(dat$contact, dat$tester)                             # every combination is observed

# Main effects only, and main effects plus the interaction (REML)
res_add <- rma(yi, vi, mods = ~ contact + tester, data = dat, method = "REML")
res_int <- rma(yi, vi, mods = ~ contact * tester, data = dat, method = "REML")
res_int

# Is the interaction needed? Wald test of its coefficient, and a likelihood ratio test (needs ML)
anova(res_int, btt = 4)
anova(rma(yi, vi, mods = ~ contact * tester, data = dat, method = "ML"),
      rma(yi, vi, mods = ~ contact + tester, data = dat, method = "ML"))

# Cell means: one coefficient per combination of the factors
res_cell <- rma(yi, vi, mods = ~ 0 + cell, data = dat, method = "REML")
res_cell

# All pairwise comparisons of the four cells, with Holm adjustment
X <- pairmat(res_cell, btt = 1:4)
anova(res_cell, X = X, adjust = "holm")

# Predicted effect in each combination from the interaction model (columns: short, blind, short x blind)
predict(res_int, newmods = rbind(c(0, 0, 0), c(0, 1, 0), c(1, 0, 0), c(1, 1, 1)))

# A factor crossed with a continuous moderator: separate slopes of weeks for each tester type
res_wt <- rma(yi, vi, mods = ~ weeks * tester, data = dat, method = "REML")
res_wt
```

### Python

```python
# Two factors and their interaction in a meta-regression: the teacher-expectancy trials
import numpy as np
import metadat
import metafor as mf

dat = metadat.load("dat.raudenbush1985", as_frame=True)
dat["contact"] = np.where(np.asarray(dat["weeks"]) >= 3, "long", "short")   # prior contact: three weeks or more, or less
dat["cell"] = dat["contact"] + "/" + dat["tester"]                           # the four combinations of the two factors

counts = {(c, t): int(((dat["contact"] == c) & (dat["tester"] == t)).sum())
          for c in ("long", "short") for t in ("aware", "blind")}             # every combination is observed

# Main effects only, and main effects plus the interaction (REML)
res_add = mf.rma(dat["yi"], dat["vi"], mods="~ contact + tester", data=dat, method="REML")
res_int = mf.rma(dat["yi"], dat["vi"], mods="~ contact * tester", data=dat, method="REML")
print(res_int)

# Is the interaction needed? Wald test of its coefficient, and a likelihood ratio test (needs ML)
wald = mf.anova(res_int, btt=[4])
ml_int = mf.rma(dat["yi"], dat["vi"], mods="~ contact * tester", data=dat, method="ML")
ml_add = mf.rma(dat["yi"], dat["vi"], mods="~ contact + tester", data=dat, method="ML")
lrt = mf.anova(ml_int, ml_add)

# Cell means: one coefficient per combination of the factors
res_cell = mf.rma(dat["yi"], dat["vi"], mods="~ 0 + cell", data=dat, method="REML")
print(res_cell)

# All pairwise comparisons of the four cells, with Holm adjustment
X = mf.pairmat(res_cell, btt=[1, 2, 3, 4])
pw = mf.anova(res_cell, X=X, adjust="holm")

# Predicted effect in each combination from the interaction model (columns: short, blind, short x blind)
pred = mf.predict(res_int, newmods=np.array([[0, 0, 0], [0, 1, 0], [1, 0, 0], [1, 1, 1]], dtype=float))

# A factor crossed with a continuous moderator: separate slopes of weeks for each tester type
res_wt = mf.rma(dat["yi"], dat["vi"], mods="~ weeks * tester", data=dat, method="REML")
print(res_wt)
```

### Julia

```julia
# Two factors and their interaction in a meta-regression: the teacher-expectancy trials
using Metafor, Metadat

d = Metadat.dat_raudenbush1985()
contact = [w >= 3 ? "long" : "short" for w in d.weeks]               # prior contact: three weeks or more, or less
dat = merge(d, (contact = contact, cell = contact .* "/" .* d.tester,))   # cell = the four combinations of the two factors

counts = [count((dat.contact .== c) .& (dat.tester .== t)) for c in ("long", "short") for t in ("aware", "blind")]   # every combination is observed

# Main effects only, and main effects plus the interaction (REML)
res_add = rma(dat.yi, dat.vi; mods = "~ contact + tester", data = dat, method = "REML")
res_int = rma(dat.yi, dat.vi; mods = "~ contact * tester", data = dat, method = "REML")
println(res_int)

# Is the interaction needed? Wald test of its coefficient, and a likelihood ratio test (needs ML)
wald = anova(res_int; btt = [4])
ml_int = rma(dat.yi, dat.vi; mods = "~ contact * tester", data = dat, method = "ML")
ml_add = rma(dat.yi, dat.vi; mods = "~ contact + tester", data = dat, method = "ML")
lrt = anova(ml_int, ml_add)

# Cell means: one coefficient per combination of the factors
res_cell = rma(dat.yi, dat.vi; mods = "~ 0 + cell", data = dat, method = "REML")
println(res_cell)

# All pairwise comparisons of the four cells, with Holm adjustment
X = pairmat(res_cell; btt = 1:4)
pw = anova(res_cell; X = X, adjust = "holm")

# Predicted effect in each combination from the interaction model (columns: short, blind, short x blind)
pred = predict(res_int; newmods = [0.0 0 0; 0 1 0; 1 0 0; 1 1 1])

# A factor crossed with a continuous moderator: separate slopes of weeks for each tester type
res_wt = rma(dat.yi, dat.vi; mods = "~ weeks * tester", data = dat, method = "REML")
println(res_wt)
```

These snippets run on their own once the package and the data package are installed. The scripts that produced the saved results (`interactions.R`, `interactions.py`, `interactions.jl`) run
these snippets and additionally write the numbers to a results file.

## Results

Factor levels are ordered alphabetically, so the reference cell is long contact with an aware tester. The R 5.3-4 interaction model has a residual tau^2 of 0.0083, against 0.0055 for the additive model.

### Number of trials in each combination

| Number of trials in each combination | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Contact / tester: long/aware | 6 | 6 | 6 | 0 | ok |
| Contact / tester: long/blind | 2 | 2 | 2 | 0 | ok |
| Contact / tester: short/aware | 4 | 4 | 4 | 0 | ok |
| Contact / tester: short/blind | 7 | 7 | 7 | 0 | ok |

### Interaction model (REML): contact * tester

With the interaction in the model, the intercept is the effect in the reference cell (-0.0846); the contact coefficient (0.3299) is the short-minus-long difference among aware testers only, the tester coefficient (0.0509) is the
blind-minus-aware difference among long-contact trials only, and the interaction coefficient (-0.0790) is how much the contact difference changes when the tester is blind. With an interaction present, the first two are conditional effects, not
averages over the other factor.

| Interaction model (REML): contact * tester | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Intercept (long contact, aware tester): estimate | -0.0845731 | -0.0845731 | -0.0845731 | 1.2e-16 | ok |
| Intercept (long contact, aware tester): standard error | 0.0730271 | 0.0730271 | 0.0730271 | 1.4e-17 | ok |
| Intercept (long contact, aware tester): p value | 0.246821 | 0.246821 | 0.246821 | 2.8e-16 | ok |
| Short minus long contact, aware testers: estimate | 0.329944 | 0.329944 | 0.329944 | 9.4e-16 | ok |
| Short minus long contact, aware testers: standard error | 0.118958 | 0.118958 | 0.118958 | 4.2e-17 | ok |
| Short minus long contact, aware testers: p value | 0.00554381 | 0.00554381 | 0.00554381 | 4.3e-17 | ok |
| Blind minus aware testers, long contact: estimate | 0.0508605 | 0.0508605 | 0.0508605 | 2.9e-16 | ok |
| Blind minus aware testers, long contact: standard error | 0.133157 | 0.133157 | 0.133157 | 1.4e-16 | ok |
| Blind minus aware testers, long contact: p value | 0.702492 | 0.702492 | 0.702492 | 1.3e-15 | ok |
| Interaction coefficient: estimate | -0.0789867 | -0.0789867 | -0.0789867 | 4.9e-16 | ok |
| Interaction coefficient: standard error | 0.185273 | 0.185273 | 0.185273 | 3.6e-16 | ok |
| Interaction coefficient: p value | 0.66987 | 0.66987 | 0.66987 | 1.6e-15 | ok |
| Residual tau^2 | 0.0082651 | 0.0082651 | 0.0082651 | 1.2e-17 | ok |
| QE (15 df) | 22.4624 | 22.4624 | 22.4624 | 4.3e-14 | ok |
| QM (3 df) | 11.6191 | 11.6191 | 11.6191 | 4.6e-14 | ok |
| p value of QM | 0.00880881 | 0.00880881 | 0.00880881 | 2.9e-17 | ok |
| R^2 | 56.0982 | 56.0982 | 56.0982 | 5.7e-14 | ok |

### Main effects only, and tests of the interaction

The interaction is not supported by these data: the Wald p value is 0.6699 and the likelihood ratio test gives p = 0.5448. The two tests are different approximations and agree here only in their conclusion. The likelihood ratio test compares the models
by ML because REML likelihoods of models with different fixed effects are not comparable.

| Main effects only, and tests of the interaction | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Additive model: residual tau^2 | 0.00551856 | 0.00551856 | 0.00551856 | 1.6e-17 | ok |
| Additive model: QM (2 df) | 11.9105 | 11.9105 | 11.9105 | 4.4e-14 | ok |
| Additive model: R^2 | 70.687 | 70.687 | 70.687 | 8.5e-14 | ok |
| Wald test of the interaction (REML): QM | 0.181754 | 0.181754 | 0.181754 | 2.2e-15 | ok |
| Wald test of the interaction (REML): p value | 0.66987 | 0.66987 | 0.66987 | 1.6e-15 | ok |
| Likelihood ratio test, ML fits: LRT | 0.366794 | 0.366794 | 0.366794 | 7.2e-15 | ok |
| Likelihood ratio test, ML fits: p value | 0.544757 | 0.544757 | 0.544757 | 3.7e-15 | ok |

### Cell means model (REML): one coefficient per combination

The cell-means model contains the same information as the interaction model (same residual tau^2, same QE) but reports each cell directly, which is often easier to read and report. Its test of moderators tests whether all four means are zero, not whether they differ.

| Cell means model (REML): one coefficient per combination | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Mean, long/aware: estimate | -0.0845731 | -0.0845731 | -0.0845731 | 2.8e-17 | ok |
| Mean, long/aware: standard error | 0.0730271 | 0.0730271 | 0.0730271 | 0 | ok |
| Mean, long/blind: estimate | -0.0337125 | -0.0337125 | -0.0337125 | 6.9e-18 | ok |
| Mean, long/blind: standard error | 0.111346 | 0.111346 | 0.111346 | 2.5e-16 | ok |
| Mean, short/aware: estimate | 0.245371 | 0.245371 | 0.245371 | 5.6e-17 | ok |
| Mean, short/aware: standard error | 0.0939047 | 0.0939047 | 0.0939047 | 5.6e-17 | ok |
| Mean, short/blind: estimate | 0.217244 | 0.217244 | 0.217244 | 3.1e-16 | ok |
| Mean, short/blind: standard error | 0.0881878 | 0.0881878 | 0.0881878 | 4.2e-17 | ok |
| Residual tau^2 | 0.0082651 | 0.0082651 | 0.0082651 | 6.9e-18 | ok |
| QE (15 df) | 22.4624 | 22.4624 | 22.4624 | 3.9e-14 | ok |

### Pairwise comparisons of the four cells (Holm-adjusted p values)

`pairmat(res_cell, btt = 1:4)` builds a six-row matrix; each row is minus one coefficient plus another. Passing it to `anova` as `X` gives each difference with its standard error and a Holm-adjusted p value. Only
two of the six contrasts fall below 0.05 after adjustment, both between a short-contact cell and the long-contact aware cell. The long-contact blind cell has only two trials, so every comparison with it is imprecise.

| Pairwise comparisons of the four cells (Holm-adjusted p values) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| long/blind - long/aware: estimate | 0.0508605 | 0.0508605 | 0.0508605 | 4.2e-17 | ok |
| long/blind - long/aware: standard error | 0.133157 | 0.133157 | 0.133157 | 1.4e-16 | ok |
| long/blind - long/aware: adjusted p value | 1 | 1 | 1 | 0 | ok |
| short/aware - long/aware: estimate | 0.329944 | 0.329944 | 0.329944 | 2.8e-16 | ok |
| short/aware - long/aware: standard error | 0.118958 | 0.118958 | 0.118958 | 5.6e-17 | ok |
| short/aware - long/aware: adjusted p value | 0.0332629 | 0.0332629 | 0.0332629 | 4.9e-17 | ok |
| short/blind - long/aware: estimate | 0.301817 | 0.301817 | 0.301817 | 5.6e-17 | ok |
| short/blind - long/aware: standard error | 0.114499 | 0.114499 | 0.114499 | 4.0e-16 | ok |
| short/blind - long/aware: adjusted p value | 0.0419472 | 0.0419472 | 0.0419472 | 8.3e-17 | ok |
| short/aware - long/blind: estimate | 0.279083 | 0.279083 | 0.279083 | 3.9e-16 | ok |
| short/aware - long/blind: standard error | 0.145657 | 0.145657 | 0.145657 | 5.0e-16 | ok |
| short/aware - long/blind: adjusted p value | 0.221446 | 0.221446 | 0.221446 | 3.9e-16 | ok |
| short/blind - long/blind: estimate | 0.250957 | 0.250957 | 0.250957 | 1.1e-16 | ok |
| short/blind - long/blind: standard error | 0.142039 | 0.142039 | 0.142039 | 8.3e-17 | ok |
| short/blind - long/blind: adjusted p value | 0.231774 | 0.231774 | 0.231774 | 4.4e-16 | ok |
| short/blind - short/aware: estimate | -0.0281262 | -0.0281262 | -0.0281262 | 6.9e-17 | ok |
| short/blind - short/aware: standard error | 0.128822 | 0.128822 | 0.128822 | 1.4e-16 | ok |
| short/blind - short/aware: adjusted p value | 1 | 1 | 1 | 0 | ok |

### Predicted effect in each combination (interaction model)

Each row of `newmods` gives the values of the three non-intercept columns of the interaction model (short contact, blind tester, and their product). The predicted effects equal the cell means above.

| Predicted effect in each combination (interaction model) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| long/aware: predicted effect | -0.0845731 | -0.0845731 | -0.0845731 | 1.2e-16 | ok |
| long/aware: standard error | 0.0730271 | 0.0730271 | 0.0730271 | 1.4e-17 | ok |
| long/blind: predicted effect | -0.0337125 | -0.0337125 | -0.0337125 | 2.7e-16 | ok |
| long/blind: standard error | 0.111346 | 0.111346 | 0.111346 | 2.5e-16 | ok |
| short/aware: predicted effect | 0.245371 | 0.245371 | 0.245371 | 2.2e-16 | ok |
| short/aware: standard error | 0.0939047 | 0.0939047 | 0.0939047 | 4.2e-17 | ok |
| short/blind: predicted effect | 0.217244 | 0.217244 | 0.217244 | 4.2e-16 | ok |
| short/blind: standard error | 0.0881878 | 0.0881878 | 0.0881878 | 5.6e-17 | ok |

### Weeks of contact crossed with tester type

For a continuous moderator crossed with a factor, the model estimates one slope per factor level. The coefficient of the product term is the difference between the slope for blind testers and the slope for aware testers.

| Weeks of contact crossed with tester type | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Intercept: estimate | 0.189724 | 0.189724 | 0.189724 | 3.9e-16 | ok |
| Intercept: standard error | 0.0979504 | 0.0979504 | 0.0979504 | 4.2e-17 | ok |
| Intercept: p value | 0.0527531 | 0.0527531 | 0.0527531 | 7.6e-17 | ok |
| Slope of weeks for aware testers: estimate | -0.0160288 | -0.0160288 | -0.0160288 | 6.9e-18 | ok |
| Slope of weeks for aware testers: standard error | 0.00775206 | 0.00775206 | 0.00775206 | 4.3e-18 | ok |
| Slope of weeks for aware testers: p value | 0.0386699 | 0.0386699 | 0.0386699 | 4.9e-17 | ok |
| Blind minus aware testers at 0 weeks: estimate | 0.0435128 | 0.0435128 | 0.0435128 | 1.5e-16 | ok |
| Blind minus aware testers at 0 weeks: standard error | 0.143698 | 0.143698 | 0.143698 | 4.4e-16 | ok |
| Blind minus aware testers at 0 weeks: p value | 0.762036 | 0.762036 | 0.762036 | 1.6e-15 | ok |
| Difference in slopes (interaction): estimate | -0.00151604 | -0.00151604 | -0.00151604 | 9.5e-18 | ok |
| Difference in slopes (interaction): standard error | 0.0149314 | 0.0149314 | 0.0149314 | 1.4e-17 | ok |
| Difference in slopes (interaction): p value | 0.919127 | 0.919127 | 0.919127 | 5.6e-16 | ok |
| Residual tau^2 | 0.020296 | 0.020296 | 0.020296 | 3.8e-17 | ok |
| QM (3 df) | 7.01017 | 7.01017 | 7.01017 | 5.3e-15 | ok |
| p value of QM | 0.0715743 | 0.0715743 | 0.0715743 | 1.5e-16 | ok |
| R^2 | 0 | 0 | 0 | 0 | ok |

## Compared with R

The tables above set the R 5.3-4 value beside the Python and Julia value for 80 quantities. The largest absolute difference from R in any of them is 8.5e-14; no quantity differs by more than 1e-6. The tolerance used for the check column is 1e-6. Every value was produced by the scripts in this folder and written to `results_R.json`, `results_Python.json` and `results_Julia.json`.

## How to read it

- **Conditional versus average effects.** In a model with an interaction, each lower-order coefficient is the effect at the reference level of the other factor. Report cell means or contrasts when you need effects elsewhere.
- **The interaction is tested, not assumed.** Fit the additive model first when the sample is small; with 19 trials and four cells, one cell has only two trials, so interaction tests have little power. A non-significant interaction is not evidence that it is absent.
- **Empty cells.** When a combination of factor levels is never observed (as for setting and tester here), the interaction column is redundant and cannot be estimated; drop it or choose another pair of factors.
- **Multiple comparisons.** Six pairwise contrasts among four cells call for an adjustment; `adjust = "holm"` controls the familywise error rate without the conservatism of Bonferroni.
- **Constructed factor.** The contact factor was created by cutting a continuous variable, which discards information. The continuous version, crossed with the tester factor, is in the last table.

Inspired by the page "Models with Multiple Factors and Their Interaction" on the metafor project website (https://www.metafor-project.org/doku.php/tips:multiple_factors_interactions); see the original for the R version. The text, code and data handling here were written for this project.
