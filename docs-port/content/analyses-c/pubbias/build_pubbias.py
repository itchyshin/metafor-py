# Rebuild page-pubbias.md from the three results files (run in this folder: python3 build_pubbias.py).
from build_lib import *

P = "pubbias"
import math
PLAIN = {"fit.QE": "Q of the random-effects model", "regtest_sei.stat": "test statistic of the regression on the standard error",
         "ranktest.pval": "p-value of the rank correlation test", "trimfill_L0.QE": "Q after trim and fill (L0)",
         "fsn_General.pval": "p-value of the general fail-safe N", "tes.E": "expected number of significant studies",
         "sel_negexp.se_delta": "standard error of delta, negative exponential model", "sel_negexp.se": "standard error of the adjusted estimate, negative exponential model"}
def plain(key):
    return PLAIN.get(key, key)

def ncomp(rs):
    """Numbers actually compared: values that are NA in all three languages are left out."""
    return sum(int(np.sum(~np.isnan(r["r"]))) for r in rs)

SELT = {"stepfun": "step function, one cutpoint at p = 0.025", "negexp": "negative exponential", "halfnorm": "half-normal", "logistic": "logistic"}

def build():
    R = load_r(P)
    g = lambda *k: (lambda d: d)(__import__("functools").reduce(lambda a, b: a[b], k, R))[0]
    t_fit, _ = table(P, [("Pooled log odds ratio", "fit.b", 0), ("standard error", "fit.se", 0), ("tau^2", "fit.tau2", 0), ("I^2 (%)", "fit.I2", 0)], "Quantity")
    rows = []
    for nm, lab in (("sei", "regression on standard error"), ("vi", "regression on sampling variance"), ("lm", "weighted regression (t test)")):
        rows += [(f"{lab}: test statistic", f"regtest_{nm}.stat", 0), (f"{lab}: p-value", f"regtest_{nm}.pval", 0),
                 (f"{lab}: limit estimate (effect at standard error zero)", f"regtest_{nm}.est", 0), (f"{lab}: limit estimate, CI lower", f"regtest_{nm}.ci_lb", 0),
                 (f"{lab}: limit estimate, CI upper", f"regtest_{nm}.ci_ub", 0)]
    rows += [("rank correlation: Kendall's tau", "ranktest.tau", 0), ("rank correlation: p-value", "ranktest.pval", 0)]
    t_asym, _ = table(P, rows, "Test")
    rows = []
    for e in ("L0", "R0"):
        rows += [(f"{e}: missing studies (k0)", f"trimfill_{e}.k0", 0), (f"{e}: standard error of k0", f"trimfill_{e}.se_k0", 0),
                 (f"{e}: adjusted log odds ratio", f"trimfill_{e}.b", 0), (f"{e}: CI lower", f"trimfill_{e}.ci_lb", 0),
                 (f"{e}: CI upper", f"trimfill_{e}.ci_ub", 0), (f"{e}: tau^2 after filling", f"trimfill_{e}.tau2", 0)]
    t_tf, _ = table(P, rows, "Estimator and quantity")
    rows = [(f"fail-safe N, {t}", f"fsn_{t}.fsnum", 0) for t in ("Rosenthal", "Orwin", "Rosenberg", "General")]
    rows += [("excess significance: observed significant", "tes.O", 0), ("excess significance: expected significant", "tes.E", 0),
             ("excess significance: observed / expected", "tes.OEratio", 0), ("excess significance: chi-square", "tes.stat", 0),
             ("excess significance: p-value", "tes.pval", 0), ("excess significance: limit estimate (effect size at which this test's p-value is 0.10)", "tes.theta_lim", 0)]
    t_fsn, _ = table(P, rows, "Quantity")
    rows = []
    for t in ("stepfun", "negexp", "halfnorm", "logistic"):
        i = 1 if t == "stepfun" else 0
        rows += [(f"{t}: adjusted log odds ratio", f"sel_{t}.b", 0), (f"{t}: standard error", f"sel_{t}.se", 0), (f"{t}: tau^2", f"sel_{t}.tau2", 0),
                 (f"{t}: selection parameter (delta)", f"sel_{t}.delta", i), (f"{t}: standard error of delta", f"sel_{t}.se_delta", i),
                 (f"{t}: likelihood ratio test", f"sel_{t}.LRT", 0), (f"{t}: p-value", f"sel_{t}.LRTp", 0)]
    t_sel, _ = table(P, rows, "Model and quantity")
    # largest difference from R, by group, over every number saved
    groups = [("Pooled model", "fit."), ("Regression tests", "regtest_"), ("Rank test", "ranktest."), ("Trim and fill", "trimfill_"),
              ("Fail-safe N", "fsn_"), ("Excess significance", "tes."), ("Selection models", "sel_")]
    allr = compare(P)
    lines = ["| Step | Numbers compared | Largest absolute difference, Python | Largest absolute difference, Julia | Quantity with the largest difference |", "|---|---:|---|---|---|"]
    for name, pre in groups:
        rs = [r for r in allr if r["key"].startswith(pre)]
        n = ncomp(rs)
        wp = max(rs, key=lambda r: r["diff"]["py"]); wj = max(rs, key=lambda r: r["diff"]["jl"])
        w = wp if wp["diff"]["py"] >= wj["diff"]["jl"] else wj
        lines.append(f"| {name} | {n} | {wp['diff']['py']:.1e} | {wj['diff']['jl']:.1e} | {plain(w['key'])} |")
    t_diff = "\n".join(lines)
    worst, bad, _ = summary_all(P)
    n = ncomp(allr)
    worst_key = max(allr, key=lambda r: max(v for v in r["diff"].values() if v is not None))["key"]
    second = max(v for r in allr if r["key"] != worst_key for v in r["diff"].values() if v is not None)
    # numbers for the prose (all from R)
    b0, ci0 = g("fit", "b"), (g("fit", "ci_lb"), g("fit", "ci_ub"))
    rs_, rv_, rl_ = R["regtest_sei"], R["regtest_vi"], R["regtest_lm"]
    tfl, tfr = R["trimfill_L0"], R["trimfill_R0"]
    se = {t: R[f"sel_{t}"] for t in SELT}
    adj = [se[t]["b"][0] for t in SELT]
    LN = {"py": "Python", "jl": "Julia"}
    badtxt = "No value differs by more than 1e-6." if not bad else "These differ by more than 1e-6: " + ", ".join(f"{plain(k)} ({LN[l]}, {v:.1e})" for k, l, v in bad) + f". Every other number agrees with R to {second:.1e} or better."
    ng = se["negexp"]
    wald_z = ng["delta"][0] / ng["se_delta"][0]
    wald_p = math.erfc(abs(wald_z) / math.sqrt(2))                     # two-sided Wald p-value for delta
    ng_lb, ng_ub = ng["b"][0] - 1.959964 * ng["se"][0], ng["b"][0] + 1.959964 * ng["se"][0]
    sf = se["stepfun"]["b"][0]
    assert rs_['ci_ub'][0] >= b0 and ng_lb < b0 < ng_ub   # the prose relies on both
    txt = f"""# Is the pooled effect inflated by publication bias?

## Description

**The question.** Studies with small samples and unimpressive results are less likely to be published. If that happens, the studies we can find overestimate the effect, and a funnel plot of effect size against precision looks lopsided. How strong is the evidence of such a pattern here, and how much would the pooled effect change if we allowed for it?

We use the 37 studies of `dat.hackshaw1998` (lung cancer in non-smoking women and exposure to a partner's smoking; the effect size is the log odds ratio, already stored as `yi` with its sampling variance `vi`). The page covers five tools:

| Tool | What it does | Function |
|---|---|---|
| Funnel plot | Effect size against standard error (or precision), with a reference line (here at zero) and significance contours | `funnel` |
| Regression and rank tests | Test whether effect size is related to standard error or sampling variance (regression), or to the ranks (Kendall's tau) | `regtest`, `ranktest` |
| Trim and fill | Estimates how many studies are missing on one side, adds them, and re-estimates the pooled effect | `trimfill` |
| Fail-safe N and excess significance | How many null results would overturn the finding; whether there are more significant studies than their power predicts | `fsn`, `tes` |
| Selection models | Model the chance that a study is reported as a function of its p-value, and estimate the effect allowing for that | `selmodel` |

Versions: R metafor 5.3-4, Python metafor 5.3.4.dev0, Julia Metafor 0.1.0 (development versions of both translations).

## Steps

**Step 1. Fit the random-effects model** with the default REML estimator. Every tool below starts from this fit. The selection models refit it by maximum likelihood (in all three languages), so their tau^2 values are maximum likelihood estimates and differ from the REML tau^2.

**Step 2. Draw funnel plots.** Three variants: the standard error on the vertical axis with contours for p = 0.10, 0.05 and 0.01; the same plot after trim and fill (added studies drawn in light grey); and the precision (inverse standard error) on the vertical axis.

**Step 3. Test for asymmetry.** Regression tests with the standard error and with the sampling variance as predictor, a classical weighted regression with a t test, and the rank correlation test.

**Step 4. Trim and fill** with two estimators of the number of missing studies, `L0` (the default) and `R0`.

**Step 5. Fail-safe N and the test of excess significance.**

**Step 6. Selection models.** A step function with one cutpoint at p = 0.025 (one-sided), and three smooth selection functions: negative exponential, half-normal and logistic. The estimated selection function of the negative exponential model is drawn with `plot` (R) and `plot_selmodel` (Python and Julia).

### R

{code(f"{P}-r.R", "r")}

### Python

{code(f"{P}-py.py", "python")}

### Julia

{code(f"{P}-jl.jl", "julia")}

### Code for the figures (Steps 2 and 6)

The figures below came from the following calls, run in each language (the scripts `figures-r.R`, `figures-py.py` and `figures-jl.jl` also save them as images).

```r
res <- rma(yi, vi, data = dat.hackshaw1998)
tf <- trimfill(res)
funnel(res, level = c(90, 95, 99), shade = c("white", "gray55", "gray75"), refline = 0, xlab = "Log odds ratio")
funnel(tf,  level = c(90, 95, 99), shade = c("white", "gray55", "gray75"), refline = 0, xlab = "Log odds ratio")
funnel(res, yaxis = "seinv", level = c(90, 95, 99), shade = c("white", "gray55", "gray75"), refline = 0, xlab = "Log odds ratio")
plot(selmodel(res, type = "negexp"))
```

```python
res = m.rma(yi, vi)
tf = m.trimfill(res)
m.funnel(res, level=[90, 95, 99], shade=["white", "gray55", "gray75"], refline=0, xlab="Log odds ratio")
m.funnel(tf, level=[90, 95, 99], shade=["white", "gray55", "gray75"], refline=0, xlab="Log odds ratio")
m.funnel(res, yaxis="seinv", level=[90, 95, 99], shade=["white", "gray55", "gray75"], refline=0, xlab="Log odds ratio")
m.plot_selmodel(m.selmodel(res, type="negexp"))
```

```julia
using Metafor, CairoMakie                             # CairoMakie writes the image files
using Metafor: funnel_trace, render_trace             # not exported
res = rma(d.yi, d.vi)
tf = trimfill(res)
shade = ["white", "gray55", "gray75"]
render_trace(funnel_trace(res; level = [90, 95, 99], shade = shade, refline = 0, xlab = "Log odds ratio"); file = "funnel-contour.png")
render_trace(funnel_trace(tf; level = [90, 95, 99], shade = shade, refline = 0, xlab = "Log odds ratio"); file = "funnel-trimfill.png")
render_trace(funnel_trace(res; yaxis = "seinv", level = [90, 95, 99], shade = shade, refline = 0, xlab = "Log odds ratio"); file = "funnel-precision.png")
render_trace(plot_selmodel(selmodel(res; type = "negexp"); draw = false).trace; file = "selmodel-negexp.png")
```

In Python the calls are made with `draw=False` and the recorded drawing is rendered to an image with `metafor.plot_render.render`; in Julia the plain `funnel(res)` was not used for the figures, because the drawing is made by recording the call with `funnel_trace` and rendering it, as shown. The scripts hold the exact code, including the image sizes.

## Results

### Funnel plots

Standard error axis with significance contours (R, Python, Julia):

| R | Python | Julia |
|---|---|---|
| ![Funnel plot, R](img/funnel-contour-r.png) | ![Funnel plot, Python](img/funnel-contour-py.png) | ![Funnel plot, Julia](img/funnel-contour-jl.png) |

After trim and fill (R and Python draw the added studies as light grey circles with a black outline; Julia draws them as solid black circles, the same as the observed studies, so in the Julia figure they cannot be told apart; see "What Python and Julia cannot do yet" below):

| R | Python | Julia |
|---|---|---|
| ![Trim and fill funnel, R](img/funnel-trimfill-r.png) | ![Trim and fill funnel, Python](img/funnel-trimfill-py.png) | ![Trim and fill funnel, Julia](img/funnel-trimfill-jl.png) |

Precision axis:

| R | Python | Julia |
|---|---|---|
| ![Funnel plot, precision axis, R](img/funnel-precision-r.png) | ![Funnel plot, precision axis, Python](img/funnel-precision-py.png) | ![Funnel plot, precision axis, Julia](img/funnel-precision-jl.png) |

The positions of the points and the contour lines agree across languages. Small cosmetic differences remain: the shading outside the outermost contour is a lighter grey in Python and Julia than in R, and axis tick labels differ slightly. Figures are judged by eye; no numbers were extracted from them. The plots mark a reference line at zero, not the pooled estimate.

Selection function of the negative exponential model (relative likelihood that a study is reported, against its one-sided p-value):

| R | Python | Julia |
|---|---|---|
| ![Selection function, R](img/selmodel-negexp-r.png) | ![Selection function, Python](img/selmodel-negexp-py.png) | ![Selection function, Julia](img/selmodel-negexp-jl.png) |

The three curves agree. R and Python mark the observed p-values as a rug along the bottom axis; the Julia figure has no rug (see below).

### The random-effects model

{t_fit}

### Tests for funnel plot asymmetry

{t_asym}

### Trim and fill

{t_tf}

### Fail-safe N and test of excess significance

{t_fsn}

### Selection models

{t_sel}

## Compared with R

All {n} numbers saved for this page were compared with R (values that do not exist in any of the three languages, such as R^2 for a model without moderators, are left out); the largest absolute difference is {worst:.1e}. {badtxt} Largest absolute difference by step:

{t_diff}

The selection model standard errors come from a numerical Hessian, which is why they agree to fewer digits than the point estimates.

### What Python and Julia cannot do yet

- **Julia, trim-and-fill funnel plot.** The added studies are drawn as solid black circles instead of light grey ones, so they cannot be told apart from the observed studies. The positions are right.
- **Julia, selection function plot.** `plot_selmodel` records the rug of observed p-values, but `render_trace` does not draw it, so the Julia figure lacks the rug.
- **Julia, fail-safe N.** The positional form `fsn(d.yi, d.vi; type = ...)` fails with a method error because the data set columns are vectors that allow missing values (`Vector{{Union{{Missing, Float64}}}}`). The keyword form `fsn(d.yi; vi = d.vi, type = ...)`, used on this page, works.

## How to read it

- **The funnel plot is lopsided, but not dramatically.** The pooled log odds ratio is {b0:.3f} (95% interval {ci0[0]:.3f} to {ci0[1]:.3f}). The plots draw a reference line at zero, not at the pooled value, so picture a vertical line at 0.22: several small, imprecise studies lie to the right of it and few lie to the left, which is where trim and fill adds its studies. A funnel plot is a visual hint, not a test.
- **The asymmetry tests lean towards asymmetry, mildly, and do not agree with each other.** Regression on the standard error gives z = {rs_['stat'][0]:.2f}, p = {rs_['pval'][0]:.3f}; on the sampling variance p = {rv_['pval'][0]:.3f}; the weighted regression with a t test p = {rl_['pval'][0]:.3f}; the rank correlation test has Kendall's tau = {R['ranktest']['tau'][0]:.2f}, p = {R['ranktest']['pval'][0]:.2f}. Two are under 0.05, one is just over it, and the rank test is well over (it has little power with 37 studies). Treat this as borderline evidence of a small-study effect, and do not decide by which p-value crosses 0.05.
- **The limit estimate says how much the asymmetry could matter, but it is imprecise.** It is the predicted effect for a study with a standard error of zero. Here it is {rs_['est'][0]:.3f}, much lower than the pooled {b0:.3f}, but its interval ({rs_['ci_lb'][0]:.2f} to {rs_['ci_ub'][0]:.2f}) is wide and its upper end reaches the pooled value, so the limit estimate is lower, but the data do not show that it is far lower. With the sampling variance as predictor the limit estimate is {rv_['est'][0]:.3f}. The two differ a lot, which shows how sensitive an extrapolation to "infinite precision" is to the chosen form; the standard error version is known to be biased downward when the true effect is not zero, and the sampling variance version less so.
- **Asymmetry is not proof of publication bias.** Heterogeneity (tau^2 is {R['fit']['tau2'][0]:.3f}, I^2 is {R['fit']['I2'][0]:.0f}%), differences in study design between small and large studies, and chance can all tilt a funnel plot.
- **Trim and fill suggests {tfl['k0'][0]:.0f} missing studies on the left** (standard error {tfl['se_k0'][0]:.1f}); the `R0` estimator gives the same count. Adding them moves the pooled log odds ratio from {b0:.3f} to {tfl['b'][0]:.3f} (interval {tfl['ci_lb'][0]:.3f} to {tfl['ci_ub'][0]:.3f}). The effect shrinks by about {100*(1-tfl['b'][0]/b0):.0f}% and stays clearly above zero. Use trim and fill as a sensitivity check, not as a corrected estimate: it assumes the asymmetry is entirely due to selection.
- **Fail-safe N is large ({R['fsn_Rosenthal']['fsnum'][0]:.0f} by Rosenthal's method) but says little.** It counts null studies needed to bring the combined p-value above 0.05, ignores heterogeneity and the size of the effect, and does not test for bias. The other versions range from {min(R[f'fsn_{t}']['fsnum'][0] for t in ('Orwin','Rosenberg','General')):.0f} to {max(R[f'fsn_{t}']['fsnum'][0] for t in ('Orwin','Rosenberg','General')):.0f}. Prefer the other tools.
- **The test of excess significance finds no excess, but that is weak evidence.** {R['tes']['O'][0]:.0f} studies are significant and {R['tes']['E'][0]:.1f} are expected from their power at the pooled effect (p = {R['tes']['pval'][0]:.2f}). The test has little power when, as here, most studies have low power, and the power is computed at the pooled estimate, which would itself be too large if results had been selected; both make the test conservative. Finding no excess does not show that there was no selection. The table also gives this test's own limit estimate ({R['tes']['theta_lim'][0]:.3f}), which is not the regression's limit estimate above: it is the true effect size at which the test would have p = 0.10, so the observed number of significant studies would count as an excess (at that level) only if the true effect were below about {R['tes']['theta_lim'][0]:.2f}.
- **The selection models give a wide range of answers.** The step function with one cutpoint gives an adjusted log odds ratio of {se['stepfun']['b'][0]:.3f} and no evidence of selection (p = {se['stepfun']['LRTp'][0]:.2f}). The negative exponential model gives borderline evidence of selection: the likelihood ratio test has p = {se['negexp']['LRTp'][0]:.3f}, but the Wald test of the same parameter has p = {wald_p:.3f}, and the parameter is tested at the edge of its allowed range (delta = 0), where neither p-value is exact. Its adjusted effect is {se['negexp']['b'][0]:.3f}, close to zero, but with a wide interval ({ng_lb:.2f} to {ng_ub:.2f}) that also includes the pooled value; the half-normal and logistic models give {se['halfnorm']['b'][0]:.3f} and {se['logistic']['b'][0]:.3f}, with p = {se['halfnorm']['LRTp'][0]:.2f} and {se['logistic']['LRTp'][0]:.3f}. With 37 studies these models carry little information about the selection process, so the adjusted values show how far the estimate could move, not where it truly lies.
- **Bottom line.** Every adjustment points the same way (lower). The step function model, which finds no evidence of selection, lowers the estimate by about {100*(1-sf/b0):.0f}%, trim and fill by about {100*(1-tfl['b'][0]/b0):.0f}%, and the negative exponential selection model removes nearly all of it. A fair report says the evidence of bias is borderline and that the conclusion that the effect is positive is not robust to the stronger selection scenarios.
"""
    open(f"page-{P}.md", "w").write(txt)
    return worst, bad

if __name__ == "__main__":
    print(build())
