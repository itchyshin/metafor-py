"""A short example of its own for functions whose help-page example never calls them (docs-port/gen.py, own_example()).

R documents many functions on one shared help page, and that page's example often uses only a few of them.  A reader of
a function page then sees an example that never calls the function of the page.  OWN gives such a function a short
example that does call it; it is shown first under "Examples" on the function page.  For the names in OWN_ONLY (the
transformation functions, which all share one help page) it is shown instead of the shared example, with a link to it.

The examples are written for this site (they are not translations of R's help pages) and use the data sets bundled with
the package.  Every one of them is run by docs-port/tools/run_page_examples.py.
"""
from __future__ import annotations

_BCG = '''from metafor import load_dataset, escalc{imports}

# BCG vaccine trials: log risk ratios and their sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=load_dataset("dat.bcg"))
'''


def _bcg(imports: str, body: str, numpy: bool = False) -> str:
    return ("import numpy as np\n" if numpy else "") + _BCG.format(imports=(", " + imports) if imports else "") + body


OWN: dict[str, str] = {
    # ---- methods for list.rma objects (results that print as a table with one row per study) -------------------------
    "set_list_rma": _bcg("rma, rstudent, set_list_rma", '''res = rma("yi", "vi", data=dat)
out = rstudent(res)

# add the publication year as a further column of the result
out = set_list_rma(out, "year", dat["year"])
print(out)
'''),
    "head_list_rma": _bcg("rma, rstudent, head_list_rma", '''res = rma("yi", "vi", data=dat)
out = rstudent(res)

# the first three rows
print(head_list_rma(out, 3))
'''),
    "tail_list_rma": _bcg("rma, rstudent, tail_list_rma", '''res = rma("yi", "vi", data=dat)
out = rstudent(res)

# the last three rows
print(tail_list_rma(out, 3))
'''),
    "as_data_frame_list_rma": _bcg("rma, rstudent, as_data_frame_list_rma", '''res = rma("yi", "vi", data=dat)
out = rstudent(res)

# the same numbers as a plain table (one column per element, study labels as row names)
tab = as_data_frame_list_rma(out)
print(tab.format())
'''),
    "as_matrix_list_rma": _bcg("rma, rstudent, as_matrix_list_rma", '''res = rma("yi", "vi", data=dat)
out = rstudent(res)

# the same numbers as a matrix: one row per study, columns resid, se and z
mat = as_matrix_list_rma(out)
print(mat.shape)
print(mat[:3])
'''),
    # ---- tables of test and interval results -----------------------------------------------------------------------
    "as_data_frame_anova": _bcg("rma, anova, as_data_frame_anova", '''res = rma("yi", "vi", mods="~ ablat + alloc", data=dat)

# omnibus test of the moderators, then the same test as a one-row table
tst = anova(res)
print(tst)
print(as_data_frame_anova(tst).format())
'''),
    "as_data_frame_list_anova": _bcg("rma, anova, as_data_frame_list_anova", '''res = rma("yi", "vi", mods="~ ablat + alloc", data=dat)

# two tests at once: the latitude coefficient, and the two allocation coefficients together
tst = anova(res, btt=[[2], [3, 4]])
print(as_data_frame_list_anova(tst).format())
'''),
    "as_data_frame_confint": _bcg("rma, confint, as_data_frame_confint", '''res = rma("yi", "vi", data=dat)

# confidence intervals for tau^2, tau, I^2 and H^2, then the same numbers as a matrix
ci = confint(res)
print(ci)
print(as_data_frame_confint(ci))   # rows: tau^2, tau, I^2(%), H^2; columns: estimate, ci.lb, ci.ub
'''),
    "as_data_frame_list_confint": '''from metafor import load_dataset, rma_mv, confint, as_data_frame_list_confint

# schools nested in districts: a model with two variance components
dat = load_dataset("dat.konstantopoulos2011")
res = rma_mv("yi", "vi", random="~ 1 | district/school", data=dat)

# one confidence interval table per variance component, then all of them stacked into one matrix
ci = confint(res)
print(ci)
print(as_data_frame_list_confint(ci))   # rows: sigma^2.1, sigma.1, sigma^2.2, sigma.2
''',
    # ---- methods for escalc objects ----------------------------------------------------------------------------------
    "dollar_assign_escalc": _bcg("dollar_assign_escalc", '''
# add the standard errors as a new column (the object is changed in place and also returned)
dollar_assign_escalc(dat, "sei", np.sqrt(np.asarray(dat["vi"], dtype=float)))
print(dat)

# None removes a column again
dollar_assign_escalc(dat, "sei", None)
print(list(dat.keys()))
''', numpy=True),
    "cbind_escalc": _bcg("cbind_escalc", '''
# put a new column next to the existing ones; yi and vi keep their effect size information
dat2 = cbind_escalc(dat, id=np.arange(1, 14))
print(dat2)
''', numpy=True),
    "rbind_escalc": '''import numpy as np
from metafor import load_dataset, escalc, rbind_escalc

# compute the log risk ratios separately for the first six and the last seven BCG trials
bcg = load_dataset("dat.bcg")
first = np.arange(13) < 6
dat1 = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=bcg, subset=first)
dat2 = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=bcg, subset=~first)

# stack the two objects: the result is again an escalc object with all 13 rows
dat = rbind_escalc(dat1, dat2)
print(dat)
''',
    # ---- residuals and case diagnostics --------------------------------------------------------------------------------
    "rstandard": '''from metafor import load_dataset, escalc, rma, rma_mh, rma_peto, rma_mv, rstandard

# BCG vaccine trials: log risk ratios and their sampling variances
bcg = load_dataset("dat.bcg")
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=bcg)

# random-effects model: internally standardized residuals (resid, their standard errors se, and z = resid / se)
res = rma("yi", "vi", data=dat)
print(rstandard(res))

# deviations from the predicted true effects of the studies instead of from the fitted values
print(rstandard(res, type="conditional"))

# Mantel-Haenszel and Peto fits
res_mh = rma_mh(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=bcg)
print(rstandard(res_mh))
res_peto = rma_peto(ai="tpos", bi="tneg", ci="cpos", di="cneg", data=bcg)
print(rstandard(res_peto))

# multilevel model fitted with rma_mv()
res_mv = rma_mv("yi", "vi", random="~ 1 | trial", data=dat)
print(rstandard(res_mv))
''',
    "residuals": _bcg("rma, residuals", '''res = rma("yi", "vi", mods="~ ablat", data=dat)

# raw residuals: observed minus fitted values
print(residuals(res))

# Pearson residuals: each raw residual divided by the square root of its marginal variance (vi + tau^2)
print(residuals(res, type="pearson"))
'''),
    "nobs": _bcg("rma, nobs", '''res = rma("yi", "vi", mods="~ ablat", data=dat)

# number of studies that the model was fitted to
print(nobs(res))
'''),
    "df_residual": _bcg("rma, df_residual", '''res = rma("yi", "vi", mods="~ ablat", data=dat)

# residual degrees of freedom: 13 studies minus 2 coefficients (intercept and slope)
print(df_residual(res))
'''),
    "dfbetas_mv": _bcg("rma_mv, dfbetas_mv", '''
# multilevel model with a random effect for each trial
res = rma_mv("yi", "vi", random="~ 1 | trial", data=dat)

# change in the pooled estimate, in standard errors, when one study is left out (the model is refitted each time)
out = dfbetas_mv(res)
for study, value in zip(out["rownames"], out["intrcpt"]):
    print(study, round(float(value), 4))
'''),
    # ---- delta method ----------------------------------------------------------------------------------------------------
    "deltamethod": _bcg("rma, deltamethod", '''
# pooled log risk ratio; the delta method gives a standard error and interval for the risk ratio exp(b)
res = rma("yi", "vi", data=dat)
print(deltamethod(res, fun=lambda b: np.exp(b)))

# meta-regression with latitude and allocation method: difference between the two allocation coefficients
res = rma("yi", "vi", mods="~ ablat + alloc", data=dat)
print(deltamethod(res, fun=lambda b1, b2, b3, b4: b3 - b4))
''', numpy=True),
    # ---- plots -----------------------------------------------------------------------------------------------------------
    "plot_profile": _bcg("rma, profile, plot_profile", '''res = rma("yi", "vi", data=dat)

# compute the profile of the restricted log-likelihood over tau^2 without drawing it
prof = profile(res, draw=False)

# draw it later from the stored values; the peak is at the REML estimate of tau^2
out = plot_profile(prof)
out["fig"].savefig("profile.png")
'''),
    "plot_rma_mv": _bcg("rma_mv, plot_rma_mv", '''res = rma_mv("yi", "vi", random="~ 1 | trial", data=dat)

# there is no plot method for models fitted with rma_mv(): the call stops with the same message as in R
try:
    plot_rma_mv(res)
except ValueError as err:
    print(err)
'''),
    "plot_rma_glmm": '''from metafor import load_dataset, rma_glmm, plot_rma_glmm

res = rma_glmm(measure="OR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=load_dataset("dat.bcg"))

# there is no plot method for models fitted with rma_glmm(): the call stops with the same message as in R
try:
    plot_rma_glmm(res)
except ValueError as err:
    print(err)
''',
    "points_regplot": _bcg("rma, regplot, points_regplot", '''res = rma("yi", "vi", mods="~ ablat", data=dat)

# bubble plot of the log risk ratios against absolute latitude
out = regplot(res, mod="ablat", xlab="Absolute Latitude")

# draw the points once more, on top of everything that was added to the plot in between
points_regplot(out, trace=out["trace"])
'''),
    "forest": '''import numpy as np
from metafor import load_dataset, escalc, rma, forest

# BCG vaccine trials: log risk ratios and their sampling variances
bcg = load_dataset("dat.bcg")
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=bcg)

# random-effects model, with author and year as study labels
labels = ["%s, %d" % (a, y) for a, y in zip(bcg["author"], bcg["year"])]
res = rma("yi", "vi", data=dat, slab=labels)

# forest plot on the risk ratio scale, with a header line above the columns
out = forest(res, atransf=np.exp, header=True)
out["fig"].savefig("forest.png")
''',
    "addpoly": _bcg("rma, forest, addpoly", '''
# random-effects model
res = rma("yi", "vi", data=dat)

# forest plot with room below the studies for a second summary row
forest(res, ylim=(-2.5, 16), header=True)

# add the pooled estimate of an equal-effects model as a further diamond
res_ee = rma("yi", "vi", data=dat, method="EE")
out = addpoly(res_ee, row=-2, mlab="Equal-Effects Model")
out["fig"].savefig("forest-two-models.png")
'''),
}

# ---- the transformation functions: one shared help page in R, one short example each here ------------------------------
_R = "r = np.array([0.2, 0.5, 0.8])            # correlations"
_Z = "z = np.array([0.2, 0.55, 1.1])           # values on Fisher's z scale"
_P = "p = np.array([0.1, 0.4, 0.75])           # proportions"
_D = "d = np.array([0.2, 0.5, 0.8])            # standardized mean differences"
_L = "lnor = np.array([0.3, 0.7, 1.2])         # log odds ratios"
_A = "alpha = np.array([0.6, 0.8, 0.9])        # values of Cronbach's alpha"
_LO = "x = np.array([-2.0, 0.0, 1.5])           # log odds"
_PB = "x = np.array([-1.0, 0.0, 1.96])          # probit values"
_AS = "x = np.array([0.3, 0.6, 1.0])            # arcsine square root values"
_LG = "x = np.array([-0.5, 0.2, 0.7])           # log risk ratios, for example"
_BT = "x = np.array([0.9, 1.6, 2.3])            # Bonett-transformed alpha values"
_HW = "x = np.array([0.26, 0.42, 0.54])         # Hakstian-Whalen transformed alpha values"
_RPB = "rpb = np.array([0.1, 0.3, 0.45])         # point-biserial correlations"
_N1 = "n1 = np.array([10, 20, 30])              # sizes of the first group"
_N2 = "n2 = np.array([40, 20, 30])              # sizes of the second group"

# name: (what the example shows, lines that set up the input, calls that are printed)
_TRANSF = {
    "transf_rtoz": ("Fisher's r-to-z transformation: correlations to the z scale", [_R], ["transf_rtoz(r)"]),
    "transf_ztor": ("back from Fisher's z scale to correlations", [_Z], ["transf_ztor(z)"]),
    "transf_ztor_int": ("average correlation when the true z values vary between studies (tau^2 is their variance)",
                        [_Z], ['transf_ztor_int(z, targs={"tau2": 0.1})']),
    "transf_ztor_mode": ("most likely correlation (the mode) when the true z values vary between studies",
                         [_Z], ['transf_ztor_mode(z, targs={"tau2": 0.1})']),
    "transf_r2toz": ("variance-stabilizing transformation of R-squared values",
                     ["r2 = np.array([0.1, 0.25, 0.6])          # R-squared values"], ["transf_r2toz(r2)"]),
    "transf_ztor2": ("back from the transformed scale to R-squared values",
                     ["z = np.array([0.2, 0.55, 1.1])           # transformed R-squared values"], ["transf_ztor2(z)"]),
    "transf_logit": ("proportions to log odds", [_P], ["transf_logit(p)"]),
    "transf_ilogit": ("log odds back to proportions", [_LO], ["transf_ilogit(x)"]),
    "transf_ilogit_int": ("average proportion when the true log odds vary between studies (tau^2 is their variance)",
                          [_LO], ['transf_ilogit_int(x, targs={"tau2": 0.2})']),
    "transf_ilogit_mode": ("most likely proportion (the mode) when the true log odds vary between studies",
                           [_LO], ['transf_ilogit_mode(x, targs={"tau2": 0.2})']),
    "transf_probit": ("proportions to the probit scale (standard normal quantiles)", [_P], ["transf_probit(p)"]),
    "transf_iprobit": ("probit values back to proportions", [_PB], ["transf_iprobit(x)"]),
    "transf_iprobit_int": ("average proportion when the true probit values vary between studies",
                           [_PB], ['transf_iprobit_int(x, targs={"tau2": 0.2})']),
    "transf_iprobit_mode": ("most likely proportion (the mode) when the true probit values vary between studies",
                            [_PB], ['transf_iprobit_mode(x, targs={"tau2": 0.2})']),
    "transf_arcsin": ("arcsine square root transformation of proportions", [_P], ["transf_arcsin(p)"]),
    "transf_iarcsin": ("arcsine square root values back to proportions", [_AS], ["transf_iarcsin(x)"]),
    "transf_iarcsin_int": ("average proportion when the true transformed values vary between studies",
                           [_AS], ['transf_iarcsin_int(x, targs={"tau2": 0.05})']),
    "transf_iarcsin_mode": ("most likely proportion (the mode) when the true transformed values vary between studies",
                            [_AS], ['transf_iarcsin_mode(x, targs={"tau2": 0.05})']),
    "transf_pft": ("Freeman-Tukey double arcsine transformation of proportions; it needs the sample sizes",
                   [_P, "n = np.array([20, 40, 80])               # sample sizes"], ["transf_pft(p, ni=n)"]),
    "transf_ipft": ("Freeman-Tukey values back to proportions, using the sample size of each study",
                    ["x = np.array([0.35, 0.69, 1.04])         # Freeman-Tukey transformed proportions",
                     "n = np.array([20, 40, 80])               # sample sizes"], ["transf_ipft(x, ni=n)"]),
    "transf_ipft_hm": ("a pooled Freeman-Tukey value back to a proportion, using the harmonic mean of the sample sizes",
                       ["x = 0.5                                  # pooled Freeman-Tukey transformed proportion"],
                       ['transf_ipft_hm(x, targs={"ni": [20, 40, 80]})']),
    "transf_irft": ("Freeman-Tukey transformation of incidence rates; it needs the person-time at risk",
                    ["rate = np.array([0.02, 0.05, 0.10])      # events per unit of person-time",
                     "t = np.array([100, 250, 400])            # person-time at risk"], ["transf_irft(rate, ti=t)"]),
    "transf_iirft": ("Freeman-Tukey values back to incidence rates",
                     ["x = np.array([0.16, 0.25, 0.33])         # Freeman-Tukey transformed rates",
                      "t = np.array([100, 250, 400])            # person-time at risk"], ["transf_iirft(x, ti=t)"]),
    "transf_isqrt": ("undo a square root transformation: the values are squared",
                     ["x = np.array([0.5, 2.0, 3.0])            # square roots"], ["transf_isqrt(x)"]),
    "transf_exp_int": ("average on the original scale when the true log values vary between studies (tau^2 is their variance)",
                       [_LG], ['transf_exp_int(x, targs={"tau2": 0.1})']),
    "transf_exp_mode": ("most likely value (the mode) on the original scale when the true log values vary between studies",
                        [_LG], ['transf_exp_mode(x, targs={"tau2": 0.1})']),
    "transf_abt": ("Bonett's transformation of coefficient alpha", [_A], ["transf_abt(alpha)"]),
    "transf_iabt": ("Bonett-transformed values back to coefficient alpha", [_BT], ["transf_iabt(x)"]),
    "transf_iabt_int": ("average alpha when the true transformed values vary between studies",
                        [_BT], ['transf_iabt_int(x, targs={"tau2": 0.1})']),
    "transf_iabt_mode": ("most likely alpha (the mode) when the true transformed values vary between studies",
                         [_BT], ['transf_iabt_mode(x, targs={"tau2": 0.1})']),
    "transf_ahw": ("Hakstian-Whalen transformation of coefficient alpha", [_A], ["transf_ahw(alpha)"]),
    "transf_iahw": ("Hakstian-Whalen values back to coefficient alpha", [_HW], ["transf_iahw(x)"]),
    "transf_iahw_int": ("average alpha when the true transformed values vary between studies",
                        [_HW], ['transf_iahw_int(x, targs={"tau2": 0.01})']),
    "transf_iahw_mode": ("most likely alpha (the mode) when the true transformed values vary between studies",
                         [_HW], ['transf_iahw_mode(x, targs={"tau2": 0.01})']),
    "transf_dtou1": ("Cohen's U1: the share of the two distributions that does not overlap", [_D], ["transf_dtou1(d)"]),
    "transf_dtou2": ("Cohen's U2: the share of one group that lies above the same share of the other group", [_D], ["transf_dtou2(d)"]),
    "transf_dtou3": ("Cohen's U3: the share of one group that lies below the mean of the other group", [_D], ["transf_dtou3(d)"]),
    "transf_dtoovl": ("overlapping coefficient: the area that the two distributions share", [_D], ["transf_dtoovl(d)"]),
    "transf_dtocles": ("common language effect size: the chance that a random person from one group scores higher than one from the other",
                       [_D], ["transf_dtocles(d)"]),
    "transf_dtocles_int": ("average common language effect size when the true standardized mean differences vary between studies",
                           [_D], ['transf_dtocles_int(d, targs={"tau2": 0.1})']),
    "transf_clestod": ("common language effect sizes back to standardized mean differences",
                       ["cles = np.array([0.56, 0.64, 0.71])      # common language effect sizes"], ["transf_clestod(cles)"]),
    "transf_dtocliffd": ("Cliff's delta: the chance of a higher score minus the chance of a lower score", [_D], ["transf_dtocliffd(d)"]),
    "transf_dtobesd": ("binomial effect size display: the success rate in the first group when the overall rate is one half",
                       [_D], ["transf_dtobesd(d)"]),
    "transf_dtomd": ("standardized mean differences to raw mean differences, given the standard deviation of the outcome",
                     [_D], ['transf_dtomd(d, targs={"sd": 15})']),
    "transf_dtorpb": ("standardized mean differences to point-biserial correlations; equal group sizes are assumed unless given",
                      [_D, _N1, _N2], ["transf_dtorpb(d)", "transf_dtorpb(d, n1i=n1, n2i=n2)"]),
    "transf_dtorbis": ("standardized mean differences to biserial correlations; equal group sizes are assumed unless given",
                       [_D, _N1, _N2], ["transf_dtorbis(d)", "transf_dtorbis(d, n1i=n1, n2i=n2)"]),
    "transf_rpbtod": ("point-biserial correlations to standardized mean differences; equal group sizes are assumed unless given",
                      [_RPB, _N1, _N2], ["transf_rpbtod(rpb)", "transf_rpbtod(rpb, n1i=n1, n2i=n2)"]),
    "transf_rpbtorbis": ("point-biserial to biserial correlations; pi is the share of the sample in the first group (one half unless given)",
                         [_RPB], ["transf_rpbtorbis(rpb)", "transf_rpbtorbis(rpb, pi=0.2)"]),
    "transf_rtorpb": ("Pearson correlations to point-biserial correlations, as if one variable had been split into two groups",
                      [_R], ["transf_rtorpb(r)", "transf_rtorpb(r, pi=0.2)"]),
    "transf_rtod": ("Pearson correlations to standardized mean differences, as if one variable had been split into two groups",
                    [_R, _N1, _N2], ["transf_rtod(r)", "transf_rtod(r, n1i=n1, n2i=n2)"]),
    "transf_dtolnor_logis": ("standardized mean differences to log odds ratios, assuming logistic distributions", [_D], ["transf_dtolnor_logis(d)"]),
    "transf_dtolnor_norm": ("standardized mean differences to log odds ratios, assuming normal distributions", [_D], ["transf_dtolnor_norm(d)"]),
    "transf_lnortod_logis": ("log odds ratios to standardized mean differences, assuming logistic distributions", [_L], ["transf_lnortod_logis(lnor)"]),
    "transf_lnortod_norm": ("log odds ratios to standardized mean differences, assuming normal distributions", [_L], ["transf_lnortod_norm(lnor)"]),
    "transf_lnortord": ("log odds ratios to risk differences, for a given risk in the control group (pc)", [_L], ["transf_lnortord(lnor, pc=0.2)"]),
    "transf_lnortorr": ("log odds ratios to risk ratios, for a given risk in the control group (pc)", [_L], ["transf_lnortorr(lnor, pc=0.2)"]),
    "transf_lnortortet_pearson": ("log odds ratios to tetrachoric correlations, with Pearson's approximation", [_L], ["transf_lnortortet_pearson(lnor)"]),
    "transf_lnortortet_digby": ("log odds ratios to tetrachoric correlations, with Digby's approximation", [_L], ["transf_lnortortet_digby(lnor)"]),
}


def _transf_example(name: str) -> str:
    what, setup, calls = _TRANSF[name]
    uses_np = any("np." in ln for ln in setup)
    return (("import numpy as np\n" if uses_np else "") + f"from metafor import {name}\n\n# {what}\n" + "\n".join(setup) + "\n"
            + "\n".join(f"print({c})" for c in calls) + "\n")


for _n in _TRANSF:
    OWN[_n] = _transf_example(_n)
OWN_ONLY = set(_TRANSF)
