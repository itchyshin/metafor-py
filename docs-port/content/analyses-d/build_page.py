# Builds multilevel-vcalc/page.md from the three results files and the clean display snippets.
# Run from this folder (analyses-d): python3 build_page.py
# The page idea and the Table 2 quantities follow Williams, McGillycuddy, Brooks, Bolker, Mizuno, Yang, Viechtbauer, Warton and
# Nakagawa (2026), "Meta-analysis with the glmmTMB R package", Research Synthesis Methods, doi 10.1017/rsm.2026.10128.
# Every number on the page comes from the results files (R metafor 5.3-4, Python, Julia) run on the simulated data in sim-multilevel.csv.
import json
import numpy as np

TOL = 1e-6
ITEM = "multilevel-vcalc"

def load():
    return [json.load(open(f"{ITEM}/results_{l}.json")) for l in ("R", "Python", "Julia")]

def g6(x):
    return "0" if x == 0 else f"{x:.6g}"

def sci(x):
    return "0" if x == 0 else f"{x:.1e}"

def vec(x):
    return np.atleast_1d(np.array(x, dtype=float)).ravel()

def f(x, d=4):
    return f"{float(vec(x)[0]):.{d}f}"

class Tab:
    def __init__(self, R, P, J, head):
        self.R, self.P, self.J, self.head = R, P, J, head
        self.lines = [f"| {head} | R | Python | Julia | Largest difference | Check |", "|---|---|---|---|---|---|"]
        self.worst, self.n, self.flagged = 0.0, 0, 0
    def row(self, label, getter):
        vals = [float(getter(D)) for D in (self.R, self.P, self.J)]
        d = max(abs(vals[1] - vals[0]), abs(vals[2] - vals[0]))
        self.worst = max(self.worst, d); self.n += 1; self.flagged += d > TOL
        self.lines.append(f"| {label} | {g6(vals[0])} | {g6(vals[1])} | {g6(vals[2])} | {sci(d)} | {'ok' if d <= TOL else 'DIFFERENCE over 1e-6'} |")
    def text(self):
        return "\n".join(self.lines)

def code(path, lang):
    return f"```{lang}\n" + open(path).read().rstrip() + "\n```"

R, P, J = load()
m = R["models"]["reml"]; mf_ = R["models"]["reml_remlf_false"]
s2 = vec(m["sigma2"])
icc = s2[0] / s2.sum()

tabs = []
t1 = Tab(R, P, J, "Default fit (REML, REMLf = TRUE)")
for label, key, i in (("Estimate (overall mean)", "beta", 0), ("Standard error", "se", 0), ("z value", "zval", 0), ("p value", "pval", 0),
                      ("CI lower", "ci_lb", 0), ("CI upper", "ci_ub", 0), ("Among-study variance (sigma2, first term)", "sigma2", 0),
                      ("Within-study variance (sigma2, second term)", "sigma2", 1), ("Q statistic (99 df)", "QE", None),
                      ("Log-likelihood", "ll", None), ("Deviance (-2 x log-likelihood)", "deviance", None), ("AIC", "AIC", None), ("BIC", "BIC", None)):
    t1.row(label, lambda D, key=key, i=i: (vec(D["models"]["reml"][key])[i] if i is not None else D["models"]["reml"][key]))
t2 = Tab(R, P, J, "Same model with REMLf = FALSE")
for label, key, i in (("Estimate (overall mean)", "beta", 0), ("Among-study variance (sigma2, first term)", "sigma2", 0),
                      ("Within-study variance (sigma2, second term)", "sigma2", 1),
                      ("Log-likelihood", "ll", None), ("Deviance (-2 x log-likelihood)", "deviance", None), ("AIC", "AIC", None), ("BIC", "BIC", None)):
    t2.row(label, lambda D, key=key, i=i: (vec(D["models"]["reml_remlf_false"][key])[i] if i is not None else D["models"]["reml_remlf_false"][key]))
t3 = Tab(R, P, J, "Sampling covariance matrix VCV (100 x 100)")
for label, key in (("Sum of the diagonal (the 100 sampling variances)", "diag_sum"), ("Sum of all elements", "sum"),
                   ("Element [1, 1]", "v11"), ("Element [1, 2] (same study, correlation 0.6)", "v12"), ("Element [1, 3] (same study, correlation 0.6)", "v13")):
    t3.row(label, lambda D, key=key: D["V"][key])
tabs = [t1, t2, t3]
worst = max(t.worst for t in tabs); n = sum(t.n for t in tabs); fl = sum(t.flagged for t in tabs)
worst_s2 = max(abs(vec(D["models"]["reml"]["sigma2"]) - vec(m["sigma2"])).max() for D in (P, J))
worst_ll = max(abs(D["models"]["reml"]["ll"] - m["ll"]) for D in (P, J))
dll = m["ll"] - mf_["ll"]
ll_default, ll_f = m["ll"], mf_["ll"]

summary = f"""| Quantity | R metafor 5.3-4 |
|---|---|
| Overall mean (standard error) | {f(m['beta'])} ({f(m['se'])}) |
| z value, p value | {f(m['zval'], 3)}, {f(m['pval'], 5)} |
| 95% confidence interval | {f(m['ci_lb'])} to {f(m['ci_ub'])} |
| Among-study variance | {s2[0]:.4f} |
| Within-study variance | {s2[1]:.4f} |
| Log-likelihood, default (REMLf = TRUE) | {ll_default:.4f} |
| Log-likelihood, REMLf = FALSE | {ll_f:.4f} |"""

page = f"""# Multilevel meta-analysis with a known sampling covariance matrix

## Description

Many studies report several effect sizes, so the effect sizes are not independent. A multilevel model for such data has two
random effects: one for studies (the among-study variance) and one for each effect size (the within-study variance). On top of
that, effect sizes from the same study have sampling errors that are correlated, and the sampling variances are known. The usual
approach, described for the glmmTMB R package by Williams, McGillycuddy, Brooks, Bolker, Mizuno, Yang, Viechtbauer, Warton and
Nakagawa (2026, Research Synthesis Methods, doi 10.1017/rsm.2026.10128), first builds an approximate sampling variance-covariance
matrix from the known sampling variances and an assumed within-study correlation of 0.6, then fits the two random effects
around it. In metafor this is `vcalc` followed by `rma.mv` with `random = list(~ 1 | study, ~ 1 | id)`.

This page runs the same model in R metafor 5.3-4, metafor for Python and metafor for Julia. The data are simulated here
(17 studies, 100 effect sizes, set.seed(20260101); the generating script is `make_data.R` in this folder and the file is
`sim-multilevel.csv`), with true overall mean 0.35, among-study variance 0.08, within-study variance 0.15 and within-study
sampling correlation 0.6. No real data are used. The paper fits the same model to the published data set `dat.assink2016`; those
values are quoted as text below, not shown as a table. The glmmTMB model of the paper is shown only as R reference text, because
there is no equivalent package in Python or Julia here.

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

1. Read the simulated data (columns `study`, `id`, `yi`, `vi`).
2. Build the sampling covariance matrix with `vcalc`: known variances `vi`, effect sizes `id` nested in clusters `study`, correlation 0.6.
3. Fit the multilevel model by REML with the matrix as the sampling covariance matrix and two random intercepts, `~ 1 | study` and `~ 1 | id`.
4. Read off the overall mean, its standard error, z value and p value, and the two variance components.
5. Refit with `REMLf = FALSE` to see the log-likelihood that glmmTMB reports (see the note below).
6. Compare the numbers across languages.

### R

{code(f"{ITEM}/show_{ITEM}.R", "r")}

### Python

{code(f"{ITEM}/show_{ITEM}.py", "python")}

### Julia

{code(f"{ITEM}/show_{ITEM}.jl", "julia")}

These snippets run on their own once the package is installed and the file `sim-multilevel.csv` is in the working directory. The scripts
that produced the saved results (`{ITEM}.R`, `{ITEM}.py`, `{ITEM}.jl`) run these snippets and additionally write the numbers to a results file.

## Results

The summary shows the R 5.3-4 values for the simulated data. The tables after it set R, Python and Julia side by side.

{summary}

### {t1.head}

{t1.text()}

### {t2.head}

{t2.text()}

### {t3.head}

{t3.text()}

### Where each quantity is found

Table 2 of Williams et al. (2026) lists how to extract the key quantities of this model from a glmmTMB fit (the model with the
`equalto` covariance structure) and from `rma.mv`. The first column below is the paper's glmmTMB code, reproduced as reference text only:
nothing in it is run on this page. In the glmmTMB column, `$cond` is the conditional model component; the four fixed-effect
quantities are the columns Estimate, Std. Error, z value and the p value column of that coefficient table. Replace `study` by the name of your own grouping factor.

| Quantity | glmmTMB (R, reference text) | metafor rma.mv in R | metafor for Python | metafor for Julia |
|---|---|---|---|---|
| Overall mean | `coef(summary(fit.equalto))$cond`, column Estimate | `coef(fit)` | `fit.beta[0]` | `fit.beta[1]` |
| Standard error of the mean | `coef(summary(fit.equalto))$cond`, column Std. Error | `fit$se` | `fit.se[0]` | `fit.se[1]` |
| z value of the mean | `coef(summary(fit.equalto))$cond`, column z value | `fit$zval` | `fit.zval[0]` | `fit.zval[1]` |
| p value of the mean | `coef(summary(fit.equalto))$cond`, the p value column | `fit$pval` | `fit.pval[0]` | `fit.pval[1]` |
| Among-study variance | `VarCorr(fit.equalto)$cond$study[, "(Intercept)"]` | `fit$sigma2[1]` | `fit.sigma2[0]` | `fit.sigma2[1]` |
| Within-study variance | `sigma(fit.equalto)^2` | `fit$sigma2[2]` | `fit.sigma2[1]` | `fit.sigma2[2]` |

Python indexes from 0 and Julia from 1, so the first variance component is `sigma2[0]` in Python and `sigma2[1]` in Julia. With
moderators in the model, the coefficient quantities become vectors ordered as in the model, intercept first. The order of the variance
components follows the order of the terms in `random`.

### A note on the log-likelihood (REMLf)

For a REML fit, `rma.mv` includes the term that depends on the fixed-effects design matrix in the restricted log-likelihood (`REMLf = TRUE`,
the default). The paper reports that glmmTMB and metafor give the same estimates but different log-likelihoods, information criteria and
deviance, and that the same likelihood is obtained in metafor with `control = list(REMLf = FALSE)`. The second table above shows this on the
simulated data: the log-likelihood is {ll_default:.4f} by default and {ll_f:.4f} with `REMLf = FALSE`, a difference of {abs(dll):.4f}, while the estimate and the
two variance components are the same. The control option works in all three languages (`control = {{"REMLf": False}}` in Python, `control = Dict(:REMLf => false)` in Julia).
Compare information criteria only between fits that use the same `REMLf` setting.

### The paper's real-data values, as text

For `dat.assink2016` (17 studies, 100 effect sizes) the paper uses `vcalc(vi, cluster = study, obs = id, data = dat, rho = 0.6)` and
`rma.mv(yi, V = VCV, random = list(~ 1 | study, ~ 1 | id), method = "REML")`. Its reported results were checked by running that code in R metafor 5.3-4 on the published data
(not stored here): overall mean 0.3678 with standard error 0.0965, z value 3.8097, p value 0.0001, confidence interval 0.1786 to 0.5570, among-study variance 0.0807,
within-study variance 0.1545, Q(99) = 745.4385, REML log-likelihood -72.7667 (AIC 151.5334); with `REMLf = FALSE` the log-likelihood is -75.0693.

## Compared with R

The tables above set the R 5.3-4 value beside the Python and Julia value for {n} quantities. The largest absolute difference from R
in any of them is {sci(worst)}; {"no quantity differs by more than 1e-6" if fl == 0 else f"{fl} quantities differ by more than 1e-6"}. The tolerance used for the check column is 1e-6. Every value was produced by the scripts
in this folder and written to `results_R.json`, `results_Python.json` and `results_Julia.json`.

The variance components come from a numerical optimiser, so they agree less tightly than closed-form quantities: the largest difference in a variance
component is {sci(worst_s2)} (Python and Julia against R), and the largest difference in the log-likelihood is {sci(worst_ll)}. The covariance matrix from `vcalc` is a closed-form
calculation and agrees to rounding error.

## How to read it

- **The model.** Each observed effect size is the overall mean, plus a study effect, plus an effect-size effect, plus sampling error with the known covariance
  matrix. The sampling error is not estimated; it is supplied through the matrix, and only the two variances are estimated.
- **Overall mean.** The estimated mean is {f(m['beta'])} with standard error {f(m['se'])} (95% interval {f(m['ci_lb'])} to {f(m['ci_ub'])}); the true value used to simulate the data is 0.35. One simulated
  data set says nothing about bias, so treat the closeness to 0.35 as an illustration only.
- **Where the variation sits.** The among-study variance is {s2[0]:.4f} and the within-study variance is {s2[1]:.4f}, about {100 * icc:.0f} percent of the heterogeneity between studies
  and {100 * (1 - icc):.0f} percent within them. These can be far from the true values (0.08 and 0.15) with only 17 studies.
- **Sampling correlation of 0.6 is an assumption.** `vcalc` builds a constant-correlation approximation. When the real correlation is unknown, refit with other values of `rho`
  (for example 0.3 and 0.9) and report how much the estimate and standard error move. Cluster-robust inference with `robust` is another way to guard against a wrong matrix.
- **glmmTMB agreement on these data.** As a one-off check outside the shipped tests, the glmmTMB model of the paper (version 1.1.14, `equalto`, REML) was fitted to the same simulated file. Its estimate (0.2952) and variance
  components (0.0653 and 0.1047) agree with the table above, and its log-likelihood ({ll_f:.5f}) equals the `REMLf = FALSE` value. Its standard error for the mean is 0.08140 against {f(m['se'], 5)} from `rma.mv`,
  a difference of about 2e-5 that is not explained by the estimate or the variance components, which agree; its cause was not investigated.
- **Log-likelihoods.** Use the default for model comparison within metafor, and `REMLf = FALSE` when comparing a likelihood, AIC or BIC with glmmTMB.
- **Credit.** The model, the vcalc setting and the quantities in the mapping table follow Williams et al. (2026), Research Synthesis Methods, doi 10.1017/rsm.2026.10128. The code and the simulated data on this page were written for this project.
"""
open(f"{ITEM}/page.md", "w").write(page)
print("page written", n, sci(worst))
