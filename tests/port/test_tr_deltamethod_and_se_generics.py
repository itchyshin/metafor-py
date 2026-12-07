# SPDX-License-Identifier: GPL-2.0-or-later
"""R 5.3-4 cross-check of deltamethod / coef.deltamethod / vcov.deltamethod / print.deltamethod / se / se.default /
se.rma against oracle_tr/deltamethod_and_se_generics.json (make_deltamethod_and_se_generics.R; simulated data only).

The oracle is R's own deltamethod() with the 'calculus' package (1.1.0; regenerated in PYFIX14, before that the
oracle used exact symbolic derivatives because 'calculus' was absent); the port uses calculus's finite-difference
stencils and step sizes.  Tolerance 1e-8 relative (atol 1e-12) for everything; the location-
scale and selection-model fits are iterative in R (nlminb / optim), and their values are compared at the same 1e-8.
Printed text is compared exactly.  Run: `python tests/port/test_tr_deltamethod_and_se_generics.py` (or pytest)."""
import json
import math
import os
import warnings

import numpy as np

from metafor import rma_uni, rma_mv, rma_mh, rma_peto
from metafor.tr_deltamethod_and_se_generics import (DeltaMethod, coef_deltamethod, deltamethod, se, se_default,
                                                    se_rma, vcov_deltamethod)

HERE = os.path.dirname(os.path.abspath(__file__))
O = json.load(open(os.path.join(HERE, "oracle_tr", "deltamethod_and_se_generics.json")))
IN, OUT = O["inputs"], O["outputs"]
RT, AT = 1e-8, 1e-12
# Documented overrides (measured gap, tolerance = next decade above 3 x the gap):
#  * m_mv / ci_lb, 1.0e-8: the second bound is 0.0093, the difference of two numbers near 0.18 that come from an
#    iterative rma.mv fit (absolute gap 9.5e-11);
#  * se(ls, type="alpha"), 1.1e-8: standard errors from the numerical Hessian of the scale part (numDeriv, r = 8).
TOL_OVERRIDE = {("m_mv", "ci_lb"): 1e-7, ("se", "ls$alpha"): 1e-7, ("se", "ls_alpha"): 1e-7}

D = {k: np.array([r[k] for r in IN["dat"]], dtype=float) for k in ("yi", "vi", "mod1", "mod2", "study")}
D["study"] = D["study"].astype(int)
T = {k: np.array([r[k] for r in IN["tab"]], dtype=float) for k in ("ai", "bi", "ci", "di")}


def _fits():
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        from metafor import selmodel
        base = rma_uni(D["yi"], D["vi"], method="ML")
        return dict(
            uni_mods=rma_uni(D["yi"], D["vi"], mods="~ mod1 + mod2", data=D, method="REML"),
            uni_int=rma_uni(D["yi"], D["vi"], method="REML", digits=3),
            uni_fe=rma_uni(D["yi"], D["vi"], mods="~ mod1", data=D, method="FE", level=90),
            ls=rma_uni(D["yi"], D["vi"], mods="~ mod1", scale="~ mod2", data=D, method="REML"),
            mh=rma_mh(ai=T["ai"], bi=T["bi"], ci=T["ci"], di=T["di"]),
            peto=rma_peto(ai=T["ai"], bi=T["bi"], ci=T["ci"], di=T["di"]),
            mv=rma_mv("yi", "vi", mods="~ mod1", random="~ 1 | study", data=D, method="REML"),
            sel=selmodel(base, type="stepfun", steps=[0.05, 1]),
            sel2=selmodel(base, type="stepfun", steps=[0.025, 0.1, 1]),
        )


FITS = _fits()

FUNS = {
    "lin2": lambda b0, b1: b0 + 1.5 * b1,
    "ratio2": lambda a, b: [a / b, a * b],
    "poly2": lambda a, b: [a ** 2 * b, a + b ** 3],
    "vec3": lambda x: {"ea": math.exp(x[0]), "sq": math.exp(x[1]) + x[2] ** 2, "pr": x[0] * x[1] * x[2]},
    "exp1": lambda x: np.exp(x),
    "mods3": lambda b0, b1, b2: b1 / b2,
    "mods3v": lambda x: [x[0] + x[1], x[1] - x[2]],
    "beta2": lambda x: {"sum": x[0] + x[1], "ex": math.exp(x[0] + 0.5 * x[1])},
    "mv2": lambda int_, slope: [int_ + slope, int_ / slope],
}


def _vcov_in(v):
    val = np.atleast_1d(np.asarray(v["value"], dtype=float))
    if v.get("dim") is None:
        return val
    return val.reshape(v["dim"], order="F")


def _close(a, b, rt=RT):
    a = np.atleast_1d(np.asarray(a, dtype=float)).ravel()
    b = np.atleast_1d(np.asarray([np.nan if z is None else z for z in np.atleast_1d(b)], dtype=float)).ravel()
    return a.shape == b.shape and bool(np.all(np.isclose(a, b, rtol=rt, atol=AT, equal_nan=True)))


def _r_text(s):
    return s  # capture.output joined by "\n" == the rendered text without its final newline


def run_case(cs):
    kw = dict(fun=FUNS[cs["fun"]], order=cs["order"])
    if "model" in cs:
        x = FITS[cs["model"]]
    else:
        x = np.atleast_1d(np.asarray(cs["x"], dtype=float))
    if "vcov" in cs:
        kw["vcov"] = _vcov_in(cs["vcov"])
    if "level" in cs:
        kw["level"] = cs["level"]
    if "H0" in cs:
        kw["H0"] = cs["H0"]
    if "digits" in cs:
        d = cs["digits"]
        kw["digits"] = d if isinstance(d, dict) else int(np.atleast_1d(d)[0])
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        res = deltamethod(x, **kw)
    return res, [str(z.message) for z in w]


def check_case(cs):
    exp = OUT["deltamethod"][cs["id"]]
    res, warns = run_case(cs)
    fails = []
    t = res.tab
    for key, col in (("coef", "coef"), ("se", "se"), ("zval", "zval"), ("pval", "pval"), ("ci_lb", "ci_lb"),
                     ("ci_ub", "ci_ub")):
        if not _close(t[col], exp[key], TOL_OVERRIDE.get((cs["id"], key), RT)):
            fails.append("%s: %s vs %s" % (key, np.asarray(t[col]).tolist(), exp[key]))
    if not _close(vcov_deltamethod(res), exp["vcov"]):
        fails.append("vcov")
    cf = coef_deltamethod(res)
    if list(cf.keys()) != list(np.atleast_1d(exp["coef_names"])):
        fails.append("coef names %s" % list(cf.keys()))
    if list(t["rownames"]) != list(np.atleast_1d(exp["rownames"])):
        fails.append("rownames")
    vn = getattr(vcov_deltamethod(res), "names", None)
    if (vn is None) != (exp["vcov_dimnames"] is None) or (vn is not None and vn != list(np.atleast_1d(exp["vcov_dimnames"]))):
        fails.append("vcov dimnames")
    s = se(res)
    if not _close(np.asarray(s), exp["se_default"]):
        fails.append("se.default")
    if (exp["se_default_names"] is None) != (not isinstance(s, dict)):
        fails.append("se.default names")
    if not math.isclose(res.level, exp["level"], rel_tol=1e-12):
        fails.append("level %s vs %s" % (res.level, exp["level"]))
    for k, v in exp["digits"].items():
        if res.digits.get(k) != v:
            fails.append("digits %s" % k)
    if warns != list(np.atleast_1d(exp["warnings"])) and not (warns == [] and exp["warnings"] == []):
        fails.append("warnings %s" % warns)
    for key, txt in (("print", res.format()), ("print_nostars", res.format(signif_stars=False)),
                     ("print_digits2", res.format(digits=2))):
        if txt[:-1] != exp[key]:
            fails.append("%s:\n%s\n--- R ---\n%s" % (key, txt[:-1], exp[key]))
    return fails


def _err(f):
    try:
        f()
    except Exception as e:  # noqa: BLE001
        return str(e)
    return None


V2 = np.asarray(IN["V2"], dtype=float).reshape(2, 2, order="F")
V3 = np.asarray(IN["V3"], dtype=float).reshape(3, 3, order="F")


def nonvec(a, b):
    return [[a], [b, b]]


ERRORS = {
    "fun_not_function": lambda: deltamethod([0.8, 1.6], V2, fun="a"),
    "order_4": lambda: deltamethod([0.8, 1.6], V2, fun=FUNS["ratio2"], order=4),
    "vector_no_vcov": lambda: deltamethod([0.8, 1.6], fun=FUNS["ratio2"]),
    "vcov_list": lambda: deltamethod([0.8, 1.6], [V2], fun=FUNS["ratio2"]),
    "vcov_nonsquare": lambda: deltamethod([0.8, 1.6], np.arange(1, 7).reshape(2, 3, order="F") / 10, fun=FUNS["ratio2"]),
    "vcov_asymmetric": lambda: deltamethod([0.8, 1.6], np.array([[0.04, 0.02], [0.012, 0.09]]), fun=FUNS["ratio2"]),
    "coef_vcov_len": lambda: deltamethod([0.8, 1.6, 2], V2, fun=FUNS["ratio2"]),
    "nargs_mismatch": lambda: deltamethod([0.2, -0.1, 0.4], V3, fun=FUNS["ratio2"]),
    "not_atomic": lambda: deltamethod([0.8, 1.6], V2, fun=nonvec),
    "H0_length": lambda: deltamethod([0.8, 1.6], V2, fun=FUNS["ratio2"], H0=[0, 1, 2]),
    "level_range": lambda: deltamethod([0.8, 1.6], V2, fun=FUNS["ratio2"], level=150),
    "coef_wrong_class": lambda: coef_deltamethod({"a": 1}),
    "vcov_wrong_class": lambda: vcov_deltamethod({"a": 1}),
    "se_rma_wrong": lambda: se_rma({"a": 1}),
    "se_default_fail": lambda: se({"a": 1}),
}


def check_errors():
    fails = []
    for k, f in ERRORS.items():
        got = _err(f)
        if got != OUT["errors"][k]:
            fails.append("%s: %r vs %r" % (k, got, OUT["errors"][k]))
    return fails


def check_near_symmetric():
    v = np.asarray(OUT["near_symmetric"]["vcov_in"], dtype=float).reshape(2, 2, order="F")
    r = deltamethod([0.8, 1.6], v, fun=FUNS["ratio2"])
    return [] if _close(r.tab["se"], OUT["near_symmetric"]["se"]) else ["near_symmetric"]


def _cmp_named(got, exp, tag):
    fails = []
    if not _close(np.asarray(got), exp["value"], TOL_OVERRIDE.get(("se", tag), RT)):
        fails.append("%s values %s vs %s" % (tag, np.asarray(got).tolist(), exp["value"]))
    if exp["names"] is None:
        if isinstance(got, dict):
            fails.append("%s should be unnamed" % tag)
    elif not isinstance(got, dict) or list(got.keys()) != list(np.atleast_1d(exp["names"])):
        fails.append("%s names %s" % (tag, list(got.keys())))
    return fails


def check_se():
    fails = []
    for nm, exp in OUT["se"].items():
        if nm == "ls_beta":
            got = se(FITS["ls"], type="beta")
        elif nm == "ls_alpha":
            got = se(FITS["ls"], type="alpha")
        elif nm == "uni_type_alpha":
            got = se(FITS["uni_mods"], type="alpha")
        elif nm.endswith("_delta"):
            got = se(FITS[nm[:-6]], type="delta")
        else:
            got = se(FITS[nm])
        if "value" in exp:
            fails += _cmp_named(got, exp, nm)
        else:
            if not isinstance(got, dict) or list(got.keys()) != list(exp.keys()):
                fails.append("%s: structure %s" % (nm, type(got)))
                continue
            for part in exp:
                fails += _cmp_named(got[part], exp[part], "%s$%s" % (nm, part))
    return fails


def test_deltamethod_cases():
    fails = []
    for cs in IN["cases"]:
        fails += ["%s: %s" % (cs["id"], f) for f in check_case(cs)]
    assert not fails, "\n".join(fails)


def test_errors():
    f = check_errors()
    assert not f, "\n".join(f)


def test_near_symmetric():
    assert not check_near_symmetric()


def test_se():
    f = check_se()
    assert not f, "\n".join(f)


def _msg(fn, *a, **k):
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        try:
            fn(*a, **k)
        except Exception as e:
            return str(e), [str(x.message) for x in w]
    return None, [str(x.message) for x in w]


def test_character_x_and_print_class_message():
    """Lane py-deltamethod: a character 'x' is a vector (R .is.vector), not a model; print/render name 'x'."""
    V2 = np.array([[1.0, 0.2], [0.2, 1.0]])
    m, w = _msg(deltamethod, ["a", "b"], V2, fun=lambda x: np.exp(x))
    assert m == "Error when applying the function to the coefficient(s).", m
    assert not w, w
    m, w = _msg(deltamethod, ["a", "b"], V2, fun=lambda x: x)
    assert m == "Error when computing the gradient.", m
    assert not w, w
    from metafor.tr_deltamethod_and_se_generics import render_deltamethod, print_deltamethod
    fit = rma_uni([0.1, 0.3, 0.5, 0.2], [0.04, 0.05, 0.03, 0.06])
    for fn in (render_deltamethod, print_deltamethod):
        m, _ = _msg(fn, fit)
        assert m == 'Argument \'x\' must be an object of class "deltamethod".', m
    for fn in (coef_deltamethod, vcov_deltamethod):
        m, _ = _msg(fn, fit)
        assert m == 'Argument \'object\' must be an object of class "deltamethod".', m


if __name__ == "__main__":
    allf = []
    for cs in IN["cases"]:
        f = check_case(cs)
        print("%-16s %s" % (cs["id"], "ok" if not f else "FAIL"))
        allf += ["%s: %s" % (cs["id"], z) for z in f]
    for name, fn in (("errors", check_errors), ("near_symmetric", check_near_symmetric), ("se", check_se)):
        f = fn()
        print("%-16s %s" % (name, "ok" if not f else "FAIL"))
        allf += f
    print("\n".join(allf))
    print("FAILURES: %d" % len(allf))
