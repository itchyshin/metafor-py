# SPDX-License-Identifier: GPL-2.0-or-later
"""Fixtures and call recipes for the generic-by-class smoke matrix (Rose guard 2).

Mirrors ``tools/parity_smoke_r.R`` line by line: the same simulated numbers, the same fixture for
each R class and the same call (default arguments only) for each ``S3method(generic, class)`` row.

Every call goes through the public R name a user types (``metafor.confint``, ``metafor.plot``,
``metafor.head`` ...). The only Python idioms accepted in place of an R name are ``print``/``repr``
for ``print``, indexing for ``[`` and item assignment for ``$<-``. A class-specific function
(``head_list_rma``, ``plot_rma_mv`` ...) does not count: it is recorded in the note as
"working code under another name".

``run_row(generic, cls)`` returns a dict: outcome (ok / error), error text, whether the result
prints through the user path (``repr``/``str``), and a note.
"""
import io
import os
import re
import shutil
import tempfile
import warnings
from contextlib import redirect_stdout

import numpy as np

import metafor as mf

try:  # plots must not open windows
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as _plt
except Exception:  # pragma: no cover - matplotlib is the optional plot extra
    _plt = None

YI = np.array([-0.42, 0.11, -0.65, 0.30, -0.21, -0.80, 0.05, -0.33, -0.12, -0.55,
               0.22, -0.47, -0.05, -0.71, 0.14, -0.28, -0.39, 0.02, -0.60, -0.18])
VI = np.array([0.040, 0.025, 0.090, 0.060, 0.030, 0.110, 0.020, 0.050, 0.035, 0.080,
               0.045, 0.070, 0.028, 0.100, 0.033, 0.055, 0.065, 0.024, 0.085, 0.042])
XM = np.array([1.2, 0.4, 2.1, 0.0, 1.0, 2.6, 0.3, 1.5, 0.9, 2.2, 0.1, 1.8, 0.7, 2.4, 0.2, 1.3, 1.6, 0.5, 2.0, 1.1])
ZM = np.array([0, 1, 0, 1, 1, 0, 1, 0, 0, 1, 1, 0, 1, 0, 1, 0, 1, 1, 0, 0], dtype=float)
CL = np.repeat(np.arange(1, 11), 2).astype(float)
ID = np.arange(1, 21).astype(float)
AI = np.array([12, 8, 15, 20, 5, 9, 14, 11, 7, 18], dtype=float)
BI = np.array([38, 42, 35, 30, 45, 41, 36, 39, 43, 32], dtype=float)
CI = np.array([18, 12, 20, 22, 9, 15, 16, 17, 10, 24], dtype=float)
DI = np.array([32, 38, 30, 28, 41, 35, 34, 33, 40, 26], dtype=float)
DAT = {"yi": YI, "vi": VI, "xm": XM, "zm": ZM, "cl": CL, "id": ID}
RMAT = np.array([[1, 0.3, 0.4], [0.3, 1, 0.2], [0.4, 0.2, 1]])

_FX = {}


def _build(name):
    fx = fixture
    if name == "rma.uni":
        return mf.rma(YI, VI)
    if name == "rma.mods":
        return mf.rma("yi", "vi", mods="~ xm + zm", data=DAT)
    if name == "rma.mv":
        return mf.rma_mv("yi", "vi", random="~ 1 | cl/id", data=DAT)
    if name == "rma.mh":
        return mf.rma_mh(ai=AI, bi=BI, ci=CI, di=DI)
    if name == "rma.peto":
        return mf.rma_peto(ai=AI, bi=BI, ci=CI, di=DI)
    if name == "rma.glmm":
        return mf.rma_glmm(measure="OR", ai=AI, bi=BI, ci=CI, di=DI, method="EE")
    if name == "rma.ls":
        return mf.rma("yi", "vi", scale="~ xm", data=DAT)
    if name == "rma.uni.selmodel":
        return mf.selmodel(fx("rma.uni"), type="beta")
    if name == "escalc":
        return mf.escalc(measure="OR", ai=AI, bi=BI, ci=CI, di=DI)
    if name == "list.rma":
        return mf.leave1out(fx("rma.uni"))
    if name == "vcovmat":
        return mf.predict(fx("rma.mods"), vcov=True)["vcov"]
    if name == "anova.rma":
        return mf.anova(fx("rma.mods"))
    if name == "list.anova.rma":
        return mf.anova(fx("rma.mods"), btt=[[2], [3]])
    if name == "confint.rma":
        return mf.confint(fx("rma.uni"))
    if name == "list.confint.rma":
        return mf.confint(fx("rma.mv"))
    if name == "predict.rma":
        return mf.predict(fx("rma.uni"))
    if name == "summary.rma":
        return mf.summary(fx("rma.uni"))
    if name == "vif.rma":
        return mf.vif(fx("rma.mods"))
    if name == "vif.rma.sim":
        return mf.vif(fx("rma.mods"), sim=20, seed=1)
    if name == "permutest.rma.uni":
        return mf.permutest(fx("rma.mods"), iter=50)
    if name == "profile.rma":
        return mf.profile(fx("rma.uni"), steps=5)
    if name == "gosh.rma":
        return mf.gosh(fx("rma.uni"), subsets=50, progbar=False)
    if name == "cumul.rma":
        return mf.cumul(fx("rma.uni"))
    if name == "infl.rma.uni":
        return mf.influence(fx("rma.uni"))
    if name == "hc.rma.uni":
        return mf.hc(fx("rma.uni"))
    if name == "fsn":
        return mf.fsn(YI, VI)
    if name == "ranktest":
        return mf.ranktest(fx("rma.uni"))
    if name == "regtest":
        return mf.regtest(fx("rma.uni"))
    if name == "tes":
        return mf.tes(fx("rma.uni"))
    if name == "hettest":
        return mf.hettest(fx("rma.uni"), boot=False, progbar=False)
    if name == "deltamethod":
        return mf.deltamethod(fx("rma.mods"), fun=lambda b0, b1, b2: b0 + b1)
    if name == "matreg":
        return mf.matreg(y=1, x=[2, 3], R=RMAT, n=100)
    if name == "summary.matreg":
        return mf.summary(fx("matreg"))
    if name == "confint.matreg":
        return mf.confint(fx("matreg"))
    if name == "regplot":
        return mf.regplot(fx("rma.mods"), mod="xm")
    raise KeyError("no fixture " + name)


def fixture(name):
    if name not in _FX:
        with warnings.catch_warnings(), redirect_stdout(io.StringIO()):
            warnings.simplefilter("ignore")
            np.random.seed(1234)
            _FX[name] = _build(name)
    return _FX[name]


def _fixture_for(cls):
    return {"rma": "rma.uni"}.get(cls, cls)


def _r(name):
    """The public port function for an R name: metafor.<name with . -> _>. AttributeError if absent."""
    py = name.replace(".", "_")
    if not hasattr(mf, py):
        raise AttributeError("metafor has no public '%s' (R name '%s')" % (py, name))
    return getattr(mf, py)


def call_row(gen, cls):
    if cls == "default":
        if gen == "addpoly":
            _r("forest")(YI, VI)
            return _r("addpoly")(-0.3, vi=0.01)
        if gen == "forest":
            return _r("forest")(YI, VI)
        if gen == "funnel":
            return _r("funnel")(YI, VI)
        if gen == "se":
            return _r("se")(fixture("matreg"))
        raise KeyError("no default recipe for " + gen)
    obj = fixture(_fixture_for(cls))
    if gen == "plot" and cls == "vif.rma":
        obj = fixture("vif.rma.sim")
    if gen == "print":
        return obj  # printed by run_row through repr/str/print
    if gen == "[":
        return obj[0:2, 0:2] if cls == "vcovmat" else obj[0:2]
    if gen == "$<-":  # R: obj$yi2 <- 1. Python idioms: item assignment, else attribute assignment
        try:
            obj["yi2"] = 1
        except TypeError:
            setattr(obj, "yi2", 1)
        return obj
    if gen == "addpoly":
        _r("forest")(fixture("rma.uni"))
        return _r("addpoly")(obj)
    if gen == "anova":
        return _r("anova")(fixture("rma.mods"))
    if gen == "aggregate":
        return _r("aggregate")(obj, cluster=[1, 1, 2, 2, 3, 3, 4, 4, 5, 5], rho=0.5)
    if gen == "cbind":
        return _r("cbind")(obj, z=1)
    if gen == "rbind":
        return _r("rbind")(obj, obj)
    if gen == "labbe":
        return _r("labbe")(fixture("rma.mh"))
    if gen == "points":
        _r("regplot")(fixture("rma.mods"), mod="xm")
        return _r("points")(obj)
    if gen == "regplot":
        return _r("regplot")(fixture("rma.mods"), mod="xm")
    if gen == "robust":
        return _r("robust")(obj, cluster=CL)
    if gen == "reporter":
        d = tempfile.mkdtemp()
        try:
            return _r("reporter")(obj, dir=d, open=False, verbose=False)
        finally:
            shutil.rmtree(d, ignore_errors=True)     # the returned path is only printed; the report is not read again
    if gen == "simulate":
        return _r("simulate")(obj, nsim=2)
    if gen == "update":
        return _r("update")(obj, method="ML")
    if gen == "vif":
        return _r("vif")(fixture("rma.mods"))
    if gen == "selmodel":
        return _r("selmodel")(obj, type="beta")
    if gen == "predict":
        return _r("predict")(obj, newmods=[0.5, 0.5]) if cls == "matreg" else _r("predict")(obj)
    if gen in ("formula", "model.matrix"):
        return _r(gen)(fixture("rma.mods"))
    if gen == "permutest":
        return _r("permutest")(fixture("rma.mods") if cls == "rma.uni" else obj, iter=50)
    if gen == "gosh":
        return _r("gosh")(obj, subsets=50, progbar=False)
    if gen == "profile":
        return _r("profile")(obj, steps=5, progbar=False)
    return _r(gen)(obj)


_DEFAULT_REPR = re.compile(r"^<[\w.]+ object at 0x[0-9a-f]+>$")


def print_check(val):
    """Print a result the way a user does. Returns (ok, reason)."""
    if val is None:
        return True, "returns None"
    try:
        with redirect_stdout(io.StringIO()) as buf:
            print(val)
        text = buf.getvalue().strip()
        r = repr(val).strip()
    except Exception as e:  # noqa: BLE001
        return False, "print raised %s: %s" % (type(e).__name__, str(e)[:120])
    for t in (text, r):
        if _DEFAULT_REPR.match(t):
            return False, "default Python repr: " + t[:80]
    name = type(val).__name__
    if hasattr(val, "__dataclass_fields__") and r.startswith(name + "("):
        return False, "dataclass auto-repr, not R-style output"
    return True, ""


def other_names(gen, cls):
    """Class-specific public functions that look like this generic: working code under another name."""
    stem = gen.replace(".", "_").replace("[", "getitem").replace("$<-", "dollar_assign")
    return sorted(n for n in dir(mf) if n.startswith(stem + "_") and callable(getattr(mf, n, None)))


_DECISION = re.compile(r"\bD-\d+\b")


def run_row(gen, cls):
    res = {"generic": gen, "class": cls, "outcome": "ok", "error": "", "error_type": "", "print_ok": "",
           "print_note": "", "decision": "", "other_names": ";".join(other_names(gen, cls))}
    try:
        with warnings.catch_warnings(), redirect_stdout(io.StringIO()):
            warnings.simplefilter("ignore")
            np.random.seed(1234)
            val = call_row(gen, cls)
        ok, why = print_check(val)
        res["print_ok"] = "yes" if ok else "no"
        res["print_note"] = why
    except Exception as e:  # noqa: BLE001
        res["outcome"] = "error"
        res["error_type"] = type(e).__name__
        res["error"] = re.sub(r"\s+", " ", str(e))[:200]
        m = _DECISION.search(str(e))
        if type(e).__name__ == "NotImplementedInPort" and m:
            res["decision"] = m.group(0)
    finally:
        if _plt is not None:
            _plt.close("all")
    return res
