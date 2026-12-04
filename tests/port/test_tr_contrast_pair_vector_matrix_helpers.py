# SPDX-License-Identifier: GPL-2.0-or-later
"""contrmat / pairmat / vec2mat / cmicalc against oracle_tr/Contrast_pair_vector_matrix_helpers.json
(metafor 5.3-4; make_Contrast_pair_vector_matrix_helpers.R; simulated data). Tolerance 1e-8 relative (atol 1e-12);
none of these functions is iterative. Run `python tests/port/test_tr_contrast_pair_vector_matrix_helpers.py`
(also collected by pytest)."""
import json
import os

import numpy as np

from metafor.reshape import Factor, RFrame
from metafor.rma_uni import rma_uni
from metafor.tr_contrast_pair_vector_matrix_helpers import cmicalc, contrmat, pairmat, vec2mat

HERE = os.path.dirname(os.path.abspath(__file__))
O = json.load(open(os.path.join(HERE, "oracle_tr", "Contrast_pair_vector_matrix_helpers.json")))
IN, OUT = O["inputs"], O["outputs"]
RT, AT = 1e-8, 1e-12


def num(v):
    v = v if isinstance(v, list) else [v]
    return np.array([np.nan if x in ("NA", None) else float(x) for x in v], dtype=float)


def close(a, b):
    a, b = np.asarray(a, float).ravel(), np.asarray(b, float).ravel()
    return a.shape == b.shape and bool(np.all((np.isnan(a) & np.isnan(b)) | np.isclose(a, b, rtol=RT, atol=AT)))


def lst(v):
    return v if isinstance(v, list) else ([] if v is None else [v])


def frame(spec, factor_levels=None):
    cols = []
    for n, c in zip(spec["names"], spec["cols"]):
        c = lst(c)
        if factor_levels is not None:
            cols.append(Factor(c, levels=factor_levels))
        elif any(isinstance(v, str) and v != "NA" for v in c):
            cols.append(np.array(c, dtype=object))
        else:
            cols.append(num(c))
    return RFrame(spec["names"], cols)


DATA = {k: frame(v, IN["contrmat"]["d3_levels"] if k == "d3" else None) for k, v in IN["contrmat"]["data"].items()}


def pyargs(a):
    out = {}
    for k, v in a.items():
        out[k] = float("nan") if v == "NA" else v
    return out


def check_mat(res, exp):
    assert list(res.shape) == lst(exp["dim"]), (res.shape, exp["dim"])
    vals = np.asarray(res, float).ravel(order="F")
    assert close(vals, num(exp["values"])), (vals, exp["values"])
    dn = res.dimnames or [None, None]
    assert (dn[0] if dn else None) == (lst(exp["rownames"]) or None), (dn, exp["rownames"])
    assert (dn[1] if len(dn) > 1 else None) == (lst(exp["colnames"]) or None), (dn, exp["colnames"])


def check_contrmat(name):
    cs = IN["contrmat"]["cases"][name]
    exp = OUT["contrmat"][name]
    res = contrmat(DATA[cs["data"]], **pyargs(cs["args"]))
    if exp["type"] == "frame":
        e = exp["value"]
        assert res.names == e["names"], (res.names, e["names"])
        ncol0 = DATA[cs["data"]].ncol
        for j in range(ncol0, len(e["names"])):
            assert close(res[j], num(e["cols"][j])), (j, res[j], e["cols"][j])
    else:
        check_mat(res, exp["value"])


def raises(fn, msg):
    try:
        fn()
    except ValueError as e:
        assert str(e) == msg, (str(e), msg)
        return
    raise AssertionError("no error; expected: " + msg)


def check_contrmat_error(name):
    if name == "na_grp1":
        d = DATA["d1"].copy()
        col = np.array(d["t1"], dtype=object)
        col[2] = None
        d.set_col("t1", col)
        return raises(lambda: contrmat(d, grp1="t1", grp2="t2"), OUT["contrmat_errors"][name])
    cs = IN["contrmat"]["error_cases"][name]
    raises(lambda: contrmat(DATA[cs["data"]], **pyargs(cs["args"])), OUT["contrmat_errors"][name])


PD = {n: num(c) for n, c in zip(IN["pairmat"]["data"]["names"], IN["pairmat"]["data"]["cols"])}
FITS = {"int": rma_uni("yi", "vi", mods="~ x1 + x2 + x3 + z12", data=PD),
        "noint": rma_uni("yi", "vi", mods="~ x1 + x2 + x3 - 1", data=PD),
        "io": rma_uni("yi", "vi", data=PD)}


def check_pairmat(name):
    cs = IN["pairmat"]["cases"][name]
    kw = {"btt": cs["btt"]}
    if "btt2" in cs:
        kw["btt2"] = cs["btt2"]
    if "fixed" in cs:
        kw["fixed"] = cs["fixed"]
    check_mat(pairmat(FITS[cs["fit"]], **kw), OUT["pairmat"][name])


PM_ERR = {"int_only": lambda: pairmat(FITS["io"], btt=1), "single": lambda: pairmat(FITS["int"], btt=2),
          "no_btt": lambda: pairmat(FITS["int"]), "nonexist": lambda: pairmat(FITS["int"], btt=9),
          "mix": lambda: pairmat(FITS["int"], btt=[-1, 2]), "nomatch": lambda: pairmat(FITS["int"], btt="w"),
          "fixed_nomatch": lambda: pairmat(FITS["int"], btt="x.", fixed=True)}


def check_vec2mat(name):
    cs = dict(IN["vec2mat"]["cases"][name])
    cs["x"] = num(cs["x"])
    if "dimnames" in cs:
        cs["dimnames"] = lst(cs["dimnames"])
    check_mat(vec2mat(**cs), OUT["vec2mat"][name])


VM_ERR = {"len4": lambda: vec2mat([1, 2, 3, 4]), "diag_len4": lambda: vec2mat([1, 2, 3, 4], diag=True),
          "dimn": lambda: vec2mat([0.3, 0.5, 0.2], dimnames=["a", "b"])}

MI = num(IN["cmicalc"]["mi"])


def check_cmicalc(name):
    if name == "default":
        res = cmicalc(MI)
    elif name == "scalar":
        res = cmicalc(10)
    else:
        res = cmicalc(MI, method=IN["cmicalc"]["cases"][name]["method"])
    assert close(res, num(OUT["cmicalc"][name])), (name, res, OUT["cmicalc"][name])


CM_ERR = {"bad": lambda: cmicalc(MI, method="foo"), "empty": lambda: cmicalc(MI, method="")}

CHECKS = ([("contrmat:" + n, lambda n=n: check_contrmat(n)) for n in OUT["contrmat"]]
          + [("contrmat_err:" + n, lambda n=n: check_contrmat_error(n)) for n in OUT["contrmat_errors"]]
          + [("pairmat:" + n, lambda n=n: check_pairmat(n)) for n in OUT["pairmat"]]
          + [("pairmat_err:" + n, lambda n=n: raises(PM_ERR[n], OUT["pairmat_errors"][n])) for n in OUT["pairmat_errors"]]
          + [("vec2mat:" + n, lambda n=n: check_vec2mat(n)) for n in OUT["vec2mat"]]
          + [("vec2mat_err:" + n, lambda n=n: raises(VM_ERR[n], OUT["vec2mat_errors"][n])) for n in OUT["vec2mat_errors"]]
          + [("cmicalc:" + n, lambda n=n: check_cmicalc(n)) for n in OUT["cmicalc"]]
          + [("cmicalc_err:" + n, lambda n=n: raises(CM_ERR[n], OUT["cmicalc_errors"][n])) for n in OUT["cmicalc_errors"]])


def test_all():
    fails = []
    for name, fn in CHECKS:
        try:
            fn()
        except Exception as e:  # noqa: BLE001
            fails.append("%s: %r" % (name, e))
    assert not fails, "\n".join(fails)


if __name__ == "__main__":
    nf = 0
    for name, fn in CHECKS:
        try:
            fn()
            print("PASS", name)
        except Exception as e:  # noqa: BLE001
            nf += 1
            print("FAIL", name, repr(e)[:400])
    print("%d/%d passed" % (len(CHECKS) - nf, len(CHECKS)))
