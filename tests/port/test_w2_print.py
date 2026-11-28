# SPDX-License-Identifier: GPL-2.0-or-later
"""W2: printed output (print / summary of rma.uni, rma.ls, rma.mh, rma.peto; predict, confint, anova, leave1out,
ranef, blup prints) must equal R's text character for character.  Oracle: planning/w2/oracle-w2-print.json
(make-w2-print.R, R's capture.output(print(...)))."""
import os
import sys
import warnings

import numpy as np
import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import w2_common as C  # noqa: E402
import test_w2_methods as M  # noqa: E402
from metafor import uni_methods as U  # noqa: E402

_O = C.load("print")
_PR = _O["prints"]
TR = M.TRANSF


def _digits(v):
    if isinstance(v, dict):
        return {k: (int(z) if not isinstance(z, list) else z) for k, z in v.items()}
    if isinstance(v, list):
        if len(v) == 10:
            # representation fix: the oracle JSON dropped the names of the named vector in make-w2-print.R
            # (est, se, test, pval, ci, var, ll, I2, tau, ci); R's pmatch keeps the first 'ci' and ignores
            # ll, I2, tau and the duplicate ci.
            return dict(est=v[0], se=v[1], test=v[2], pval=v[3], ci=v[4], var=v[5])
        return [int(z) for z in v]
    return int(v)


def render(p):
    x = M.get_fit(p["fit"])
    a = p["args"] if isinstance(p["args"], dict) else {}
    what = p["what"]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        if what == "print":
            kw = {}
            if "digits" in a:
                kw["digits"] = _digits(a["digits"])
            if "showfit" in a:
                kw["showfit"] = bool(a["showfit"])
            if "signif.stars" in a:
                kw["signif_stars"] = bool(a["signif.stars"])
            if "signif.legend" in a:
                kw["signif_legend"] = bool(a["signif.legend"])
            if "num" in a:
                kw["num"] = bool(a["num"])
            return x.format(**kw)
        if what == "summary":
            s = x.summary(digits=_digits(a["digits"])) if "digits" in a and not isinstance(a["digits"], (list, dict)) else x.summary()
            kw = {}
            if "digits" in a:
                kw["digits"] = _digits(a["digits"])
            if "signif.stars" in a:
                kw["signif_stars"] = bool(a["signif.stars"])
            if "signif.legend" in a:
                kw["signif_legend"] = bool(a["signif.legend"])
            return s.format(**kw)
        kw = M.port_args({k: v for k, v in a.items() if k not in ("pdigits", "other")})
        if isinstance(a.get("transf"), str):
            kw["transf"] = a["transf"]   # R was given the string "exp" (not a function); keep it as a string
        if what in ("predict", "predict_digits"):
            r = U.predict(x, **kw)
        elif what == "confint":
            r = U.confint(x, **kw)
        elif what == "anova":
            r = U.anova(x, **kw)
        elif what == "anova_lrt":
            r = U.anova(x, M.get_fit(a["other"]))
        elif what == "leave1out":
            r = U.leave1out(x, **kw)
        elif what == "ranef":
            r = U.ranef(x)
        elif what == "blup":
            r = U.blup(x)
        else:
            raise KeyError(what)
        d = {"digits": _digits(a["pdigits"])} if "pdigits" in a else {}
        return r.format(**d) if hasattr(r, "format") else str(r)


def norm(s):
    return "\n".join(z.rstrip() for z in s.rstrip("\n").split("\n")).strip("\n")


def check(p):
    exp = p["text"]
    try:
        got = render(p)
    except Exception as e:  # noqa
        return [] if exp.startswith("ERROR") else ["port raised %s: %s" % (type(e).__name__, str(e)[:160])]
    if exp.startswith("ERROR"):
        return ["R errored (%s) but the port printed" % exp[:60]]
    if norm(got) != norm(exp):
        return ["text differs"]
    return []


@pytest.mark.parametrize("p", _PR, ids=[p["id"] for p in _PR])
def test_print_case(p):
    probs = check(p)
    assert not probs, "%s: %s" % (p["id"], probs)


if __name__ == "__main__":
    bad = 0
    for p in _PR:
        pr = check(p)
        if pr:
            bad += 1
            print("FAIL", p["id"], "|", "; ".join(pr)[:200])
    print("prints", len(_PR), "failed", bad)
