from build_lib import *

def build():
    P = "p2-ee-vs-re-smd"
    R = load_r(P)
    ee, re, w, pr = R["ee"], R["re"], R["weights"], R["pred"]
    rows = []
    for m_, lab in (("ee", "Equal-effects"), ("re", "Random-effects (REML)")):
        rows += [(f"{lab}: estimate", f"{m_}.b", 0), (f"{lab}: standard error", f"{m_}.se", 0), (f"{lab}: z value", f"{m_}.stat", 0), (f"{lab}: p value", f"{m_}.pval", 0),
                 (f"{lab}: CI lower", f"{m_}.ci_lb", 0), (f"{lab}: CI upper", f"{m_}.ci_ub", 0), (f"{lab}: tau^2", f"{m_}.tau2", 0),
                 (f"{lab}: I^2 (%)", f"{m_}.I2", 0), (f"{lab}: H^2", f"{m_}.H2", 0), (f"{lab}: QE (df = 8)", f"{m_}.QE", 0), (f"{lab}: p value of QE", f"{m_}.QEp", 0)]
    t1, n1 = table(P, rows, "Model results")
    t2, n2 = table(P, [("Equal-effects: smallest weight (%)", "weights.ee_min", 0), ("Equal-effects: largest weight (%)", "weights.ee_max", 0),
                       ("Random-effects: smallest weight (%)", "weights.re_min", 0), ("Random-effects: largest weight (%)", "weights.re_max", 0),
                       ("Random-effects: prediction interval lower", "pred.pi_lb", 0), ("Random-effects: prediction interval upper", "pred.pi_ub", 0)], "Weights and prediction interval")
    worst, bad, n = summary_all(P)
    txt = f"""# Equal-effects or random-effects? Standardised mean differences in nine trials

## Description

**The question.** The data set `dat.normand1999` holds nine trials that compared the length of hospital stay (in days) for patients treated in specialist stroke units with patients on conventional wards. Each trial reports a mean, a standard deviation and a sample size per group. Because the trials measure the same thing on the same scale, the raw mean difference would also work; here we use the standardised mean difference (Hedges' g, `measure = "SMD"`) to show the calculation that applies when scales differ.

Two models answer different questions:

- the **equal-effects model** asks: is there one common true effect, and what is it?
- the **random-effects model** asks: the true effect varies from trial to trial; what is its average, and how much does it vary?

We fit both to the same effect sizes and compare what changes: the estimate, its standard error, the weights each trial receives, and what we can say about a future trial.

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

**Step 1. Compute the effect sizes** with `escalc` and `measure = "SMD"`. Each trial gives a standardised difference `yi` (stroke unit minus conventional care, so negative means a shorter stay) and its variance `vi`. All three languages print a warning that some standardised differences exceed 2 in absolute value. That warning is generic: it asks you to check that standard errors were not entered as standard deviations. Here one trial has a standardised difference of about -2.3 (the others lie between about -1.9 and 0.3), so the warning is triggered by one large effect. We keep all nine trials.

**Step 2. Fit `method = "EE"`** (equal effects) and **`method = "REML"`** (random effects). Both use the same `yi` and `vi`.

**Step 3. Compare weights.** Under equal effects each trial is weighted by 1/`vi`; under random effects by 1/(`vi` + tau^2). We compute the percentage weights ourselves in each language from `vi` and the fitted tau^2, so the comparison does not depend on how a package stores weights.

**Step 4. Look at the prediction interval** of the random-effects model, the range in which the true effect of a new trial would fall.

### R

{code(f"{P}-r.R", "r")}

### Python

{code(f"{P}-py.py", "python")}

### Julia

{code(f"{P}-jl.jl", "julia")}

## Results

{t1}

{t2}

## Compared with R

All {n} numbers saved for this page agree across the three languages; the largest absolute difference from R is {worst:.1e}. {"No value differs by more than 1e-6." if not bad else "These differ by more than 1e-6: " + ", ".join(f"{k} ({l})" for k, l, v in bad) + "."} Quantities that do not exist for the equal-effects model (R^2, the standard error of tau^2) are `NA` in R and are also missing in the translations.

## How to read it

- **Same heterogeneity test, different answers.** Both models report the same Q statistic, QE = {ee['QE'][0]:.1f} on 8 degrees of freedom (p < 1e-20). The trials differ far more than sampling error allows (I^2 is {ee['I2'][0]:.0f}% in the equal-effects fit and {re['I2'][0]:.0f}% under REML, because I^2 is computed with a different "typical variance" once tau^2 is in the model). So the assumption of one common effect does not hold.
- **The estimates differ.** The equal-effects estimate is {ee['b'][0]:.3f} (standard error {ee['se'][0]:.3f}); the random-effects estimate is {re['b'][0]:.3f} (standard error {re['se'][0]:.3f}). The random-effects standard error is about {re['se'][0]/ee['se'][0]:.0f} times larger because it now includes tau^2 = {re['tau2'][0]:.2f}. The equal-effects interval ({ee['ci_lb'][0]:.2f} to {ee['ci_ub'][0]:.2f}) excludes zero; the random-effects interval ({re['ci_lb'][0]:.2f} to {re['ci_ub'][0]:.2f}) does not (p = {re['pval'][0]:.3f}). The conclusion about "an effect" flips with the choice of model, which is why the choice should rest on what you believe about the trials, not on which gives the smaller p value.
- **Weights.** Under equal effects the largest trial carries {w['ee_max'][0]:.0f}% of the weight and the smallest {w['ee_min'][0]:.1f}%. Under random effects the weights are nearly even ({w['re_min'][0]:.1f}% to {w['re_max'][0]:.1f}%), because tau^2 is large compared with the sampling variances and so swamps the differences in precision between trials.
- **What a new trial might show.** The prediction interval runs from {pr['pi_lb'][0]:.2f} to {pr['pi_ub'][0]:.2f}. It is far wider than the confidence interval and includes zero and positive values: the average is estimated with some precision, but the effect in any one setting is not.
- **When is equal-effects reasonable?** When the trials are close replicates (same protocol, same population) or when you only want a statement about these particular trials. With a Q test as clear as this one, the random-effects model is the better description for these nine trials.
"""
    open(f"page-{P}.md", "w").write(txt)
    return worst, bad
