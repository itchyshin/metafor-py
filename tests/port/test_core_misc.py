# SPDX-License-Identifier: GPL-2.0-or-later
"""Small items checked against R metafor 5.3-4 (oracle_pygap3/core_misc.json, make_core_misc.R, dat.bcg):
vif(sim=, seed=) with R's arguments parallel / ncpus / cl (R was run serially, with a two-process "snow" cluster and
with "multicore": the three give the same numbers, because simulation l starts from seed + l), vif(sim=) for the
location and the scale part of location-scale models, and the printed text of influence() results with infonly=True.
Values at rtol 1e-10; printed text must equal R's.
Run: python tests/port/test_core_misc.py   (also collected by pytest)."""
import io
import json
import os
import sys
import warnings
import contextlib

import numpy as np

import metafor as mf

HERE = os.path.dirname(os.path.abspath(__file__))
O = json.load(open(os.path.join(HERE, "oracle_pygap3", "core_misc.json")))
D = {k: np.array(v, dtype=float) for k, v in O["data"].items()}
YI, VI = D["yi"], D["vi"]


def _fit(**kw):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return mf.rma_uni(YI, VI, data=D, **kw)


def test_vif_sim_parallel_arguments():
    V = O["vif"]
    assert V["serial"] == V["snow"] == V["multicore"]   # R itself: the back end does not change the numbers
    res = _fit(mods="~ ablat + year")
    for kw in (dict(), dict(parallel="snow", ncpus=2), dict(parallel="multicore", ncpus=2), dict(ncpus=3),
               dict(parallel="snow", ncpus=2, cl=object())):
        v = mf.vif(res, sim=20, seed=1234, progbar=False, **kw)
        np.testing.assert_allclose(v.vifs, V["serial"]["vif"], rtol=1e-10)
        np.testing.assert_allclose(v.prop, V["serial"]["prop"], rtol=1e-12)
        np.testing.assert_allclose(np.asarray(v.sim, dtype=float), np.array(V["serial"]["sim"], dtype=float), rtol=1e-10)


def test_vif_parallel_argument_errors():
    V = O["vif"]
    res = _fit(mods="~ ablat + year")
    for kw, key in ((dict(parallel="fork"), "err_parallel"), (dict(parallel="multicore", ncpus=0), "err_ncpus")):
        try:
            mf.vif(res, sim=20, seed=1, progbar=False, **kw)
        except ValueError as err:
            assert str(err) == V[key], (str(err), V[key])
        else:
            raise AssertionError(key)


def _cmp_vif(v, e, rt, tag):
    np.testing.assert_allclose(v.vifs, np.atleast_1d(e["vif"]), rtol=rt, err_msg=tag)
    if e.get("sim") is None:
        assert getattr(v, "sim", None) is None, tag
        return
    np.testing.assert_allclose(np.asarray(v.sim, dtype=float), np.array(e["sim"], dtype=float).reshape(np.shape(v.sim)),
                               rtol=rt, err_msg=tag)
    np.testing.assert_allclose(v.prop, np.atleast_1d(e["prop"]), rtol=1e-12, err_msg=tag)


def test_vif_sim_location_scale_models():
    """vif(sim=) for both parts of a location-scale model.  The permutations follow R's generator; every simulated
    data set is a location-scale fit (nlminb), and the scale-part values come from its numerical Hessian: rtol 1e-5 for
    the scale part (largest gap measured 2.7e-7), 1e-6 for the location part (3.5e-8).  Simulated data with k = 80."""
    L = O["vif_ls"]
    S = {k_: np.array(v_, dtype=float) for k_, v_ in O["sim"].items()}
    X = np.column_stack([S["x1"], S["x2"]])
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        ls1 = mf.rma_uni(S["yi"], S["vi"], mods="~ x1 + x2", scale="~ x1 + x2", data=S)
        ls2 = mf.rma_uni(S["yi"], S["vi"], mods=X, scale=X)
        got = {"data": mf.vif(ls1, sim=12, seed=77, progbar=False),
               "data_re": mf.vif(ls1, sim=8, seed=5, progbar=False, reestimate=True),
               "mat": mf.vif(ls2, sim=12, seed=77, progbar=False)}
        v_att = mf.vif(ls1, att=2, sim=10, seed=9, progbar=False)
    for key, v in got.items():
        _cmp_vif(v.beta, L[key]["beta"], 1e-6, key + " beta")
        if key != "data_re":
            _cmp_vif(v.alpha, L[key]["alpha"], 1e-5, key + " alpha")
        assert v.beta.sim_type == L[key]["type_beta"] and v.alpha.sim_type == L[key]["type_alpha"], key
    _cmp_vif(v_att.alpha, L["att"]["alpha"], 1e-5, "att alpha")
    # reestimate=TRUE, scale part.  The VIFs of the fit agree with R.  For the simulated ones R 5.3-4 calls
    # .compvif() without coef="alpha", so that the refits use the location coefficients (POSSIBLE-R-ISSUES);
    # here the scale coefficients are used.  Calling the helper the way R does reproduces R's numbers:
    e = L["data_re"]["alpha"]
    np.testing.assert_allclose(got["data_re"].alpha.vifs, e["vif"], rtol=1e-5)
    bt = sys.modules["metafor.bias_tests"]
    orig = bt._compvif

    def as_r_does(j, btt, vcov, xintercept, intercept, spec=None, colnames=None, obj=None, coef="beta"):
        if obj is not None and obj is not ls1 and coef == "alpha":
            coef, colnames = "beta", list(obj.beta_names)
        return orig(j, btt, vcov, xintercept, intercept, spec=spec, colnames=colnames, obj=obj, coef=coef)

    bt._compvif = as_r_does
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            v_r = mf.vif(ls1, sim=8, seed=5, progbar=False, reestimate=True)
    finally:
        bt._compvif = orig
    np.testing.assert_allclose(np.asarray(v_r.alpha.sim, dtype=float), np.array(e["sim"], dtype=float), rtol=1e-6)
    np.testing.assert_allclose(v_r.alpha.prop, e["prop"], rtol=1e-12)
    assert not np.allclose(np.asarray(got["data_re"].alpha.sim, dtype=float), np.array(e["sim"], dtype=float), rtol=1e-3)
    txt = [ln.rstrip() for ln in str(got["data"]).strip("\n").split("\n")]
    assert [ln for ln in txt if ln] == [ln.rstrip() for ln in L["data"]["print"] if ln.strip()], txt


def _text(x, **kw):
    buf = io.StringIO()
    with contextlib.redirect_stderr(buf), contextlib.redirect_stdout(buf):
        t = x.format(**kw)
    return [ln.rstrip() for ln in t.rstrip("\n").split("\n")]


def _same(got, exp):
    exp = [ln.rstrip() for ln in exp]
    strip = lambda L: [ln for ln in L if ln != ""]  # noqa: E731
    return strip(got) == strip(exp)


def test_print_influence_infonly():
    I = O["infl"]
    inf0 = mf.influence(_fit())
    inf1 = mf.influence(_fit(mods="~ ablat"))
    y2 = YI.copy()
    y2[3] += 4
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        inf2 = mf.influence(mf.rma_uni(y2, VI))
    assert list(np.asarray(inf2.is_infl, dtype=bool)) == I["is_infl"]["shifted"]
    assert not np.asarray(inf0.is_infl, dtype=bool).any() and not np.asarray(inf1.is_infl, dtype=bool).any()
    assert _same(_text(inf0), I["int_all"])
    assert _same(_text(inf2, infonly=True), I["shifted_infonly"]), _text(inf2, infonly=True)
    assert _same(_text(inf0, infonly=True), I["int_infonly"]), _text(inf0, infonly=True)
    assert _same(_text(inf1, infonly=True), I["mods_infonly"]), _text(inf1, infonly=True)
    assert _same(_text(inf1, infonly=True, digits=2), I["mods_infonly_d2"])


if __name__ == "__main__":
    fails = 0
    for name, fn in list(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print("PASS", name)
            except Exception as err:  # noqa: BLE001
                fails += 1
                print("FAIL", name, repr(err)[:1500])
    sys.exit(1 if fails else 0)
