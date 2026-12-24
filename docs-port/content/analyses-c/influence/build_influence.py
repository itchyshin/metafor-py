# Build page-influence.md from the three results files (run: python3 build_influence.py)
from build_lib import *

P = "influence"
R = load_r(P)
rows = {r["key"]: r for r in compare(P)}
full, wo = R["full"], R["without3"]
rs, inf, loo, dfb, cd = R["rstudent"], R["infl"], R["loo"], R["dfbetas"], R["cooks"]
k = 9

def maxdiff(key):
    r = rows[key]
    return max(float(np.max(np.abs(r["r"] - r[l]))) for l in ("py", "jl"))

def per_study(cols):
    """cols: list of (header, key). One row per study; R values plus the largest difference from R."""
    head = "| Study | " + " | ".join(h for h, _ in cols) + " |"
    lines = [head, "|---|" + "---|" * len(cols)]
    for i in range(k):
        lines.append(f"| {i+1} | " + " | ".join(g6(float(rows[key]["r"][i])) for _, key in cols) + " |")
    lines.append("| Largest difference from R (Python, Julia) | " + " | ".join(f"{maxdiff(key):.1e}" for _, key in cols) + " |")
    return "\n".join(lines)

t_full, n1 = table(P, [("Pooled estimate (standardised mean difference)", "full.b", 0), ("Standard error", "full.se", 0),
                       ("p value", "full.pval", 0), ("CI lower", "full.ci_lb", 0), ("CI upper", "full.ci_ub", 0),
                       ("tau^2", "full.tau2", 0), ("I^2 (%)", "full.I2", 0), ("Q (df = 8)", "full.QE", 0)], "All nine studies")
t_wo, n2 = table(P, [("Pooled estimate (standardised mean difference)", "without3.b", 0), ("Standard error", "without3.se", 0),
                     ("p value", "without3.pval", 0), ("CI lower", "without3.ci_lb", 0), ("CI upper", "without3.ci_ub", 0),
                     ("tau^2", "without3.tau2", 0), ("I^2 (%)", "without3.I2", 0), ("Q (df = 7)", "without3.QE", 0)], "Study 3 left out")
t_res = per_study([("Raw residual", "rstandard.resid"), ("Standardised residual", "rstandard.z"), ("Studentised residual", "rstudent.z"),
                   ("Leverage (hat value)", "hat.hat"), ("Weight (%)", "hat.weight")])
t_loo = per_study([("Estimate without this study", "loo.estimate"), ("Standard error", "loo.se"), ("tau^2", "loo.tau2"),
                   ("I^2 (%)", "loo.I2"), ("Q", "loo.Q")])
t_inf = per_study([("DFFITS", "infl.dffits"), ("Cook's distance", "cooks.cook_d"), ("DFBETAS (intercept)", "dfbetas.intrcpt"),
                   ("Covariance ratio", "infl.cov_r"), ("Flagged (1 = yes)", "infl.is_infl")])
worst, bad, n = summary_all(P)
n_num = sum(int(np.sum(~np.isnan(r["r"]))) for r in compare(P))   # numbers actually compared (NA in all three left out)
flag = [i + 1 for i in range(k) if inf["is_infl"][i] == 1]
b0, b1 = full["b"][0], wo["b"][0]
import math
f3 = flag[0]
low_cov = [i + 1 for i in range(k) if inf["cov_r"][i] < 1 and i + 1 != f3]   # other studies whose removal improves precision
assert low_cov == [4], low_cov
shift = loo["estimate"][f3-1] - b0                       # change in the pooled estimate when study 3 is deleted
dfb_den = abs(shift / dfb["intrcpt"][f3-1])              # standard error metafor divides by
p_any = 1 - 0.95 ** k                                    # chance of at least one |z| > 1.96 among k well-fitting studies
p_far = 1 - (1 - math.erfc(abs(rs["z"][f3-1]) / math.sqrt(2))) ** k
from statistics import NormalDist
cook_cut = NormalDist().inv_cdf(0.75) ** 2                # 50th percentile of chi-squared with 1 df (0.4549)
yi = [R["rstandard"]["resid"][i] + b0 for i in range(k)]  # observed effect sizes (raw residual plus pooled estimate)
big = [i + 1 for i in range(k) if abs(yi[i]) > 2]
assert big == [f3], big

txt = f"""# Outliers and influential studies: residuals, leave-one-out, Cook's distance and DFBETAS

## Description

**The question.** A pooled estimate can be dominated by one study that does not look like the others. Before trusting a random-effects result we ask three things: which studies fit the model poorly (outliers), which studies move the result most when they are removed (influential studies), and what happens to the conclusions if we set the worst offender aside.

**The data.** Nine trials of a treatment compared with a control, with the standardised mean difference (Hedges' g, `measure = "SMD"`) as the effect size, from the data set `dat.normand1999` that ships with R's metadat package and with both translations. A negative value means a lower outcome in the treated group. The model is a random-effects model fitted by REML (the same model as the random-effects fit on the equal-effects versus random-effects page).

We work through these steps, all with functions that exist in R metafor 5.3-4, Python metafor and Julia Metafor:

1. residuals (raw, standardised and studentised) and leverage;
2. leave-one-out: refit the model nine times, each time without one study;
3. Cook's distance, DFBETAS and the other case-deletion diagnostics in one call (`influence`);
4. the influence plot, which shows all of them side by side;
5. what to do with the findings: refit without the flagged study and compare.

Every number in the tables was produced by the full script for each language, which makes the same calls as the snippets shown on this page; the numbers each snippet prints were checked against those tables.

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

**Step 1. Fit the model and look at residuals.** `rma` gives the random-effects fit. `residuals` returns raw residuals, the observed effect minus the fitted pooled effect. `rstandard` divides by the standard error of each residual. `rstudent` does the same after refitting the model without that study, so a study cannot hide its own misfit by pulling the fit toward itself; this is the usual outlier check. `hatvalues` gives leverage and `weights` the percentage weights.

**Step 2. Leave one out.** `leave1out` refits the model without each study in turn and returns the pooled estimate, its standard error, tau^2, I^2 and Q for each refit.

**Step 3. Cook's distance and DFBETAS.** `influence` computes, for each study, the studentised residual, DFFITS, Cook's distance, the covariance ratio, tau^2 and Q when the study is deleted, leverage and weight, and marks a study with an asterisk if any rule of thumb is crossed. `cooks_distance` (`cooks.distance` in R) and `dfbetas` return two of these on their own. With an intercept-only model there is one DFBETAS column, for the intercept; in a meta-regression there is one column per coefficient.

**Step 4. Draw the influence plot.** `plot` of the `influence` result (`plot_infl` in Python and Julia) shows the eight diagnostics side by side, with flagged studies in red and the usual cut-offs as dotted lines.

**Step 5. Decide what to do.** Refit the model without the flagged study and put the two results next to each other.

### R

{code(f"{P}-r.R", "r")}

### Python

{code(f"{P}-py.py", "python")}

### Julia

{code(f"{P}-jl.jl", "julia")}

Each snippet loads the data, fits the model, runs the diagnostics, saves the influence plot and prints the headline numbers, so it can be pasted into a fresh session and run as it is. In Julia the plot needs the optional CairoMakie package (`using CairoMakie`); the numbers do not. All three print metafor's warning that one or more standardised mean differences are unusually large (absolute value above 2) and that standard errors may have been entered in place of standard deviations. The value that triggers it is study {f3}'s ({yi[f3-1]:.2f}), the same study the diagnostics below flag. The warning is a prompt to check that study's inputs against the original report; nothing in the data set shows that standard errors were used, so the analysis below keeps the value as reported.

## Results

### Pooled result with and without study 3

{t_full}

{t_wo}

### Residuals and leverage (R values; the last row compares Python and Julia with R)

{t_res}

### Leave-one-out (R values)

{t_loo}

### Case-deletion diagnostics (R values)

{t_inf}

### Influence plot

R:

![Influence plot from R](influence-plot-r.png)

Python:

![Influence plot from Python](influence-plot-py.png)

Julia:

![Influence plot from Julia](influence-plot-jl.png)

## Compared with R

Across every number saved for this page ({n_num} numbers, including ones not shown above; a quantity returned by two functions, such as the studentised residual from `rstudent` and from `influence`, is counted twice), the largest absolute difference from R is {worst:.1e} in the Python and Julia versions taken together. {"No value differs from R by more than 1e-6." if not bad else "These values differ from R by more than 1e-6: " + ", ".join(f"{kk} ({l})" for kk, l, v in bad) + "."} The flagged study is the same in all three languages. All steps on this page exist in Python and Julia; nothing was left out. The three influence plots show the same points and cut-offs, but R draws with its base graphics, Python with matplotlib and Julia with CairoMakie, so fonts, sizes and axis ticks differ a little, and the Julia figure arranges the eight panels in three columns rather than two.

## How to read it

- **Residuals.** Study {flag[0]} has a studentised residual of {rs['z'][flag[0]-1]:.2f}, far outside the usual limits of plus and minus 1.96; every other study lies within about 1.6. Its raw residual is {R['rstandard']['resid'][flag[0]-1]:.2f}: it sits {abs(R['rstandard']['resid'][flag[0]-1]):.1f} standardised-mean-difference units below the fitted pooled estimate. If all nine studies fitted the model, the chance that at least one studentised residual falls beyond plus or minus 1.96 would be about {100*p_any:.0f}% (1 - 0.95^9), so a single value just past 1.96 would not be remarkable. A value as far out as {rs['z'][f3-1]:.2f} in any of nine studies has a chance of only about {100*p_far:.1f}% under the same normal approximation.
- **Leverage is not the problem.** The hat values are all close to 1/9 = 0.11 because the nine studies receive similar weights ({min(R['hat']['weight']):.1f} to {max(R['hat']['weight']):.1f} percent). Study {flag[0]} is influential because it is poorly fitted, not because it is large.
- **Leave-one-out.** Without study {flag[0]} the pooled estimate moves from {b0:.2f} to {loo['estimate'][flag[0]-1]:.2f}. Leaving out any other study moves it to between {min(v for i, v in enumerate(loo['estimate']) if i != flag[0]-1):.2f} and {max(v for i, v in enumerate(loo['estimate']) if i != flag[0]-1):.2f}. The more striking change is in heterogeneity: tau^2 falls from {full['tau2'][0]:.2f} to {loo['tau2'][flag[0]-1]:.2f} and Q from {full['QE'][0]:.0f} to {loo['Q'][flag[0]-1]:.0f}. Study {flag[0]} accounts for most of the disagreement between studies.
- **Cook's distance and DFBETAS.** Study {flag[0]} has Cook's distance {cd['cook_d'][flag[0]-1]:.2f} (the plot's cut-off is {cook_cut:.2f}, the 50th percentile of a chi-squared distribution with one degree of freedom) and DFFITS {inf['dffits'][flag[0]-1]:.2f} (cut-off about 1.06). The DFBETAS for the intercept is {dfb['intrcpt'][f3-1]:.2f}. Deleting the study moves the pooled estimate by {abs(shift):.2f} (from {b0:.2f} to {loo['estimate'][f3-1]:.2f}), which is {abs(shift)/full['se'][0]:.2f} times the standard error of the full fit ({full['se'][0]:.2f}). DFBETAS is larger than that ratio because metafor divides the shift by a standard error computed with the smaller tau^2 of the fit without the study (about {dfb_den:.2f} here), so a DFBETAS above 1 does not mean the shift exceeds the standard error shown in the table. Study 4 is the next largest on each of these measures (studentised residual, DFFITS, Cook's distance and DFBETAS) but stays below the cut-offs.
- **Covariance ratio.** The ratio compares the variance of the pooled estimate without the study to the variance with it. A value of {inf['cov_r'][flag[0]-1]:.2f} for study {flag[0]} (below 1) means the estimate would be about twice as precise without it, because tau^2 falls so much. Study 4 is also just below 1 ({inf['cov_r'][3]:.2f}): without it the standard error is {loo['se'][3]:.3f} against {full['se'][0]:.3f} for the full fit, so removing it makes the estimate slightly more precise. Every other study has a value above 1, so removing any of them makes the estimate less precise. Read it together with the drop in tau^2.
- **What to do.** Do not delete a study just because a diagnostic flags it. Look for a reason: a data entry error, a different population, outcome or scale, an unusually short follow-up. If there is a substantive reason, say so and report the model without it as the main or a sensitivity analysis. If there is none, keep the study in the main analysis and report the result without it beside it. Here the pooled estimate is {b0:.2f} (95% CI {full['ci_lb'][0]:.2f} to {full['ci_ub'][0]:.2f}, p = {full['pval'][0]:.2f}) with all nine studies and {b1:.2f} ({wo['ci_lb'][0]:.2f} to {wo['ci_ub'][0]:.2f}, p = {wo['pval'][0]:.2f}) without study 3. The estimate is roughly halved, the interval still includes zero in both, tau^2 drops from {full['tau2'][0]:.2f} to {wo['tau2'][0]:.2f} and I^2 from {full['I2'][0]:.0f}% to {wo['I2'][0]:.0f}%; heterogeneity remains large. The conclusion (no clear effect, high heterogeneity) does not change, but the size of the effect and the amount of heterogeneity depend on one study, which the write-up should say.
- **Caution.** These diagnostics assume the random-effects model is right and look at one study at a time. Two outliers can mask each other, and with only nine studies the cut-offs are rough guides. The flag marks a study to look at, not one to remove.

"""
open(f"page-{P}.md", "w").write(txt)
print(worst, bad, flag, n1 + n2)
