# When tau^2 goes up after adding a moderator

```{raw} html
<p class="crumb"><a href="index.html">Tips and notes</a> / When tau^2 goes up after adding a moderator</p>
```

R version of this note: [the <code>metafor</code> project tip](https://www.metafor-project.org/doku.php/tips:increasing_tau2_when_adding_moderators).

Checked against R <code>metafor</code> 5.3-4: 29 values, largest difference 1.7e-13. [Details](../r-check/notes/increasing-tau2-when-adding-moderators.md)

## Description

In a meta-regression the estimate of tau^2 is the leftover, residual heterogeneity after the moderators have been accounted for. People often expect that adding a
moderator can only lower it, and are surprised, sometimes alarmed, when it goes up. This page shows that this can happen with perfectly ordinary data, explains why it is not a
bug, and gives the numbers that tell you what the moderator did. We use two examples: 48 trials of writing-to-learn interventions with school grade level as the moderator
(data set `dat.bangertdrowns2004` from the metadat collection; rows not shown) and a table of eight invented studies written out in the scripts, where the effect is easy to see.

## Code

1. Fit the random-effects model without moderator and the meta-regression with the moderator, both by REML, and compare tau^2.
2. Fit the same two models by maximum likelihood and compare them with a likelihood ratio test (full model first, reduced model second).
3. Test the moderator with an omnibus Wald test (`anova` with `btt`); read the pseudo-R^2.
4. Repeat with the eight-study example, where tau^2 rises a lot under REML.
5. Plot the meta-regression.

```python
# Why the residual tau^2 can go up when a moderator is added
import numpy as np
import metafor as mf

# Part 1: writing-intervention trials (48 studies), grade level (1 to 4) as a moderator
d = mf.load_dataset("dat.bangertdrowns2004")
yi, vi = d["yi"].to_numpy(float), d["vi"].to_numpy(float)
grade = d["grade"].to_numpy(float)
res0 = mf.rma(yi, vi, method="REML")                    # no moderator: total tau^2
res1 = mf.rma(yi, vi, mods=grade, method="REML")        # residual tau^2 given grade

# The same two models with maximum likelihood, which also allows a likelihood ratio test
res0_ml = mf.rma(yi, vi, method="ML")
res1_ml = mf.rma(yi, vi, mods=grade, method="ML")
lrt = mf.anova(res1_ml, res0_ml)                        # full model first, reduced model second

# Omnibus (Wald) test of the moderator in the REML model (coefficient 2; the intercept is coefficient 1)
wald = mf.anova(res1, btt=[2])

# Part 2: eight made-up studies and a two-group moderator, where the increase is large
yi2 = np.array([-0.37, 0.76, 0.30, -0.46, 0.07, 0.02, -0.09, 0.77])
vi2 = np.array([0.18, 0.09, 0.04, 0.17, 0.07, 0.19, 0.14, 0.05])
x = np.repeat([0.0, 1.0], 4)
toy0    = mf.rma(yi2, vi2, method="REML")
toy1    = mf.rma(yi2, vi2, mods=x, method="REML")
toy0_ml = mf.rma(yi2, vi2, method="ML")
toy1_ml = mf.rma(yi2, vi2, mods=x, method="ML")

# Scatter plot with the fitted line for the moderator model
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from metafor.plot_render import render
r = mf.regplot(res1, mod=2, xlab="Grade level", ylab="Standardized mean difference", xlim=(0.5, 4.5), refline=0, draw=False)
fig, ax = render(r["trace"], figsize=(7, 5.5)); fig.set_size_inches(7, 5.5)
fig.savefig("regplot_Python.png", dpi=150); plt.close(fig)
```

The moderator is called by position in the two Wald tests: coefficient 1 is the intercept and coefficient 2 is grade (or the group indicator).

## Output

The code above fits the models and prints nothing. Add these lines at the end to print the results:

```python
print("REML tau2, no moderator and with grade:", res0.tau2, res1.tau2)
print(lrt)
print(wald)
print("toy data, REML tau2:", toy0.tau2, toy1.tau2, " ML tau2:", toy0_ml.tau2, toy1_ml.tau2)
```

What the code prints with those lines added:

```text
REML tau2, no moderator and with grade: 0.04994108387488671 0.05377894308182594

        df     AIC     BIC    AICc   logLik    LRT   pval       QE  tau^2 
Full     3 42.3849 47.9985 42.9304 -18.1925               107.0874 0.0476 
Reduced  2 40.5243 44.2667 40.7910 -18.2622 0.1394 0.7089 107.1061 0.0470 
            R^2 
Full            
Reduced 0.0000% 


Test of Moderators (coefficient 2):
QM(df = 1) = 0.1536, p-val = 0.6951

toy data, REML tau2: 0.10794918888077838 0.14272087967336528  ML tau2: 0.07962669057692172 0.07754936368124349
```

## Results

### Eight made-up studies, two groups of four

| Eight made-up studies, two groups of four | Python |
|---|---|
| tau^2, REML, no moderator | 0.107949 |
| tau^2, REML, group | 0.142721 |
| tau^2, ML, no moderator | 0.0796267 |
| tau^2, ML, group | 0.0775494 |
| I^2 (percent), REML, no moderator | 54.7183 |
| I^2 (percent), REML, group | 59.7855 |
| Group difference (slope), REML | 0.104912 |
| Standard error of the slope | 0.350853 |
| QM of the group difference | 0.0894129 |
| p value of QM | 0.764925 |
| R^2 reported | 0 |

### Plot of the meta-regression

Grade level against the standardized mean difference, with the fitted line and its confidence band. Circle area follows the study weight. The line is almost flat.

![Meta-regression plot drawn in Python](increasing-tau2-when-adding-moderators_files/regplot_Python.png)

The R version of this note, with its own figure, is at [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/tips:increasing_tau2_when_adding_moderators).

## How to read this

Adding grade as a moderator moves tau squared from 0.0499 to 0.0538, so it goes up. That can happen: when the moderator explains nothing, both values estimate the same variance, each with its own sampling error. The slope is 0.0148 per grade (standard error 0.0377), the omnibus test gives p = 0.6951 and the likelihood ratio test p = 0.7089. The fitted line in the figure is almost flat, so there is nothing here for the moderator to explain.


## Not yet available

Nothing needed for this page is missing from the Python copy. The comparison of the two ML fits uses `anova(full, reduced)` in both, with the full model first.

## Credit

Inspired by the "Increasing Value of tau2 When Adding Moderators" page of the <code>metafor</code> project documentation, [https://www.metafor-project.org/doku.php/tips:increasing_tau2_when_adding_moderators](https://www.metafor-project.org/doku.php/tips:increasing_tau2_when_adding_moderators); see the original for the R version. The text, code, made-up data and figures on this page were written for this project.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
