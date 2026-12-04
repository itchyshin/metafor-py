# Models with multiple factors and their interactions

```{raw} html
<p class="crumb"><a href="index.html">Tips and notes</a> / Models with multiple factors and their interactions</p>
```

R version of this note: [the <code>metafor</code> project tip](https://www.metafor-project.org/doku.php/tips:multiple_factors_interactions).

Checked against R <code>metafor</code> 5.3-4: 80 values, largest difference 8.5e-14. [Details](../r-check/notes/multiple-factors-interactions.md)

## Description

A meta-regression often has two or more categorical moderators, and the question is whether the effect of one depends on the level of the other: an interaction.

The data are the 19 trials of the teacher-expectancy experiments (`dat.raudenbush1985`, standardised mean differences, from the metadat collection: Python `load_dataset("dat.raudenbush1985")`). The
data have two natural factors, the setting of testing (group or individual) and whether the tester was aware of the expectancy manipulation (aware or blind), but every individual-setting trial has a blind tester,
so that pair of factors has an empty cell and its interaction cannot be estimated. For the interaction examples this page therefore builds its own two-level factor from the number of weeks of prior contact between teachers and students
(`weeks`): "short" for fewer than three weeks and "long" for three or more. The cut at three weeks is a choice made for this illustration, not something the original studies defined. Crossed with the tester factor,
it fills all four cells.

## Code

1. Load the data, create the contact factor and a combined cell label, and count the trials in each combination.
2. Fit the main-effects model and the model with the interaction (REML).
3. Test the interaction two ways: a Wald test of its coefficient, and a likelihood ratio test of the nested models fitted by ML.
4. Fit the cell-means model and compare all pairs of cells with a contrast matrix from `pairmat`, with Holm adjustment.
5. Predict the effect in each combination from the interaction model.
6. Cross the tester factor with weeks as a continuous moderator.

```python
# Two factors and their interaction in a meta-regression: the teacher-expectancy trials
import numpy as np
import metafor as mf

dat = mf.load_dataset("dat.raudenbush1985")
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

These snippets run on their own from a clone of the repository (see Getting started).

## Output

What the code above prints:

```text
Mixed-Effects Model (k = 19; tau^2 estimator: REML)

tau^2 (estimated amount of residual heterogeneity):     0.0083 (SE = 0.0134)
tau (square root of estimated tau^2 value):             0.0909
I^2 (residual heterogeneity / unaccounted variability): 21.33%
H^2 (unaccounted variability / sampling variability):   1.27
R^2 (amount of heterogeneity accounted for):            56.10%

Test for Residual Heterogeneity:
QE(df = 15) = 22.4624, p-val = 0.0962

Test of Moderators (coefficients 2:4):
QM(df = 3) = 11.6191, p-val = 0.0088

Model Results:

                          estimate      se     zval    pval    ci.lb   ci.ub 
intrcpt                    -0.0846  0.0730  -1.1581  0.2468  -0.2277  0.0586 
contactshort                0.3299  0.1190   2.7736  0.0055   0.0968  0.5631 
testerblind                 0.0509  0.1332   0.3820  0.7025  -0.2101  0.3118 
contactshort:testerblind   -0.0790  0.1853  -0.4263  0.6699  -0.4421  0.2841 
                             
intrcpt                      
contactshort              ** 
testerblind                  
contactshort:testerblind     

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


Mixed-Effects Model (k = 19; tau^2 estimator: REML)

tau^2 (estimated amount of residual heterogeneity):     0.0083 (SE = 0.0134)
tau (square root of estimated tau^2 value):             0.0909
I^2 (residual heterogeneity / unaccounted variability): 21.33%
H^2 (unaccounted variability / sampling variability):   1.27
R^2 (amount of heterogeneity accounted for):            56.10%

Test for Residual Heterogeneity:
QE(df = 15) = 22.4624, p-val = 0.0962

Test of Moderators (coefficients 1:4):
QM(df = 4) = 14.3290, p-val = 0.0063

Model Results:

                 estimate      se     zval    pval    ci.lb   ci.ub     
celllong/aware    -0.0846  0.0730  -1.1581  0.2468  -0.2277  0.0586     
celllong/blind    -0.0337  0.1113  -0.3028  0.7621  -0.2519  0.1845     
cellshort/aware    0.2454  0.0939   2.6130  0.0090   0.0613  0.4294  ** 
cellshort/blind    0.2172  0.0882   2.4634  0.0138   0.0444  0.3901   * 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


Mixed-Effects Model (k = 19; tau^2 estimator: REML)

tau^2 (estimated amount of residual heterogeneity):     0.0203 (SE = 0.0189)
tau (square root of estimated tau^2 value):             0.1425
I^2 (residual heterogeneity / unaccounted variability): 40.07%
H^2 (unaccounted variability / sampling variability):   1.67
R^2 (amount of heterogeneity accounted for):            0.00%

Test for Residual Heterogeneity:
QE(df = 15) = 27.4156, p-val = 0.0255

Test of Moderators (coefficients 2:4):
QM(df = 3) = 7.0102, p-val = 0.0716

Model Results:

                   estimate      se     zval    pval    ci.lb    ci.ub    
intrcpt              0.1897  0.0980   1.9369  0.0528  -0.0023   0.3817  . 
weeks               -0.0160  0.0078  -2.0677  0.0387  -0.0312  -0.0008  * 
testerblind          0.0435  0.1437   0.3028  0.7620  -0.2381   0.3252    
weeks:testerblind   -0.0015  0.0149  -0.1015  0.9191  -0.0308   0.0277    

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1
```

## Results

Factor levels are ordered alphabetically, so the reference cell is long contact with an aware tester.

### Interaction model (REML): contact * tester

With the interaction in the model, the intercept is the effect in the reference cell (-0.0846); the contact coefficient (0.3299) is the short-minus-long difference among aware testers only, the tester coefficient (0.0509) is the
blind-minus-aware difference among long-contact trials only, and the interaction coefficient (-0.0790) is how much the contact difference changes when the tester is blind. With an interaction present, the first two are conditional effects, not
averages over the other factor.

### Main effects only, and tests of the interaction

The interaction is not supported by these data: the Wald p value is 0.6699 and the likelihood ratio test gives p = 0.5448. The two tests are different approximations and agree here only in their conclusion. The likelihood ratio test compares the models
by ML because REML likelihoods of models with different fixed effects are not comparable.

| Main effects only, and tests of the interaction | Python |
|---|---|
| Additive model: residual tau^2 | 0.00551856 |
| Additive model: QM (2 df) | 11.9105 |
| Additive model: R^2 | 70.687 |
| Wald test of the interaction (REML): QM | 0.181754 |
| Wald test of the interaction (REML): p value | 0.66987 |
| Likelihood ratio test, ML fits: LRT | 0.366794 |
| Likelihood ratio test, ML fits: p value | 0.544757 |

### Cell means model (REML): one coefficient per combination

The cell-means model contains the same information as the interaction model (same residual tau^2, same QE) but reports each cell directly, which is often easier to read and report. Its test of moderators tests whether all four means are zero, not whether they differ.

### Pairwise comparisons of the four cells (Holm-adjusted p values)

`pairmat(res_cell, btt = 1:4)` builds a six-row matrix; each row is minus one coefficient plus another. Passing it to `anova` as `X` gives each difference with its standard error and a Holm-adjusted p value. Only
two of the six contrasts fall below 0.05 after adjustment, both between a short-contact cell and the long-contact aware cell. The long-contact blind cell has only two trials, so every comparison with it is imprecise.

### Predicted effect in each combination (interaction model)

Each row of `newmods` gives the values of the three non-intercept columns of the interaction model (short contact, blind tester, and their product). The predicted effects equal the cell means above.

### Weeks of contact crossed with tester type

For a continuous moderator crossed with a factor, the model estimates one slope per factor level. The coefficient of the product term is the difference between the slope for blind testers and the slope for aware testers.

## How to read this

In a model with an interaction, each lower-order coefficient is the effect at the reference level of the other factor. Report cell means or contrasts when you need effects elsewhere. Fit the additive model first when the sample is small; with 19 trials and four cells, one cell has only two trials, so interaction tests have little power. A non-significant interaction is not evidence that it is absent. When a combination of factor levels is never observed (as for setting and tester here), the interaction column is redundant and cannot be estimated; drop it or choose another pair of factors. Six pairwise contrasts among four cells call for an adjustment; `adjust = "holm"` controls the familywise error rate without the conservatism of Bonferroni.


## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
