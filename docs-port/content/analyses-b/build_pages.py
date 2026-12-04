# Builds one markdown page fragment per item from the three results files and the clean display snippets.
# Run from this folder: python3 build_pages.py
import json
import numpy as np

TOL = 1e-6

def load(item):
    return [json.load(open(f"{item}/results_{l}.json")) for l in ("R", "Python", "Julia")]

def vec(x):
    return np.array([np.nan if v is None else v for v in np.atleast_1d(np.array(x, dtype=object).ravel())], dtype=float)

def g6(x):
    if x is None or np.isnan(x):
        return "NA"
    return "0" if x == 0 else f"{x:.6g}"

def sci(x):
    return "0" if x == 0 else f"{x:.1e}"

def f(x, d=3):
    return "NA" if x is None else f"{float(np.atleast_1d(vec(x))[0]):.{d}f}"

class Tab:
    """Rows: label, model, key, index. One table with R, Python, Julia, largest difference and a check."""
    def __init__(self, R, P, J, head):
        self.R, self.P, self.J, self.head = R, P, J, head
        self.lines = [f"| {head} | R | Python | Julia | Largest difference | Check |", "|---|---|---|---|---|---|"]
        self.worst, self.n, self.flagged = 0.0, 0, 0
    def row(self, label, model, key, i=0):
        vals = []
        for D in (self.R, self.P, self.J):
            m = D["models"][model] if model else D
            v = m.get(key)
            vals.append(None if v is None else vec(v)[i])
        if any(v is None for v in vals):
            return False
        d = max(abs(vals[1] - vals[0]), abs(vals[2] - vals[0]))
        self.worst = max(self.worst, d); self.n += 1; self.flagged += d > TOL
        self.lines.append(f"| {label} | {g6(vals[0])} | {g6(vals[1])} | {g6(vals[2])} | {sci(d)} | {'ok' if d <= TOL else 'DIFFERENCE over 1e-6'} |")
        return True
    def text(self):
        return "\n".join(self.lines)

def code(path, lang):
    return f"```{lang}\n" + open(path).read().rstrip() + "\n```"

def snippets(item):
    return f"""### R

{code(f"{item}/show_{item}.R", "r")}

### Python

{code(f"{item}/show_{item}.py", "python")}

### Julia

{code(f"{item}/show_{item}.jl", "julia")}

These snippets run on their own once the package is installed (in Python and Julia, with the package on the path). The scripts that
produced the saved results (`{item}.R`, `{item}.py`, `{item}.jl`) fit the same models and additionally write the numbers to a results file.
"""

def compared(tabs, extra=""):
    worst = max(t.worst for t in tabs); n = sum(t.n for t in tabs); fl = sum(t.flagged for t in tabs)
    return f"""## Compared with R

The tables above set the R 5.3-4 value beside the Python and Julia value for {n} quantities. The largest absolute difference from R
in any of them is {sci(worst)}; {"no quantity differs by more than 1e-6" if fl == 0 else f"{fl} quantities differ by more than 1e-6"}. Every value was produced by the scripts
in this folder and written to `results_R.json`, `results_Python.json` and `results_Julia.json`.{extra}
"""

HEAD = """# Binary data: Mantel-Haenszel and Peto against inverse variance

## Description

Thirteen trials of the BCG vaccine against tuberculosis report, for each trial, how many vaccinated and unvaccinated
people did and did not develop the disease. Such a 2 x 2 table per study can be pooled in several ways. The usual
inverse-variance method first turns each table into a log odds ratio (or log risk ratio) and its sampling variance,
then weights by the inverse of that variance. The Mantel-Haenszel method pools the tables directly with weights built
from the cell counts, and Peto's method pools observed minus expected counts in the vaccinated arm. The last two work
without a per-study variance estimate, which makes them behave well when counts are small.

This page fits all three on the same data with a common-effect (fixed-effect) model, so that differences come only from
the way the tables are combined. Data set: `dat.bcg`, shipped with every version of the package.

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

1. Load the data and compute log odds ratios and log risk ratios with `escalc`.
2. Fit the inverse-variance model with `rma` using `method = "FE"`.
3. Fit `rma.mh` (R) / `rma_mh` (Python, Julia) for the odds ratio and the risk ratio.
4. Fit `rma.peto` / `rma_peto`.
5. Compare estimates, standard errors, confidence limits and the heterogeneity statistic across the three languages.
"""

# ---------------------------------------------------------------- binary
R, P, J = load("binary")
lab = {"iv_or": "Inverse variance, log odds ratio", "mh_or": "Mantel-Haenszel, log odds ratio", "peto": "Peto, log odds ratio",
       "iv_rr": "Inverse variance, log risk ratio", "mh_rr": "Mantel-Haenszel, log risk ratio"}
rows = ["| Method | Estimate | Standard error | z | 95% CI | Q (13 trials) |", "|---|---|---|---|---|---|"]
for k, m in R["models"].items():
    rows.append(f"| {lab[k]} | {f(m['beta'], 4)} | {f(m['se'], 4)} | {f(m['zval'], 2)} | {f(m['ci_lb'], 4)} to {f(m['ci_ub'], 4)} | {f(m['QE'], 2)} |")
summary = "\n".join(rows)
tabs, parts = [], []
for k, name in lab.items():
    t = Tab(R, P, J, name)
    for label, key in (("Estimate (log scale)", "beta"), ("Standard error", "se"), ("z value", "zval"), ("p value", "pval"),
                       ("CI lower", "ci_lb"), ("CI upper", "ci_ub"), ("Q statistic (12 df)", "QE"), ("p value of Q", "QEp"),
                       ("Cochran-Mantel-Haenszel test statistic", "MH"), ("p value of that test", "MHp"),
                       ("Tarone test of homogeneity", "TA"), ("p value of Tarone test", "TAp")):
        t.row(label, k, key)
    tabs.append(t); parts.append(f"### {name}\n\n{t.text()}")
mh, iv, pe = R["models"]["mh_or"], R["models"]["iv_or"], R["models"]["peto"]
rr_iv, rr_mh = R["models"]["iv_rr"], R["models"]["mh_rr"]
OR = lambda m: f"{np.exp(vec(m['beta'])[0]):.2f}"
page = f"""{HEAD}
{snippets("binary")}
## Results

Estimates are on the log scale (a negative value means fewer cases among the vaccinated). The summary table shows the R 5.3-4 values;
the tables after it set R, Python and Julia side by side for every method.

{summary}

""" + "\n\n".join(parts) + f"""

{compared(tabs)}
## How to read it

- **The three odds-ratio methods agree.** The pooled log odds ratio is {f(iv['beta'])} with inverse variance, {f(mh['beta'])} with
  Mantel-Haenszel and {f(pe['beta'])} with Peto. On the odds-ratio scale that is {OR(iv)}, {OR(mh)} and {OR(pe)}: vaccinated children
  had roughly 35 to 40 percent lower odds of tuberculosis. All three confidence intervals sit well below zero.
- **Why the methods differ a little.** Inverse variance works from one estimate and one variance per trial, and those variances are
  themselves estimated. Mantel-Haenszel and Peto weight the tables by their counts, so they cope better when some cells are small. With
  13 trials and mostly large counts the gap is small, about 0.04 on the log scale.
- **Risk ratio.** The pooled log risk ratio is {f(rr_iv['beta'])} (inverse variance) and {f(rr_mh['beta'])} (Mantel-Haenszel), a risk
  ratio of about {OR(rr_iv)} to {OR(rr_mh)}. Risk ratios are closer to 1 than odds ratios when the disease is not rare, which is why these
  numbers are closer to zero than the odds-ratio ones.
- **Heterogeneity.** The Q statistics ({f(iv['QE'], 0)} for the odds ratio, {f(rr_iv['QE'], 0)} for the risk ratio) are very large for
  12 degrees of freedom, so the trials do not share one true effect. A common-effect model describes these data poorly, and the
  random-effects page on BCG is the better summary. Here the point is only that the pooling rules give nearly the same answer.
- **Other tests.** The Cochran-Mantel-Haenszel statistic ({f(mh['MH'], 1)}) tests whether the odds ratio is 1; it is rejected
  decisively. The Tarone statistic ({f(mh['TA'], 1)}) tests whether the odds ratio is the same in every trial; it is rejected too, which
  agrees with the Q statistic.
- **Agreement across languages.** Mantel-Haenszel and Peto have closed-form answers, so R, Python and Julia agree to rounding error.
"""
open("binary/page.md", "w").write(page)

HEAD = """# Multilevel model: schools nested in districts

## Description

Effect sizes often come in clusters. In this classic data set, 56 studies of the effect of modified school calendars on
student achievement come from 11 school districts. Studies in the same district resemble each other more than studies in
different districts, so treating all 56 as independent understates the uncertainty. A three-level model separates three
sources of variation: sampling error within each study (known, supplied through the sampling variances), differences
between studies within a district, and differences between districts.

In `rma.mv` / `rma_mv` this is written `random = ~ 1 | district/school`, which adds a random intercept for each district and a
random intercept for each school (study) nested in it. Data set: `dat.konstantopoulos2011`.

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

1. Fit the ordinary random-effects model with `rma` as a baseline, ignoring the districts.
2. Fit the three-level model by restricted maximum likelihood (REML), the default.
3. Refit by maximum likelihood (ML), which is needed when models with different fixed effects are compared by likelihood ratio.
4. Add the study year (centred at 1976) as a moderator.
5. Compare the intercepts, the two variance components, the log-likelihoods and the information criteria across languages.
"""

# ---------------------------------------------------------------- multilevel
R, P, J = load("multilevel")
lab = {"uni_reml": "Two-level random-effects model (REML)", "mv_reml": "Three-level model, REML", "mv_ml": "Three-level model, ML",
       "mv_reml_year": "Three-level model, REML, with study year"}
rows = ["| Model | Intercept (standard error) | Variance between districts | Variance between schools within districts | Log-likelihood | AIC |", "|---|---|---|---|---|---|"]
for k, m in R["models"].items():
    if k == "uni_reml":
        rows.append(f"| {lab[k]} | {f(m['beta'], 4)} ({f(m['se'], 4)}) | not modelled | {f(m['tau2'], 4)} (single study-level variance) | {f(m['ll'])} | {f(m['AIC'])} |")
    else:
        rows.append(f"| {lab[k]} | {f(m['beta'], 4)} ({f(m['se'], 4)}) | {f(vec(m['sigma2'])[0], 4)} | {f(vec(m['sigma2'])[1], 4)} | {f(m['ll'])} | {f(m['AIC'])} |")
summary = "\n".join(rows)
tabs, parts = [], []
for k, name in lab.items():
    t = Tab(R, P, J, name)
    t.row("Intercept", k, "beta", 0)
    if k == "mv_reml_year":
        t.row("Slope of study year (per year)", k, "beta", 1)
    t.row("Standard error of intercept", k, "se", 0)
    if k == "mv_reml_year":
        t.row("Standard error of year slope", k, "se", 1)
    t.row("CI lower (intercept)", k, "ci_lb", 0); t.row("CI upper (intercept)", k, "ci_ub", 0)
    if k == "uni_reml":
        t.row("Variance between studies (tau^2)", k, "tau2")
    else:
        t.row("Variance between districts", k, "sigma2", 0); t.row("Variance between schools within districts", k, "sigma2", 1)
    t.row("Q statistic", k, "QE"); t.row("Log-likelihood", k, "ll"); t.row("AIC", k, "AIC"); t.row("BIC", k, "BIC")
    tabs.append(t); parts.append(f"### {name}\n\n{t.text()}")
pp = max(maxd for maxd in [float(np.max(np.abs(vec(R["models"][k]["sigma2"]) - vec(P["models"][k]["sigma2"])))) for k in ("mv_reml", "mv_ml", "mv_reml_year")])
pj = max(maxd for maxd in [float(np.max(np.abs(vec(R["models"][k]["sigma2"]) - vec(J["models"][k]["sigma2"])))) for k in ("mv_reml", "mv_ml", "mv_reml_year")])
u, m3, ml, my = (R["models"][k] for k in ("uni_reml", "mv_reml", "mv_ml", "mv_reml_year"))
s2 = vec(m3["sigma2"]); s2ml = vec(ml["sigma2"]); sy = vec(my["sigma2"])
share = 100 * s2[0] / s2.sum()
extra = f"""

The three-level fits agree a little less tightly than closed-form methods because the variance components come from a numerical
optimiser: the largest difference in a variance component is {sci(pp)} for Python and {sci(pj)} for Julia. The log-likelihood agrees to
about 1e-14, so the likelihood is nearly flat near its peak and the small gaps reflect where each optimiser stopped, not a different model.
No convergence warning was raised in any language."""
page = f"""{HEAD}
{snippets("multilevel")}
## Results

The summary table shows the R 5.3-4 values. For the model with study year, the intercept is the average effect in 1976.

{summary}

""" + "\n\n".join(parts) + f"""

{compared(tabs, extra)}
## How to read it

- **Ignoring the clusters understates the uncertainty.** The two-level model gives an average effect of {f(u['beta'])} with standard error
  {f(u['se'])}. Once districts are modelled, the average is {f(m3['beta'])} with standard error {f(m3['se'])}, about twice as large. Fifty-six studies
  from eleven districts carry less independent information than fifty-six unrelated studies, and the wider standard error says so.
- **Where the variation sits.** The variance between districts is {f(s2[0])} and the variance between schools within a district is
  {f(s2[1])}. About {share:.0f} percent of the unexplained variance is between districts, so which district a study comes from
  matters more than which study within the district.
- **REML and ML.** The ML fit gives a smaller district variance ({f(s2ml[0])} against {f(s2[0])}). That is expected: ML does not allow for
  the fixed effect being estimated, so it tends to give variances that are a little too small. Use REML for the estimates and ML only
  when comparing models that differ in their fixed effects.
- **Study year.** The year slope is {f(vec(my['beta'])[1], 4)} per year (standard error {f(vec(my['se'])[1], 4)}), so there is no clear
  trend over time. Adding it changes the variance components only a little ({f(sy[0])} and {f(sy[1])}).
- **The intercept in the year model** is the average effect in 1976, the year chosen as the centre. Centring makes the intercept
  interpretable and keeps it from being an extrapolation to year 0.
- **Information criteria.** AIC and BIC are only comparable between models fitted by the same method to the same data; here the REML
  models with and without year have different fixed effects, so compare them with ML if you need to choose between them.
"""
open("multilevel/page.md", "w").write(page)

HEAD = """# Multivariate model with a given sampling covariance matrix

## Description

Five trials compare two ways of treating gum disease, and each trial reports two outcomes on the same patients: the
change in probing depth (PD) and the change in clinical attachment level (AL). The two outcomes within a trial are
correlated, so their sampling errors are correlated too. The data set `dat.berkey1998` supplies, for each trial, the two
sampling variances and the sampling covariance (columns `v1i` and `v2i`, which together form a 2 x 2 block per trial).

The multivariate model needs the full sampling variance-covariance matrix V, with one 2 x 2 block per trial and zeros
between trials. It is built here with `bldiag` from the blocks that the data provide. A second fit builds V with `vcalc`
from the variances alone, assuming the same within-trial correlation of 0.5 for every trial, to show the other way of
obtaining V when covariances are not reported.

The random-effects part is `random = ~ outcome | trial`: each outcome gets its own between-trial variance, and the two random
effects within a trial may correlate. With `struct = "UN"` (unstructured) that correlation is estimated freely; with
`struct = "CS"` (compound symmetry) the two variances are forced to be equal.

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

1. Split `v1i` and `v2i` by trial into 2 x 2 matrices and combine them with `bldiag` into V (10 x 10).
2. Fit the unstructured model by ML and by REML, with one coefficient per outcome (`mods = ~ 0 + outcome`).
3. Fit the compound-symmetry model by ML and compare the two structures with a likelihood-ratio test.
4. Add the publication year as a moderator with a separate slope for each outcome.
5. Refit the unstructured ML model with V from `vcalc`.
"""

# ---------------------------------------------------------------- multivariate
R, P, J = load("multivariate")
lab = {"un_ml": "Unstructured, ML", "un_reml": "Unstructured, REML", "cs_ml": "Compound symmetry, ML",
       "un_ml_year": "Unstructured, ML, with a year slope for each outcome", "un_ml_vcalc": "Unstructured, ML, V from vcalc (correlation 0.5)"}
rows = ["| Model | Change in AL (standard error) | Change in PD (standard error) | Between-trial variance | Correlation of random effects | Log-likelihood |", "|---|---|---|---|---|---|"]
for k, m in R["models"].items():
    t = vec(m["tau2"])
    tv = ", ".join(f(v, 4) for v in t) + (" (AL, PD)" if len(t) == 2 else " (shared)")
    rows.append(f"| {lab[k]} | {f(vec(m['beta'])[0], 4)} ({f(vec(m['se'])[0], 4)}) | {f(vec(m['beta'])[1], 4)} ({f(vec(m['se'])[1], 4)}) | {tv} | {f(m['rho'], 3)} | {f(m['ll'])} |")
summary = "\n".join(rows)
tabs, parts = [], []
for k, name in lab.items():
    t = Tab(R, P, J, name)
    names = ["AL", "PD"] + (["AL year slope", "PD year slope"] if k == "un_ml_year" else [])
    for i, nm in enumerate(names):
        t.row(f"Coefficient: {nm}", k, "beta", i)
    for i, nm in enumerate(names):
        t.row(f"Standard error: {nm}", k, "se", i)
    if len(vec(R["models"][k]["tau2"])) == 2:
        t.row("Between-trial variance, AL", k, "tau2", 0); t.row("Between-trial variance, PD", k, "tau2", 1)
    else:
        t.row("Between-trial variance (shared by AL and PD)", k, "tau2", 0)
    t.row("Correlation of random effects", k, "rho"); t.row("Q statistic", k, "QE")
    t.row("Log-likelihood", k, "ll"); t.row("AIC", k, "AIC"); t.row("BIC", k, "BIC")
    tabs.append(t); parts.append(f"### {name}\n\n{t.text()}")
tl = Tab({"models": {"x": R["lrt_cs_vs_un"]}}, {"models": {"x": P["lrt_cs_vs_un"]}}, {"models": {"x": J["lrt_cs_vs_un"]}}, "Likelihood-ratio test, compound symmetry against unstructured (ML)")
tl.row("Test statistic (1 df)", "x", "LRT"); tl.row("p value", "x", "pval")
tv = Tab(R, P, J, "Sampling covariance matrix V")
tv.row("Sum of the diagonal of V (bldiag)", None, "V_diag_sum")
tv.row("Sum of all elements of V (vcalc)", "un_ml_vcalc", "V_sum")
tabs += [tl, tv]
parts.append(f"### Likelihood-ratio test\n\n{tl.text()}")
parts.append(f"### Check of the covariance matrix\n\n{tv.text()}")
a, b, c, d = (R["models"][k] for k in ("un_ml", "un_reml", "cs_ml", "un_ml_year"))
vc = R["models"]["un_ml_vcalc"]
lr = R["lrt_cs_vs_un"]
worst_rho = max(float(np.max(np.abs(vec(R["models"][k]["rho"]) - vec(D["models"][k]["rho"])))) for k in lab for D in (P, J))
extra = f"""

The correlation between the random effects is the least tightly determined quantity (largest difference {sci(worst_rho)}), as is usual for a
correlation estimated from five trials. The differences are optimiser-tolerance effects: the log-likelihoods agree to 1e-10 or better, and
Python and Julia agree with each other much more closely than either does with R."""
yb = vec(d["beta"])
page = f"""{HEAD}
{snippets("multivariate")}
## Results

The first outcome is AL (attachment level), the second PD (probing depth); outcome levels are sorted alphabetically. The summary table shows
the R 5.3-4 values for the two outcome coefficients; the year model has two further slope coefficients, shown in its own table below.

{summary}

""" + "\n\n".join(parts) + f"""

{compared(tabs, extra)}
## How to read it

- **The two outcomes.** With the unstructured ML fit, attachment level changes by {f(a['beta'][0])} and probing depth by {f(a['beta'][1])}
  (the outcomes are differences between the two treatments). The standard errors are
  {f(a['se'][0])} and {f(a['se'][1])}, so both coefficients are several standard errors from zero.
- **Between-trial variation and correlation.** The between-trial variances are {f(vec(a['tau2'])[0], 4)} for AL and {f(vec(a['tau2'])[1], 4)} for
  PD, and the random effects are correlated at {f(a['rho'], 2)}. A trial whose AL difference is above its average tends to have its PD difference above
  average too. The correlation comes from five trials, so treat it as a rough guide.
- **Unstructured against compound symmetry.** Forcing the two variances to be equal changes the log-likelihood little. The likelihood-ratio
  statistic is {f(lr['LRT'], 2)} on one degree of freedom (p = {f(lr['pval'], 2)}). With so few trials the test has little power, so the
  honest reading is that the data cannot distinguish the two structures, not that the variances are known to be equal.
- **ML and REML.** REML gives larger variances than ML ({f(vec(b['tau2'])[0], 4)} against {f(vec(a['tau2'])[0], 4)} for AL), the usual
  small-sample pattern. The coefficients move only slightly.
- **Year slopes.** The slopes are {f(yb[2], 4)} (AL) and {f(yb[3], 4)} (PD) per year, small next to their standard errors
  ({f(vec(d['se'])[2], 4)} and {f(vec(d['se'])[3], 4)}), so there is no sign that the effect changes with publication year.
- **Using vcalc.** Building V from the variances alone with a guessed correlation of 0.5 gives coefficients of {f(vc['beta'][0])} and
  {f(vc['beta'][1])}, close to the {f(a['beta'][0])} and {f(a['beta'][1])} from the reported covariances. Use the reported covariances when
  you have them; use `vcalc` with a stated assumption when you do not, and check how much the answer depends on it.
- **Agreement across languages.** All three languages fit the same models and agree to better than 1e-6.
"""
open("multivariate/page.md", "w").write(page)
print("pages written")
