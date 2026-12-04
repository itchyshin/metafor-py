# SPDX-License-Identifier: GPL-2.0-or-later
"""Coverage of src/metafor/_print.py: the S5 renderers (render_rma_uni, render_confint, render_anova) against R.

Oracle: the print, summary, confint and anova texts that R 5.3-4 wrote for tests/port/test_print_rma.py
(planning/w2/oracle-w2-print.json, capture.output of print()).  _print.render_* is the older text writer; the live one is
print_rma.py.  The renderers handle intercept-only rma.uni fits and the plain confint/anova tables; for moderator and
location-scale fits they either raise NotImplementedInPort or print a different layout, so only the cases listed in
data/cov_print_legacy_ids.json (those where the text equals R's, found by running every oracle case) are asserted,
and the unsupported model types are asserted to raise.
"""
import json
import os
import sys
import warnings

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import test_print_rma as T  # noqa: E402
from metafor import _print as P  # noqa: E402
from metafor import uni_methods as U  # noqa: E402
from metafor.rma_uni import NotImplementedInPort  # noqa: E402

_HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(_HERE, "data", "cov_print_legacy_ids.json")) as fh:
    _IDS = json.load(fh)
_CASES = {p["id"]: p for p in T._PR}


def _kw(a, w):
    kw = {}
    if "digits" in a and w in ("print", "summary"):
        kw["digits"] = T._digits(a["digits"])
    for rname, pname in (("showfit", "showfit"), ("signif.stars", "signif_stars"), ("signif.legend", "signif_legend"),
                         ("num", "num")):
        if rname in a:
            kw[pname] = bool(a[rname])
    return kw


def _render(p):
    w = p["what"]
    a = p["args"] if isinstance(p["args"], dict) else {}
    x = T.M.get_fit(p["fit"])
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        if w == "print":
            return P.render_rma_uni(x, **_kw(a, w))
        if w == "summary":
            kw = _kw(a, w)
            kw["showfit"] = True   # summary() prints the fit statistics
            return P.render_rma_uni(x.summary(), **kw)
        r = getattr(U, w)(x, **T.M.port_args({k: v for k, v in a.items() if k not in ("pdigits", "other")}))
        return (P.render_confint if w == "confint" else P.render_anova)(r)


@pytest.mark.parametrize("cid", _IDS)
def test_legacy_render_equals_r(cid):
    p = _CASES[cid]
    assert T.norm(_render(p)) == T.norm(p["text"])


def test_legacy_ids_cover_every_renderer():
    kinds = {_CASES[i]["what"] for i in _IDS}
    assert kinds == {"print", "summary", "confint", "anova"}
    assert len(_IDS) > 300


def test_unsupported_models_raise():
    x = T.M.get_fit(next(p for p in T._PR if p["id"] == "print-ls_REML")["fit"])
    with pytest.raises(NotImplementedInPort):
        P.render_rma_uni(x)


# ---- small helpers: digits, number formatting, p-values, btt, symnum (R: .get.digits, fmtx, fmtp, .format.btt, symnum) ----

def test_get_digits_forms():
    assert P.get_digits(None, None) == dict.fromkeys(P._DIGIT_NAMES, 4)
    d = P.get_digits(None, 2)
    assert set(d.values()) == {2}
    d = P.get_digits({"est": 3, "p": 5}, None)   # R pmatch: "p" matches "pval"
    assert d["est"] == 3 and d["pval"] == 5 and d["se"] == 4
    d = P.get_digits({"est": 1}, {"se": 7})      # an explicit digits argument overrides the stored vector
    assert d["se"] == 7


def test_fmtx_fmtp_against_r_values():
    # R: formatC(c(-0.714532, 0.0001234, NA), digits = 4, format = "f") -> "-0.7145" "0.0001" "NA"
    assert P.fmtx1(-0.714532348, 4) == "-0.7145"
    assert P.fmtx([0.5, float("nan")], 2)[0] == "0.50"
    # R fmtp: p < .0001 prints "<.0001"; p = .0412 prints "0.0412"
    assert P.fmtp1(0.00001234, 4) == "<.0001"
    assert P.fmtp1(0.0412, 4) == "0.0412"
    assert list(P.fmtp([0.00001234, 0.0412], 4)) == ["<.0001", "0.0412"]   # R: fmtp(c(1.234e-05, .0412), 4)


def test_format_btt_and_symnum():
    assert P.format_btt([2]) == "2"
    assert P.format_btt([2, 3, 4]) == "2:4"        # R: .format.btt gives 2:4 for a run, 1,3 otherwise (R 5.3-4 checked)
    assert P.format_btt([1, 3]) == "1,3"
    # R symnum(c(.0004, .004, .04, .08, .5), cutpoints = c(0,.001,.01,.05,.1,1))
    assert P.symnum([0.0004, 0.004, 0.04, 0.08, 0.5]) == ["***", "**", "*", ".", " "]
