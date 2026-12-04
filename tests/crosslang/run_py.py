"""Cross-language sweep, Python side: run every case in tests/crosslang/inputs/*.json through `metafor`
and write tests/crosslang/outputs/py.json.

Output layout: {case_id: {call_key: dump | {"__error__": msg}}}. A call_key is "<R name>|<variant>".
The dump is a generic, JSON-safe rendering of the returned object (public attributes, recursively),
so the comparison does not depend on a hand-picked field list.

Run (from the Python worktree root):
  OPENBLAS_NUM_THREADS=1 PYTHONPATH=src <venv python> tests/crosslang/run_py.py [family ...]
"""
import glob
import json
import math
import os
import sys
import warnings

import numpy as np

import metafor as mf

HERE = os.path.dirname(os.path.abspath(__file__))
SKIP = {"data", "call", "control", "con", "user_control", "outdat_f", "outdat", "frame", "digits",
        "formula_yi", "formula_mods", "formula_scale", "mf_yi", "mf_mods", "print", "summary", "format",
        "verbose", "fit_stats_print"}


def dump(o, depth=0):
    if depth > 9:
        return None
    if o is None:
        return None
    if isinstance(o, (bool, np.bool_)):
        return bool(o)
    if isinstance(o, (int, float, np.integer, np.floating)):
        f = float(o)
        if math.isnan(f):
            return None
        if math.isinf(f):
            return "Inf" if f > 0 else "-Inf"
        return f
    if isinstance(o, str):
        return o
    if type(o).__name__ in ("NamedVec", "NamedVector") and isinstance(o, dict):
        return dump(list(o.values()), depth + 1)      # named vector: values only, as in R and Julia
    if isinstance(o, np.ndarray):
        if o.ndim > 2:                                # flatten column-major, as R as.vector() and Julia
            o = o.reshape(-1, order="F")
        if o.dtype.kind in "fiub":
            return dump(o.astype(float).tolist(), depth + 1)
        return dump(o.tolist(), depth + 1)
    if isinstance(o, (list, tuple)):
        return [dump(v, depth + 1) for v in o]
    if isinstance(o, dict):
        return {str(k): dump(v, depth + 1) for k, v in o.items() if str(k) not in SKIP}
    if callable(o) and not hasattr(o, "__dict__"):
        return None
    td = getattr(o, "to_dict", None)
    if callable(td):
        try:
            return dump(td(), depth + 1)
        except Exception:
            pass
    if hasattr(o, "__array__"):
        try:
            return dump(np.asarray(o), depth + 1)
        except Exception:
            pass
    if hasattr(o, "__dict__"):
        out = {}
        for k, v in vars(o).items():
            if k.startswith("_") or k in SKIP or callable(v) and not hasattr(v, "__dict__"):
                continue
            out[k] = dump(v, depth + 1)
        return out
    return str(o)


def col(m):
    return np.array(m, dtype=float).reshape(-1, 1)


def es_cols(d):
    return {"yi": dump(np.asarray(d["yi"], dtype=float)), "vi": dump(np.asarray(d["vi"], dtype=float))}


def run_family(c, call):
    f = c["family"]
    if f == "escalc_2x2":
        for m in c["measures"]:
            call(f"escalc|{m}", lambda m=m: es_cols(mf.escalc(m, ai=c["ai"], bi=c["bi"], ci=c["ci"], di=c["di"])))
    elif f == "escalc_means":
        for m in c["measures"]:
            call(f"escalc|{m}", lambda m=m: es_cols(mf.escalc(m, m1i=c["m1i"], m2i=c["m2i"], sd1i=c["sd1i"],
                                                              sd2i=c["sd2i"], n1i=c["n1i"], n2i=c["n2i"])))
    elif f == "escalc_cor":
        for m in c["measures"]:
            call(f"escalc|{m}", lambda m=m: es_cols(mf.escalc(m, ri=c["ri"], ni=c["ni"])))
    elif f == "escalc_counts":
        for m in c["measures_prop"]:
            call(f"escalc|{m}", lambda m=m: es_cols(mf.escalc(m, xi=c["xi"], ni=c["ni"])))
        for m in c["measures_ir"]:
            call(f"escalc|{m}", lambda m=m: es_cols(mf.escalc(m, xi=c["x1i"], ti=c["t1i"])))
        for m in c["measures_irr"]:
            call(f"escalc|{m}", lambda m=m: es_cols(mf.escalc(m, x1i=c["x1i"], x2i=c["x2i"], t1i=c["t1i"],
                                                              t2i=c["t2i"])))
    elif f == "rma_uni":
        yi, vi = np.array(c["yi"]), np.array(c["vi"])
        mods = col(c["x1"]) if c["use_mods"] else None
        fits = {}
        for m in c["methods"]:
            def fit(m=m):
                fits[m] = mf.rma_uni(yi, vi, mods=mods, method=m)
                return fits[m]
            call(f"rma.uni|{m}", fit)
        call("rma.uni|REML-knha", lambda: mf.rma_uni(yi, vi, mods=mods, method="REML", test="knha"))
        x = fits.get("REML")
        if x is not None:
            call("predict.rma|REML", lambda: mf.predict(x))
            call("confint.rma|REML", lambda: mf.confint(x))
            call("fitted.rma|REML", lambda: mf.fitted(x))
            call("residuals.rma|response", lambda: mf.residuals(x))
            call("residuals.rma|rstandard", lambda: mf.rstandard(x))
            call("residuals.rma|rstudent", lambda: mf.rstudent(x))
            call("influence.rma.uni|REML", lambda: mf.influence(x))
            call("coef.rma|REML", lambda: mf.coef(x))
            call("vcov.rma|REML", lambda: mf.vcov(x))
            call("regtest|REML", lambda: mf.regtest(x))
            if c["use_mods"]:
                call("anova.rma|btt2", lambda: mf.anova(x, btt=[2]))
            else:
                call("ranktest|REML", lambda: mf.ranktest(x))
        call("fsn|Rosenthal", lambda: mf.fsn(yi, vi))
        call("fsn|Orwin", lambda: mf.fsn(yi, vi, type="Orwin"))
        call("fsn|Rosenberg", lambda: mf.fsn(yi, vi, type="Rosenberg"))
        call("tes|default", lambda: mf.tes(yi, vi))
    elif f == "rma_2x2":
        t = dict(ai=c["ai"], bi=c["bi"], ci=c["ci"], di=c["di"])
        for m in c["measures_mh"]:
            call(f"rma.mh|{m}", lambda m=m: mf.rma_mh(measure=m, **t))
        call("rma.peto|OR", lambda: mf.rma_peto(**t))
        call("rma.glmm|OR-UM.FS", lambda: mf.rma_glmm(measure="OR", model="UM.FS", **t))
        call("rma.glmm|PLO", lambda: mf.rma_glmm(measure="PLO", xi=c["ai"],
                                                 ni=[a + b for a, b in zip(c["ai"], c["bi"])]))
    elif f == "rma_mv":
        D = {k: np.array(c[k]) for k in ("study", "es", "yi", "vi", "x1")}
        mods = "~ x1" if c["use_mods"] else None
        fits = {}
        for m in ("REML", "ML"):
            def fit(m=m):
                fits[m] = mf.rma_mv("yi", "vi", mods=mods, random="~ 1 | study/es", data=D, method=m)
                return fits[m]
            call(f"rma.mv|{m}", fit)
        if "REML" in fits:
            call("predict.rma|mv-REML-generic", lambda: mf.predict(fits["REML"]))  # exported generic
            call("predict.rma|mv-REML", lambda: fits["REML"].predict())             # method on the object
        V = {}

        def vc():
            V["V"] = mf.vcalc(D["vi"], D["study"], obs=D["es"], rho=c["rho"])
            return V["V"]
        call("vcalc|rho", vc)
        if "V" in V:
            call("rma.mv|REML-vcalcV", lambda: mf.rma_mv("yi", np.asarray(V["V"], dtype=float),
                                                         random="~ 1 | study", data=D, method="REML"))
    elif f == "corr_matrix":
        R = np.array(c["R"])
        p = R.shape[0]
        call("rcalc|matrix", lambda: mf.rcalc(R, ni=c["n"]))
        call("matreg|y1", lambda: mf.matreg(1, list(range(2, p + 1)), R=R, n=c["n"]))
    elif f == "conv":
        call("conv.wald|ci", lambda: mf.conv_wald(out=c["out"], ci_lb=c["ci_lb"], ci_ub=c["ci_ub"], n=c["n"],
                                                  transf=np.log))
        call("conv.delta|exp", lambda: mf.conv_delta(c["dyi"], c["dvi"], transf=np.exp))
        call("conv.fivenum|default", lambda: mf.conv_fivenum(min=c["min"], q1=c["q1"], median=c["median"],
                                                             q3=c["q3"], max=c["max"], n=c["n"]))
        call("conv.2x2|ori", lambda: mf.conv_2x2(ori=c["ori"], ni=c["ni"], n1i=c["n1i"], n2i=c["n2i"]))
        call("conv.2x2|ri", lambda: mf.conv_2x2(ri=c["ri"], ni=c["ni"], n1i=c["n1i"], n2i=c["n2i"]))
    elif f == "transf":
        for t in c["calls"]:
            fn = getattr(mf, "transf_" + t["fn"])
            k, xi = t["kind"], t["xi"]
            rname = "transf." + t["fn"].replace("_", ".")
            if k == "plain":
                g = lambda fn=fn, xi=xi: fn(xi)
            elif k == "tau2":
                g = lambda fn=fn, xi=xi, t=t: fn(xi, targs={"tau2": t["tau2"]})
            elif k == "ni":
                g = lambda fn=fn, xi=xi, t=t: fn(xi, ni=t["ni"])
            elif k == "targs_ni":
                g = lambda fn=fn, xi=xi, t=t: fn(xi, targs={"ni": t["ni"]})
            elif k == "ti":
                g = lambda fn=fn, xi=xi, t=t: fn(xi, ti=t["ti"])
            elif k == "targs_sd":
                g = lambda fn=fn, xi=xi, t=t: fn(xi, targs={"sd": t["sd"]})
            elif k == "n12":
                g = lambda fn=fn, xi=xi, t=t: fn(xi, n1i=t.get("n1i"), n2i=t.get("n2i"))
            elif k == "pi":
                g = lambda fn=fn, xi=xi, t=t: fn(xi, pi=t["pi"])
            elif k == "pc":
                g = lambda fn=fn, xi=xi, t=t: fn(xi, pc=t["pc"])
            call(f"{rname}|{k}", lambda g=g: np.asarray(g(), dtype=float))
    elif f == "containers":
        call("bldiag|blocks", lambda: np.asarray(mf.bldiag(*[np.array(b) for b in c["blocks"]]), dtype=float))

        def agg():
            e = mf.escalc(measure="GEN", yi=c["yi"], vi=c["vi"])
            return es_cols(mf.aggregate_escalc(e, cluster=c["cluster"], rho=c["rho"]))
        call("aggregate.escalc|CS", agg)
        t = dict(ai=c["ai"], bi=c["bi"], ci=c["ci"], di=c["di"])
        call("to.long|OR", lambda: mf.to_long("OR", **t))
        call("to.table|OR", lambda: mf.to_table("OR", **t))
    else:
        raise ValueError(f)


def main():
    fams = sys.argv[1:]
    files = sorted(glob.glob(os.path.join(HERE, "inputs", "*.json")))
    outpath = os.path.join(HERE, "outputs", "py.json")
    os.makedirs(os.path.dirname(outpath), exist_ok=True)
    res = {}
    if fams and os.path.exists(outpath):
        res = json.load(open(outpath))
    for fp in files:
        fam = os.path.basename(fp)[:-5]
        if fams and fam not in fams:
            continue
        for c in json.load(open(fp)):
            r = {}

            def call(key, thunk):
                try:
                    with warnings.catch_warnings():
                        warnings.simplefilter("ignore")
                        r[key] = dump(thunk())
                except Exception as e:  # recorded, not raised: an error is itself a result to compare
                    r[key] = {"__error__": f"{type(e).__name__}: {e}"[:300]}
            run_family(c, call)
            res[c["id"]] = r
        print("done", fam, flush=True)
    with open(outpath, "w") as fh:
        json.dump(res, fh)
    print("wrote", outpath)


if __name__ == "__main__":
    main()
