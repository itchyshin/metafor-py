# Network meta-analysis from arm-level counts: smoking cessation

```{raw} html
<p class="crumb"><a href="index.html">Analysis examples</a> / Network meta-analysis from arm-level counts: smoking cessation</p>
```

R functions used here: [`rma.mv`](https://wviechtb.github.io/metafor/reference/rma.mv.html) (R has no separate write-up of this analysis).

Checked against R <code>metafor</code> 5.3-4: 68 values, largest difference 7.0e-10. [Details](../r-check/analyses/network-hasselblad1998.md)

## Description

Many networks of trials report counts: how many people in each arm had the event. This page starts from such arm-level data and shows two ways to fit the same network meta-analysis with `rma.mv`.
The *arm-based* route keeps one row per arm, models the log odds of each arm, and gives every trial its own fixed intercept, so that only differences within trials inform the treatment effects.
The *contrast-based* route first turns each trial into log odds ratios against a reference arm (the route of the page "Network meta-analysis from contrasts: glucose-lowering drugs", whose helper code is reused here).
With REML estimation the two routes are the same model, and the page checks that they give the same numbers.

The data are `dat.hasselblad1998` from the metadat collection: 24 trials (50 arms, two trials with three arms) of four smoking cessation strategies: no contact, self-help, individual counselling and group counselling. The outcome is the number of participants who had stopped smoking at follow-up.

## Code

1. Load the arm-level counts (columns `study`, `trt`, `xi`, `ni`) and compute the log odds of quitting and its sampling variance for every arm with `escalc` (measure `"PLO"`).
2. Arm-based model: `rma.mv` with a fixed intercept per trial, three treatment indicators (no contact is the reference) and a random effect for each arm within a trial with correlation 1/2.
3. Contrast-based model: reshape with `to.wide`, take differences of log odds, build `V` with `bldiag` (two contrasts of a three-arm trial share the reference arm and covary by its variance), add contrast columns with `contrmat`, fit with `rma.mv`.
4. Turn the three basic parameters into odds ratios for all six pairs with `predict` and `transf = exp`.
5. Check consistency with the design model, without and with heterogeneity.
6. Go back from the contrast table to group rows with `to.long`.
7. Draw the network.

```python
# Network meta-analysis from arm-level counts: 4 smoking cessation strategies, 24 trials, outcome = number who quit
from itertools import combinations
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import metafor as mf

arms = mf.load_dataset("dat.hasselblad1998")[["study", "trt", "xi", "ni"]]   # one row per trial arm: quitters xi out of ni
es = mf.escalc(measure="PLO", xi=arms["xi"], ni=arms["ni"])                  # log odds of quitting per arm (adds 1/2 to an arm with 0 events)
arms = arms.assign(yi=np.asarray(es["yi"]), vi=np.asarray(es["vi"]))

# Route 1, arm-based: a fixed intercept for every trial, treatment effects against no contact,
# and a random effect per arm with correlation 1/2 within a trial
others = ["self_help", "ind_counseling", "grp_counseling"]
arms = arms.assign(sid=arms["study"].map("s{:02d}".format), **{t: (arms["trt"] == t).astype(float) for t in others})
res_arm = mf.rma_mv(arms["yi"], arms["vi"], mods="~ 0 + sid + self_help + ind_counseling + grp_counseling",
                    random="~ trt | study", rho=0.5, data=arms)
print(pd.DataFrame({"estimate": np.ravel(res_arm.beta), "se": np.ravel(res_arm.se)}, index=res_arm.beta_names).tail(3))

# Route 2, contrast-based: one row per contrast against the reference arm of the trial (no contact when present)
wide = mf.to_wide(arms[["study", "trt", "xi", "ni", "yi", "vi"]], study="study", grp="trt", ref="no_contact",
                  grpvars=["xi", "ni", "yi", "vi"])
dat = pd.DataFrame(wide.to_dict())
dat = dat.assign(lor=dat["yi.1"] - dat["yi.2"],     # log odds ratio
                 vlor=dat["vi.1"] + dat["vi.2"])    # its sampling variance

# Sampling covariance matrix: contrasts of a multi-arm trial share the reference arm and covary by its variance
def block(s):
    b = np.full((len(s), len(s)), s["vi.2"].iloc[0])
    np.fill_diagonal(b, s["vlor"])
    return b

V = mf.bldiag(*[block(s) for _, s in dat.groupby("study", sort=False)])   # one block per trial, in row order

# Contrast columns (+1 first treatment, -1 second), no contact last, then the consistency model
X = mf.contrmat(dat, grp1="trt.1", grp2="trt.2", last="no_contact", append=False)
X = pd.DataFrame(np.asarray(X), columns=X.dimnames[1], index=dat.index)
dat = dat.join(X)
trts = [t for t in X.columns if t != "no_contact"]
cons = "~ 0 + " + " + ".join(trts)
res = mf.rma_mv(dat["lor"], V, mods=cons, random="~ comp | study", rho=0.5, data=dat)
print(res)

# League table as odds ratios: all 6 pairwise comparisons
all_trts = trts + ["no_contact"]
pairs = list(combinations(all_trts, 2))
L = np.array([[(t == a) - (t == b) for t in trts] for a, b in pairs], dtype=float)
league = mf.predict(res, newmods=L, transf=np.exp)
league_tab = pd.DataFrame(pairs, columns=["first", "second"]).assign(
    OR=np.ravel(league.pred), ci_lb=np.ravel(league.ci_lb), ci_ub=np.ravel(league.ci_ub))
print(league_tab.round(3))

# Inconsistency: design model (one parameter per design and contrast) against the consistency model
dat["dpar"] = dat["design"] + ":" + dat["comp"]
fe_cons = mf.rma_mv(dat["lor"], V, mods=cons, data=dat, method="ML")
fe_des = mf.rma_mv(dat["lor"], V, mods="~ 0 + dpar", data=dat, method="ML")
q_split = mf.anova(fe_des, fe_cons)                  # common-effect version: LRT equals Q(total) - Q(within designs)
re_cons = mf.rma_mv(dat["lor"], V, mods=cons, random="~ comp | study", rho=0.5, data=dat, method="ML")
re_des = mf.rma_mv(dat["lor"], V, mods="~ 0 + dpar", random="~ comp | study", rho=0.5, data=dat, method="ML")
lrt_inc = mf.anova(re_des, re_cons)                  # random-effects version
print(q_split)
print(lrt_inc)

# Back to one row per group: to_long() rebuilds group rows from the contrast table (useful when data arrive as 2x2 tables)
tables = dat[["study", "comp", "xi.1", "ni.1", "xi.2", "ni.2"]]
long = mf.to_long(measure="OR", ai=tables["xi.1"], n1i=tables["ni.1"], ci=tables["xi.2"], n2i=tables["ni.2"], data=tables)
long = pd.DataFrame({name: (col.as_character() if hasattr(col, "as_character") else col)   # factor columns become strings
                     for name, col in long.to_dict().items()})
print(long.head(4))

# Figure: the network (line width = number of contrasts making that comparison, point size = number of arms)
edges = dat.groupby(["trt.1", "trt.2"]).size().rename("n").reset_index()
ang = 2 * np.pi * np.arange(len(all_trts)) / len(all_trts) + np.pi / 4
pos = pd.DataFrame({"x": np.cos(ang), "y": np.sin(ang)}, index=all_trts)
fig, ax = plt.subplots(figsize=(6, 5.5))
for _, e in edges.iterrows():
    ax.plot(pos.loc[[e["trt.1"], e["trt.2"]], "x"], pos.loc[[e["trt.1"], e["trt.2"]], "y"], color="grey", lw=e["n"], zorder=1)
ax.scatter(pos["x"], pos["y"], s=25 * arms["trt"].value_counts()[all_trts], color="steelblue", edgecolor="black", zorder=2)
for t, p in pos.iterrows():
    ax.annotate(t, (1.3 * p["x"], 1.3 * p["y"]), ha="center", va="center")
ax.set(xlim=(-1.6, 1.6), ylim=(-1.4, 1.4), aspect="equal")
ax.axis("off")
fig.savefig("network_Python.png", dpi=200, bbox_inches="tight")
plt.close(fig)
```

The functions `block`, the pairs matrix `L` and the design-model comparison are the same as on the glucose-lowering page; only the effect size changes.

## Output

What the code above prints:

```text
                estimate        se
self_help       0.396477  0.328402
ind_counseling  0.707996  0.195110
grp_counseling  0.867078  0.371867

Multivariate Meta-Analysis Model (k = 26; method: REML)

Variance Components:

outer factor: study (nlvls = 24)
inner factor: comp  (nlvls = 6)

            estim    sqrt  fixed 
tau^2      0.4494  0.6704     no 
rho        0.5000            yes 

Test for Residual Heterogeneity:
QE(df = 23) = 202.4933, p-val < .0001

Test of Moderators (coefficients 1:3):
QM(df = 3) = 14.4057, p-val = 0.0024

Model Results:

                estimate      se    zval    pval    ci.lb   ci.ub      
grp_counseling    0.8671  0.3719  2.3317  0.0197   0.1382  1.5959    * 
ind_counseling    0.7080  0.1951  3.6287  0.0003   0.3256  1.0904  *** 
self_help         0.3965  0.3284  1.2073  0.2273  -0.2472  1.0401      

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1

            first          second     OR  ci_lb  ci_ub
0  grp_counseling  ind_counseling  1.172  0.587  2.342
1  grp_counseling       self_help  1.601  0.724  3.542
2  grp_counseling      no_contact  2.380  1.148  4.933
3  ind_counseling       self_help  1.365  0.703  2.653
4  ind_counseling      no_contact  2.030  1.385  2.975
5       self_help      no_contact  1.487  0.781  2.830

        df      AIC      BIC     AICc    logLik     LRT   pval       QE 
Full    10 205.5052 218.0861 220.1718  -92.7526                187.3124 
Reduced  3 206.6860 210.4603 207.7770 -100.3430 15.1809 0.0337 202.4933 


        df     AIC     BIC    AICc   logLik    LRT   pval       QE 
Full    11 78.4870 92.3261 97.3441 -28.2435               187.3124 
Reduced  4 70.9275 75.9599 72.8323 -31.4638 6.4405 0.4894 202.4933 

   study   comp  xi.1  ni.1  xi.2  ni.2 study.1 group   out1   out2
0      1  in-no   363   714    75   731       1     1  363.0  351.0
1      1  in-no   363   714    75   731       1     2   75.0  656.0
2      2  gr-no    10   138     9   140       2     1   10.0  128.0
3      2  gr-no    10   138     9   140       2     2    9.0  131.0
```

## Results

Compared with no contact, the odds of quitting are higher by a factor of 2.03 (95% interval 1.38 to 2.98) with individual counselling, 2.38 (95% interval 1.15 to 4.93) with group counselling and 1.49 (95% interval 0.78 to 2.83) with self-help.
The heterogeneity variance is large (tau^2 = 0.449 on the log odds ratio scale).

### Figure: The network of comparisons

![The network of comparisons, Python](network-hasselblad1998_files/network_Python.png)

The figure is drawn with matplotlib. Line width shows the number of contrast rows for a pair of treatments (individual counselling against no contact: 15; every other pair: 2 or 3), point size the number of arms.

### Inconsistency: design model against consistency model

The design model has 10 parameters (one for each of the six two-arm designs and two for each of the two three-arm designs) against 3 in the consistency model, hence 7 degrees of freedom.

### Back to group rows with to.long

| Back to group rows with to.long | Python |
|---|---|
| Number of rows (2 per contrast) | 52 |
| Sum of events (out1) | 2102 |
| Sum of non-events (out2) | 14856 |
| First 6 rows: events and non-events | 12 values |

`to.long` with measure `"OR"` takes the four counts of each 2x2 table and returns two rows per table, one per group, with events (`out1`) and non-events (`out2`). The reference arm of a three-arm trial therefore appears twice.
R adds a table number in a second column called `study`; the pandas conversion in the Python snippet keeps one `study` column.

## How to read this

It is compared with no contact in 15 contrasts, and its interval excludes an odds ratio of 1. Group counselling has a larger point estimate but rests on few trials, so its interval is about twice as wide on the log scale. The interval for self-help includes 1. Group against individual counselling: odds ratio 1.17 (95% interval 0.59 to 2.34). The network cannot say which form of counselling is better. With tau^2 = 0.45, the 95% prediction interval for individual counselling against no contact in a new trial runs from 0.52 to 7.98.

Wolfgang Viechtbauer's reference pages for the functions used here: [`rma.mv`](https://wviechtb.github.io/metafor/reference/rma.mv.html).

## Not yet available

Things to know: in Python, `to_long` returns the package's own table type whose factor columns need `as_character()` before they go into a pandas DataFrame (shown in the snippet).

## Credit

Inspired by the worked analyses of the <code>metafor</code> project (https://www.metafor-project.org/doku.php/analyses) and the documentation of this data set (https://wviechtb.github.io/metadat/reference/dat.hasselblad1998.html); see the original for the R version.
Reference: Hasselblad, V. (1998). Meta-analysis of multitreatment studies. Medical Decision Making, 18, 37-43.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
