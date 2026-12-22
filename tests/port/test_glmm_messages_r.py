# SPDX-License-Identifier: GPL-2.0-or-later
"""rma_glmm() for measures OR, IRR, PLO and IRLN: the messages of lme4 and of glm.fit() that R passes on.

R gives, through rma.glmm(), the warnings of lme4's checkConv() ("unable to evaluate scaled gradient", "Model
failed to converge with max|grad| = ...", "Hessian is numerically singular", "degenerate Hessian", "Model is nearly
unidentifiable"), the message of vcov() when it falls back to RX, and glm.fit()'s "fitted probabilities numerically
0 or 1 occurred".  Until 22 December 2026 this package gave none of them for these measures (the numbers were R's).

They are given on the path that runs lme4's own arithmetic (default on macOS arm64), where the gradient and the
Hessian are R's; the test runs there only.  The lists are compared in full and in order.

Oracles (R 4.6.0, metafor 5.3-4, lme4 2.0-1, macOS arm64, all made from live R):
tests/port/data/glmm_messages_r534.json (cases glmm_messages_cases.json, script make_glmm_round2_oracle.R),
glmm_round2_r534.json and glmm_umfs_keep00_r534.json.

Run:  python3 -m pytest tests/port/test_glmm_messages_r.py"""
import json
import os
import warnings

import numpy as np
import pytest

from metafor import _glmm_lme4 as L
from metafor.rma_glmm import rma_glmm

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
KINDS = ("unable to evaluate scaled gradient", "Model failed to converge", " Hessian is numerically singular",
         "Model is nearly unidentifiable", "variance-covariance matrix computed from finite-difference Hessian",
         "glm.fit:", "Cannot fit saturated model", "Problem with Hessian check")


def _load(cases, oracle):
    with open(os.path.join(HERE, oracle)) as fh:
        o = json.load(fh)
    with open(os.path.join(HERE, cases)) as fh:
        c = {x["id"]: x for x in json.load(fh)}
    return {k: (c[k], o[k]["warnings"]) for k in c if "error" not in o[k]}


ALL = {}
ALL.update(_load("glmm_messages_cases.json", "glmm_messages_r534.json"))
ALL.update(_load("glmm_round2_cases.json", "glmm_round2_r534.json"))
with open(os.path.join(HERE, "glmm_umfs_keep00_r534.json")) as _fh:
    for _k, _v in json.load(_fh).items():
        if _k != "session":
            _d = {k: (v[0] if k == "measure" else v) for k, v in _v["d"].items()}
            _a = dict(model="UM.FS", drop00=False)
            _a.update({k: v[0] for k, v in dict(_v["a"] or {}).items()})
            _a["measure"] = _d.pop("measure")
            ALL["keep00-" + _k] = (dict(d=_d, a=_a, mods=_d.pop("mods", None)), _v["warnings"])


def _kinds(msgs):
    return [m for m in msgs if m.startswith(KINDS)]


def test_the_oracles_hold_every_kind_of_message():
    r = [m for _, w in ALL.values() for m in _kinds(w)]
    assert len(ALL) >= 60
    for kind in KINDS[:7]:
        assert any(m.startswith(kind) for m in r), kind
    assert sum(m.startswith("Model failed to converge with max|grad|") for m in r) >= 8


@pytest.mark.skipif(not L._EXACT, reason="lme4's messages are given on the exact glmer path (default on macOS arm64) only")
@pytest.mark.parametrize("nm", list(ALL))
def test_messages_equal_r(nm):
    c, r = ALL[nm]
    kw = dict(c["d"])
    kw.update(c["a"])
    if c.get("mods") is not None:
        kw["mods"] = np.array(c["mods"], dtype=float).reshape(-1, 1)
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        rma_glmm(**kw)
    assert _kinds([str(x.message) for x in w]) == _kinds(r)
