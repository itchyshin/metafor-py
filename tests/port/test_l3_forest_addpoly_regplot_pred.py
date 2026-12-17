# SPDX-License-Identifier: GPL-2.0-or-later
"""COPY of test_forest_addpoly_regplot_pred.py for py-l3-16dec (one change in _check: R's density() records are kept, see there).

forest.rma / addpoly / regplot features added on top of the earlier plot tests, against real R traces:

* forest(predstyle="dist"/"shade") with every supported transf, predlim, predtail, preddist (vector of draws, an
  (x, y) pair, a dict with level / pi_lb / pi_ub);
* addpoly(predstyle="dist"/"shade") with the same options, constarea, and the errors R raises;
* regplot(pred=<predict() object>, xvals=...).

The oracle is tests/port/fap_oracle.json.gz, built by tests/port/fap_oracle.R (metafor 5.3-4).  Every case is one
test: the sequence of graphics calls, their compared arguments (x, y, col, border, ..., see plot_compare.KEYS) and
the usr box are compared with R at rtol 1e-9 (REML-based cases 1e-8); vectors longer than 400 elements are compared
through the summary stored in the oracle (length, head, tail, sum, sum of squares, every 37th element).  Cases where
R stops must raise the same error message.  Runs under pytest or as a script (python test_forest_addpoly_regplot_pred.py).
"""
import gzip
import json
import math
import os
import sys
import warnings

import matplotlib

matplotlib.use("Agg")
import numpy as np
from scipy import special

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import plot_compare  # noqa: E402

import metafor  # noqa: E402
from metafor import uni_methods  # noqa: E402
from metafor.addpoly_plot import addpoly_default, addpoly_predict_rma, addpoly_rma  # noqa: E402
from metafor.forest_plot import forest_rma  # noqa: E402
from metafor.r_graphics_funs import r_density  # noqa: E402
from metafor.regression_plot import regplot  # noqa: E402

with gzip.open(os.path.join(HERE, "fap_oracle.json.gz"), "rt") as fh:
    _O = json.load(fh)
CASES = _O["cases"]
INP = _O["inputs"]

CT = dict(threshold=1e-12, maxiter=1000)
yi, vi = np.array(INP["yi"]), np.array(INP["vi"])
slab = list(INP["slab"])
ablat = np.array(INP["ablat"])
vs = np.array([.05, .08, .04, .06, .05, .09, .07, .04, .06, .05])
ys1 = np.array([-1.3, -0.9, -0.4, -0.1, 0.2, 0.5, 0.8, -0.6, 0.1, 0.35])
ys2 = np.array([0.2, 0.35, 0.5, 0.28, 0.6, 0.42, 0.3, 0.55, 0.45, 0.25])
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    resR = metafor.rma_uni(yi, vi, method="REML", slab=slab, measure="RR", control=CT)
    resK = metafor.rma_uni(yi, vi, method="REML", test="knha", slab=slab, measure="RR", control=CT)
    resM = metafor.rma_uni(yi, vi, mods="~ ablat", data=dict(ablat=ablat), method="REML", slab=slab, measure="RR", control=CT)
    res1 = metafor.rma_uni(ys1, vs, method="REML", control=CT)
    res2 = metafor.rma_uni(ys2, vs, method="REML", control=CT)
    res2k = metafor.rma_uni(ys2, vs, method="REML", test="knha", control=CT)
    pred1 = uni_methods.predict(res1)
    pred2k = uni_methods.predict(res2k)
    predM = uni_methods.predict(resM, newmods=np.array([[15.0], [30.0], [45.0]]))

samples = np.array(INP["samples"])
samp2 = np.array(INP["samp2"])
gx, gy = np.array(INP["gx"]), np.array(INP["gy"])
pdlist = (gx, gy)
pdlev = dict(x=gx, y=gy, level=0.10)
pdbnd = dict(x=gx, y=gy, pi_lb=-1.0, pi_ub=1.125)

ilogit, ztor, iarcsin, iprobit = (metafor.transf_ilogit, metafor.transf_ztor, metafor.transf_iarcsin,
                                  metafor.transf_iprobit)
iahw, iabt = metafor.transf_iahw, metafor.transf_iabt
plogis, pnorm = special.expit, special.ndtr          # R's plogis / pnorm (matched by name, see _forest._TRANSF_KIND)
times2 = lambda v: v * 2                              # noqa: E731  (a transformation forest cannot draw)


def F(res, **kw):
    return forest_rma(res, draw=False, **kw)


def FA(**kw):
    """forest.rma() the addpoly cases start from; returns (result, number of recorded calls)."""
    f = forest_rma(res1, addfit=False, ylim=(-2.5, 13), rows=np.arange(3, 13), draw=False, **kw)
    return f, len(f["trace"].records)


def A_rma(res, **kw):
    f, n0 = FA()
    return addpoly_rma(res, row=1, trace=f["trace"], draw=False, **kw), n0


def A_default(*a, **kw):
    f, n0 = FA()
    return addpoly_default(*a, trace=f["trace"], draw=False, **kw), n0


def A_pred(p, **kw):
    f, n0 = FA()
    return addpoly_predict_rma(p, trace=f["trace"], draw=False, **kw), n0


CI = dict(ci_lb=-0.3, ci_ub=0.5)
PIB = dict(pi_lb=-1.2, pi_ub=1.4)
TAILCOL = ["black", "gray50", "lightblue", "pink"]

RUN = {
    # ---- forest.rma
    "f.dist.id": lambda: F(resR, addpred=True, predstyle="dist"),
    "f.dist.exp": lambda: F(resR, predstyle="dist", transf=np.exp),
    "f.shade.exp": lambda: F(resR, predstyle="shade", transf=np.exp),
    "f.dist.exp.k": lambda: F(resK, predstyle="dist", transf=np.exp),
    "f.shade.exp.k": lambda: F(resK, predstyle="shade", transf=np.exp),
    "f.dist.tanh": lambda: F(res1, predstyle="dist", transf=np.tanh),
    "f.dist.ztor": lambda: F(res1, predstyle="dist", transf=ztor),
    "f.dist.ilogit": lambda: F(res1, predstyle="dist", transf=ilogit),
    "f.shade.ilogit": lambda: F(res1, predstyle="shade", transf=ilogit),
    "f.dist.plogis": lambda: F(res1, predstyle="dist", transf=plogis),
    "f.dist.iarcsin": lambda: F(res2, predstyle="dist", transf=iarcsin),
    "f.shade.iarcsin": lambda: F(res2, predstyle="shade", transf=iarcsin),
    "f.dist.iprobit": lambda: F(res1, predstyle="dist", transf=iprobit),
    "f.dist.pnorm": lambda: F(res1, predstyle="dist", transf=pnorm),
    "f.shade.pnorm": lambda: F(res1, predstyle="shade", transf=pnorm),
    "f.dist.iahw": lambda: F(res2, predstyle="dist", transf=iahw),
    "f.shade.iahw": lambda: F(res2, predstyle="shade", transf=iahw),
    "f.dist.iabt": lambda: F(res2, predstyle="dist", transf=iabt),
    "f.dist.iabt.k": lambda: F(res2k, predstyle="dist", transf=iabt),
    "f.dist.predlim": lambda: F(resR, predstyle="dist", predlim=[-2, 1.5]),
    "f.dist.predlim.exp": lambda: F(resR, predstyle="dist", transf=np.exp, predlim=[0.1, 4]),
    "f.dist.predlim.ilogit": lambda: F(res1, predstyle="dist", transf=ilogit, predlim=[0.05, 0.9]),
    "f.dist.predlim.tanh": lambda: F(res1, predstyle="dist", transf=np.tanh, predlim=[-0.8, 0.8]),
    "f.dist.predlim.k": lambda: F(resK, predstyle="dist", predlim=[-3, 2]),
    "f.shade.predlim": lambda: F(resR, predstyle="shade", predlim=[-2, 1.5]),
    "f.dist.tail.lt": lambda: F(resR, predstyle="dist", predtail="<log(0.5)"),
    "f.dist.tail.gt": lambda: F(resR, predstyle="dist", predtail=">-0.5"),
    "f.dist.tail.exp": lambda: F(resR, predstyle="dist", transf=np.exp, predtail="<-1"),
    "f.dist.tail.bad": lambda: F(resR, predstyle="dist", predtail="<zzz"),
    "f.dist.col": lambda: F(resR, predstyle="dist", col=TAILCOL, border=["black", "red"], efac=[1, 1, 1, 3]),
    "f.dist.alim": lambda: F(resR, predstyle="dist", alim=[-2, 1], xlim=[-3, 2]),
    "f.dist.olim": lambda: F(resR, predstyle="dist", olim=[-1.5, 1]),
    "f.dist.level": lambda: F(resR, predstyle="dist", level=90),
    "f.dist.mlab": lambda: F(resR, predstyle="dist", mlab="RE"),
    "f.pd.vec.dist": lambda: F(resR, predstyle="dist", preddist=samples),
    "f.pd.vec.shade": lambda: F(resR, predstyle="shade", preddist=samples),
    "f.pd.vec.line": lambda: F(resR, addpred=True, preddist=samples),
    "f.pd.vec.exp": lambda: F(resR, predstyle="dist", preddist=samples, transf=np.exp),
    "f.pd.vec.shade.exp": lambda: F(resR, predstyle="shade", preddist=samples, transf=np.exp),
    "f.pd.vec.predlim": lambda: F(resR, predstyle="dist", preddist=samples, predlim=[-0.5, 0.6]),
    "f.pd.list.dist": lambda: F(resR, predstyle="dist", preddist=pdlist),
    "f.pd.list.shade": lambda: F(resR, predstyle="shade", preddist=pdlist),
    "f.pd.list.level": lambda: F(resR, predstyle="dist", preddist=pdlev),
    "f.pd.list.bounds": lambda: F(resR, predstyle="dist", preddist=pdbnd),
    "f.pd.list.bounds.shade": lambda: F(resR, predstyle="shade", preddist=pdbnd),
    "f.pd.list.tail": lambda: F(resR, predstyle="dist", preddist=pdlist, predtail=">0.25"),
    "f.pd.list.ilogit.predlim": lambda: F(res1, predstyle="dist", preddist=pdlist, transf=ilogit,
                                          predlim=[0.1, 0.9]),
    "f.err.transf": lambda: F(resR, predstyle="dist", transf=times2),
    "f.err.pd.chr": lambda: F(resR, predstyle="dist", preddist="a"),
    "f.err.pd.len": lambda: F(resR, predstyle="dist", preddist=([1, 2, 3], [1, 2])),
    "f.err.pd.short": lambda: F(resR, predstyle="dist", preddist=([1, 2, 3],)),
    "f.err.predlim": lambda: F(resR, predstyle="dist", predlim=[1]),
    # ---- addpoly
    "a.dist.default": lambda: A_default(0.1, rows=1, predstyle="dist", mlab="X", **CI, **PIB),
    "a.dist.rma": lambda: A_rma(res1, predstyle="dist"),
    "a.dist.rma.k": lambda: A_rma(res2k, predstyle="dist"),
    "a.dist.rma.exp": lambda: A_rma(resR, predstyle="dist", transf=np.exp),
    "a.shade.rma.exp": lambda: A_rma(resR, predstyle="shade", transf=np.exp),
    "a.shade.rma.ilogit": lambda: A_rma(res1, predstyle="shade", transf=ilogit),
    "a.dist.rma.ilogit": lambda: A_rma(res1, predstyle="dist", transf=ilogit),
    "a.dist.rma.tanh": lambda: A_rma(res1, predstyle="dist", transf=np.tanh),
    "a.dist.rma.iarcsin": lambda: A_rma(res2, predstyle="dist", transf=iarcsin),
    "a.dist.rma.iabt": lambda: A_rma(res2, predstyle="dist", transf=iabt),
    "a.dist.rma.pnorm": lambda: A_rma(res1, predstyle="dist", transf=pnorm),
    "a.dist.predlim": lambda: A_rma(res1, predstyle="dist", predlim=[-2, 2]),
    "a.dist.predlim.exp": lambda: A_rma(resR, predstyle="dist", predlim=[0.1, 4], transf=np.exp),
    "a.dist.predtail": lambda: A_rma(res1, predstyle="dist", predtail="<-0.5"),
    "a.dist.predtail.gt": lambda: A_rma(res1, predstyle="dist", predtail=">0.5", col=TAILCOL),
    "a.dist.pred": lambda: A_pred(pred1, rows=1, predstyle="dist"),
    "a.dist.pred2k": lambda: A_pred(pred2k, rows=1, predstyle="dist", mlab="Q"),
    "a.dist.level": lambda: A_rma(res1, predstyle="dist", level=90),
    "a.pd.vec": lambda: A_rma(res1, predstyle="dist", preddist=samples),
    "a.pd.vec.shade": lambda: A_rma(res1, predstyle="shade", preddist=samples),
    "a.pd.vec.exp": lambda: A_rma(res1, predstyle="dist", preddist=samples, transf=np.exp),
    "a.err.transf.log": lambda: A_rma(res1, predstyle="dist", preddist=samp2, transf=np.log),
    "a.pd.list": lambda: A_rma(res1, predstyle="dist", preddist=pdlist),
    "a.pd.list.lev": lambda: A_rma(res1, predstyle="dist", preddist=pdlev),
    "a.pd.list.bnd": lambda: A_rma(res1, predstyle="shade", preddist=pdbnd),
    "a.pd.default": lambda: A_default(0.1, rows=1, predstyle="dist", preddist=pdlist, **CI),
    "a.pd.default.line": lambda: A_default(0.1, rows=1, preddist=pdlist, **CI),
    "a.pd.default.piuser": lambda: A_default(0.1, rows=1, predstyle="dist", preddist=pdlist, pi_lb=-0.75, pi_ub=0.875,
                                             **CI),
    "a.pd.predlim": lambda: A_rma(res1, predstyle="dist", preddist=samples, predlim=[-0.5, 0.7]),
    "a.pd.k2": lambda: A_default([0.1, 0.2], rows=[2, 1], preddist=pdlist, ci_lb=[-0.3, -0.2], ci_ub=[0.5, 0.6]),
    "a.err.noSE": lambda: A_default(0.1, rows=1, predstyle="shade", **CI, **PIB),
    "a.err.transf": lambda: A_default(0.1, rows=1, predstyle="dist", transf=times2, preddist=pdlist, **CI, **PIB),
    "a.err.k2": lambda: A_default([0.1, 0.2], rows=[2, 1], predstyle="dist", pi_lb=[-1, -1], pi_ub=[1, 1],
                                  ci_lb=[-0.3, -0.2], ci_ub=[0.5, 0.6]),
    "a.constarea": lambda: A_default([0.1, 0.2, -0.4], sei=[0.2, 0.05, 0.4], rows=[2, 1, 0], constarea=True,
                                     mlab=["a", "b", "c"]),
    "a.constarea.rma": lambda: A_rma(res1, constarea=True),
    "a.constarea.pred": lambda: A_pred(predM, rows=[2, 1, 0], constarea=True, mlab=["a", "b", "c"]),
    # ---- regplot(pred = predict() object)
    "r.pred.basic": lambda: regplot(resM, mod="ablat", pred=predM, xvals=[15, 30, 45], draw=False),
    "r.pred.pi": lambda: regplot(resM, mod="ablat", pred=predM, xvals=[15, 30, 45], pi=True, draw=False),
    "r.pred.noci": lambda: regplot(resM, mod="ablat", pred=predM, xvals=[15, 30, 45], ci=False, shade=False,
                                   grid=True, draw=False),
    "r.pred.label": lambda: regplot(resM, mod="ablat", pred=predM, xvals=[15, 30, 45], label="all",
                                    offset=(1, 1), draw=False),
    "r.pred.ciout": lambda: regplot(resM, mod="ablat", pred=predM, xvals=[15, 30, 45], label="ciout", draw=False),
    "r.pred.legend": lambda: regplot(resM, mod="ablat", pred=predM, xvals=[15, 30, 45], pi=True, legend=True,
                                     psize=1.2, draw=False),
    "r.pred.transf": lambda: regplot(resM, mod="ablat", pred=predM, xvals=[15, 30, 45], transf=np.exp, draw=False),
    "r.pred.olim": lambda: regplot(resM, mod="ablat", pred=predM, xvals=[15, 30, 45], olim=[-1.2, 0.2],
                                   ylim=[-1.5, 0.5], draw=False),
    "r.err.noxvals": lambda: regplot(resM, mod="ablat", pred=predM, draw=False),
    "r.err.xvalslen": lambda: regplot(resM, mod="ablat", pred=predM, xvals=[15, 30], draw=False),
}

REML_TOL = 1e-8     # every model here is REML-fitted; the closed-form parts agree far below this
RTOL = 1e-8
LONG = 400
SUMMARY = {"gap": {}}


def thin_port(v):
    """The summary the oracle stores for a vector of more than LONG elements (see fap_oracle.R)."""
    toks = plot_compare.toks_port(v)
    n = len(toks)
    if n <= LONG:
        return v
    nums = [t[1] if t[0] == "n" else np.nan for t in toks]
    is_str = any(t[0] == "s" for t in toks)
    fin = [x for x in nums if math.isfinite(x)]
    out = dict(n=n, head=list(_raw(v, slice(0, 5))), tail=list(_raw(v, slice(n - 5, n))),
               samp=list(_raw(v, slice(0, n, 37))))
    if is_str:
        out["str"] = True
    else:
        out.update(sum=float(np.sum(fin)), sumsq=float(np.sum(np.square(fin))), nna=n - len(fin))
    return out


def _raw(v, sl):
    flat = np.ravel(np.asarray(v, dtype=object)) if not isinstance(v, np.ndarray) else v.ravel()
    return flat[sl].tolist()


def cmp_long(ref, py, where, rtol, gap, errs):
    p = thin_port(py)
    if not isinstance(p, dict):
        errs.append("%s: R has %d elements, Python %d" % (where, ref["n"], len(plot_compare.toks_port(py))))
        return
    if ref["n"] != p["n"]:
        errs.append("%s: length %d (R) vs %d (Python)" % (where, ref["n"], p["n"]))
        return
    for k in ("head", "tail", "samp"):
        plot_compare.cmp_vals(ref[k], p[k], rtol, gap, where + "." + k, errs)
    if not ref.get("str"):
        plot_compare.cmp_vals([ref["sum"], ref["sumsq"]], [p["sum"], p["sumsq"]], rtol, gap, where + ".sum", errs)
        if int(ref["nna"]) != int(p["nna"]):
            errs.append("%s: %d non-finite (R) vs %d (Python)" % (where, ref["nna"], p["nna"]))


def compare(ref_trace, py_trace, errs, gap):
    rfn = [t["fn"] for t in ref_trace]
    pfn = [t["fn"] for t in py_trace]
    if rfn != pfn:
        errs.append("fn sequence differs: R %s vs Python %s" % (rfn, pfn))
        return
    for i, (rt, pt) in enumerate(zip(ref_trace, py_trace)):
        where = "%d:%s" % (i, rt["fn"])
        for k in plot_compare.KEYS + plot_compare.LABKEYS:
            if k not in rt["args"]:
                continue
            rv = rt["args"][k]
            if k in plot_compare.LABKEYS and isinstance(rv, str) and rv.startswith("expression("):
                continue
            if k not in pt["args"]:
                errs.append("%s: missing key %s" % (where, k))
                continue
            if isinstance(rv, dict) and rv.get("__long__"):
                cmp_long(rv, pt["args"][k], where + "." + k, RTOL, gap, errs)
            elif rv is None and len(plot_compare.toks_port(pt["args"][k])) == 0:
                pass        # R's empty vector, which the harness writes as null
            else:
                plot_compare.cmp_vals(rv, pt["args"][k], RTOL, gap, where + "." + k, errs)
        if "usr" in rt:
            if "usr" not in pt:
                errs.append("%s: missing usr" % where)
            else:
                plot_compare.cmp_vals(rt["usr"], pt["usr"], RTOL, gap, where + ".usr", errs)


def _check(name):
    ref = CASES[name]
    if "error" in ref:
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                RUN[name]()
        except Exception as e:      # noqa: BLE001
            msg = str(e).strip()
            assert msg == ref["error"].strip(), "error text: R %r vs Python %r" % (ref["error"], msg)
            return
        raise AssertionError("R raised an error (%s) but Python did not" % ref["error"])
    with warnings.catch_warnings(record=True) as wl:
        warnings.simplefilter("always")
        out = RUN[name]()
    n0 = 0
    if isinstance(out, tuple):
        out, n0 = out
    ptrace = [{"fn": r["fn"], "args": dict(r["args"]), **({"usr": r["usr"]} if "usr" in r else {})}
              for r in out["trace"].records[n0:]]
    # R's density() call of 'preddist' draws (forest.rma(), addpoly.default()) is a traced call that the port now records too
    # (py-l3-16dec): the R trace is compared whole, density() included.  (The original test, test_forest_addpoly_regplot_pred.py,
    # removed it from R's trace because the port did not record it; that file is unchanged and its 10 'draws' cases fail since the fix.)
    rtrace = ref["trace"]
    errs, gap = [], plot_compare.Gap()
    compare(rtrace, ptrace, errs, gap)
    SUMMARY["gap"][name] = gap.max
    if errs:
        raise AssertionError("; ".join(errs[:6]))
    return wl


def _mk(name):
    def t():
        _check(name)
    t.__name__ = "test_" + name.replace(".", "_")
    return t


for _n in CASES:
    _f = _mk(_n)
    globals()[_f.__name__] = _f


def test_density_of_draws_matches_R():
    """R's density() on the 400 draws, as recorded by the harness inside forest.rma()."""
    ref = [t for t in CASES["f.pd.vec.dist"]["trace"] if t["fn"] == "density"]
    assert len(ref) == 1
    d = r_density(samples)
    errs, gap = [], plot_compare.Gap()
    for key in ("x", "y"):
        rv = ref[0]["ret"][key]
        if isinstance(rv, dict) and rv.get("__long__"):
            cmp_long(rv, d[key], "density." + key, RTOL, gap, errs)
        else:
            plot_compare.cmp_vals(rv, d[key], RTOL, gap, "density." + key, errs)
    assert not errs, errs[:4]


def test_predtail_and_transf_helpers():
    from metafor._forest import parse_predtail, transf_kind, process_preddist
    assert parse_predtail(None, 0.3) == (0.0, True)
    assert parse_predtail(None, -0.3) == (0.0, False)
    t0, lower = parse_predtail("<log(2)", 1.0)
    assert lower and abs(t0 - math.log(2)) < 1e-15
    t0, lower = parse_predtail(">=-0.5", 1.0)
    assert (not lower) and t0 == -0.5
    assert math.isnan(parse_predtail("<nonsense", 1.0)[0])
    assert [transf_kind(f) for f in (np.exp, ztor, np.tanh, ilogit, plogis, iarcsin, iprobit, pnorm, iahw, iabt)] \
        == list(range(1, 11))
    assert transf_kind(None) == 0
    out = process_preddist(samples, 0.05)
    assert abs(out["pi_lb"] - np.quantile(samples, 0.025)) < 1e-15


def test_zz_all_cases_have_a_run_entry():
    assert set(RUN) == set(CASES), "RUN table and oracle differ: %s" % (set(RUN) ^ set(CASES))


if __name__ == "__main__":
    fails = 0
    tests = [(k, v) for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]
    for k, v in tests:
        try:
            v()
            print("PASS", k)
        except Exception as e:      # noqa: BLE001
            fails += 1
            print("FAIL", k, "::", str(e)[:400])
    print("%d tests, %d failed; max gap %.3g" % (len(tests), fails, max(SUMMARY["gap"].values() or [0])))
    sys.exit(1 if fails else 0)
