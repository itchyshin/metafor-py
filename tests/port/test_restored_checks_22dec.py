# SPDX-License-Identifier: GPL-2.0-or-later
"""Checks that three existing tests no longer make, restored as new tests (22 December 2026).

Since commit 0eb779cd three tests check less than before; they are left as they are and this file adds what was lost.

1. tests/port/test_pyfix18.py: the real stepcon fit of mcd/two and cur/less (selmodel() started from its own start values) is now run only
   on the R-order path.  Off it (arm64 macOS with METAFOR_MV_RLINALG=0; the solnp path is checked only where the oracle was made) the
   real fit was not checked at all.  It is pinned here to the values measured on 22 December 2026, and the old claim, that the real fit
   reaches the constrained optimum found by profiling, is kept as a strict xfail because it does not hold on either path any more.
2. tests/port/test_rma_mv_fit.py::test_error_cases: for sp-SPLIN the port is now run under strict_nlminb().  The default call (with the
   fallback optimiser allowed) is checked here: it stops with R's error text.
3. tests/port/test_print_rma.py::_matched_ls_prints(): when the matched reference (oracle_uni/ls-print-identical.json) does not fit the
   inputs or model specifications of the harness, the helper silently returns fewer cases, or none, and the test falls back to the
   archived text.  Here such a mismatch is an error.

Run:  python3 -m pytest tests/port/test_restored_checks_22dec.py"""
import json
import os
import sys
import warnings

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import test_print_rma as PR  # noqa: E402
import test_pyfix18 as P18  # noqa: E402
import test_rma_mv_fit as MVF  # noqa: E402
import test_uni_methods as M  # noqa: E402
from metafor import _mv_optim  # noqa: E402

R_ORDER = bool(_mv_optim._DEFAULT_R_LINALG and _mv_optim._R_LINALG)


# ---- 1. the real stepcon fit off the R-order path ------------------------------------------------------------------------------------

# The port's own results on arm64 macOS with METAFOR_MV_RLINALG=0 (22 December 2026): log-likelihood and the two equal deltas.  They are a
# record of the port, not of R.  For comparison, R's log-likelihood with Accelerate / with the reference BLAS / at the profile optimum:
# mcd/two 6.370644946742331 / 6.370582567272017 / 6.371181649191696, cur/less 8.722151913155136 / 8.722958984417659 / 8.786064138106905.
# So off the R-order path the port's mcd/two fit is 2.0e-3 below both of R's end points; its cur/less fit lies between them.
OFF_PATH_FIT = {"mcd/two": (6.36857436363594, 0.9761633171995295, 0.976163317278447),
                "cur/less": (8.722757295844184, 0.99827839398315, 0.9982783950072371)}
_ONLY_OFF_PATH = pytest.mark.skipif(not P18.BITWISE or _mv_optim._R_LINALG, reason=(
    "runs on arm64 macOS with METAFOR_MV_RLINALG=0 only: the solnp path is platform-fragile, and on the R-order path "
    "tests/port/test_pyfix18.py checks the real fit"))


@_ONLY_OFF_PATH
@pytest.mark.parametrize("cid", sorted(OFF_PATH_FIT))
def test_stepcon_real_fit_off_the_r_order_path(cid):
    ll, d1, d2 = OFF_PATH_FIT[cid]
    fitted = P18._stepcon_py(cid)
    assert abs(fitted.ll - ll) <= 1e-7 * abs(ll)                       # the bounds test_pyfix18.py uses on the R-order path
    assert abs(fitted.delta[1] - d1) <= 1e-4 and abs(fitted.delta[2] - d2) <= 1e-4
    assert fitted.ll < P18.O["profile"][cid]["ll"]                     # never above the constrained optimum


@_ONLY_OFF_PATH
@pytest.mark.xfail(strict=True, reason=(
    "the check of 0eb779cd: the real fit reaches the constrained optimum found by profiling.  It no longer holds: the fit stops 2.6e-3 "
    "(mcd/two) and 6.3e-2 (cur/less) below it in log-likelihood, as R's own fits do (5.4e-4 to 6.4e-2 below)"))
@pytest.mark.parametrize("cid", sorted(OFF_PATH_FIT))
def test_stepcon_real_fit_reaches_the_profile_optimum(cid):
    fitted, prof = P18._stepcon_py(cid), P18.O["profile"][cid]
    assert abs(fitted.ll - prof["ll"]) <= 1e-7 * abs(prof["ll"])
    assert abs(fitted.delta[1] - prof["d"]) <= 1e-4 and abs(fitted.delta[2] - prof["d"]) <= 1e-4


# ---- 2. sp-SPLIN with the default optimiser rule ----------------------------------------------------------------------------------------

def test_sp_splin_default_call_stops_with_rs_error():
    case = MVF.CASES["sp-SPLIN"]
    assert case["error"] == "Optimizer (nlminb) did not achieve convergence (convergence = 1)."      # R 5.3-4
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        with pytest.raises(ValueError) as e:
            MVF.fit_spec(case["spec"])                                 # no strict_nlminb(): the fallback optimiser is allowed
    assert str(e.value) == case["error"]


# ---- 3. the matched location-scale print reference fits the harness ----------------------------------------------------------------------

def _reference():
    with open(os.path.join(HERE, "oracle_uni", "ls-print-identical.json")) as fh:
        return json.load(fh)


def test_matched_ls_print_reference_fits_the_harness():
    ref = _reference()
    assert ref["prints"], "the matched reference holds no print"
    for key, value in ref["inputs"].items():                           # a difference here makes _matched_ls_prints() return {}
        assert M.DATA["bcg"][key] == value, "input %r of the matched reference differs from the harness data" % key
    ids = [case["id"] for case in ref["prints"]]
    assert len(set(ids)) == len(ids)
    for case in ref["prints"]:                                         # a difference here drops the case without a word
        assert case["fit"] in ref["models"] and case["fit"] in M.MODELS, case["id"]
        assert M.MODELS[case["fit"]] == ref["models"][case["fit"]], "model %r differs from the harness" % case["fit"]
    by_id = {p["id"]: p for p in PR._PR}
    for case in ref["prints"]:                                         # every matched print belongs to a case the print test runs
        assert case["id"] in by_id, case["id"]
        for key in ("fit", "what", "args"):                            # check() of test_print_rma.py ignores the matched text otherwise
            assert by_id[case["id"]][key] == case[key], "%s: %r differs from the archived case" % (case["id"], key)


def test_matched_ls_prints_are_all_used_on_the_r_order_path_and_none_off_it():
    ref = _reference()
    want = {case["id"]: case for case in ref["prints"]} if R_ORDER else {}
    assert PR._MATCHED_LS_PRINTS == want


def test_a_mismatch_in_the_matched_reference_is_seen(monkeypatch):
    # the check above is not vacuous: one changed input value, or one changed model specification, must fail it
    ref = _reference()
    data = dict(M.DATA["bcg"])
    data["yi"] = [v + (1e-12 if i == 0 else 0.0) for i, v in enumerate(data["yi"])]
    monkeypatch.setitem(M.DATA, "bcg", data)
    with pytest.raises(AssertionError, match="input 'yi'"):
        test_matched_ls_print_reference_fits_the_harness()
    monkeypatch.undo()
    fit = ref["prints"][0]["fit"]
    monkeypatch.setitem(M.MODELS, fit, dict(M.MODELS[fit], changed=True) if isinstance(M.MODELS[fit], dict) else None)
    with pytest.raises(AssertionError, match="differs from the harness"):
        test_matched_ls_print_reference_fits_the_harness()
