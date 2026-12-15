# SPDX-License-Identifier: GPL-2.0-or-later
"""rma_glmm() against R on data sets that were not used while the glmer() sequence was written.

Oracle: tests/port/data/glmm_unseen_r534.json, written by tests/port/data/make_glmm_unseen_oracle.R with R 4.6.0,
metafor 5.3-4 and lme4 2.0-1.  For every case the file holds R's results and, for every glmer() call inside
rma.glmm(), the start, the end and the number of evaluations of both optimizer stages.

* test_second_stage_start: the point from which glmer() starts its simplex search (theta and the fixed effects left
  by the first stage) and the step sizes of that search agree with R to START_TOL.  The first stage of lme4 minimises
  a deviance function whose inner iteration always restarts from one fixed linear predictor and stops at a relative
  change of 1e-7; its minimum is up to 6e-5 away from the minimum of the converged function.
* test_results: every reported field agrees with R to 1e-4 (relative), or the case is listed with its MEASURED gap in
  data/glmm_unseen_known_gaps.json; a listed gap may not grow by more than 1.5 times.  Nothing is hidden: the table
  is the measured state.

Run:  python3 tests/port/test_glmm_unseen.py   (prints the table; about one minute)."""
import json
import math
import os
import sys
import warnings

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import test_glmm_cmp as C  # noqa: E402
from metafor import _glmm_lme4 as L  # noqa: E402
from metafor.rma_glmm import rma_glmm  # noqa: E402

RTOL = 1e-4
GUARD = 1.5
START_TOL = 1e-6          # |start - R's start| <= START_TOL * max(1, |R's start|); step sizes: relative
# Measured exception (not hidden): in the saturated model of this case one coefficient belongs to a cell without
# events and runs off to minus infinity; the inner iteration stops it at -20.99 here and at -20.90 in R.
START_KNOWN = {"egger.IRR.UM.RS.ML": 4.4e-3}
# Measured gaps of the earlier glmer path (the default off macOS arm64).  With lme4's own arithmetic
# (_glmm_lme4._EXACT, the default on macOS arm64) these cases match R, so there the table entry is not stale.
EXACT_PATH_MATCHES = {"li.OR.UM.RS.ML", "li.OR.UM.RS.EE", "bcg.OR.UM.RS.FE.ablat"}

with open(os.path.join(HERE, "data", "glmm_unseen_r534.json")) as _fh:
    R = json.load(_fh)
with open(os.path.join(HERE, "data", "glmm_unseen_known_gaps.json")) as _fh:
    KNOWN = json.load(_fh)
DATA = {k: C.to_data(v) for k, v in R["data"].items()}
_OR = dict(measure="OR", ai="ai", n1i="n1i", ci="ci", n2i="n2i")
_IRR = dict(measure="IRR", x1i="ai", t1i="n1i", x2i="ci", t2i="n2i")
_BCG = dict(measure="OR", ai="tpos", bi="tneg", ci="cpos", di="cneg")
KW = {
    "egger.OR.CM.AL": dict(_OR, model="CM.AL"),
    "egger.OR.CM.AL.year": dict(_OR, model="CM.AL", mods="~year"),
    "egger.OR.UM.RS.ML": dict(_OR, model="UM.RS"),
    "li.OR.UM.RS.ML": dict(_OR, model="UM.RS"),
    "li.OR.UM.RS.EE": dict(_OR, model="UM.RS", method="EE"),
    "egger.OR.UM.RS.cor": dict(_OR, model="UM.RS", cor=True),
    "egger.IRR.CM.EL": dict(_IRR, model="CM.EL"),
    "egger.IRR.UM.RS.ML": dict(_IRR, model="UM.RS"),
    "li.PLO": dict(measure="PLO", xi="ci", ni="n2i"),
    "li.PLO.year.nAGQ1": dict(measure="PLO", xi="ci", ni="n2i", mods="~year", nAGQ=1),
    "li.IRLN": dict(measure="IRLN", xi="ci", ti="n2i"),
    "pritz.PLO": dict(measure="PLO", xi="xi", ni="ni"),
    "pritz.PLO.nAGQ15": dict(measure="PLO", xi="xi", ni="ni", nAGQ=15),
    "pritz.PLO.ni": dict(measure="PLO", xi="xi", ni="ni", mods="~ni"),
    "bcg.OR.CM.AL": dict(_BCG, model="CM.AL"),
    "bcg.OR.CM.AL.alloc": dict(_BCG, model="CM.AL", mods="~factor(alloc)"),
    "bcg.OR.CM.AL.ablat": dict(_BCG, model="CM.AL", mods="~ablat"),
    "bcg.OR.UM.RS.FE.ablat": dict(_BCG, model="UM.RS", method="FE", mods="~ablat"),
    "bcg.OR.UM.RS.ML": dict(_BCG, model="UM.RS"),
}
ATTR = {"beta": "beta", "se": "se", "zval": "zval", "pval": "pval", "ci.lb": "ci_lb", "ci.ub": "ci_ub", "tau2": "tau2",
        "sigma2": "sigma2", "QE.Wld": "QE_Wld", "QEp.Wld": "QEp_Wld", "QE.LRT": "QE_LRT", "QEp.LRT": "QEp_LRT",
        "QM": "QM", "QMp": "QMp"}
_CACHE = {}


def run(case):
    """-> (fit, list of the glmer() results inside it)."""
    cid = case["id"]
    if cid not in _CACHE:
        rec = []
        orig = L.glmer

        def spy(*a, **k):
            f = orig(*a, **k)
            rec.append(f)
            return f

        L.glmer = spy
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                out = rma_glmm(data=DATA[case["data"]], **KW[cid])
        finally:
            L.glmer = orig
        _CACHE[cid] = (out, rec)
    return _CACHE[cid]


def start_gap(case):
    """-> (largest scaled gap of the second-stage start and step sizes, [(evaluations here, in R)])."""
    _, rec = run(case)
    nm = [s for s in case["stages"] if s["opt"] == "Nelder_Mead"]
    if len(rec) != len(nm):
        return math.inf, []
    worst, ev = 0.0, []
    for f, s in zip(rec, nm):
        got = np.concatenate([f["stage1"]["theta"], f["stage1"]["beta"]])
        want = np.atleast_1d(np.array(s["start"], float))
        nth = len(f["stage1"]["theta"])
        xst = 0.2 * np.concatenate([np.full(nth, 0.1), np.minimum(f["stage1"]["betaSD"], 10.0)])
        xst_r = np.atleast_1d(np.array(s["xst"], float))
        worst = max(worst, float(np.max(np.abs(got - want) / np.maximum(1.0, np.abs(want)))),
                    float(np.max(np.abs(xst / xst_r - 1.0))))
        ev.append((f["feval"], s["feval"]))
    return worst, ev


def field_gaps(case):
    out, _ = run(case)
    gaps = {}
    for name, want in case["fields"].items():
        if name == "ll":
            got = out.fit_stats["ML"]["ll"]
        else:
            got = getattr(out, ATTR[name])
        w = np.atleast_1d(np.array([np.nan if v is None else v for v in np.atleast_1d(want)], float))
        g = np.atleast_1d(np.array([np.nan if v is None else v for v in np.ravel(got)], float)) if got is not None \
            else np.array([np.nan])
        gaps[name] = C.rel_gap(g, w, C.FIELD_ATOL.get(name, 1e-12))
    return gaps


def judge(case):
    """-> (verdict, gaps above RTOL): match / known / unmatched, by the rule of test_glmm.judge()."""
    g = field_gaps(case)
    big = {k: v for k, v in g.items() if v > RTOL}
    if not big:
        return "match", big
    kn = KNOWN.get(case["id"])
    if kn is None:
        return "unmatched", big
    bad = {k: v for k, v in big.items() if math.isinf(v) and k not in kn["inf"]
           or not math.isinf(v) and v > max(RTOL, GUARD * kn["gaps"].get(k, 0.0))}
    return ("unmatched" if bad else "known"), big


def test_second_stage_start():
    bad = []
    for case in R["cases"]:
        gap, _ = start_gap(case)
        if not gap <= max(START_TOL, GUARD * START_KNOWN.get(case["id"], 0.0)):
            bad.append((case["id"], gap))
    assert not bad, bad


def test_results():
    bad = []
    for case in R["cases"]:
        v, big = judge(case)
        if v == "unmatched":
            bad.append((case["id"], big))
    assert not bad, bad


def test_known_gap_table_is_current():
    """A case listed as a gap that now matches R must be taken out of the table."""
    stale = [c["id"] for c in R["cases"] if c["id"] in KNOWN and judge(c)[0] == "match"
             and not (L._EXACT and c["id"] in EXACT_PATH_MATCHES)]
    assert not stale, stale


if __name__ == "__main__":
    n = {"match": 0, "known": 0, "unmatched": 0}
    for case in R["cases"]:
        sg, ev = start_gap(case)
        v, big = judge(case)
        n[v] += 1
        print("%-24s %-9s start gap %.1e  evaluations (here, R) %s  %s" % (
            case["id"], v, sg, ev, {k: float("%.3g" % x) for k, x in big.items()}), flush=True)
    print(n)
    if "--write-known" in sys.argv:
        tab = {}
        for case in R["cases"]:
            g = field_gaps(case)
            big = {k: float("%.3g" % v) for k, v in g.items() if v > RTOL and not math.isinf(v)}
            inf = [k for k, v in g.items() if math.isinf(v)]
            if big or inf:
                tab[case["id"]] = {"gaps": big, "inf": inf}
        with open(os.path.join(HERE, "data", "glmm_unseen_known_gaps.json"), "w") as fh:
            json.dump(tab, fh, indent=1, sort_keys=True)
        print("written", len(tab))
    else:
        test_second_stage_start()
        test_results()
        test_known_gap_table_is_current()
        print("3 tests pass")
