"""metafor._nlopt (NLopt 2.10.1 NLOPT_LN_BOBYQA behind nloptr 2.2.1) against nloptr::nloptr in R 4.6.0: every call of the
objective, in order, and the returned fields, bit for bit.

Oracles (new files, written by R):
* tests/nlopt_r_oracle.json (tests/nlopt_make_oracle.R): test functions with default and non-default options (stopping by
  ftol_rel, ftol_abs, xtol_rel, xtol_abs, stopval, maxeval), bounds, constant and two-valued objectives, and objectives that
  return 1e300, 1e200 scale values, NaN or Inf beyond a barrier (the failure modes of .ll.rma.mv; several reach NLopt's
  RESCUE), plus the error messages of nloptr's own checks before NLopt starts.
* tests/nlopt_r_rma_mv.json (tests/nlopt_make_rma_mv.R): the calls of .ll.rma.mv made by nloptr inside
  rma.mv(yi, vi, random = ~ 1 | district/school, data = dat.konstantopoulos2011, control = list(optimizer = "nloptr")),
  fed back here by look-up so the optimiser is tested alone.

The routine is plain double arithmetic (no BLAS, no fused multiply-add in R's build), so the comparison is exact on every platform.
"""
import json
import math
import os

import numpy as np
import pytest

from metafor import _nlopt as N

HERE = os.path.dirname(__file__)
_O = json.load(open(os.path.join(HERE, "nlopt_r_oracle.json")))
CASES = _O["cases"]
ERRORS = _O["errors"]
KON = json.load(open(os.path.join(HERE, "nlopt_r_rma_mv.json")))["kon_default"]


def _num(v):
    return {"NaN": math.nan, "Inf": math.inf, "-Inf": -math.inf}.get(v, v) if isinstance(v, str) else float(v)


def _vec(v):
    if v is None:
        return None
    return np.array([_num(a) for a in np.atleast_1d(v)], dtype=float) if isinstance(v, list) else np.array([_num(v)])


def _calls(case):
    return [[_num(a) for a in row] for row in case["calls"]]


def _opts(o):
    return {k: (_vec(v) if isinstance(v, list) else _num(v)) for k, v in o.items()}


def _bits(a):
    return np.asarray(a, dtype=float).view(np.int64)


def _replay(rows, n):
    """An objective that returns R's value for each call and records whether the argument is R's, bit for bit."""
    st = dict(i=0, bad=None)

    def f(x):
        i = st["i"]
        st["i"] += 1
        if i >= len(rows):
            st["bad"] = st["bad"] or ("extra call", i)
            return 0.0
        if st["bad"] is None and not np.array_equal(_bits(x), _bits(rows[i][:n])):
            st["bad"] = ("call differs", i, np.asarray(x, float) - np.asarray(rows[i][:n]))
        return rows[i][n]
    return f, st


@pytest.mark.parametrize("name", sorted(CASES))
def test_nloptr_bobyqa_is_rs(name):
    c = CASES[name]
    x0 = _vec(c["x0"])
    n = len(x0)
    rows = _calls(c)
    f, st = _replay(rows, n)
    r = N.nloptr_bobyqa(x0, f, _vec(c.get("lb")), _vec(c.get("ub")), _opts(c["opts"]))
    assert st["bad"] is None, st["bad"]
    assert st["i"] == len(rows)
    assert r["status"] == c["status"]
    assert r["iterations"] == c["iterations"]
    assert _bits(r["objective"]) == _bits(_num(c["objective"]))
    assert np.array_equal(_bits(r["solution"]), _bits(_vec(c["solution"])))


def test_cases_cover_rescue_and_every_stop():
    """The oracle cases reach NLopt's RESCUE and each stopping rule (R's status 1 to 5), so the comparison above covers them.
    RESCUE is reached by the unbounded linear objectives (lin01 to lin07), where the iterates grow to about 1e77, NaN spreads
    through the model and kopt becomes 0, an out-of-range subscript in the C code that the port reproduces (module docstring);
    lin02 to lin05 and lin07 differed from R before that was done."""
    seen = {"rescue_": 0}
    orig = N.rescue_

    def spy(*a):
        seen["rescue_"] += 1
        return orig(*a)
    N.rescue_ = spy
    try:
        for c in CASES.values():
            x0 = _vec(c["x0"])
            f, _ = _replay(_calls(c), len(x0))
            N.nloptr_bobyqa(x0, f, _vec(c.get("lb")), _vec(c.get("ub")), _opts(c["opts"]))
    finally:
        N.rescue_ = orig
    assert seen["rescue_"] > 0
    assert {c["status"] for c in CASES.values()} >= {1, 2, 3, 4, 5}


@pytest.mark.parametrize("name", sorted(ERRORS))
def test_nloptr_checks_before_nlopt_are_rs(name):
    spec = dict(x0_below_lb=([0, 0], dict(lb=[1, -1]), "quad"), x0_above_ub=([0, 0], dict(ub=[1, -1]), "quad"),
                x0_na=([math.nan, 0], {}, "quad"), f_nan_at_x0=([0, 0], {}, "nan"), f_na_at_x0=([1, 1], {}, "nan"))[name]
    x0, kw, kind = spec
    calls = []

    def f(x):
        calls.append(1)
        return math.nan if kind == "nan" else float(np.sum(np.asarray(x) ** 2))
    with pytest.raises(ValueError) as e:
        N.nloptr_bobyqa(np.array(x0, float), f, kw.get("lb"), kw.get("ub"), dict(ftol_rel=1e-8))
    assert str(e.value) == ERRORS[name]["message"]
    assert len(calls) == ERRORS[name]["calls"]


def test_kon_objective_calls_are_rs():
    """The 53 calls of .ll.rma.mv that R's nloptr makes for the Konstantopoulos fit: reproduced from R's own values."""
    rows = [[_num(a) for a in r] for r in KON["calls"]]
    n = len(rows[0]) - 1
    f, st = _replay(rows, n)
    x0 = np.array(rows[0][:n])
    r = N.nloptr_bobyqa(x0, f, None, None, dict(ftol_rel=1e-8))
    assert st["bad"] is None and st["i"] == len(rows) == 53
    assert r["status"] == KON["nloptr"]["status"] == 3
    assert r["iterations"] == KON["nloptr"]["iterations"]
    assert np.array_equal(_bits(r["solution"]), _bits(_vec(KON["nloptr"]["solution"])))
