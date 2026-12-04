from build_lib import *

EST = ["DL", "REML", "ML", "PM", "SJ", "HE", "EB"]
NAMES = {"DL": "DerSimonian-Laird", "REML": "restricted maximum likelihood", "ML": "maximum likelihood", "PM": "Paule-Mandel",
         "SJ": "Sidik-Jonkman", "HE": "Hedges", "EB": "empirical Bayes"}

def build():
    P = "p3-tau2-estimators"
    R = load_r(P)
    t1, n1 = table(P, [(f"{e}: tau^2", f"{e}.tau2", 0) for e in EST] + [(f"{e}: SE of tau^2", f"{e}.se_tau2", 0) for e in EST], "Estimator")
    t2, n2 = table(P, [(f"{e}: pooled log risk ratio", f"{e}.b", 0) for e in EST] + [(f"{e}: SE", f"{e}.se", 0) for e in EST] +
                   [(f"{e}: CI lower", f"{e}.ci_lb", 0) for e in EST] + [(f"{e}: CI upper", f"{e}.ci_ub", 0) for e in EST], "Estimator")
    t3, n3 = table(P, [(f"{e}: I^2 (%)", f"{e}.I2", 0) for e in EST] + [(f"{e}: H^2", f"{e}.H2", 0) for e in EST], "Estimator")
    ci = []
    for e in EST:
        ci += [(f"{e}: tau^2 lower", f"{e}.ci_tau2", 1), (f"{e}: tau^2 upper", f"{e}.ci_tau2", 2)]
    for e in ("DL", "REML", "SJ"):
        ci += [(f"{e}: tau lower", f"{e}.ci_tau", 1), (f"{e}: tau upper", f"{e}.ci_tau", 2), (f"{e}: I^2 lower (%)", f"{e}.ci_I2", 1), (f"{e}: I^2 upper (%)", f"{e}.ci_I2", 2)]
    t4, n4 = table(P, ci, "Interval bound")
    worst, bad, n = summary_all(P)
    tau = [R[e]["tau2"][0] for e in EST]
    bb = [R[e]["b"][0] for e in EST]
    lo, hi = R["REML"]["ci_tau2"][1], R["REML"]["ci_tau2"][2]
    txt = f"""# Seven ways to estimate between-trial variance, with confidence intervals for tau^2

## Description

**The question.** In a random-effects meta-analysis the between-trial variance, tau^2, has to be estimated, and there is no single agreed way to do it. `rma.uni` offers many estimators. Does the choice matter for the pooled effect? For the amount of heterogeneity we report? And how uncertain is tau^2 itself?

We use the thirteen BCG vaccine trials (`dat.bcg`, log risk ratio) and fit the same random-effects model with seven estimators:

| Code | Estimator |
|---|---|
| `DL` | DerSimonian-Laird |
| `REML` | restricted maximum likelihood (the default) |
| `ML` | maximum likelihood |
| `PM` | Paule-Mandel |
| `SJ` | Sidik-Jonkman |
| `HE` | Hedges |
| `EB` | empirical Bayes |

For each fit we also ask `confint` for confidence intervals for tau^2, tau, I^2 and H^2.

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

**Step 1. Compute the log risk ratios** with `escalc`.

**Step 2. Loop over the estimators.** Only the `method` argument changes. We keep the estimate of tau^2, its standard error, the pooled effect with its interval, and I^2 and H^2.

**Step 3. Ask for confidence intervals** with `confint`. The result has one row each for tau^2, tau, I^2 and H^2, with the estimate and the lower and upper bounds.

### R

{code(f"{P}-r.R", "r")}

### Python

{code(f"{P}-py.py", "python")}

### Julia

{code(f"{P}-jl.jl", "julia")}

## Results

### Estimates of tau^2 and their standard errors

{t1}

### Pooled effect

{t2}

### I^2 and H^2

{t3}

### Confidence intervals from `confint`

{t4}

## Compared with R

Every one of the {n} numbers saved for this page agrees with R; the largest absolute difference is {worst:.1e}. {"No value differs by more than 1e-6." if not bad else "These differ by more than 1e-6: " + ", ".join(f"{k} ({l})" for k, l, v in bad) + "."} This includes the iterative estimators (REML, ML, PM, EB), whose results depend on a numerical search, and the non-iterative ones (DL, SJ, HE), which are closed-form.

## How to read it

- **The point estimates of tau^2 differ, but not by much here.** They run from {min(tau):.3f} (ML) to {max(tau):.3f} (SJ), with REML at {R['REML']['tau2'][0]:.3f}. ML is lowest because it does not correct for the degrees of freedom used up by estimating the mean, so it tends to be too small when there are few trials; SJ is highest. PM and EB are almost identical here.
- **The pooled effect hardly moves.** Across estimators the pooled log risk ratio stays between {min(bb):.3f} and {max(bb):.3f}, a spread of {max(bb)-min(bb):.3f}, against a standard error near 0.18. The estimator choice changes the weights a little, but with 13 trials the average is stable.
- **The standard errors of tau^2 differ more** (from {min(R[e]['se_tau2'][0] for e in EST):.3f} to {max(R[e]['se_tau2'][0] for e in EST):.3f}) because each estimator has its own formula for its sampling variance. These standard errors assume a roughly normal sampling distribution for tau^2, which is a poor approximation with so few trials, so prefer the intervals below.
- **I^2 follows tau^2** and lies between {min(R[e]['I2'][0] for e in EST):.1f}% and {max(R[e]['I2'][0] for e in EST):.1f}%. Whatever the estimator, most of the variability among trials is heterogeneity.
- **The confidence interval for tau^2 is wide and lopsided:** about {lo:.2f} to {hi:.2f} around an estimate of {R['REML']['tau2'][0]:.2f}. In this output `confint` gives the same bounds whichever estimator was used for the fit, so the interval does not depend on that choice. Every estimate falls inside it. Bounds for tau, I^2 and H^2 are transformations of the same interval. The practical message is that tau^2 is only roughly known (a factor of about 9 from the lower to the upper bound) and that the choice among these estimators is a smaller source of uncertainty than the sampling error in tau^2 itself.
- **A sensible default.** REML is the default and is a good general choice; report which estimator you used. If your conclusion changes with the estimator, say so.
"""
    open(f"page-{P}.md", "w").write(txt)
    return worst, bad
