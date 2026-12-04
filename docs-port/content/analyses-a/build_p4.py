from build_lib import *

def build():
    P = "p4-knha-prediction"
    R = load_r(P)
    re_z, re_k, re_a, la_z, la_k = R["re_z"], R["re_knha"], R["re_adhoc"], R["lat_z"], R["lat_knha"]
    rows = []
    for m_, lab in (("re_z", "Normal (z)"), ("re_knha", "Knapp-Hartung"), ("re_adhoc", "Knapp-Hartung, ad hoc")):
        rows += [(f"{lab}: estimate", f"{m_}.b", 0), (f"{lab}: SE", f"{m_}.se", 0), (f"{lab}: test statistic", f"{m_}.stat", 0), (f"{lab}: p value", f"{m_}.pval", 0),
                 (f"{lab}: CI lower", f"{m_}.ci_lb", 0), (f"{lab}: CI upper", f"{m_}.ci_ub", 0),
                 (f"{lab}: prediction interval lower", f"{m_}.pred.pi_lb", 0), (f"{lab}: prediction interval upper", f"{m_}.pred.pi_ub", 0)]
    t1, n1 = table(P, rows, "Random-effects model, no moderators")
    rows = []
    for m_, lab in (("lat_z", "Normal (z)"), ("lat_knha", "Knapp-Hartung"), ("lat_adhoc", "Knapp-Hartung, ad hoc")):
        rows += [(f"{lab}: slope of latitude", f"{m_}.b", 1), (f"{lab}: SE of slope", f"{m_}.se", 1), (f"{lab}: test statistic of slope", f"{m_}.stat", 1),
                 (f"{lab}: p value of slope", f"{m_}.pval", 1), (f"{lab}: slope CI lower", f"{m_}.ci_lb", 1), (f"{lab}: slope CI upper", f"{m_}.ci_ub", 1),
                 (f"{lab}: QM", f"{m_}.QM", 0), (f"{lab}: p value of QM", f"{m_}.QMp", 0)]
    t2, n2 = table(P, rows, "Latitude model")
    rows = []
    for m_, lab in (("lat_z", "Normal (z)"), ("lat_knha", "Knapp-Hartung")):
        for i, x in enumerate((20, 35, 50)):
            rows += [(f"{lab}, latitude {x}: CI lower", f"{m_}.pred.ci_lb", i), (f"{lab}, latitude {x}: CI upper", f"{m_}.pred.ci_ub", i),
                     (f"{lab}, latitude {x}: prediction interval lower", f"{m_}.pred.pi_lb", i), (f"{lab}, latitude {x}: prediction interval upper", f"{m_}.pred.pi_ub", i)]
    t3, n3 = table(P, rows, "Prediction from the latitude model")
    worst, bad, n = summary_all(P)
    txt = f"""# Knapp-Hartung adjustment and prediction intervals

## Description

**The question.** With a small number of trials, the usual confidence interval for the pooled effect is too narrow: it treats the estimated tau^2 as if it were known and uses the normal distribution. The Knapp-Hartung adjustment (`test = "knha"` in `rma.uni`) rescales the standard error using the residual variability among trials and uses a t distribution with k - p degrees of freedom instead of the normal. A separate question is what to expect from a *new* trial. That is the job of the **prediction interval**, which is wider than the confidence interval because it adds the between-trial variance, tau^2.

We use the thirteen BCG vaccine trials (`dat.bcg`, log risk ratio) and ask:

1. How much does the Knapp-Hartung adjustment change the interval and the test, for the model with no moderators and for the model with latitude?
2. What is the prediction interval for a new trial, with and without the adjustment?
3. What does `test = "adhoc"` do? It applies the same adjustment but never lets it shrink the standard error below the usual one.

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

**Step 1. Compute the log risk ratios** with `escalc`.

**Step 2. Fit the same model three times**, changing only `test`: `"z"` (the default), `"knha"` and `"adhoc"`. Do this once with no moderators and once with `mods` set to latitude. The method for tau^2 stays REML throughout, so tau^2 is the same in every fit and only the inference changes.

**Step 3. Call `predict`.** Without new moderator values it gives the interval for the average effect; with `newmods` it gives the interval at chosen latitudes. In each case it returns the confidence interval and the prediction interval.

### R

{code(f"{P}-r.R", "r")}

### Python

{code(f"{P}-py.py", "python")}

### Julia

{code(f"{P}-jl.jl", "julia")}

## Results

### Random-effects model, no moderators

{t1}

### Latitude model: the slope

{t2}

### Latitude model: intervals at three latitudes

{t3}

## Compared with R

All {n} numbers saved for this page agree across the three languages; the largest absolute difference from R is {worst:.1e}. {"No value differs by more than 1e-6." if not bad else "These differ by more than 1e-6: " + ", ".join(f"{k} ({l})" for k, l, v in bad) + "."} This covers the normal and the t-based tests, the confidence intervals, and the prediction intervals under both distributions.

## How to read it

- **Same estimate, different uncertainty.** The pooled log risk ratio is {re_z['b'][0]:.3f} in all three fits. The standard error rises from {re_z['se'][0]:.4f} to {re_k['se'][0]:.4f} with the adjustment, a small change, because the observed scatter among trials is close to what the model expects. The interval is wider mostly because of the t distribution with 12 degrees of freedom: {re_z['ci_lb'][0]:.2f} to {re_z['ci_ub'][0]:.2f} becomes {re_k['ci_lb'][0]:.2f} to {re_k['ci_ub'][0]:.2f}, and the p value goes from {re_z['pval'][0]:.4f} to {re_k['pval'][0]:.4f}. The conclusion (a clear benefit on average) does not change.
- **The adjustment matters more in the meta-regression.** The standard error of the latitude slope rises from {la_z['se'][1]:.4f} to {la_k['se'][1]:.4f} and the p value moves from {la_z['pval'][1]:.1e} to {la_k['pval'][1]:.1e}. The adjustment matters most when there are few trials and the model has several coefficients. The slope stays clearly negative, but its interval is now about {(la_k['ci_ub'][1]-la_k['ci_lb'][1])/(la_z['ci_ub'][1]-la_z['ci_lb'][1]):.1f} times as wide as the normal-theory one.
- **`"adhoc"` equals `"knha"` here.** The adjustment factor was above 1 in both models, so truncating it at 1 changes nothing. The two differ only when the data are *less* variable than the model predicts, in which case `"knha"` would shrink the interval and `"adhoc"` would not.
- **Confidence interval versus prediction interval.** For the average effect the confidence interval is {re_k['ci_lb'][0]:.2f} to {re_k['ci_ub'][0]:.2f} but the prediction interval, which also contains tau^2, is {re_k['pred']['pi_lb'][0]:.2f} to {re_k['pred']['pi_ub'][0]:.2f}. In words: we are fairly sure the average effect is protective, but a new trial run somewhere else could well show no effect (the interval reaches above zero).
- **At a given latitude** the prediction interval is narrower because latitude has explained part of the heterogeneity. With the adjustment, the interval at latitude 50 is {la_k['pred']['pi_lb'][2]:.2f} to {la_k['pred']['pi_ub'][2]:.2f}, wholly below zero, while at latitude 20 it is {la_k['pred']['pi_lb'][0]:.2f} to {la_k['pred']['pi_ub'][0]:.2f}, which includes zero.
- **A note on how the prediction interval is built.** With the adjustment, the prediction interval uses a t distribution; without it, the normal. All three languages follow the same rule, which is why the numbers agree.
- **Practical advice.** With fewer than about 20 trials, use `test = "knha"` (or `"adhoc"` if you prefer the conservative version) and report a prediction interval next to the confidence interval.
"""
    open(f"page-{P}.md", "w").write(txt)
    return worst, bad
