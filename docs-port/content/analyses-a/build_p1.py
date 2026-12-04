import json
from build_lib import *

def build():
    P = "p1-bcg-metaregression"
    R = load_r(P)
    re, lat, ly, pr = R["re"], R["lat"], R["latyear"], R["pred_lat"]
    rr = lambda x: np.exp(x)
    t_re, n1 = table(P, [("Intercept (log risk ratio)", "re.b", 0), ("SE", "re.se", 0), ("z value", "re.stat", 0), ("p value", "re.pval", 0),
                         ("CI lower", "re.ci_lb", 0), ("CI upper", "re.ci_ub", 0), ("tau^2", "re.tau2", 0), ("SE of tau^2", "re.se_tau2", 0),
                         ("I^2 (%)", "re.I2", 0), ("H^2", "re.H2", 0), ("QE (df = 12)", "re.QE", 0), ("p value of QE", "re.QEp", 0)], "Random-effects model")
    t_lat, n2 = table(P, [("Intercept", "lat.b", 0), ("Slope of latitude", "lat.b", 1), ("SE of intercept", "lat.se", 0), ("SE of slope", "lat.se", 1),
                          ("z value of slope", "lat.stat", 1), ("p value of slope", "lat.pval", 1), ("CI lower of slope", "lat.ci_lb", 1), ("CI upper of slope", "lat.ci_ub", 1),
                          ("tau^2 (residual)", "lat.tau2", 0), ("I^2 (%) (residual)", "lat.I2", 0), ("H^2", "lat.H2", 0), ("QE (df = 11)", "lat.QE", 0), ("p value of QE", "lat.QEp", 0),
                          ("QM (df = 1)", "lat.QM", 0), ("p value of QM", "lat.QMp", 0), ("R^2 (%)", "lat.R2", 0)], "Latitude model")
    t_ly, n3 = table(P, [("Intercept", "latyear.b", 0), ("Slope of latitude", "latyear.b", 1), ("Slope of year", "latyear.b", 2),
                         ("SE of intercept", "latyear.se", 0), ("SE of latitude slope", "latyear.se", 1), ("SE of year slope", "latyear.se", 2),
                         ("p value of latitude slope", "latyear.pval", 1), ("p value of year slope", "latyear.pval", 2),
                         ("tau^2 (residual)", "latyear.tau2", 0), ("I^2 (%) (residual)", "latyear.I2", 0), ("QE (df = 10)", "latyear.QE", 0),
                         ("QM (df = 2)", "latyear.QM", 0), ("p value of QM", "latyear.QMp", 0), ("R^2 (%)", "latyear.R2", 0)], "Latitude and year model")
    items = []
    for i, x in enumerate((20, 35, 50)):
        items += [(f"Latitude {x}: predicted log risk ratio", "pred_lat.pred", i), (f"Latitude {x}: CI lower", "pred_lat.ci_lb", i), (f"Latitude {x}: CI upper", "pred_lat.ci_ub", i),
                  (f"Latitude {x}: prediction interval lower", "pred_lat.pi_lb", i), (f"Latitude {x}: prediction interval upper", "pred_lat.pi_ub", i)]
    t_pr, n4 = table(P, items, "Prediction from the latitude model")
    worst, bad, n = summary_all(P)
    txt = f"""# BCG vaccine trials: a random-effects model and meta-regression on latitude and year

## Description

**The question.** Thirteen trials compared tuberculosis cases among vaccinated children with cases among unvaccinated controls (the data set `dat.bcg`, which ships with the R package and with both translations). Does the vaccine lower the risk of tuberculosis on average? Do the trials agree with each other? If not, does the distance of the trial site from the equator, or the year of the trial, explain why?

The outcome is the log risk ratio, where a negative value means fewer cases among the vaccinated. We fit three models, all with the `rma.uni` family of functions:

1. a random-effects model with no moderators (REML estimate of the between-trial variance, tau^2);
2. a mixed-effects meta-regression with absolute latitude (`ablat`) as the one moderator;
3. a mixed-effects meta-regression with latitude and publication year (`year`) together.

The results come from R metafor 5.3-4, the Python version and the Julia version. Every number in the tables below was produced by running the same calls as the three snippets shown on this page.

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

**Step 1. Compute the effect sizes.** `escalc` turns the four cell counts of each trial (vaccinated and control, with and without tuberculosis) into a log risk ratio `yi` and its sampling variance `vi`.

**Step 2. Fit the random-effects model.** With no moderators the model estimates one average log risk ratio and one tau^2.

**Step 3. Add moderators.** Giving `mods` turns the model into a meta-regression. The coefficient on latitude is the change in the log risk ratio for each extra degree of latitude. Note that `year` is on its raw scale (about 1900 to 1980), so the intercept of the third model is the predicted effect at latitude 0 in year 0, which has no real meaning. The slopes are what matter; centring `year` would give a useful intercept without changing the slopes.

**Step 4. Predict.** `predict` with new values of latitude gives the model's average effect at those latitudes, a confidence interval for that average, and a prediction interval for the effect in a new trial.

### R

{code(f"{P}-r.R", "r")}

### Python

{code(f"{P}-py.py", "python")}

### Julia

{code(f"{P}-jl.jl", "julia")}

Each snippet loads the data, computes the effect sizes, fits the models and prints the headline numbers, so it can be pasted into a fresh session and run as it is.

## Results

### Random-effects model (k = 13)

{t_re}

### Meta-regression on latitude

{t_lat}

### Meta-regression on latitude and year

{t_ly}

### Predicted log risk ratio at three latitudes (latitude model)

{t_pr}

## Compared with R

Across every number saved for this page ({n} values, including the ones not shown above), the largest absolute difference from R is {worst:.1e} in the Python and Julia versions taken together. {"No value differs from R by more than 1e-6." if not bad else "These values differ from R by more than 1e-6: " + ", ".join(f"{k} ({l})" for k, l, v in bad) + "."} The "Check" column in each table marks any single row over 1e-6 ({n1 + n2 + n3 + n4} rows flagged out of the rows shown). The slightly larger differences (around 1e-10) in the latitude-and-year model come from the numerical search for tau^2 stopping at a slightly different point; they are far below anything that matters.

## How to read it

- **Average effect.** The pooled log risk ratio is {re['b'][0]:.3f}, which is a risk ratio of {rr(re['b'][0]):.2f}: on average the vaccinated group had about {100*(1-rr(re['b'][0])):.0f}% fewer cases. The confidence interval excludes zero (p = {re['pval'][0]:.1e}).
- **The trials disagree.** tau^2 is {re['tau2'][0]:.2f} and I^2 is {re['I2'][0]:.0f}%: nearly all of the variation between trials is real differences in effect, not sampling noise. The Q test (QE = {re['QE'][0]:.1f}, 12 degrees of freedom) agrees. A single average hides this, which is why we look for moderators.
- **Latitude explains much of it.** The slope of latitude is {lat['b'][1]:.4f} per degree (p = {lat['pval'][1]:.1e}). Each extra 10 degrees of latitude lowers the log risk ratio by about {abs(lat['b'][1])*10:.2f}, so the vaccine works better in trials farther from the equator. The residual tau^2 drops from {re['tau2'][0]:.2f} to {lat['tau2'][0]:.3f}, and R^2 is {lat['R2'][0]:.0f}%: latitude accounts for about three quarters of the between-trial variance. Some heterogeneity remains (QE = {lat['QE'][0]:.1f}, p = {lat['QEp'][0]:.4f}).
- **Year adds little.** With latitude already in the model, the year slope is {ly['b'][2]:.4f} with a p value of {ly['pval'][2]:.2f}; the confidence interval spans zero by a wide margin, and R^2 does not rise (it is {ly['R2'][0]:.0f}%, lower than {lat['R2'][0]:.0f}%). With only 13 trials, a model with two moderators is also fragile, so we would not claim anything about year from these data.
- **Predictions.** At latitude 20 the model expects a log risk ratio of {pr['pred'][0]:.2f} (risk ratio {rr(pr['pred'][0]):.2f}); at latitude 50 it expects {pr['pred'][2]:.2f} (risk ratio {rr(pr['pred'][2]):.2f}). The prediction interval at latitude 20 runs from {pr['pi_lb'][0]:.2f} to {pr['pi_ub'][0]:.2f}, so a new trial there could still show no benefit, while at latitude 50 the whole interval is below zero.
- **Caution.** Latitude is a property of the trial site, not of the children, and it is tangled up with other differences between sites. The slope describes a pattern across trials; it does not prove that latitude itself changes how well the vaccine works.

"""
    open(f"page-{P}.md", "w").write(txt)
    return worst, bad
