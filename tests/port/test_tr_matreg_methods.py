# Oracle tests for tr_matreg_methods (R metafor 5.3-4 golden: oracle_tr/matreg_methods.json; simulated data).
import json
import os
import warnings

import numpy as np
import pytest

from metafor.matreg_fit import matreg
from metafor.tr_matreg_methods import (confint_matreg, format_confint_matreg, format_matreg, format_predict_matreg,
                                       format_summary_matreg, predict_matreg, summary_matreg)

G = json.load(open(os.path.join(os.path.dirname(__file__), "oracle_tr", "matreg_methods.json"), encoding="utf-8"))
I = G["inputs"]
RTOL = 1e-8
NM3 = np.array([[0.5, -1, 1], [0, 0, 0], [1, 2, -0.5]])
NM2 = np.array([[5, -2], [6, -1.5]])


def L(v):
    return v if isinstance(v, list) else [v]


def arr(v):
    v = L(v)
    return np.array([np.nan if e is None else e for e in v], dtype=float)


def close(a, b):
    np.testing.assert_allclose(np.asarray(a, dtype=float), arr(b), rtol=RTOL, atol=1e-13, equal_nan=True)


def fit(case):
    f = G["cases"][case]["fit"]
    Rm = np.array(I[f.get("R", "S" if f["cov"] else "R")], dtype=float)
    kw = dict(cov=f["cov"])
    if f.get("means"):
        kw["means"] = I[f.get("means_in", "means")]
    if "n" in f:
        kw["n"] = f["n"]
    else:
        kw["V"] = np.array(I[f["V"]], dtype=float)
    for k in ("level", "digits"):
        if k in f:
            kw[k] = f[k]
    x = f["x"] if isinstance(f["x"], list) else [f["x"]]
    return matreg(f["y"], x, R=(Rm, I["names"][:Rm.shape[0]]), **kw)


CASES = list(G["cases"])


@pytest.mark.parametrize("case", CASES)
def test_print_summary_confint(case):
    o, x = G["cases"][case]["out"], fit(case)
    assert format_matreg(x)[:-1] == o["print"]
    assert format_matreg(x, digits=2)[:-1] == o["print_d2"]
    assert format_matreg(x, signif_stars=False)[:-1] == o["print_nostars"]
    assert format_summary_matreg(summary_matreg(x))[:-1] == o["summary"]
    assert format_summary_matreg(summary_matreg(x, digits=3))[:-1] == o["summary_d3"]
    for key, kw in (("confint", {}), ("confint_90", {"level": 90}), ("confint_d2", {"digits": 2})):
        ci = confint_matreg(x, **kw)
        close(ci.tab[:, 0], o[key]["estimate"]); close(ci.tab[:, 1], o[key]["ci_lb"]); close(ci.tab[:, 2], o[key]["ci_ub"])
        assert ci.rownames == L(o[key]["rownames"])
        assert format_confint_matreg(ci)[:-1] == o[key]["print"]


PRED = {
    ("cor_n", "pred_mat"): dict(newmods=NM3),
    ("cor_n", "pred_vec"): dict(newmods=[0.5, -1, 1]),
    ("cor_n", "pred_adj"): dict(newmods=NM3, adjust=True, level=90),
    ("cor_n", "pred_vcov"): dict(newmods=NM3, vcov=True),
    ("cor_n", "pred_transf"): dict(newmods=NM3, transf=np.exp),
    ("cor_n", "pred_d2"): dict(newmods=NM3, digits=2),
    ("cor_n", "pred_named"): dict(newmods=NM3[:, [2, 0, 1]], colnames=["x3", "x1", "x2"], rownames=["a", "b", "c"], addx=True),
    ("cov_means", "pred_mat"): dict(newmods=NM2),
    ("cov_means", "pred_noint"): dict(newmods=NM2, intercept=False, addx=True),
    ("cov_means", "pred_pcols"): dict(newmods=np.column_stack([np.ones(2), NM2]), intercept=False),
    ("cov_nomeans", "pred_mat"): dict(newmods=NM2),
    ("cov_nomeans", "pred_noint"): dict(newmods=NM2, intercept=False),
    ("single", "pred_vec"): dict(newmods=[-1, 0, 1.5], names=["a", "b", "c"]),
    ("single", "pred_one"): dict(newmods=2),
    ("cor_V", "pred_mat"): dict(newmods=NM3),
    ("cor_V", "pred_vcov"): dict(newmods=NM3, vcov=True),
    ("cor_V", "pred_adj"): dict(newmods=NM3, adjust=True),
    ("cov_V", "pred_mat"): dict(newmods=NM2),
    ("level90_d3", "pred_mat"): dict(newmods=NM3),
}


@pytest.mark.parametrize("ck", list(PRED))
def test_predict(ck):
    case, key = ck
    o = G["cases"][case]["out"][key]
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        pr = predict_matreg(fit(case), **PRED[(case, key)])
    assert [str(e.message) for e in w] == L(o.get("warnings", []))
    if "vcov" in o:
        close(np.ravel(pr["vcov"]), list(np.ravel(np.array(o["vcov"], dtype=float))))
        assert pr["vcov_names"] == L(o["vcov_names"])
        pr = pr["pred"]
    for k in ("pred", "se", "ci_lb", "ci_ub"):
        close(pr[k], o[k])
    assert pr["slab"] == L(o["slab"]) and pr["transf"] == o["transf"]
    assert pr.get("ddf") == o.get("ddf")
    if "X" in o:
        close(np.ravel(pr["X"]), list(np.ravel(np.array(o["X"], dtype=float))))
        assert pr["X_colnames"] == L(o["X_colnames"])
    if o["print"].startswith("ERROR: "):
        with pytest.raises(ValueError) as e:
            format_predict_matreg(pr)
        assert str(e.value) == o["print"][7:]
    else:
        assert format_predict_matreg(pr)[:-1] == o["print"]


def test_predict_errors():
    o, x = G["cases"]["cor_n"]["out"], fit("cor_n")
    with pytest.raises(ValueError) as e:
        predict_matreg(x)
    assert str(e.value) == o["err_nonewmods"]
    with pytest.raises(ValueError) as e:
        predict_matreg(x, newmods=np.array([[1.0, 2.0]]))
    assert str(e.value) == o["err_dims"]
