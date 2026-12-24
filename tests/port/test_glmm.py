# SPDX-License-Identifier: GPL-2.0-or-later
"""rma_glmm() fits against the R oracle (planning/w6/oracle-w6-glmm.json: real R 4.6.0, metafor 5.3.4, lme4, BiasedUrn).

Every oracle case that has a data set (336 rma.glmm cases; the clogit / optimParallel stubs have none) is run on the
port.  Field by field (beta, se, zval, pval, ci, vb, tau2, sigma2, I2, H2, QE.Wld, QE.LRT, QM, fit.stats, ...):

  * default tolerance: relative gap 1e-4 (atol 1e-12 on near-zero values; see test_glmm_cmp.FIELD_ATOL);
  * cases listed in data/glmm_known_gaps.json have a MEASURED gap above that.  They are not hidden: the table is the
    port's measured gap per field, the test fails if a gap grows by more than 1.5 times (regression guard), and
    PROVENANCE-glmm-utilities.md names the cause of each class.  The table was re-measured on 2026-11-30; an entry
    whose field is further from R than in the table of 2026-11-26 says so ("above_table_of_2026-11-26": field ->
    [gap then, gap now]), and an entry whose field was not finite on one side then and is a finite gap now lists
    it under "not_finite_on_one_side_on_2026-11-26";
  * cases whose R call must fail: the port must raise (ValueError, or NotImplementedInPort naming R's message for
    packages the oracle library lacks).  One R error (minqa::newuoa stopped at maxfun) is optimiser non-convergence that the port does not reproduce (its
    own optimiser converges and returns a fit); it is listed in R_ONLY_ERRORS (the six nlminb cases listed there
    before PYFIX19 are now reproduced);
  * not run on purpose: optimizer 'SANN' (stochastic), optimizer 'clogit' (survival package, absent from the port).

Run:  python3 tests/port/test_glmm.py [id-substring]   (prints the table per group; about 7 minutes in full)."""
import json
import math
import platform
import re
import signal
import sys
import time
import warnings

import numpy as np

try:
    import pytest
except ImportError:  # pragma: no cover - the file also runs as a script without pytest
    pytest = None

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import test_glmm_cmp as C  # noqa: E402
from metafor.rma_glmm import rma_glmm  # noqa: E402
from metafor.rma_util import set_na_action  # noqa: E402
from metafor.rma_uni import NotImplementedInPort  # noqa: E402

RTOL = 1e-4
GUARD = 1.5
_O = C.load_oracle()
META = _O["meta"]
DATA = {k: C.to_data(v) for k, v in META["data"].items()}
CASES = [c for c in _O["cases"] if c["fn"] == "rma.glmm" and "dataset" in c]
with open(__file__.rsplit("/", 1)[0] + "/data/glmm_known_gaps.json") as _fh:
    KNOWN = json.load(_fh)
with open(__file__.rsplit("/", 1)[0] + "/data/glmm_known_gaps_cmel_16dec.json") as _fh:
    KNOWN.update({k: v for k, v in json.load(_fh).items() if not k.startswith("_")})

# x86-64 Linux only: 15 UM.FS cases (8 different fits) whose gap there is above the bound that holds on arm64 macOS,
# where the table above was measured.  The second stage of these fits follows lme4's simplex search step by step; a
# difference in the last digits of the deviance sends the search along another path, which ends up to about 1e-5
# (relative) away in the coefficients, and the p-value of a z-value near 4 enlarges that about 18 times.  Example,
# OR.bcg.UM.FS.ML, pval: 5.52e-5 on macOS, 4.28e-4 on Linux (beta 1.3e-5 and 1.7e-5, se 1.6e-5 and 4.0e-5).  The file
# holds, per case and field, the gap measured on Linux on 2026-12-01 next to the macOS value; the bound on Linux is
# 1.5 times the measured gap, as for the table above.  PYFIX20 added three CM.EL ML cases (nlminb on R's integrate()
# objective, PYFIX19), each with its reason in the file: OR.bcg.k2.CM.EL.ML, where the port raises R's nlminb convergence
# error on Linux although R (arm64) and the port on arm64 macOS fit ("port_error": the exact message accepted), and two
# cases whose numDeriv (r = 16) standard-error fields are further from R on Linux than on macOS.
KNOWN_PLATFORM = {}
if sys.platform.startswith("linux") and platform.machine() == "x86_64":
    with open(__file__.rsplit("/", 1)[0] + "/data/glmm_known_gaps_linux_x86_64.json") as _fh:
        KNOWN_PLATFORM = {k: v for k, v in json.load(_fh).items() if not k.startswith("_")}

SKIP = lambda cid: "SANN" in cid or "clogit" in cid   # noqa: E731

# 16 December 2026 (owner ruling, option B of planning/w5/cmel-sheet-16dec/SHEET.md): R's DEFAULT Hessian of the CM.EL ML fit (numDeriv, r = 16) is
# noise limited and R's own other settings contradict it, so the port no longer copies it.  For the 13 CM.EL cases whose stored R value is that
# default, the port is compared with R's own r = 4 Hessian instead (same call; tests/port/oracle_cmel_16dec/make_cmel_r4.R), at the same RTOL and
# with no known-gap allowance; the stored R-default values stay in the oracle, unedited.  The fields the Hessian does not touch are compared as before.
with open(__file__.rsplit("/", 1)[0] + "/oracle_cmel_16dec/oracle-cmel-r4.json") as _fh:
    CMEL_R4 = json.load(_fh)
# Two of the 13 are ill-conditioned fits (tau2 about 5e-4 to 6e-4, condition number of the Hessian 7e3 and 1.5e6): R's own Hessian settings disagree
# with each other by factors of 10 to 400 there (se of the intercept, bcg k = 2: 1.6e-6 at r = 16, 3.7e-3 at r = 4; the port's accurate value, 0.36,
# is the same to 6 digits for integral tolerances 1e-10 to 1e-13 and r = 4 to 8).  There is no R value to compare with; they keep the known-gap
# table of the R default, with the gaps measured on 16 December 2026 added in data/glmm_known_gaps_cmel_16dec.json (new file; the old table is unedited).
CMEL_ILL = {"OR.bcg.btt-2.CM.EL", "OR.bcg.k2.CM.EL.ML"}


def _r4_case(case):
    c = json.loads(json.dumps(case))
    for fld, val in CMEL_R4[case["id"]].items():
        if fld in c["out"]["fields"] and isinstance(val, list):
            c["out"]["fields"][fld]["value"] = val
    return c

# R stops with an optimiser convergence error; the port's optimiser converges and returns a fit.  (Until PYFIX19 six
# nlminb cases of CM.EL were listed here too; the FE / ML fits of CM.EL now run the nlminb translation on R's objective
# and stop with R's message, so they are ordinary error cases.)
R_ONLY_ERRORS = {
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
        na = kw.pop("na_action", None)   # R: options(na.action = ...), rma.glmm has no such argument
        old = set_na_action(na) if na is not None else None
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                out = rma_glmm(**kw)
        finally:
            if na is not None:
                set_na_action(old)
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
        g = C.compare_fit(out, _r4_case(case) if case["id"] in CMEL_R4 and case["id"] not in CMEL_ILL else case)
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
        pe = KNOWN_PLATFORM.get(cid, {}).get("port_error")   # x86-64 Linux: R fits, the port raises R's nlminb error
        if pe is not None and rec["err"][1] == pe:
            return "known", "port raised %r on this platform (%s)" % (pe, KNOWN_PLATFORM[cid]["reason"])
        return "unmatched", "port raised %s: %s" % rec["err"]
    kn = KNOWN.get(cid)
    if not rec["gaps"] and not rec["inf"]:
        return "match", ""
    kp = KNOWN_PLATFORM.get(cid, {}).get("gaps", {})   # measured on this platform (x86-64 Linux), else empty
    if kn is None and not kp:
        return "unmatched", "gaps %s inf %s (not in the known-gap table)" % (rec["gaps"], rec["inf"])
    kn = kn or {"gaps": {}, "inf": []}
    bad = {f: g for f, g in rec["gaps"].items() if g > max(RTOL, GUARD * max(kn["gaps"].get(f, 0.0), kp.get(f, 0.0)))}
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


# Strict xfail on x86-64 Linux (GitHub run 50668623591 and Totoro, 21 and 22 December 2026).  33 option cases (32 with model = "UM.FS", one
# "UM.RS") are the same fit as OR.bcg.UM.FS.ML, which is in data/glmm_known_gaps_linux_x86_64.json with a p-value gap of 4.28e-4, but
# they are not in that table themselves.  Port against R on the same Linux machine: beta 1.3e-9, tau2 3.8e-8, standard error 5.6e-5.
# The standard error comes from glmer's finite-difference Hessian (step 1e-4), which R itself does not reproduce beyond about 5e-5
# (R's own deriv12 at 20 points within 1e-9 of its stopping point: 6.8e-5 spread).  On arm64 macOS the test runs un-marked.
_OPTIONS_LINUX = (lambda f: f) if pytest is None else pytest.mark.xfail(
    sys.platform.startswith("linux") and platform.machine() == "x86_64", strict=True, reason=(
        "33 option cases repeat the fit OR.bcg.UM.FS.ML, whose p-value is 4.28e-4 from the arm64 macOS reference on x86-64 Linux (glmer's "
        "finite-difference Hessian is not reproducible beyond about 5e-5 in R itself), and are not in the Linux table of known gaps"))


@_OPTIONS_LINUX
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
