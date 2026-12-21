# SPDX-License-Identifier: GPL-2.0-or-later
"""R 5.0-1 cross-check: result containers / result types (Escalc, RmaUni, RmaLs, RmaMh, RmaPeto, RmaMv, RmaGlmm,
Matreg, ListRma) against oracle_r50/containers_result_types.json (metafor 5.0-1, R 4.6.0;
make_containers_result_types.R; simulated data only, seed 5012).
Per container: class, names present, k, p, tau2, beta/se/zval/pval/ci, vb, yi/vi, fit.stats (where the oracle has them).
Tolerance 1e-8 relative (atol 1e-12); nothing loosened, failures are recorded and listed.  Oracle entries that are
NULL/None are not compared.  No pytest needed: run `python tests/port/test_r50_containers_result_types.py`
(also collected by pytest as one test per container/check)."""
import json
import os
import warnings

import numpy as np

from metafor import rma_uni, rma_mv, rma_mh, rma_peto, rma_glmm, escalc
from metafor import (Escalc, RmaUni, RmaLs, RmaMh, RmaPeto, RmaMv, RmaGlmm, ListRma)
from metafor.influence_diagnostics import leave1out, cumul
from metafor.matreg_fit import matreg, Matreg
from metafor._permutest import permutest

HERE = os.path.dirname(os.path.abspath(__file__))
O = json.load(open(os.path.join(HERE, "oracle_r50", "containers_result_types" + os.environ.get("METAFOR_ORACLE_SUFFIX", "") + ".json")))
IN, OUT = O["inputs"], O["outputs"]
RT, AT = 1e-8, 1e-12

D = {k: np.array(v, dtype=float) for k, v in IN["dat"].items()}
D["study"] = D["study"].astype(int)
D["grp"] = D["grp"].astype(int)
T = {k: np.array(v, dtype=float) for k, v in IN["tab"].items()}
RM = np.array(IN["Rm"]["values"], dtype=float).reshape(IN["Rm"]["dim"], order="F")

# R class -> Python class (first R class is the type of the object)
PYCLASS = {"escalc": Escalc, "rma.uni": RmaUni, "rma.ls": RmaLs, "rma.mh": RmaMh, "rma.peto": RmaPeto,
           "rma.mv": RmaMv, "rma.glmm": RmaGlmm, "matreg": Matreg, "list.rma": ListRma, "cumul.rma": ListRma}


def close(g, e):
    g, e = np.asarray(g, dtype=float).ravel(), np.asarray(e, dtype=float).ravel()
    if g.shape != e.shape:
        return False, "shape %s vs %s" % (g.shape, e.shape)
    gap = float(np.max(np.abs(g - e) / np.maximum(np.abs(e), 1e-300))) if g.size else 0.0
    return bool(np.allclose(g, e, rtol=RT, atol=AT)), "max rel gap %.3g" % gap


def attr(o, name):
    """R name ('ci.lb') -> Python attribute / key ('ci_lb'); raises AttributeError if absent."""
    alts = [name, name.replace(".", "_")]
    for n in alts:
        try:
            v = getattr(o, n)
            return v
        except AttributeError:
            pass
        try:
            return o[n]
        except (KeyError, TypeError, IndexError, AttributeError):
            pass
    raise AttributeError(name)


def has(o, name):
    try:
        attr(o, name)
        return True
    except AttributeError:
        return False


# ---- builders ---------------------------------------------------------------------------------------------------
def build(name):
    if name == "RmaUni":
        return rma_uni(D["yi"], D["vi"], mods=D["mod1"].reshape(-1, 1), method="REML")
    if name == "RmaLs":
        return rma_uni(D["yi"], D["vi"], scale="~ mod1", data=D, method="REML")
    if name == "RmaMh":
        return rma_mh(ai=T["ai"], bi=T["bi"], ci=T["ci"], di=T["di"])
    if name == "RmaPeto":
        return rma_peto(ai=T["ai"], bi=T["bi"], ci=T["ci"], di=T["di"])
    if name == "RmaMv":
        return rma_mv("yi", "vi", random="~ 1 | study", data=D, method="REML")
    if name == "RmaGlmm":
        return rma_glmm(ai=T["ai"], bi=T["bi"], ci=T["ci"], di=T["di"], measure="OR", model="UM.FS")
    if name == "Matreg":
        return matreg(y="y", x=["x1", "x2"], R=(RM, ["y", "x1", "x2"]), n=IN["n_matreg"])
    raise KeyError(name)


def mat_vals(m):
    return np.asarray(m["values"], dtype=float).reshape(m["dim"], order="F")


# ---- check functions: each returns (ok, message) -----------------------------------------------------------------
def chk_class(name, f):
    exp = OUT[name]["class"]
    exp = [exp] if isinstance(exp, str) else exp
    py = PYCLASS[exp[0]]
    ok = isinstance(f, py)
    return ok, "python type %s, R class %s" % (type(f).__name__, "/".join(exp))


def chk_names(name, f):
    missing = [n for n in OUT[name]["names"] if not has(f, n)]
    return (not missing), ("all %d R names present" % len(OUT[name]["names"]) if not missing
                           else "%d of %d R names missing: %s" % (len(missing), len(OUT[name]["names"]),
                                                                 ", ".join(missing)))


def chk_scalar(name, f, key, pyname=None):
    e = OUT[name][key]
    return close(attr(f, pyname or key), e)


def chk_vb(name, f):
    return close(np.asarray(attr(f, "vb"), dtype=float), mat_vals(OUT[name]["vb"]))


def chk_fit_stats(name, f):
    fs = OUT[name]["fit_stats"]
    rn, cn = fs["rownames"], fs["colnames"]
    vals = np.asarray(fs["values"], dtype=float).reshape((len(rn), len(cn)), order="F")
    got = attr(f, "fit_stats")
    bad = []
    for j, c in enumerate(cn):
        for i, r in enumerate(rn):
            e = vals[i, j]
            if np.isnan(e):
                continue
            g = float(got[c][r])
            if not np.allclose(g, e, rtol=RT, atol=AT):
                bad.append("%s.%s %.12g vs %.12g" % (c, r, g, e))
    return (not bad), ("fit.stats match" if not bad else "; ".join(bad))


def chk_dims(name, f):
    """k, p"""
    out, ok = [], True
    for key in ("k", "p"):
        e = OUT[name].get(key)
        if e is None:
            continue
        g = int(np.ravel(attr(f, key))[0])
        if g != e:
            ok = False
        out.append("%s %s vs %s" % (key, g, e))
    return ok, "; ".join(out)


def case_list(name):
    exp = OUT[name]
    cases = [("class", chk_class), ("names", chk_names), ("k_p", chk_dims)]
    for key, pyn in (("tau2", None), ("se_tau2", "se_tau2"), ("I2", None), ("H2", None), ("QE", None), ("QEp", None),
                     ("beta", None), ("se", None), ("zval", None), ("pval", None), ("ci_lb", "ci_lb"),
                     ("ci_ub", "ci_ub"), ("yi", None), ("vi", None)):
        if exp.get(key) is not None and name != "Matreg":
            cases.append((key, (lambda nm, f, k=key, p=pyn: chk_scalar(nm, f, k, p))))
    if exp.get("vb") is not None:
        cases.append(("vb", chk_vb))
    if exp.get("fit_stats") is not None:
        cases.append(("fit_stats", chk_fit_stats))
    return cases


# ---- special containers ------------------------------------------------------------------------------------------
def esc_cases():
    e = OUT["Escalc"]
    es = escalc(measure="OR", ai=T["ai"], bi=T["bi"], ci=T["ci"], di=T["di"], data=T)
    es2 = escalc(measure="GEN", yi="yi", vi="vi", data=D)

    def names():
        miss = [n for n in e["names"] if n not in es.keys()]
        extra = [n for n in es.keys() if n not in e["names"]]
        return (not miss and not extra), "R names %s; python keys %s" % (e["names"], list(es.keys()))

    def head():
        bad = []
        for key in ("ai", "bi", "ci", "di", "yi", "vi"):
            if key not in es.keys():
                bad.append("%s absent" % key)
                continue
            if not np.allclose(np.asarray(es[key], dtype=float)[:3], e["head"][key], rtol=RT, atol=AT):
                bad.append("head %s" % key)
        return (not bad), "; ".join(bad) or "head ok"

    def tail():
        bad = []
        for key in ("yi", "vi"):
            if not np.allclose(np.asarray(es[key], dtype=float)[-3:], e["tail"][key], rtol=RT, atol=AT):
                bad.append("tail %s" % key)
        return (not bad), "; ".join(bad) or "tail ok"

    def measure():
        g = es.measure if hasattr(es, "measure") else es.col_attrs["yi"].get("measure")
        return g == e["measure"], "measure %r vs %r" % (g, e["measure"])

    def ni():
        g = es.col_attrs["yi"]["ni"]
        return close(g, e["yi_attr_ni"])

    return [
        ("class", lambda: (isinstance(es, Escalc), "python type %s, R class %s" % (type(es).__name__, e["class"]))),
        ("names", names),
        ("nrow", lambda: (len(es["yi"]) == e["nrow"], "nrow %d vs %d" % (len(es["yi"]), e["nrow"]))),
        ("yi", lambda: close(es["yi"], e["yi"])),
        ("vi", lambda: close(es["vi"], e["vi"])),
        ("yi_attr_ni", ni),
        ("measure", measure),
        ("head", head),
        ("tail", tail),
        ("gen_names", lambda: (list(es2.keys()) == e["gen"]["names"],
                               "python %s vs R %s" % (list(es2.keys()), e["gen"]["names"]))),
        ("gen_yi", lambda: close(es2["yi"], e["gen"]["yi"])),
        ("gen_vi", lambda: close(es2["vi"], e["gen"]["vi"])),
    ]


def matreg_cases():
    e = OUT["Matreg"]
    f = build("Matreg")

    def names():
        miss = [n for n in e["names"] if not has(f, n)]
        return (not miss), ("all R names present" if not miss else "missing: %s" % ", ".join(miss))

    return [
        ("class", lambda: (isinstance(f, Matreg), "python type %s, R class %s" % (type(f).__name__, e["class"]))),
        ("names", names),
        ("p", lambda: (int(attr(f, "p")) == e["p"], "p %s vs %s" % (attr(f, "p"), e["p"]))),
        ("vb", lambda: close(np.asarray(f["vb"], dtype=float), mat_vals(e["vb"]))),
    ]


def listrma_cases():
    e = OUT["ListRma"]
    rf = rma_uni("yi", "vi", data=D, method="REML")
    cu = cumul(rf, order=D["yi"])
    l1 = leave1out(rf)

    def names(obj, exp):
        miss = [n for n in exp if not has(obj, n)]
        return (not miss), ("all %d R names present" % len(exp) if not miss
                            else "%d of %d R names missing: %s" % (len(miss), len(exp), ", ".join(miss)))

    cs = [("cumul.class", lambda: (isinstance(cu, ListRma), "python type %s, R class %s" % (type(cu).__name__,
                                                                                         e["cumul"]["class"]))),
          ("cumul.names", lambda: names(cu, e["cumul"]["names"])),
          ("cumul.n", lambda: (len(np.ravel(cu["estimate"])) == e["cumul"]["n_studies"], "n studies"))]
    for k in ("estimate", "se", "tau2", "I2", "H2"):
        cs.append(("cumul.%s" % k, (lambda k=k: close(cu[k], e["cumul"][k]))))
    cs += [("leave1out.class", lambda: (isinstance(l1, ListRma), "python type %s, R class %s" % (
                type(l1).__name__, e["leave1out"]["class"]))),
           ("leave1out.names", lambda: names(l1, e["leave1out"]["names"]))]
    for k in ("estimate", "se", "tau2"):
        cs.append(("leave1out.%s" % k, (lambda k=k: close(l1[k], e["leave1out"][k]))))

    def perm():
        fm = rma_uni(D["yi"], D["vi"], mods=D["mod1"].reshape(-1, 1))
        pt = permutest(fm, exact=False, iter=200)
        return names(pt, e["permutest_names"])

    cs.append(("permutest.names", perm))
    cs.append(("permutest.class", lambda: (type(permutest(rma_uni(D["yi"], D["vi"], mods=D["mod1"].reshape(-1, 1)),
                                                          exact=False, iter=200)).__name__ == "PermutestRmaUni",
                                           "R class %s" % e["permutest_class"])))
    return cs


def all_cases():
    cases = [("Escalc", c, fn) for c, fn in esc_cases()]
    for name in ("RmaUni", "RmaLs", "RmaMh", "RmaPeto", "RmaMv", "RmaGlmm"):
        if OUT.get(name) is None:
            continue
        cases += [(name, c, (lambda fn=fn, name=name: fn(name, build(name)))) for c, fn in case_list(name)]
    cases += [("Matreg", c, fn) for c, fn in matreg_cases()]
    cases += [("ListRma", c, fn) for c, fn in listrma_cases()]
    return cases


SKIPPED = [("ListRma", "rma_list_structure",
            "R list.rma wrapping a list of two rma.uni fits has no Python analogue (ListRma is a keyword-attribute "
            "container, not a list wrapper); not compared")]


def run(fn):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            return fn()
        except Exception as ex:  # noqa: BLE001
            return False, "%s: %s" % (type(ex).__name__, ex)


CASES = all_cases()


def test_containers_result_types():
    bad = []
    for n, c, fn in CASES:
        ok, msg = run(fn)
        if not ok:
            bad.append("%s.%s %s" % (n, c, msg))
    assert not bad, "\n".join(bad)


def test_fit_call_and_elapsed_time_survive_public_update():
    from metafor import update

    fit = rma_uni(D["yi"], D["vi"], method="REML")
    assert fit["call"]["method"] == "REML"
    assert np.isfinite(fit["time"]) and fit["time"] >= 0
    call = fit.call
    call.args["method"] = "ML"
    assert fit.call["method"] == "REML"

    updated = update(fit, method="ML")
    assert updated.call["method"] == "ML"
    assert np.isfinite(updated.time) and updated.time >= 0


def test_replayed_and_serialized_fit_metadata():
    from copy import copy, deepcopy
    import pickle

    from metafor import update
    from metafor.rma_uni import rma_uni as fit_without_metadata

    yi, vi = [0.1, 0.2, 0.4, 0.5], [0.01, 0.02, 0.01, 0.04]
    original = rma_uni(yi, vi, method="DL")
    deferred = update(original, evaluate=False, lev=90)
    assert "lev" in deferred.args
    replayed = original.call()
    assert replayed.call["method"] == "DL" and replayed.time >= 0
    result = pickle.loads(pickle.dumps(deferred))()
    assert result.call["level"] == 90 and result.time >= 0
    for restored in (copy(result), deepcopy(result), pickle.loads(pickle.dumps(result))):
        assert restored.call["level"] == 90
        assert restored.time == result.time
        assert update(restored, level=95).call["level"] == 95

    legacy = pickle.loads(pickle.dumps(fit_without_metadata(yi, vi, method="DL")))
    assert legacy.call is None
    assert legacy.time is None


def test_fit_call_with_public_fitter_can_roundtrip_and_update(monkeypatch):
    from functools import wraps
    import pickle

    from metafor import fit_call, rma, tr_rma_model_object_utilities, update

    yi, vi = [0.1, 0.2, 0.4, 0.5], [0.01, 0.02, 0.01, 0.04]
    with monkeypatch.context() as timing:
        timing.setattr(tr_rma_model_object_utilities, "perf_counter", iter([1.0, 2.0, 4.0, 8.0]).__next__)
        fit = fit_call(rma, yi, vi, meth="DL")
    assert fit.time == 7.0
    restored = pickle.loads(pickle.dumps(fit))
    assert restored.call["method"] == "DL"
    assert restored.time == fit.time and restored.time >= 0
    assert update(restored, method="ML").call["method"] == "ML"
    assert restored.call().call["method"] == "DL"

    invocations = []

    @wraps(rma)
    def decorated(*args, **kwargs):
        invocations.append(kwargs["method"])
        return rma(*args, **kwargs)

    other = fit_call(decorated, yi, vi, method="DL")
    assert other.call.fn is decorated
    assert update(other, method="ML").call.fn is decorated
    assert invocations == ["DL", "ML"]


def test_rframe_column_selection_preserves_column_attributes():
    from metafor import RFrame

    frame = RFrame(["a", "b", "c"], [[1, 2], [3, 4], [5, 6]], row_names=["one", "two"],
                   attrs={"source": "studies"}, col_attrs={"a": {"units": "kg"}, "b": {"units": "m"}})
    selected = frame[["b", "a", "a", "c"]]

    assert selected.names == ["b", "a", "a.1", "c"]
    assert selected.row_names == ["one", "two"]
    assert selected.col_attrs == {"b": {"units": "m"}, "a": {"units": "kg"}, "a.1": {"units": "kg"}}
    assert selected.attrs == {}
    selected.col_attrs["a"]["units"] = "g"
    assert selected.col_attrs["a.1"]["units"] == frame.col_attrs["a"]["units"] == "kg"


def main():
    npass, nfail, fails = 0, 0, []
    for n, c, fn in CASES:
        ok, msg = run(fn)
        print("%-4s %-9s %-18s %s" % ("ok" if ok else "FAIL", n, c, msg))
        if ok:
            npass += 1
        else:
            nfail += 1
            fails.append("%s.%s: %s" % (n, c, msg))
    for n, c, why in SKIPPED:
        print("skip %-9s %-18s %s" % (n, c, why))
    print("\nR 5.0-1 containers_result_types: %d passed, %d failed of %d (%d skipped)" % (
        npass, nfail, npass + nfail, len(SKIPPED)))
    for f in fails:
        print("  FAILED", f)


if __name__ == "__main__":
    main()
