# SPDX-License-Identifier: GPL-2.0-or-later
"""formula.rma / model.matrix.rma / update.rma / simulate.rma against the metafor 5.3-4 oracle
(oracle_tr/make_rma_model_object_utilities_formula_model_matrix_update_simulate_.R; simulated data)."""
import json
import os
import warnings

import numpy as np
import pytest

from metafor._selmodel import selmodel
from metafor.rma_mh_peto import rma_mh, rma_peto
from metafor.rma_mv import rma_mv
from metafor.rma_uni import rma_uni
from metafor.tr_rma_model_object_utilities_formula_model_matrix_update_simulate_ import (RmaCall, deparse_formula, fit_call, formula_rma, model_matrix_rma, simulate_rma,
                                                    update_formula, update_rma)
from metafor import r_rng

HERE = os.path.dirname(__file__)
G = json.load(open(os.path.join(HERE, "oracle_tr", "rma_model_object_utilities_formula_model_matrix_update_simulate_.json")))
TOL = 1e-8    # R's fits are iterative (REML/ML); the oracle and the port use the same convergence criteria


def _arr(v):
    return np.array([np.nan if e is None else e for e in v], dtype=float)


D = {k: (np.array(v) if k in ("g", "slab") else _arr(v)) for k, v in G["data"].items()}


def _close(a, b, tol=TOL):
    a, b = np.asarray(a, float), _arr(np.ravel(b)) if isinstance(b, list) else np.asarray(b, float)
    np.testing.assert_allclose(np.ravel(a), np.ravel(b), rtol=tol, atol=tol * 1e-2, equal_nan=True)


def _mat(m):
    return np.array([[np.nan if e is None else e for e in (r if isinstance(r, list) else [r])] for r in m["values"]],
                    dtype=float)


@pytest.fixture(scope="module")
def fits():
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        f = {}
        f["null"] = fit_call(rma_uni, "yi", "vi", data=D)
        f["mod"] = fit_call(rma_uni, "yi", "vi", mods="~ x1 + x2", data=D, slab="slab")
        f["fac"] = fit_call(rma_uni, "yi", "vi", mods="~ x1 * g", data=D)
        f["yi"] = fit_call(rma_uni, "yi ~ x1", "vi", data=D)
        f["matx"] = fit_call(rma_uni, "yi", "vi", mods=D["x1"][:, None], data=D)
        f["ls"] = fit_call(rma_uni, "yi", "vi", mods="~ x1", scale="~ x2", data=D)
        f["mv"] = fit_call(rma_mv, "yi", "vi", mods="~ x1 + x2", random="~ 1 | cl/id", data=D, slab=D["slab"])
        f["mvyi"] = fit_call(rma_mv, "yi ~ x1", "vi", random="~ 1 | cl", data=D)
        f["mh"] = fit_call(rma_mh, ai="ai", n1i="n1i", ci="ci", n2i="n2i", data=D)
        f["peto"] = fit_call(rma_peto, ai="ai", n1i="n1i", ci="ci", n2i="n2i", data=D)
        f["sel"] = fit_call(selmodel, f["null"], type="logistic")
    return f


# ---------------------------------------------------------------- formula
@pytest.mark.parametrize("key,model,typ", [
    ("null_mods", "null", "mods"), ("mod_mods", "mod", "mods"), ("fac_mods", "fac", "mods"), ("yi_mods", "yi", "mods"),
    ("yi_yi", "yi", "yi"), ("mod_yi", "mod", "yi"), ("matx_mods", "matx", "mods"), ("ls_mods", "ls", "mods"),
    ("ls_scale", "ls", "scale"), ("mv_mods", "mv", "mods"), ("mvyi_yi", "mvyi", "yi"), ("mh_mods", "mh", "mods"),
    ("sel_mods", "sel", "mods")])
def test_formula(fits, key, model, typ):
    got = formula_rma(fits[model], type=typ)
    exp = G["formula"][key]
    assert (got is None) == (exp is None)
    if exp is not None:   # the port keeps the formula string as given; compare R's deparse of it
        assert deparse_formula(got) == exp


def test_formula_errors(fits):
    with pytest.raises(ValueError, match=G["formula"]["err_scale_uni"].replace("(", r"\(").replace(")", r"\)")):
        formula_rma(fits["mod"], type="scale")
    with pytest.raises(ValueError) as e:
        formula_rma(fits["mod"], type="foo")
    assert str(e.value) == G["formula"]["err_type"]
    with pytest.raises(TypeError, match="Argument 'x' must be an object of class \"rma\"."):
        formula_rma(1)


# ---------------------------------------------------------------- model.matrix
@pytest.mark.parametrize("key,model,act,asdf", [
    ("mod_omit", "mod", "na.omit", False), ("mod_exclude", "mod", "na.exclude", False),
    ("mod_pass", "mod", "na.pass", False), ("mod_df", "mod", "na.omit", True), ("fac_omit", "fac", "na.omit", False),
    ("mv_omit", "mv", "na.omit", False), ("mv_exclude", "mv", "na.exclude", False), ("mh_omit", "mh", "na.omit", False),
    ("peto_omit", "peto", "na.omit", False), ("sel_omit", "sel", "na.omit", False)])
def test_model_matrix(fits, key, model, act, asdf):
    exp = G["model_matrix"][key]
    got = model_matrix_rma(fits[model], asdf=asdf, na_action=act)
    if asdf:
        assert exp["isdf"] is True
        assert got.names == exp["m"]["colnames"]
        got = np.column_stack([got[n] for n in got.names])
    _close(got, _mat(exp["m"]))


@pytest.mark.parametrize("key,act", [("ls_omit", "na.omit"), ("ls_exclude", "na.exclude")])
def test_model_matrix_ls(fits, key, act):
    got = model_matrix_rma(fits["ls"], na_action=act)
    _close(got["location"], _mat(G["model_matrix"][key]["location"]))
    _close(got["scale"], _mat(G["model_matrix"][key]["scale"]))


@pytest.mark.parametrize("key,model,act", [("mod_fail", "mod", "na.fail"), ("null_fail", "null", "na.fail"),
                                           ("ls_fail", "ls", "na.fail"), ("err_naact", "mod", "na.foo")])
def test_model_matrix_errors(fits, key, model, act):
    with pytest.raises(Exception) as e:
        model_matrix_rma(fits[model], na_action=act)
    assert str(e.value).strip("'\"") == G["model_matrix"][key]["error"]


# ---------------------------------------------------------------- update.formula
@pytest.mark.parametrize("old,new,exp", [
    ("~x", "~.-x", "~1"), ("~x-1", "~.-x", "~1 - 1"), ("~0+x", "~.", "~x - 1"), ("~x1+g:x1", "~.", "~x1 + x1:g"),
    ("~g:x1+x1", "~.", "~x1 + g:x1"), ("~x1*g", "~.+x2", "~x1 + g + x2 + x1:g"),
    ("yi~x1", "~.+I(x1^2)", "yi ~ x1 + I(x1^2)"),
    ("~x1", "~ . + I(x2 *  3) + log(x2+1) + poly(x1,2,raw=TRUE)", "~x1 + I(x2 * 3) + log(x2 + 1) + poly(x1, 2, raw = TRUE)"),
    ("~(a+b+c)^2", "~.", "~a + b + c + a:b + a:c + b:c"), ("~a/b", "~.", "~a + a:b"), ("~a", "~.+b-a", "~b"),
    ("y~a", "z~.", "z ~ a"), ("y~a", "log(.)~.", "log(y) ~ a"), ("~x1+x2", "~.:x3", "~x1:x3 + x2:x3"),
    ("~a+b", "~.-1+0", "~a + b - 1"), ("~a+b", "~ -1 + .", "~a + b - 1"), ("~a", "~ . + I(-a)", "~a + I(-a)"),
    ("~b+a+a:b", "~.", "~b + a + b:a"), ("~a:b + c", "~ .", "~c + a:b")])
def test_update_formula(old, new, exp):
    # expected values: R 4.6.0 deparse(update.formula(old, new))
    assert update_formula(old, new) == exp


# ---------------------------------------------------------------- update.rma
def _cmp_fit(got, exp):
    _close(np.ravel(got.beta), exp["beta"])
    _close(np.ravel(got.se), exp["se"])
    for a in ("tau2", "sigma2", "delta"):
        if exp.get(a) is not None:
            _close(np.ravel(getattr(got, a)), exp[a], tol=1e-6)   # iterative variance-component estimates
    if exp.get("coefnames") is not None:
        names = getattr(got, "X_names", None) or getattr(got, "xnames", None) or got.beta_names
        assert list(names) == ([exp["coefnames"]] if isinstance(exp["coefnames"], str) else exp["coefnames"])
    for a in ("formula_mods", "formula_yi"):
        g = getattr(got, a, None)
        assert (g is None) == (exp[a] is None)
        if g is not None:   # compare R's deparse
            assert deparse_formula(g) == exp[a]
    if exp.get("level") is not None and hasattr(got, "level"):
        _close(got.level, exp["level"])


UPD = [("uni_add", "mod", "~ . + g", {}), ("uni_drop", "mod", "~ . - x2", {}), ("uni_null_add", "null", "~ x1", {}),
       ("uni_null_dot", "null", "~ . + x1 + x2", {}), ("uni_inter", "mod", "~ . + x1:x2", {}),
       ("uni_noint", "mod", "~ . - 1", {}), ("uni_fac_drop", "fac", "~ . - x1:g", {}),
       ("uni_method", "mod", None, {"method": "DL"}), ("uni_extra", "mod", None, {"test": "knha", "level": 90}),
       ("uni_both", "null", "~ x1", {"method": "ML"}), ("yi_add", "yi", "~ . + x2", {}),
       ("yi_replace", "yi", ". ~ x2", {}), ("ls_add", "ls", "~ . + g", {}), ("ls_method", "ls", None, {"method": "ML"}),
       ("mv_add", "mv", "~ . - x2", {}), ("mv_method", "mv", None, {"method": "ML"}),
       ("mvyi_add", "mvyi", "~ . + x2", {}), ("mh_measure", "mh", None, {"measure": "RR"}),
       ("mh_formula", "mh", "~ x1", {}), ("peto_level", "peto", None, {"level": 90}),
       ("sel_type", "sel", None, {"type": "power"})]


@pytest.mark.parametrize("key,model,f,kw", UPD)
def test_update(fits, key, model, f, kw):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        got = update_rma(fits[model], f, **kw)
    exp = G["update"][key]
    _cmp_fit(got, exp)


def test_update_errors(fits):
    with pytest.raises(ValueError) as e:
        update_rma(fits["matx"], "~ . + x2")
    assert str(e.value) == G["update"]["err_matx"]
    with pytest.raises(ValueError, match="Need an object with call component."):
        update_rma(rma_uni("yi", "vi", data=D))


@pytest.mark.parametrize("key,model,f,kw", [("call_uni", "mod", "~ . + g", {"method": "DL"}),
                                            ("call_null", "null", "~ x1", {}),
                                            ("call_yi", "yi", "~ . + x2", {}),
                                            ("call_mh", "mh", "~ x1", {"correct": False})])
def test_update_call(fits, key, model, f, kw):
    c = update_rma(fits[model], f, evaluate=False, **kw)
    exp = G["update"][key]
    assert isinstance(c, RmaCall)
    assert list(c.args) == exp["argnames"] or sorted(c.args) == sorted(exp["argnames"])
    for a in ("mods", "yi"):
        if a in exp["args"] and "~" in exp["args"][a]:
            assert c.args[a] == exp["args"][a]
    if "method" in exp["args"]:
        assert c.args["method"] == "DL"


# ---------------------------------------------------------------- simulate.rma
SIM = [("uni_1", "mod", "na.omit", dict(nsim=1, seed=1234)), ("uni_3", "mod", "na.omit", dict(nsim=3, seed=42)),
       ("uni_exclude", "mod", "na.exclude", dict(nsim=2, seed=42)),
       ("uni_round", "mod", "na.omit", dict(nsim=2.4, seed=42)),
       ("uni_withvb", "mod", "na.omit", dict(nsim=2, seed=7, withvb=True)),
       ("uni_olim", "mod", "na.omit", dict(nsim=4, seed=99, olim=[0.5, -0.2])),
       ("null_2", "null", "na.omit", dict(nsim=2, seed=5)), ("ls_2", "ls", "na.omit", dict(nsim=2, seed=11)),
       ("mv_2", "mv", "na.omit", dict(nsim=2, seed=3)), ("mv_withvb", "mv", "na.omit", dict(nsim=2, seed=3, withvb=True)),
       ("mv_exclude", "mv", "na.exclude", dict(nsim=1, seed=3))]


@pytest.mark.parametrize("key,model,act,kw", SIM)
def test_simulate(fits, key, model, act, kw):
    exp = G["simulate"][key]
    got = simulate_rma(fits[model], na_action=act, **kw)
    assert got.names == ([exp["colnames"]] if isinstance(exp["colnames"], str) else exp["colnames"])
    assert got.row_names == exp["rownames"]
    M = np.column_stack([got[n] for n in got.names])
    _close(M, _mat(exp), tol=1e-7)   # fitted beta / tau2 enter the draws (iterative fits)
    assert got.attrs["seed"] == kw["seed"]


@pytest.mark.parametrize("key,model,kw", [("err_mh", "mh", {}), ("err_peto", "peto", {}), ("err_sel", "sel", {}),
                                          ("err_nsim", "mod", {"nsim": 0}), ("err_olim", "mod", {"olim": 1}),
                                          ("err_naact", "mod", {"na_action": "na.foo"})])
def test_simulate_errors(fits, key, model, kw):
    with pytest.raises(ValueError) as e:
        simulate_rma(fits[model], seed=1, **kw)
    assert str(e.value) == G["simulate"][key]["error"]


def test_simulate_state(fits):
    r_rng.set_seed(2024)
    a1 = r_rng.unif_rand()
    simulate_rma(fits["mod"], seed=9)
    a2 = r_rng.unif_rand()
    r_rng.set_seed(2024)
    assert [a1, a2] == [r_rng.unif_rand(), r_rng.unif_rand()]
    assert G["simulate"]["restore"]["same"] is True
    r_rng.set_seed(77)
    g1 = simulate_rma(fits["mod"], nsim=2)
    g2 = simulate_rma(fits["mod"], nsim=2, seed=77)
    np.testing.assert_array_equal(g1["sim_1"], g2["sim_1"])
    assert G["simulate"]["global_eq_seed"] is True


def test_simulate_inputs(fits):
    inp = G["simulate"]["inputs"]
    m = fits["mod"]
    _close(m.X @ np.ravel(m.beta), inp["uni_pred"])
    _close(m.M, _mat(inp["uni_M"]), tol=1e-6)
    _close(fits["mv"].M, _mat(inp["mv_M"]), tol=1e-6)
