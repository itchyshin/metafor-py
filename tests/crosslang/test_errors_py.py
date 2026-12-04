"""Cross-language misuse check: Python port vs R metafor 5.3-4 errors and warnings.

Each case is a common mistake (wrong measure, missing vi, negative variances, mismatched lengths,
NA handling, non-positive-definite V, too few studies, invalid method/test, ...). R's condition
was recorded by tests/crosslang/errors_cases.R into errors_r_oracle.json. A case passes when the
Python call raises (R error) or warns (R warning) and the message matches the case's meaning keys
(regexes from the oracle; all must match, case-insensitive). Exact wording is not required.

Simulated toy data only (the same vectors as in errors_cases.R).

Run tests:  PYTHONPATH=src python -m pytest tests/crosslang/test_errors_py.py
Dump table: PYTHONPATH=src python tests/crosslang/test_errors_py.py --dump out.json
"""
import json
import os
import re
import sys
import warnings

import numpy as np
import pytest

try:  # forest() draws only when matplotlib is present; the argument checks run either way
    import matplotlib

    matplotlib.use("Agg")
    DRAW = True
except ImportError:
    DRAW = False

import metafor as mf  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ORACLE = json.load(open(os.path.join(HERE, "errors_r_oracle.json")))
R = {c["id"]: c for c in ORACLE["cases"]}

A = np.array
ai = A([5, 8, 3, 12, 7, 9.]); bi = A([45, 42, 47, 38, 43, 41.])
ci = A([10, 12, 6, 15, 11, 14.]); di = A([40, 38, 44, 35, 39, 36.])
m1 = A([10.2, 11.5, 9.8, 12.1, 10.9, 11.0]); m2 = A([9.1, 10.2, 9.5, 10.8, 10.1, 9.9])
sd1 = A([2.1, 2.5, 1.9, 2.8, 2.2, 2.4]); sd2 = A([2.0, 2.3, 2.1, 2.6, 2.0, 2.2])
n1 = A([20, 25, 18, 30, 22, 24.]); n2 = A([21, 24, 19, 28, 23, 25.])
ri = A([0.2, 0.35, 0.1, 0.45, 0.3, 0.25]); ni = A([30, 45, 25, 60, 40, 35.])
xi = A([3, 5, 2, 8, 4, 6.])
x1 = A([3, 5, 2, 8, 4, 6.]); t1 = A([100, 120, 90, 150, 110, 130.])
x2 = A([5, 7, 4, 9, 6, 8.]); t2 = A([100, 110, 95, 140, 105, 125.])
yi = A([0.12, 0.35, -0.05, 0.41, 0.22, 0.18]); vi = A([0.02, 0.03, 0.025, 0.04, 0.015, 0.035])
x = A([1, 2, 3, 4, 5, 6.]); study = A([1, 1, 2, 2, 3, 3.]); esid = A([1, 2, 3, 4, 5, 6.])
cl3 = A([1, 1, 1, 2, 2, 2.])
nan = np.nan


def first(v, new):
    """R's c(new, v[-1])."""
    out = A(v, dtype=float).copy()
    out[0] = new
    return out


D = {"yi": yi, "vi": vi, "x": x, "study": study, "esid": esid}
Dna = dict(D, study=first(study, nan))
Vbad = np.diag(vi); Vbad[0, 1] = Vbad[1, 0] = 1.0
Vasym = np.diag(vi); Vasym[0, 1] = 0.01

_FITS = {}


def fit(name):
    """Valid fitted objects used by the predict/confint/influence/forest cases (built lazily)."""
    if name not in _FITS:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            _FITS[name] = {
                "fit0": lambda: mf.rma(yi, vi),
                "fit1": lambda: mf.rma(yi, vi, mods="~ x", data=D),
                "fitEE": lambda: mf.rma(yi, vi, method="EE"),
                "fitls": lambda: mf.rma(yi, vi, scale="~ x", data=D),
                "mv0": lambda: mf.rma_mv("yi", "vi", random="~ 1 | study", data=D),
                "mv1": lambda: mf.rma_mv("yi", "vi", mods="~ x", random="~ 1 | study", data=D),
                "mvfix": lambda: mf.rma_mv("yi", "vi", random="~ 1 | study", data=D, sigma2=0.01),
                "mvEE": lambda: mf.rma_mv("yi", "vi", data=D),
            }[name]()
    return _FITS[name]


E = mf.escalc


def _forest(*a, **k):
    return mf.forest(*a, draw=DRAW, **k)


CASES = {
    # ---- escalc ----
    "E01": lambda: E("XYZ", ai=ai, bi=bi, ci=ci, di=di),
    "E02": lambda: E(ai=ai, bi=bi, ci=ci, di=di),
    "E03": lambda: E("OR", ai=ai, bi=bi, ci=ci),
    "E04": lambda: E("OR", ai=ai, bi=bi[1:], ci=ci, di=di),
    "E05": lambda: E("OR", ai=first(ai, -1), bi=bi, ci=ci, di=di),
    "E06": lambda: E("SMD", m1i=m1, m2i=m2, sd1i=first(sd1, -1), sd2i=sd2, n1i=n1, n2i=n2),
    "E07": lambda: E("SMD", m1i=m1, m2i=m2, sd1i=sd1, sd2i=sd2, n1i=first(n1, -5), n2i=n2),
    "E08": lambda: E("COR", ri=first(ri, 1.2), ni=ni),
    "E09": lambda: E("COR", ri=ri, ni=first(ni, -3)),
    "E10": lambda: E("PR", xi=first(xi, 40), ni=ni),
    "E11": lambda: E("PR", xi=xi),
    "E12": lambda: E("IRR", x1i=x1, x2i=x2, t1i=first(t1, -100), t2i=t2),
    "E13": lambda: E("OR", ai=ai, bi=bi, ci=ci, di=di, to="foo"),
    "E14": lambda: E("SMD", m1i=m1, m2i=m2, sd1i=sd1, sd2i=sd2, n1i=n1, n2i=n2, vtype="XYZ"),
    "E17": lambda: E("UCOR", ri=ri, ni=first(ni, 4)),
    "E18": lambda: E("OR", ai=ai, bi=bi, ci=ci, di=di, n1i=np.repeat(10.0, 6)),
    "E19": lambda: E("PR", xi=xi, mi=ni - xi, ni=ni + 1),
    "E20": lambda: E("MN", mi=m1, sdi=sd1, ni=first(ni, 0)),
    "E21": lambda: E("MN", mi=m1, sdi=first(sd1, -1), ni=ni),
    "E22": lambda: E(1, ai=ai, bi=bi, ci=ci, di=di),
    "E23": lambda: E("OR", ai=ai, bi=bi, ci=ci, di=di, drop00="x"),
    "E24": lambda: E("OR", ai=ai, bi=bi, ci=ci, di=di, var_names=("a",)),
    "E25": lambda: E("ROM", m1i=first(m1, -10.2), m2i=m2, sd1i=sd1, sd2i=sd2, n1i=n1, n2i=n2),
    "E26": lambda: E("ZCOR", ri=first(ri, -1.5), ni=ni),
    "E27": lambda: E("SMD", m1i=m1, m2i=m2, sd1i=sd1, sd2i=sd2, n1i=n1, n2i=n2, correct="yes"),
    "E28": lambda: E("PR", xi=first(xi, -1), ni=ni),
    "E29": lambda: E("RR", ai=ai, bi=bi, ci=ci, di=di, vtype="UB"),
    "E30": lambda: E("MD", m1i=m1, m2i=m2, sd1i=sd1, sd2i=sd2, n1i=n1),
    "E31": lambda: E(yi=yi),
    "E32": lambda: E("COR", ri=ri, ni=ni, vtype="XYZ"),
    # ---- rma.uni ----
    "R01": lambda: mf.rma(yi),
    "R02": lambda: mf.rma(yi, vi[1:]),
    "R03": lambda: mf.rma(yi, first(vi, -0.01)),
    "R04": lambda: mf.rma(yi, vi, method="XYZ"),
    "R05": lambda: mf.rma(yi, vi, test="xyz"),
    "R07": lambda: mf.rma(first(yi, nan), vi),
    "R08": lambda: mf.rma(first(yi, nan), vi, **{"na.action": "na.fail"}),
    "R09": lambda: mf.rma(yi, vi, mods=np.column_stack([x, 2 * x])),
    "R10": lambda: mf.rma(yi[:3], vi[:3], mods=np.column_stack([x[:3], [3, 1, 7], [2, 9, 4]])),
    "R12": lambda: mf.rma(yi, vi, weights=A([-1, 1, 1, 1, 1, 1.])),
    "R13": lambda: mf.rma(yi, vi, weights=np.ones(5)),
    "R14": lambda: mf.rma(yi, vi, mods="~ x", data=D, btt=5),
    "R15": lambda: mf.rma(yi, vi, foo=1),
    "R16": lambda: mf.rma(yi, vi, measure="XYZ"),
    "R17": lambda: mf.rma(yi, vi, subset=A([True, False])),
    "R18": lambda: mf.rma(np.full(6, nan), vi),
    "R19": lambda: mf.rma(yi, vi, scale="~ x", data=D, method="DL"),
    "R20": lambda: mf.rma(yi, vi, slab=["a", "b"]),
    "R21": lambda: mf.rma(yi, vi, slab=[None, "b", "c", "d", "e", "f"]),
    "R22": lambda: mf.rma(["a", "b", "c", "d", "e", "f"], vi),
    "R23": lambda: mf.rma(yi, vi, mods=first(x, nan)),
    "R24": lambda: mf.rma(yi, first(vi, 0), method="DL"),
    "R25": lambda: mf.rma(yi, vi, tau2=A([0.1, 0.2])),
    "R26": lambda: mf.rma(yi, vi, att=2),
    "R27": lambda: mf.rma(yi, vi, intercept=False),
    "R28": lambda: mf.rma(yi, np.concatenate([[1e-9], vi[1:] * 100])),
    "R29": lambda: mf.rma(np.concatenate([yi[:5], [np.inf]]), vi),
    "R30": lambda: mf.rma(yi, vi, method="GENQ"),
    "R31": lambda: mf.rma(yi[:2], vi[:2], method="REML", test="t", mods=A([[1.], [2.]])),
    "R33": lambda: mf.rma(yi[:1], vi[:1], test="t"),
    # ---- rma.mv ----
    "M01": lambda: mf.rma_mv(yi),
    "M02": lambda: mf.rma_mv(yi, Vbad),
    "M03": lambda: mf.rma_mv(yi, np.diag(vi)[:5, :5]),
    "M04": lambda: mf.rma_mv("yi", "vi", random="~ factor(esid) | study", struct="XYZ", data=D),
    "M05": lambda: mf.rma_mv(yi, vi, method="DL"),
    "M06": lambda: mf.rma_mv("yi", "vi", random="~ 1 | study", test="xyz", data=D),
    "M08": lambda: mf.rma_mv(first(yi, nan), vi, random="~ 1 | study", data=D),
    "M09": lambda: mf.rma_mv(yi, Vasym),
    "M10": lambda: mf.rma_mv(yi, np.arange(1, 13, dtype=float).reshape(2, 6).T),
    "M11": lambda: mf.rma_mv(yi, vi, mods=np.column_stack([x, 2 * x]), random="~ 1 | study", data=D),
    "M12": lambda: mf.rma_mv("yi", "vi", random="~ 1 | study", data=D, foo=1),
    "M13": lambda: mf.rma_mv("yi", "vi", random="~ 1 | study", data=D, sigma2=-1),
    "M14": lambda: mf.rma_mv("yi", "vi", random="~ 1 | study", data=D, sigma2=[0.1, 0.2]),
    "M15": lambda: mf.rma_mv("yi", "vi", random="~ 1 | study", data=D, method="EE"),
    "M16": lambda: mf.rma_mv(yi, first(vi, -0.01), random="~ 1 | study", data=D),
    "M17": lambda: mf.rma_mv("yi", "vi", random="~ 1 | study", data=Dna),
    "M18": lambda: mf.rma_mv("yi", "vi", random="~ 1 | study", data=D, test="knha"),
    "M19": lambda: mf.rma_mv("yi", "vi", random="~ 1 | study", data=D, struct="UN"),
    "M20": lambda: mf.rma_mv("yi", "vi", random="~ 1 | study", data=D, intercept=False),
    # ---- predict ----
    "P01": lambda: mf.predict(fit("fit0"), newmods=1),
    "P03": lambda: mf.predict(fit("fit1"), newmods="a"),
    "P04": lambda: mf.predict(fit("fit0"), adjust="yes"),
    "P05": lambda: mf.predict(fit("fit0"), prob=0.5, adjust=True),
    "P06": lambda: mf.predict(fit("mv0"), newmods=1),
    "P08": lambda: mf.predict(fit("fit0"), transf=np.exp, targs={"a": 1}),
    "P09": lambda: mf.predict(fit("fit0"), hetvar="a"),
    # ---- confint ----
    "C01": lambda: mf.confint(fit("fitEE")),
    "C02": lambda: mf.confint(fit("fit0"), type="xyz"),
    "C03": lambda: mf.confint(fit("fit0"), fixed=False, random=False),
    "C04": lambda: mf.confint(mf.rma(yi, first(vi, 0))),
    "C05": lambda: mf.confint(fit("mv0"), sigma2=2),
    "C06": lambda: mf.confint(fit("mv0"), tau2=1),
    "C07": lambda: mf.confint(fit("mv0"), sigma2=1, tau2=1),
    "C08": lambda: mf.confint(fit("mvfix"), sigma2=1),
    "C09": lambda: mf.confint(fit("mvEE")),
    "C10": lambda: mf.confint(fit("fit0"), level=150),
    # ---- influence ----
    "I01": lambda: mf.influence(mf.rma(yi[:1], vi[:1])),
    "I02": lambda: mf.influence(fit("fitls")),
    "I03": lambda: mf.influence(fit("mv0")),
    # ---- forest ----
    "F01": lambda: _forest(fit("fit0"), xlim=1),
    "F02": lambda: _forest(fit("fit0"), alim=1),
    "F03": lambda: _forest(fit("fit0"), ilab=A([1, 2, 3.])),
    "F04": lambda: _forest(fit("fit0"), slab=["a", "b", "c"]),
    "F05": lambda: _forest(fit("fit0"), colout=["red", "blue"]),
    "F06": lambda: _forest(fit("fit0"), shade="xyz"),
    "F07": lambda: _forest(fit("fit0"), transf=np.exp, atransf=np.exp),
    "F08": lambda: _forest(fit("fit0"), annosym=["[", ","]),
    "F09": lambda: _forest(fit("fit0"), showweights="yes"),
    "F10": lambda: _forest(fit("fit1"), addpred=True, predstyle="dist"),
    "F11": lambda: _forest(fit("fit0"), at=A([nan, 1.])),
    "F12": lambda: _forest(fit("fit0"), textpos=1),
    "F13": lambda: _forest(fit("fit0"), olim=1),
    "F14": lambda: _forest(fit("fit0"), order="xyz"),
    "F15": lambda: _forest(fit("fit0"), header=1),
    # ---- vcalc ----
    "V01": lambda: mf.vcalc(vi, None),
    "V02": lambda: mf.vcalc(None, study),
    "V03": lambda: mf.vcalc(vi, study, obs=esid),
    "V04": lambda: mf.vcalc(vi, study, obs=esid, rho=1.5),
    "V05": lambda: mf.vcalc(vi, study[1:], obs=esid, rho=0.5),
    "V06": lambda: mf.vcalc(vi, first(study, nan), obs=esid, rho=0.5),
    "V07": lambda: mf.vcalc(vi, study, time1=x),
    "V08": lambda: mf.vcalc(vi, study, time1=x, phi=1.5),
    "V09": lambda: mf.vcalc(vi, study, time2=x, phi=0.5),
    "V10": lambda: mf.vcalc(vi, study, type=A([1, 2, 1, 2, 1, 2.])),
    "V11": lambda: mf.vcalc(vi, cl3, obs=esid, rho=-0.9),
    "V12": lambda: mf.vcalc(vi, study, grp2=A([1, 2, 1, 2, 1, 2.])),
    "V13": lambda: mf.vcalc(vi, study, w2=n1),
    "V14": lambda: mf.vcalc(vi, study, obs=first(esid, nan), rho=0.5),
    "V15": lambda: mf.vcalc(vi, study, time1=["a", "b", "c", "d", "e", "f"], phi=0.5),
}

assert set(CASES) == set(R), sorted(set(CASES) ^ set(R))


def run_case(cid):
    """Run one case; return dict(kind, etype, error, warnings)."""
    err = etype = None
    with warnings.catch_warnings(record=True) as ws:
        warnings.simplefilter("always")
        try:
            CASES[cid]()
        except Exception as e:  # noqa: BLE001 - we record every exception type
            err, etype = str(e), type(e).__name__
    wmsgs = [str(w.message) for w in ws]
    kind = "error" if err is not None else ("warning" if wmsgs else "none")
    return {"kind": kind, "etype": etype, "error": err, "warnings": wmsgs}


def meaning_ok(text, keys):
    return all(re.search(k, text, flags=re.I) for k in keys)


def judge(cid, got):
    """Return (status, detail). status: MATCH, MSG_DIFF, WRONG_KIND, SILENT, NOT_PORTED."""
    r = R[cid]
    if got["etype"] == "NotImplementedInPort":
        return "NOT_PORTED", got["error"]
    if got["kind"] == "none":
        return "SILENT", ""
    if r["kind"] == "error":
        if got["kind"] != "error":
            return "WRONG_KIND", " | ".join(got["warnings"])
        text = got["error"]
    else:  # R warns
        if got["kind"] == "error":
            return "WRONG_KIND", f"{got['etype']}: {got['error']}"
        text = " | ".join(got["warnings"])
    return ("MATCH" if meaning_ok(text, r["keys"]) else "MSG_DIFF"), text


@pytest.mark.parametrize("cid", sorted(CASES))
def test_error_parity(cid):
    got = run_case(cid)
    status, detail = judge(cid, got)
    r = R[cid]
    rmsg = r["error"] if r["kind"] == "error" else " | ".join(r["warnings"])
    assert status == "MATCH", f"{cid} [{status}] R {r['kind']}: {rmsg!r}; Python: {got}"


if __name__ == "__main__":
    out = {}
    for cid in sorted(CASES):
        got = run_case(cid)
        status, detail = judge(cid, got)
        out[cid] = dict(got, status=status)
        print(f"{cid} {status:10s} {got['etype'] or ''} {(got['error'] or ' | '.join(got['warnings']))[:110]!r}")
    if "--dump" in sys.argv:
        json.dump(out, open(sys.argv[sys.argv.index("--dump") + 1], "w"), indent=1)
