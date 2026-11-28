# SPDX-License-Identifier: GPL-2.0-or-later
"""W2: rma_mh() and rma_peto() (all options) against real R metafor 5.3-4.  Oracle: planning/w2/oracle-w2-mhpeto.json
(make-w2-mhpeto.R).  Error cases pass only if the port raises too."""
import os
import sys
import warnings

import numpy as np
import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import w2_common as C  # noqa: E402
from metafor import rma_mh_peto as P  # noqa: E402

_O = C.load("mhpeto")
DATA = _O["meta"]["data"]
OVER = {}   # (case id or "*", field) -> (rtol, atol); documented in PROVENANCE-W2-mhpeto.md
NUM = ("beta", "se", "zval", "pval", "ci.lb", "ci.ub", "vb", "tau2", "I2", "H2", "QE", "QEp", "CO", "COp", "MH", "MHp",
       "BD", "BDp", "TA", "TAp", "yi", "vi", "yi.f", "vi.f", "ni", "ni.f", "level", "add")
INT = ("k", "k.f", "k.yi", "k.pos", "k.eff", "k.all", "p", "parms")


def fit_case(sp):
    dd, kw = C.build_args(sp, DATA)
    fn = P.rma_mh if sp["fn"] == "mh" else P.rma_peto
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return fn(data=dd, **kw)


def check_case(c):
    probs = []
    try:
        f = fit_case(c["spec"])
    except Exception as e:  # noqa
        return [] if "error" in c else ["port raised %s: %s" % (type(e).__name__, str(e)[:200])]
    if "error" in c:
        return ["R raised %r but the port returned a fit" % c["error"][:90]]
    cid = c["id"]
    for nm in INT:
        if c.get(nm) is not None:
            try:
                got_i, exp_i = C.pget(f, nm), c[nm]
                if isinstance(exp_i, float) and np.isnan(exp_i):   # R has NA_integer_ (e.g. k.pos for RR/RD/IRR/IRD)
                    if got_i is not None and not (isinstance(got_i, float) and np.isnan(got_i)):
                        probs.append("%s: %s vs NA" % (nm, got_i))
                    continue
                if int(got_i) != int(exp_i):
                    probs.append("%s: %s vs %s" % (nm, C.pget(f, nm), c[nm]))
            except AttributeError:
                probs.append("%s: missing" % nm)
            except TypeError:
                probs.append("%s: None in port result" % nm)
    for nm in NUM:
        if nm in c and c[nm] is not None:
            try:
                C.cmp_num(cid, nm, C.pget(f, nm), c[nm], probs, OVER)
            except AttributeError:
                probs.append("%s: missing" % nm)
            except Exception as e:  # noqa
                probs.append("%s: %r" % (nm, e))
    for nm in ("measure", "method", "test"):
        if c.get(nm) is not None:
            try:
                if str(C.pget(f, nm)) != c[nm]:
                    probs.append("%s: %r vs %r" % (nm, C.pget(f, nm), c[nm]))
            except AttributeError:
                probs.append("%s: missing" % nm)
    for nm in ("not.na",):
        if c.get(nm) is not None:
            try:
                if [bool(z) for z in C.pget(f, nm)] != [bool(z) for z in (c[nm] if isinstance(c[nm], list) else [c[nm]])]:
                    probs.append("not.na differs")
            except AttributeError:
                probs.append("not.na: missing")
    if c.get("slab") is not None:
        exp = c["slab"] if isinstance(c["slab"], list) else [c["slab"]]
        try:
            if [str(z) for z in f.slab] != exp:
                probs.append("slab: %r vs %r" % (list(f.slab)[:3], exp[:3]))
        except AttributeError:
            probs.append("slab: missing")
    fit = c.get("fit")
    if fit:
        for col in ("ML", "REML"):
            if fit.get(col) is not None:
                try:
                    got = [f.fit_stats[col][r] for r in ("ll", "dev", "AIC", "BIC", "AICc")]
                    C.cmp_num(cid, "fit." + col, got, fit[col], probs, OVER)
                except Exception as e:  # noqa
                    probs.append("fit.%s: %r" % (col, e))
    return probs


_CASES = _O["cases"]


@pytest.mark.parametrize("case", _CASES, ids=[c["id"] for c in _CASES])
def test_mhpeto_case(case):
    probs = check_case(case)
    assert not probs, "%s: %s" % (case["id"], "; ".join(probs))


if __name__ == "__main__":
    bad = 0
    for c in _CASES:
        p = check_case(c)
        if p:
            bad += 1
            print("FAIL", c["id"], "|", "; ".join(p)[:300])
    print("cases", len(_CASES), "failed", bad)
