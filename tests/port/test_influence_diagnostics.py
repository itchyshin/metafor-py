# SPDX-License-Identifier: GPL-2.0-or-later
"""Group "influence": compare metafor.influence_diagnostics (and the pilot uni_methods functions) with real R.

Oracle: planning/w4/oracle-w4-influence.json, made by planning/w4/make-w4-influence.R (metafor 5.3-4).
One test per oracle case.  Default tolerance rtol 1e-10 with atol 1e-12 (atol only matters for values that
are exactly or nearly zero, such as residuals R sets to 0).  Per-quantity overrides, with the measured gap,
are in TOL_OVERRIDE and in PROVENANCE-influence-diagnostics.md.

rma.mv: cases that do not re-estimate the variance components (hatvalues, rstandard, reestimate=FALSE) use a
model whose variance components are fixed at R's estimates (no optimiser involved), so they are held to
1e-10.  Cases with reestimate=TRUE compare against the port's own REML fits (R uses nlminb, the port BFGS +
Newton); the gap is optimiser noise and is documented.

Also: the pilot uni_methods functions are run on every rma.uni / na.omit case they support (test_pilot_*),
and the Julia results (planning/w4/jl-w4-influence.json, written by test/port/runtests_w4_influence.jl) are
compared with the Python results (test_python_vs_julia).
"""
import json
import math
import os
import warnings

import numpy as np

try:
    import pytest
except ImportError:  # pragma: no cover
    pytest = None

from metafor import rma_mv, rma_uni
from metafor import uni_methods as pilot
from metafor import influence_diagnostics as mod

import oracle_paths as _op  # noqa: E402
ORACLE = _op.here("oracle_methods", "oracle-w4-influence.json")
JLOUT = _op.here("oracle_methods", "jl-w4-influence.json")
with open(ORACLE) as fh:
    _O = json.load(fh)
CASES = _O["cases"]
INP = _O["inputs"]
MODELS = _O["models"]
RTOL, ATOL = 1e-10, 1e-12

# (case-id prefix or full id, quantity) -> (rtol, atol); measured gaps in PROVENANCE-influence-diagnostics.md
# models with 'year' (values near 1970) as a moderator: X'WX is badly conditioned, gaps up to abs 2.0e-10
TOL_OVERRIDE = {("REML_mods/", "all"): (1e-9, 1e-9), ("kon_mods/", "all"): (1e-9, 1e-9)}
# rma.mv reestimate=TRUE: each refit is optimised by R's nlminb vs the port's BFGS+Newton; measured max gaps
# abs 1.3e-5 (rel 2.7e-5, berkey cooks) and abs 6.3e-7 (rel 1.0e-3 on a value of 6e-4, kon_mods dfbetas)
MV_REEST_TOL = (1e-4, 1e-6)


def _arr(v):
    return np.array([np.nan if z is None else z for z in v], dtype=float)


B = INP["bcg"]
BCG = {kk: (np.array(v, dtype=object) if kk == "alloc" else _arr(v)) for kk, v in B.items()}
VI = BCG["vi"]


def _uni_model(mid):
    s = MODELS[mid]
    yi = BCG[s["yi"]]
    mods = None if s.get("mods") is None else {m: BCG[m] for m in (s["mods"] if isinstance(s["mods"], list) else [s["mods"]])}
    kw = dict(method=s["method"], measure="RR")  # R's fits use an escalc object (measure "RR")
    if s.get("test"):
        kw["test"] = s["test"]
    if s.get("weights") == "invvi":
        kw["weights"] = 1 / VI
    if s.get("weighted") is False:
        kw["weighted"] = False
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return rma_uni(yi, VI, mods=mods, **kw)


def _tables(tab):
    ai, bi, ci, di = BCG["tpos"].copy(), BCG["tneg"].copy(), BCG["cpos"].copy(), BCG["cneg"].copy()
    if tab == "NA":
        ai = _arr(INP["tabNA"]["tpos"])
    if tab == "zero":
        ai, ci = _arr(INP["tab0"]["tpos"]), _arr(INP["tab0"]["cpos"])
    return ai, bi, ci, di


def _mh_model(mid):
    s = MODELS[mid]
    ai, bi, ci, di = _tables(s["tab"])
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        if s["class"] == "rma.peto":
            return mod.rma_peto_stored(ai=ai, bi=bi, ci=ci, di=di)
        return mod.rma_mh_stored(ai=ai, bi=bi, ci=ci, di=di, measure=s["measure"])


def _matR(m):
    return np.array([np.nan if z is None else z for z in m["data"]], dtype=float).reshape((m["nrow"], m["ncol"]), order="F")


KON = {kk: _arr(v) for kk, v in INP["kon"].items()}
BER = dict(yi=_arr(INP["berkey"]["yi"]), trial=_arr(INP["berkey"]["trial"]),
           outcome=np.array(INP["berkey"]["outcome"], dtype=object))
BER_V = _matR(INP["berkey"]["V"])


def _mv_model(mid, fixed):
    s = MODELS[mid]
    kw = {}
    if fixed:
        if s["data"] == "kon":
            kw["sigma2"] = np.atleast_1d(s["sigma2"])
        else:
            kw["tau2"], kw["rho"] = np.atleast_1d(s["tau2"]), np.atleast_1d(s["rho"])
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        if s["data"] == "kon":
            D = dict(KON)
            D["yi"] = KON[s["yi"]]
            mods = "~ year" if s.get("mods") == "year" else None
            return rma_mv("yi", "vi", mods=mods, random="~ 1 | district/school", data=D, **kw)
        return rma_mv("yi", BER_V, mods="~ outcome - 1", random="~ outcome | trial", struct="UN", data=BER, **kw)


_CACHE = {}


def model(mid, fixed=False):
    key = (mid, fixed)
    if key not in _CACHE:
        cl = MODELS[mid]["class"]
        _CACHE[key] = (_uni_model(mid) if cl == "rma.uni" else _mh_model(mid) if cl in ("rma.mh", "rma.peto")
                       else _mv_model(mid, fixed))
    return _CACHE[key]


# ---------------------------------------------------------------------------
# run one case with the influence_diagnostics code
# ---------------------------------------------------------------------------

def _orvec(name, cl):
    return BCG[name] if name != "alloc" else BCG["alloc"]


def run_case(c, impl=mod):
    a = c["args"] if isinstance(c["args"], dict) else {}  # R list() arrives as []
    cl = MODELS[c["model"]]["class"]
    fixed = cl == "rma.mv" and (c["fn"] in ("hatvalues", "rstandard") or a.get("reestimate") is False)
    x = model(c["model"], fixed)
    na = c["na"]
    fn = c["fn"]
    tr = np.exp if a.get("transf") == "exp" else (True if a.get("transf") is True else None)
    if cl == "rma.mv":
        clv = None
        if "cluster" in a:
            clv = KON["district"] if a["cluster"] == "district" else BER["trial"]
        if fn == "hatvalues":
            return impl.hatvalues(x, type=a["type"], na_action=na)
        if fn == "rstandard":
            return impl.rstandard(x, cluster=clv, na_action=na)
        if fn == "rstudent":
            return impl.rstudent(x, cluster=clv, reestimate=a.get("reestimate", True), na_action=na)
        if fn == "cooks.distance":
            return impl.cooks_distance(x, cluster=clv, reestimate=a.get("reestimate", True), btt=a.get("btt"),
                                       na_action=na)
        if fn == "dfbetas":
            return impl.dfbetas(x, cluster=clv, reestimate=a.get("reestimate", True), na_action=na)
    if fn == "hatvalues":
        return impl.hatvalues(x, type=a["type"], na_action=na)
    if fn == "weights":
        return impl.weights(x, type=a["type"], na_action=na)
    if fn == "rstandard":
        return impl.rstandard(x, type=a.get("type", "marginal"), na_action=na)
    if fn == "rstudent":
        return impl.rstudent(x, na_action=na)
    if fn == "influence":
        return impl.influence(x, btt=a.get("btt"), na_action=na)
    if fn == "cooks.distance":
        return impl.cooks_distance(x, na_action=na)
    if fn == "dfbetas":
        return impl.dfbetas(x, na_action=na)
    if fn == "leave1out":
        clv = BCG["alloc"] if a.get("cluster") == "alloc" else None
        return impl.leave1out(x, cluster=clv, transf=tr, na_action=na)
    if fn == "cumul":
        order = BCG[a["order"]] if "order" in a else None
        return impl.cumul(x, order=order, transf=tr, collapse=a.get("collapse", False),
                          decreasing=a.get("decreasing", False), digits=a.get("digits"), na_action=na)
    raise KeyError(fn)


# ---------------------------------------------------------------------------
# normalise port output to R's names and compare
# ---------------------------------------------------------------------------

_RN = {"ci_lb": "ci.lb", "ci_ub": "ci.ub", "cook_d": "cook.d", "cov_r": "cov.r", "tau2_del": "tau2.del",
       "QE_del": "QE.del", "slab_null": "slab.null", "not_na": "not.na", "is_infl": "is.infl"}


def norm(v):
    if isinstance(v, pilot.NamedVec):   # dict subclass; compared by position, as R's oracle stores unname()d values
        v = v.to_numpy()
    if isinstance(v, mod.ListRma) or isinstance(v, pilot.ListRma):
        v = v.to_dict()
    if isinstance(v, dict):
        if set(v) == {"values", "names"}:
            return norm(v["values"])
        return {_RN.get(kk, kk): norm(vv) for kk, vv in v.items() if not kk.startswith("_") and vv is not None}
    if isinstance(v, np.ndarray) and v.ndim == 2:
        return {"nrow": v.shape[0], "ncol": v.shape[1], "data": [float(z) for z in v.ravel(order="F")]}
    if isinstance(v, (bool, np.bool_)):
        return float(v)
    if isinstance(v, (list, tuple, np.ndarray)):
        out = []
        for z in v:
            if isinstance(z, (str, np.str_)):
                out.append(str(z))
            elif z is None:
                out.append(None)
            else:
                out.append(float(z))
        return out
    if isinstance(v, str):
        return v
    return float(v)


def _strs(v):
    out = []
    for z in v:
        if isinstance(z, float) and z == int(z):
            out.append(str(int(z)))
        else:
            out.append(str(z))
    return out


def compare(exp, got, path, tol, lenient=False):
    """Compare R value ``exp`` (JSON) with normalised port value ``got``; returns list of problems."""
    probs = []
    if isinstance(exp, dict) and "nrow" in exp and "data" in exp:
        if not isinstance(got, dict) or got.get("nrow") != exp["nrow"] or got.get("ncol") != exp["ncol"]:
            return ["%s: matrix shape differs" % path]
        return compare(exp["data"], got["data"], path, tol, lenient)
    if isinstance(exp, dict):
        if not isinstance(got, dict):
            return ["%s: expected a list, got %r" % (path, type(got))]
        for kk, ev in exp.items():
            if kk not in got:
                if not lenient:  # pilot check: fields the pilot does not return (digits, ...) are skipped
                    probs.append("%s.%s: missing in port" % (path, kk))
                continue
            probs += compare(ev, got[kk], path + "." + kk, tol, lenient)
        return probs
    ev = exp if isinstance(exp, list) else [exp]
    gv = got if isinstance(got, list) else [got]
    if len(ev) != len(gv):
        return ["%s: length %d vs %d" % (path, len(ev), len(gv))]
    if any(isinstance(z, str) for z in ev) or any(isinstance(z, str) for z in gv):
        if _strs(ev) != _strs(gv):
            probs.append("%s: %s vs %s" % (path, _strs(ev)[:6], _strs(gv)[:6]))
        return probs
    e = np.array([np.nan if z is None else z for z in ev], dtype=float)
    g = np.array([np.nan if z is None else z for z in gv], dtype=float)
    if not (np.isnan(e) == np.isnan(g)).all():
        return ["%s: NA pattern differs %s vs %s" % (path, e[:8], g[:8])]
    ok = ~np.isnan(e)
    rt, at = tol
    gap = np.abs(g[ok] - e[ok])
    lim = at + rt * np.abs(e[ok])
    if (gap > lim).any():
        j = int(np.argmax(gap - lim))
        probs.append("%s: max gap %.3g (rel %.3g) at %d: %r vs %r" % (path, gap[j], gap[j] / max(abs(e[ok][j]), 1e-300),
                                                                        j, g[ok][j], e[ok][j]))
    return probs


def _tol(c):
    if MODELS[c["model"]]["class"] == "rma.mv" and (c["args"] or {}).get("reestimate", True) and \
            c["fn"] in ("rstudent", "cooks.distance", "dfbetas"):
        return MV_REEST_TOL
    for (key, q), t in TOL_OVERRIDE.items():
        if c["id"].startswith(key):
            return t
    return (RTOL, ATOL)


PY_RESULTS = {}


def check_case(c, impl=mod):
    if c["error"] is not None:
        try:
            run_case(c, impl)
        except _PilotImpl.NotPilot:
            raise
        except Exception as e:  # noqa: BLE001
            msg = str(e)
            assert msg and msg in c["error"], "%s: port error %r, R error %r" % (c["id"], msg, c["error"])
            return "error"
        raise AssertionError("%s: R raised %r, port did not" % (c["id"], c["error"]))
    got = norm(run_case(c, impl))
    if impl is mod:
        PY_RESULTS[c["id"]] = got
    exp = c["result"]
    if not isinstance(exp, dict):
        exp = {"value": exp}
        got = {"value": got}
    exp = {kk: vv for kk, vv in exp.items() if kk != "data"}  # cumul's data frame copy is not ported
    probs = compare(exp, got, c["id"], _tol(c), lenient=impl is not mod)
    assert not probs, " ; ".join(probs[:6])
    return "ok"


_ids = [c["id"] for c in CASES]


@pytest.mark.parametrize("c", CASES, ids=_ids)
def test_influence_case(c):
    check_case(c)


# ---------------------------------------------------------------------------
# the pilot uni_methods functions against the same oracle (rma.uni, na.omit, options the pilot has)
# ---------------------------------------------------------------------------

class _PilotImpl:
    """Adapter: call the pilot functions with the influence_diagnostics signature; options the pilot lacks raise NotPilot."""
    class NotPilot(Exception):
        pass

    def _chk(self, na):
        if na != "na.omit":
            raise self.NotPilot()

    def hatvalues(self, x, type, na_action):
        self._chk(na_action)
        return pilot.hatvalues(x, type=type)

    def weights(self, x, type, na_action):
        self._chk(na_action)
        return pilot.weights(x, type=type)

    def rstandard(self, x, type, na_action):
        self._chk(na_action)
        return pilot.rstandard(x, type=type)

    def rstudent(self, x, na_action):
        self._chk(na_action)
        return pilot.rstudent(x)

    def influence(self, x, btt, na_action):
        self._chk(na_action)
        return pilot.influence(x, btt=btt)

    def cooks_distance(self, x, na_action):
        self._chk(na_action)
        return pilot.cooks_distance(x)

    def dfbetas(self, x, na_action):
        self._chk(na_action)
        return pilot.dfbetas(x)

    def leave1out(self, x, cluster, transf, na_action):
        self._chk(na_action)
        if cluster is not None:
            raise self.NotPilot()
        return pilot.leave1out(x, transf=transf)

    def cumul(self, *a, **kw):
        raise self.NotPilot()


PILOT = _PilotImpl()
_pc = [c for c in CASES if MODELS[c["model"]]["class"] == "rma.uni"]
PILOT_TALLY = {"match": [], "mismatch": [], "not_in_pilot": []}


@pytest.mark.parametrize("c", _pc, ids=[c["id"] for c in _pc])
def test_pilot_case(c):
    """Pilot functions: a mismatch is recorded (reported), not a failure of this suite."""
    try:
        check_case(c, PILOT)
        PILOT_TALLY["match"].append(c["id"])
    except _PilotImpl.NotPilot:
        PILOT_TALLY["not_in_pilot"].append(c["id"])
    except Exception as e:  # noqa: BLE001
        PILOT_TALLY["mismatch"].append("%s: %s" % (c["id"], str(e)[:200]))


def test_zz_report_pilot():
    print("PILOT: match %d, mismatch %d, option not in pilot %d" % (
        len(PILOT_TALLY["match"]), len(PILOT_TALLY["mismatch"]), len(PILOT_TALLY["not_in_pilot"])))
    for m in PILOT_TALLY["mismatch"]:
        print("  PILOT-MISMATCH", m)


def test_zz_python_vs_julia():
    if not os.path.exists(JLOUT):
        print("SKIP python-vs-julia: %s absent (run the Julia suite first)" % JLOUT)
        return
    with open(JLOUT) as fh:
        jl = json.load(fh)
    probs, n = [], 0
    for cid, got in PY_RESULTS.items():
        if cid not in jl:
            continue
        n += 1
        c = next(z for z in CASES if z["id"] == cid)
        exp = {kk: vv for kk, vv in (got if isinstance(got, dict) else {"value": got}).items()}
        jv = jl[cid] if isinstance(jl[cid], dict) else {"value": jl[cid]}
        probs += compare(exp, jv, "py-vs-jl:" + cid, _tol(c))
    print("python-vs-julia: %d cases compared, %d problems" % (n, len(probs)))
    assert not probs, " ; ".join(probs[:6])
