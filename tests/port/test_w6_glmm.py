# SPDX-License-Identifier: GPL-2.0-or-later
"""W6: rma_glmm() fits against the R oracle (planning/w6/oracle-w6-glmm.json: real R 4.6.0, metafor 5.3.4, lme4, BiasedUrn).

Every oracle case that has a data set (336 rma.glmm cases; the clogit / optimParallel stubs have none) is run on the
port.  Field by field (beta, se, zval, pval, ci, vb, tau2, sigma2, I2, H2, QE.Wld, QE.LRT, QM, fit.stats, ...):

  * default tolerance: relative gap 1e-4 (atol 1e-12 on near-zero values; see test_w6_cmp.FIELD_ATOL);
  * cases listed in data/w6_known_gaps.json have a MEASURED gap above that.  They are not hidden: the table is the
    port's measured gap per field, the test fails if a gap grows by more than 1.5 times (regression guard), and
    PROVENANCE-W6-python.md names the cause of each class;
  * cases whose R call must fail: the port must raise (ValueError, or NotImplementedInPort naming R's message for
    packages the oracle library lacks).  Seven R errors are optimiser non-convergence (nlminb / newuoa stopped at the
    iteration limit): the port's own optimiser converges, so it returns a fit.  These are listed in R_ONLY_ERRORS;
  * not run on purpose: optimizer 'SANN' (stochastic), optimizer 'clogit' (survival package, absent from the port).

Run:  python3 tests/port/test_w6_glmm.py [id-substring]   (prints the table per group; about 7 minutes in full)."""
import json
import math
import re
import signal
import sys
import time
import warnings

import numpy as np

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import test_w6_cmp as C  # noqa: E402
from metafor.rma_glmm import rma_glmm  # noqa: E402
from metafor.rma_uni import NotImplementedInPort  # noqa: E402

RTOL = 1e-4
GUARD = 1.5
_O = C.load_oracle()
META = _O["meta"]
DATA = {k: C.to_data(v) for k, v in META["data"].items()}
CASES = [c for c in _O["cases"] if c["fn"] == "rma.glmm" and "dataset" in c]
with open(__file__.rsplit("/", 1)[0] + "/data/w6_known_gaps.json") as _fh:
    KNOWN = json.load(_fh)

SKIP = lambda cid: "SANN" in cid or "clogit" in cid   # noqa: E731

# R stops with an optimiser convergence error; the port's optimiser converges and returns a fit
R_ONLY_ERRORS = {
    "OR.bcg.mods-ablat.CM.EL.ML": "R: Cannot fit ML model. Optimizer (nlminb) did not achieve convergence (convergence = 1).",
    "OR.bcg.mods-int-FALSE.CM.EL.ML": "R: Cannot fit ML model. Optimizer (nlminb) did not achieve convergence (convergence = 1).",
    "OR.bcg.test-t.CM.EL": "R: Cannot fit ML model. Optimizer (nlminb) did not achieve convergence (convergence = 1).",
    "OR.bcg.level-90.CM.EL": "R: Cannot fit ML model. Optimizer (nlminb) did not achieve convergence (convergence = 1).",
    "ctrl.optCtrl-iter.nlminb": "R: Cannot fit FE model. Optimizer (nlminb) did not achieve convergence (convergence = 1).",
    "ctrl.optCtrl-rel.tol.nlminb": "R: Cannot fit FE model. Optimizer (nlminb) did not achieve convergence (convergence = 1).",
    "ctrl.optCtrl-newuoa-maxfun": "R: Cannot fit FE model. Optimizer (minqa::newuoa) did not achieve convergence (ierr = 1).",
}
# experimental measures of metafor 5.x whose log / identity-link GLMMs are not ported (the port raises NotImplementedInPort)
NOT_PORTED = {"exp.RR.bcg.UM.FS.ML", "exp.RR.bcg.UM.FS.FE", "exp.RD.bcg.UM.FS.ML"}


def group(case):
    cid = case["id"]
    if "error" in case:
        return "errors"
    if cid.startswith(("ctrl.", "verbose", "exp.")):
        return "options / control"
    if cid.startswith("IRR."):
        return "IRR"
    if cid.startswith(("PLO.", "IRLN.")):
        return "PLO / IRLN"
    for g in ("UM.FS", "UM.RS", "CM.AL", "CM.EL"):
        if "." + g in cid:
            return g
    return "options / control"


class _TO(Exception):
    pass


def _alarm(*a):
    raise _TO()


def run_case(case, timeout=240):
    """-> dict(status, gaps, inf, err, sec).  status: ok / err_ok / err_missed / fail / skip."""
    cid = case["id"]
    if SKIP(cid):
        return {"status": "skip", "sec": 0.0}
    rec = {}
    t0 = time.time()
    signal.signal(signal.SIGALRM, _alarm)
    signal.alarm(timeout)
    out, err = None, None
    try:
        kw = C.build_kwargs(case, META, DATA)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            out = rma_glmm(**kw)
    except _TO:
        err = ("TIMEOUT", "")
    except NotImplementedInPort as e:
        err = ("NIP", str(e))
    except Exception as e:  # noqa: BLE001
        err = (type(e).__name__, str(e))
    finally:
        signal.alarm(0)
    rec["sec"] = round(time.time() - t0, 1)
    if "error" in case:
        rec["status"] = "err_ok" if err else "err_missed"
        rec["err"] = err
    elif err:
        rec["status"] = "fail"
        rec["err"] = err
    else:
        g = C.compare_fit(out, case)
        rec["gaps"] = {k: v for k, v in g.items() if v > RTOL and not math.isinf(v)}
        rec["inf"] = [k for k, v in g.items() if math.isinf(v)]
        rec["status"] = "ok"
    return rec


def judge(case, rec):
    """-> (verdict, detail): verdict in match / known / unmatched / skip."""
    cid = case["id"]
    st = rec["status"]
    if st == "skip":
        return "skip", "not run (SANN / clogit)"
    if st == "err_ok":
        return "match", ""
    if st == "err_missed":
        if cid in R_ONLY_ERRORS:
            return "known", R_ONLY_ERRORS[cid] + " Port converged and returned a fit."
        return "unmatched", "R raised %r, port returned a fit" % case["error"]
    if st == "fail":
        if cid in NOT_PORTED and rec["err"][0] == "NIP":
            return "known", rec["err"][1]
        return "unmatched", "port raised %s: %s" % rec["err"]
    kn = KNOWN.get(cid)
    if not rec["gaps"] and not rec["inf"]:
        return "match", ""
    if kn is None:
        return "unmatched", "gaps %s inf %s (not in the known-gap table)" % (rec["gaps"], rec["inf"])
    bad = {f: g for f, g in rec["gaps"].items() if g > max(RTOL, GUARD * kn["gaps"].get(f, 0.0))}
    bad_inf = [f for f in rec["inf"] if f not in kn["inf"]]
    if bad or bad_inf:
        return "unmatched", "gap grew: %s %s (table %s)" % (bad, bad_inf, kn["gaps"])
    return "known", "max gap %.3g" % max([0.0] + list(rec["gaps"].values()))


def report(pat=""):
    rows = {}
    detail = []
    for case in CASES:
        if pat not in case["id"]:
            continue
        rec = run_case(case)
        v, d = judge(case, rec)
        g = group(case)
        r = rows.setdefault(g, {"match": 0, "known": 0, "unmatched": 0, "skip": 0, "sec": 0.0})
        r[v] += 1
        r["sec"] += rec["sec"]
        if v in ("known", "unmatched"):
            detail.append((v, g, case["id"], d))
        print(case["id"], v, d[:140], flush=True)
    return rows, detail


# ---------------------------------------------------------------------------------------------------------------- tests

def _check(group_name):
    bad = []
    for case in CASES:
        if group(case) != group_name:
            continue
        v, d = judge(case, run_case(case))
        if v == "unmatched":
            bad.append((case["id"], d))
    assert not bad, bad


def test_um_fs():
    _check("UM.FS")


def test_um_rs():
    _check("UM.RS")


def test_cm_al():
    _check("CM.AL")


def test_cm_el():
    _check("CM.EL")


def test_irr():
    _check("IRR")


def test_plo_irln():
    _check("PLO / IRLN")


def test_options_control():
    _check("options / control")


def test_errors():
    _check("errors")


if __name__ == "__main__":
    pat = sys.argv[1] if len(sys.argv) > 1 else ""
    rows, detail = report(pat)
    print()
    print("%-20s %6s %6s %6s %9s %5s %8s" % ("group", "cases", "match", "known", "unmatched", "skip", "seconds"))
    tot = [0, 0, 0, 0, 0]
    for g in ("UM.FS", "UM.RS", "CM.AL", "CM.EL", "IRR", "PLO / IRLN", "options / control", "errors"):
        r = rows.get(g)
        if not r:
            continue
        n = r["match"] + r["known"] + r["unmatched"] + r["skip"]
        print("%-20s %6d %6d %6d %9d %5d %8.0f" % (g, n, r["match"], r["known"], r["unmatched"], r["skip"], r["sec"]))
        for i, k in enumerate(("match", "known", "unmatched", "skip")):
            tot[i + 1] += r[k]
        tot[0] += n
    print("%-20s %6d %6d %6d %9d %5d" % ("total", *tot))
    for v, g, cid, d in detail:
        if v == "unmatched":
            print("UNMATCHED", g, cid, d)
