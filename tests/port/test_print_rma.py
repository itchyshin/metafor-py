# SPDX-License-Identifier: GPL-2.0-or-later
"""printed output (print / summary of rma.uni, rma.ls, rma.mh, rma.peto; predict, confint, anova, leave1out,
ranef, blup prints) must equal R's text character for character.  Oracle: planning/w2/oracle-w2-print.json
(make-w2-print.R, R's capture.output(print(...)))."""
import json
import os
from pathlib import Path
import sys
import warnings

import numpy as np
import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oracle_common as C  # noqa: E402
import test_uni_methods as M  # noqa: E402
from metafor import _mv_optim  # noqa: E402
from metafor import uni_methods as U  # noqa: E402

_O = C.load("print")
_PR = _O["prints"]
TR = M.TRANSF


def _matched_ls_prints():
    # This reference records R's Accelerate backend for the exact BCG values
    # read by the Python harness. Keep other backends on the archived reference.
    if not (_mv_optim._DEFAULT_R_LINALG and _mv_optim._R_LINALG):
        return {}
    path = Path(__file__).with_name("oracle_uni") / "ls-print-identical.json"
    with path.open() as fh:
        reference = json.load(fh)
    if any(M.DATA["bcg"][key] != value for key, value in reference["inputs"].items()):
        return {}
    return {
        case["id"]: case for case in reference["prints"]
        if M.MODELS.get(case["fit"]) == reference["models"][case["fit"]]
    }


_MATCHED_LS_PRINTS = _matched_ls_prints()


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
    ref = _MATCHED_LS_PRINTS.get(p["id"])
    exp = p["text"]
    if ref is not None and all(ref[key] == p[key] for key in ("fit", "what", "args")):
        exp = ref["text"]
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


def test_print_ls_new_inputs():
    """print, summary and two anova prints of nine location-scale fits that no other test uses (ML and REML, z, t and
    knha tests, with and without moderators, two or three scale coefficients; 12 to 40 studies) equal R's text
    character for character (data/pygap4_print_ls_reference.R, R with its default BLAS; R with its reference BLAS
    prints the same text)."""
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "pygap4_print_ls_reference.json")) as fh:
        O = json.load(fh)
    bad = []
    for n, c in O.items():
        s = c["spec"]
        D = {k: np.asarray(v, float) for k, v in c["data"].items()}
        kw = dict(method=s["method"], control=dict(threshold=1e-12, maxiter=1000),
                  scale=dict([("one", np.ones(len(D["yi"])))] + [(q, D[q]) for q in s["scale"].replace("~", "").split("+")]))
        if s.get("mods"):
            kw["mods"] = {q: D[q] for q in s["mods"].replace("~", "").split("+")}
        if s.get("test"):
            kw["test"] = s["test"]
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            f = M.rma_uni(D["yi"], D["vi"], **kw)
            q = f.q
            got = {"print": f.format(), "summary": f.summary().format(),
                   "anova": U.anova(f, att=list(range(1, q + 1))).format(),
                   "anova_Z": U.anova(f, Z=np.array([[1.0] + [0.0] * (q - 1), [1.0] + [1.0] * (q - 1)])).format()}
        for k, v in got.items():
            if norm(v) != norm("\n".join(c[k]) if isinstance(c[k], list) else c[k]):
                bad.append("%s/%s" % (n, k))
    assert not bad, bad


if __name__ == "__main__":
    bad = 0
    for p in _PR:
        pr = check(p)
        if pr:
            bad += 1
            print("FAIL", p["id"], "|", "; ".join(pr)[:200])
    print("prints", len(_PR), "failed", bad)
