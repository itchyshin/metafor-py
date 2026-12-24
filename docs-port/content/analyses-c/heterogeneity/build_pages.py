# Builds page.md from the three results files and the display snippets. Run from this folder: python3 build_pages.py
import json, math
import numpy as np

TOL = 1e-6
R, P, J = (json.load(open(f"results_{l}.json")) for l in ("R", "Python", "Julia"))

def vec(x):
    return np.array([np.nan if v is None else v for v in np.array(x, dtype=object).ravel()], dtype=float)
def g6(x):
    return "NA" if np.isnan(x) else ("0" if x == 0 else f"{x:.6g}")
def sci(x):
    return "0" if x == 0 else f"{x:.1e}"
def r(model, key, i=0):
    return float(vec(R["models"][model][key])[i])

class Tab:
    def __init__(self, head):
        self.head = head
        self.lines = [f"| {head} | R | Python | Julia | Largest difference | Check |", "|---|---|---|---|---|---|"]
        self.worst, self.n, self.flagged = 0.0, 0, 0
    def row(self, label, model, key, i=0):
        vals = [float(vec(D["models"][model][key])[i]) for D in (R, P, J)]
        d = max(abs(vals[1] - vals[0]), abs(vals[2] - vals[0]))
        self.worst = max(self.worst, d); self.n += 1; self.flagged += d > TOL
        self.lines.append(f"| {label} | {g6(vals[0])} | {g6(vals[1])} | {g6(vals[2])} | {sci(d)} | {'ok' if d <= TOL else f'differs by {sci(d)} (see Compared with R)'} |")
    def text(self):
        return "\n".join(self.lines)

def code(path, lang):
    return f"```{lang}\n" + open(path).read().rstrip() + "\n```"

# ---- tables -------------------------------------------------------------------------------------------------
tA = Tab("Q test (equal-effects model)")
tA.row("Q", "equal", "QE"); tA.row("Degrees of freedom", "equal", "df"); tA.row("p value", "equal", "QEp")

tB = Tab("Estimators of tau^2")
for m, lab in (("est_dl", "DerSimonian-Laird"), ("est_reml", "REML"), ("est_ml", "ML"), ("est_pm", "Paule-Mandel")):
    tB.row(f"{lab}: tau^2", m, "tau2"); tB.row(f"{lab}: tau", m, "tau"); tB.row(f"{lab}: I^2 (%)", m, "I2")
    tB.row(f"{lab}: H^2", m, "H2"); tB.row(f"{lab}: standard error of tau^2", m, "se_tau2")
    tB.row(f"{lab}: pooled log risk ratio", m, "beta"); tB.row(f"{lab}: standard error of the pooled log risk ratio", m, "se")

tC = Tab("Confidence intervals (REML fit; last eight rows from the DerSimonian-Laird fit)")
for m, lab in (("ci_qp_reml", "Q-profile"), ("ci_pl_reml", "Profile likelihood"), ("ci_qp_dl", "Q-profile, DerSimonian-Laird fit")):
    for key, nm in (("tau2", "tau^2"), ("tau", "tau"), ("I2", "I^2 (%)"), ("H2", "H^2")):
        tC.row(f"{lab}: {nm} lower", m, key, 1); tC.row(f"{lab}: {nm} upper", m, key, 2)

tD = Tab("I^2 and the prediction interval, REML")
tD.row("Typical sampling variance", "by_hand", "vt"); tD.row("I^2 by hand (%)", "by_hand", "I2"); tD.row("H^2 by hand", "by_hand", "H2")
tD.row("Prediction interval by hand: lower", "by_hand", "pi_lb"); tD.row("Prediction interval by hand: upper", "by_hand", "pi_ub")
for lab, key in (("Pooled estimate", "pred"), ("Standard error", "se"), ("Confidence interval lower", "ci_lb"), ("Confidence interval upper", "ci_ub"),
                 ("Prediction interval lower", "pi_lb"), ("Prediction interval upper", "pi_ub")):
    tD.row(f"predict: {lab}", "predict", key)

tE = Tab("Latitude as a moderator, REML")
for lab, key in (("Residual Q (QE)", "QE"), ("Degrees of freedom", "df"), ("p value of QE", "QEp"), ("Test of moderators (QM)", "QM"), ("p value of QM", "QMp"),
                 ("tau^2", "tau2"), ("Standard error of tau^2", "se_tau2"), ("tau", "tau"), ("I^2 (%)", "I2"), ("H^2", "H2"), ("R^2 (%)", "R2")):
    tE.row(lab, "latitude", key)
for key, nm in (("tau2", "tau^2"), ("I2", "I^2 (%)")):
    tE.row(f"Q-profile {nm} lower", "ci_qp_latitude", key, 1); tE.row(f"Q-profile {nm} upper", "ci_qp_latitude", key, 2)
for i, x in enumerate((20, 35, 50)):
    tE.row(f"Latitude {x}: confidence interval lower", "latitude", "ci_lb_pred", i); tE.row(f"Latitude {x}: confidence interval upper", "latitude", "ci_ub_pred", i)
    tE.row(f"Latitude {x}: prediction interval lower", "latitude", "pi_lb", i); tE.row(f"Latitude {x}: prediction interval upper", "latitude", "pi_ub", i)

tabs = [tA, tB, tC, tD, tE]
worst = max(t.worst for t in tabs); n = sum(t.n for t in tabs); flagged = sum(t.flagged for t in tabs)
diff_rows = "\n".join(f"| {t.head} | {t.n} | {sci(t.worst)} | {'ok' if t.flagged == 0 else str(t.flagged) + ' over 1e-6'} |" for t in tabs)

# ---- numbers used in the prose (R values) -------------------------------------------------------------------
Q, df, Qp = r("equal", "QE"), int(r("equal", "df")), r("equal", "QEp")
t2, tau, I2, H2, se_t2 = (r("est_reml", k) for k in ("tau2", "tau", "I2", "H2", "se_tau2"))
qp = {k: (r("ci_qp_reml", k, 1), r("ci_qp_reml", k, 2)) for k in ("tau2", "tau", "I2", "H2")}
pl = {k: (r("ci_pl_reml", k, 1), r("ci_pl_reml", k, 2)) for k in ("tau2", "tau", "I2", "H2")}
b, ci_lb, ci_ub = r("predict", "pred"), r("predict", "ci_lb"), r("predict", "ci_ub")
pi_lb, pi_ub = r("predict", "pi_lb"), r("predict", "pi_ub")
vt = r("by_hand", "vt")
L = {k: r("latitude", k) for k in ("QE", "QEp", "tau2", "tau", "I2", "H2", "R2", "QM")}
Lq = {k: (r("ci_qp_latitude", k, 1), r("ci_qp_latitude", k, 2)) for k in ("tau2", "I2")}
Lpi = [(r("latitude", "pi_lb", i), r("latitude", "pi_ub", i)) for i in range(3)]
e = math.exp
dl_t2, ml_t2, pm_t2 = (r(m, "tau2") for m in ("est_dl", "est_ml", "est_pm"))
dl_I2, ml_I2, pm_I2 = (r(m, "I2") for m in ("est_dl", "est_ml", "est_pm"))
Qp_rel = max(abs(float(vec(D["models"]["equal"]["QEp"])[0]) - Qp) / Qp for D in (P, J))   # relative difference of a tiny p value

page = f"""# Heterogeneity: Q, tau^2, I^2, H^2, confidence intervals and prediction intervals

## Description

Thirteen trials of the BCG vaccine against tuberculosis do not all find the same effect. A meta-analysis has to say how much they differ,
how sure we are about that amount, and what it means for the next trial. These are different questions and they have different statistics:

- **Q** tests whether the trials differ more than sampling error alone would produce.
- **tau^2** is the variance of the true effects among the trials, in squared units of the effect size; its square root **tau** is their standard deviation, in the units of the effect size.
- **I^2** and **H^2** compare that variation with the sampling variation of a typical trial. They have no unit and are easy to quote,
  but each one is a function of tau^2 and of the size of the trials.
- **Confidence intervals** for tau^2, tau, I^2 and H^2 show how little a set of 13 trials can say about the amount of heterogeneity.
- A **prediction interval** turns the heterogeneity into a statement about where the true effect of a new trial is likely to lie.

The page fits the random-effects model to the log risk ratios of `dat.bcg` (in R it comes with the metadat package, which metafor loads; the Python and Julia packages include it), reads off each statistic,
computes two kinds of confidence interval for tau^2 (Q-profile and profile likelihood), builds the prediction interval, and finally asks how much
heterogeneity is left once latitude is used as a moderator. Python and Julia can do every step shown; nothing was left out.

Versions: R metafor 5.3-4, Python metafor 5.3.4.dev0, Julia Metafor 0.1.0 (development versions of both translations).

## Steps

1. Compute the log risk ratio and its sampling variance of each trial with `escalc`.
2. Fit the equal-effects model (`method = "EE"`). Its heterogeneity statistic Q, with k - 1 = {df} degrees of freedom, is the test for heterogeneity.
3. Fit the random-effects model with REML, the default estimator of tau^2, and read tau^2, tau, I^2 and H^2. Fit three other estimators
   (DerSimonian-Laird, maximum likelihood, Paule-Mandel) to see how much the estimator matters.
4. Call `confint` for the confidence intervals. The default is the Q-profile method; `type = "PL"` gives the profile-likelihood interval.
   The interval for I^2 and H^2 comes from the interval for tau^2 by the same formulas that turn tau^2 into I^2 and H^2.
5. Compute I^2 once by hand, from tau^2 and the typical sampling variance, to see what it measures.
6. Call `predict` for the prediction interval of a new trial.
7. Add latitude as a moderator and repeat: residual heterogeneity, R^2 and prediction intervals at three latitudes.

### R

{code("show_heterogeneity.R", "r")}

### Python

{code("show_heterogeneity.py", "python")}

### Julia

{code("show_heterogeneity.jl", "julia")}

These snippets run on their own once the package is installed (in Python and Julia, with the package on the path). The scripts that
produced the saved results (`heterogeneity.R`, `heterogeneity.py`, `heterogeneity.jl`) fit the same models and additionally write the numbers
to a results file; they also compute the prediction interval by hand, which needs a normal quantile (`scipy` in Python, `Distributions` in Julia).

## Results

Effects are log risk ratios (negative means fewer cases among the vaccinated). The summary table shows the R 5.3-4 values; the tables after
it set R, Python and Julia side by side.

| Statistic | Estimate | 95% interval (Q-profile for tau^2, tau, I^2, H^2; see the tag otherwise) | 95% interval (profile likelihood) | What it says |
|---|---|---|---|---|
| Q (df = {df}) | {Q:.2f} (p < 0.0001) | | | The trials differ by more than chance. |
| tau^2 | {t2:.4f} | {qp['tau2'][0]:.4f} to {qp['tau2'][1]:.4f} | {pl['tau2'][0]:.4f} to {pl['tau2'][1]:.4f} | Variance of the true log risk ratios. |
| tau | {tau:.4f} | {qp['tau'][0]:.4f} to {qp['tau'][1]:.4f} | {pl['tau'][0]:.4f} to {pl['tau'][1]:.4f} | Standard deviation of the true log risk ratios. |
| I^2 | {I2:.1f}% | {qp['I2'][0]:.1f}% to {qp['I2'][1]:.1f}% | {pl['I2'][0]:.1f}% to {pl['I2'][1]:.1f}% | Estimated share of the total variance (tau^2 plus a typical trial's sampling variance) that is true variation. |
| H^2 | {H2:.2f} | {qp['H2'][0]:.2f} to {qp['H2'][1]:.2f} | {pl['H2'][0]:.2f} to {pl['H2'][1]:.2f} | Total variability divided by sampling variability. |
| Pooled log risk ratio | {b:.4f} | {ci_lb:.4f} to {ci_ub:.4f} (Wald-type confidence interval) | | Average true effect. |
| Prediction interval | | {pi_lb:.4f} to {pi_ub:.4f} (normal-based prediction interval) | | Where a new trial's true effect is likely to be. |

### Q test

{tA.text()}

### Four estimators of tau^2

{tB.text()}

### Confidence intervals for tau^2, tau, I^2 and H^2

{tC.text()}

### I^2 by hand and the prediction interval

{tD.text()}

### Heterogeneity left after latitude

{tE.text()}

## Compared with R

The tables above set the R 5.3-4 value beside the Python and Julia value for {n} quantities. The largest absolute difference from R
in any of them is {sci(worst)}; {"no quantity differs by more than 1e-6" if flagged == 0 else f"{flagged} quantities differ by more than 1e-6"}. Every value was produced by the scripts
in this folder and written to `results_R.json`, `results_Python.json` and `results_Julia.json`. The largest difference per table:

| Table | Quantities | Largest difference from R | Check |
|---|---|---|---|
{diff_rows}

For a very small value an absolute difference says little: the Q-test p value is about {Qp:.1e}, and its largest relative difference from R is {Qp_rel:.0e}.

## How to read it

- **Q says that the trials differ, not by how much.** Q = {Q:.1f} on {df} degrees of freedom, p < 0.0001, so chance alone does not explain the
  spread. Q is the same whichever estimator of tau^2 is used. It grows with the number of trials and with their size, so a significant Q in a large
  meta-analysis can describe a trivial spread, and a non-significant Q in a small one is weak evidence of homogeneity.
- **tau is the quantity to think in.** tau = {tau:.2f} is a standard deviation on the log risk ratio scale. Taken at face value, true risk ratios
  vary by a factor of about {e(tau):.1f} (that is exp(tau)) for a one-standard-deviation step either side of the average. Of the four
  statistics, only tau is in the units of the effect size; tau^2 is in squared units, and I^2 and H^2 have no unit.
- **I^2 is a ratio, not a measure of spread.** I^2 = {I2:.1f}% means that true variation makes up an estimated {I2:.0f}% of the total, where the total is tau^2 plus the
  sampling variance of a typical trial; the rest is sampling error. The typical sampling variance of a trial here is only {vt:.3f}, much smaller than tau^2 = {t2:.3f}, so almost all of the variability is
  true. If the same tau^2 were seen with smaller trials, I^2 would be lower; with larger ones, higher. The by-hand step shows the formula,
  I^2 = 100 x tau^2 / (tau^2 + typical sampling variance), and gives the same {I2:.2f}%. H^2 is the same information on another scale:
  H^2 = (tau^2 + typical sampling variance) / typical sampling variance = {H2:.2f}, so I^2 = 100 x (H^2 - 1) / H^2.
- **The estimator matters a little.** tau^2 is {dl_t2:.3f} (DerSimonian-Laird), {t2:.3f} (REML), {ml_t2:.3f} (ML) and {pm_t2:.3f} (Paule-Mandel),
  so I^2 runs from {ml_I2:.1f}% to {pm_I2:.1f}%. The conclusion (large heterogeneity) is the same; the digits are not interchangeable between papers
  that used different estimators. The pooled estimate barely moves.
- **The confidence intervals are wide, and that is the finding.** With 13 trials the 95% Q-profile interval for tau^2 runs from {qp['tau2'][0]:.2f} to {qp['tau2'][1]:.2f},
  and the one for I^2 from {qp['I2'][0]:.0f}% to {qp['I2'][1]:.0f}%. A single I^2 quoted without an interval looks more certain than it is.
  The lower limit is far from zero, which agrees with the Q test.
- **Two kinds of interval.** The Q-profile interval inverts the Q statistic computed with weights that depend on tau^2. It does not depend on which estimator was used
  for tau^2: the DerSimonian-Laird fit gives the same limits ({r('ci_qp_dl', 'tau2', 1):.4f} to {r('ci_qp_dl', 'tau2', 2):.4f}), only the point estimate differs.
  The profile-likelihood interval uses the likelihood of the REML model and relies on large-sample theory. Here its upper limit is smaller
  ({pl['tau2'][1]:.2f} against {qp['tau2'][1]:.2f}). The Q-profile interval is the default in `confint` and the one usually preferred when the number of trials is small;
  the profile-likelihood interval is a useful second look. The profile curve itself can be drawn with `profile()`; that was not run here.
- **The confidence interval answers a different question from the prediction interval.** The pooled log risk ratio is {b:.2f} with confidence interval
  {ci_lb:.2f} to {ci_ub:.2f}: the average effect is protective (risk ratio {e(b):.2f}, interval {e(ci_lb):.2f} to {e(ci_ub):.2f}). The prediction interval adds tau^2 and runs from
  {pi_lb:.2f} to {pi_ub:.2f} (risk ratio {e(pi_lb):.2f} to {e(pi_ub):.2f}). It includes zero (a risk ratio of 1): a new trial, in a new setting, could show no benefit or even harm.
  This is the clearest way to communicate what heterogeneity of this size means. It assumes normally distributed true effects and treats tau^2 as
  known, so with 13 trials it is approximate; the page [Knapp-Hartung adjustment and prediction intervals](p4-knha-prediction.html) shows the version with a t distribution.
- **Heterogeneity can be explained, partly.** With latitude in the model, tau^2 falls from {t2:.3f} to {L['tau2']:.3f} (R^2 = {L['R2']:.0f}%) and I^2 from {I2:.0f}% to {L['I2']:.0f}%. The
  residual Q = {L['QE']:.1f} on {int(r('latitude', 'df'))} degrees of freedom is still significant (p = {L['QEp']:.4f}), so heterogeneity remains, and its
  interval is still wide ({Lq['tau2'][0]:.3f} to {Lq['tau2'][1]:.3f} for tau^2). Prediction intervals at fixed latitude are narrower: at latitude 35 it is
  {Lpi[1][0]:.2f} to {Lpi[1][1]:.2f}, wholly below zero, and at latitude 50 it is {Lpi[2][0]:.2f} to {Lpi[2][1]:.2f}, while at latitude 20 it is
  {Lpi[0][0]:.2f} to {Lpi[0][1]:.2f} and includes zero. Note that R^2 is itself imprecise with 13 trials, and that a moderator found in a meta-regression is an
  observational association across trials.
- **In a model with moderators the same labels mean residual heterogeneity.** tau^2, I^2 and H^2 then describe what is left after the moderators, and
  the Q statistic becomes the test for residual heterogeneity (QE).
- **Agreement across languages.** Every step ran in R, Python and Julia and gave the same numbers to rounding error, including the Q-profile and
  profile-likelihood limits, which are found by numerical search.
"""
open("page.md", "w").write(page)
print("quantities", n, "largest", worst, "flagged", flagged)
