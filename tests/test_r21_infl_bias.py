"""regtest(model = "lm") against R 5.3-4 (tests/oracle_r21_infl_bias/regtest_lm.json, made by r21_infl_bias_make_oracle.R).

R fits lm(yi ~ 0 + X, weights = 1/vi) with LINPACK (lm.wfit -> Cdqrls: dqrdc2 / dqrsl) and summary.lm takes the standard errors from chol2inv() of the R factor.
With every yi equal the slope and its statistic are rounding errors, so the printed z of R can only be reproduced by the same arithmetic (a normal-equations solve
gives another number: the old port gave z = 1.19 where R gives -1.54).  R also stops, with the text of its C code, when a weight is not finite (vi = 0)."""
import json
import pathlib
import platform
import sys

import numpy as np
import pytest

import metafor as mf

ORA = json.loads((pathlib.Path(__file__).parent / "oracle_r21_infl_bias" / "regtest_lm.json").read_text())
DATA = ORA["data"]
CASES = {c["id"]: c for c in ORA["cases"]}


def rel(a, b):
    return abs(a - b) <= 1e-12 + 1e-10 * abs(b)


# eq6 (k = 6, all yi equal): R's z is a ratio of rounding errors that also depends on the BLAS R links (vecLib's ddot and a fused daxpy gave R's digits; the
# reference BLAS gives others).  Under the agreed 1e-12 jitter R's own z moves by up to 3.09 (eq6/sei) and 2.71 (eq6/vi), more than the gap of 0.57 and 0.31:
# rule R1, evidence py-infl-bias-14dec/work/jit/jit_eq.json.  These two cases are recorded as an expected failure, not matched.
R1_EQ6 = {"eq6/sei", "eq6/vi"}


# Strict xfail off arm64 macOS (owner ruling of 21 Dec 2026): ids, reasons and evidence in tests/port/XFAIL-OFF-ARM64-21dec.md.
_ARM64_MAC = sys.platform == "darwin" and platform.machine().lower() in ("arm64", "aarch64")
# eq10 (k = 10, all yi equal, as eq6): R's z is a ratio of rounding errors; the port reproduces R's digits on arm64 macOS only.
EQ10_OFF_ARM64 = {"eq10/sei", "eq10/vi", "eq10/ninv", "eq10/sqrtninv"}
_EQ10 = pytest.mark.xfail(not _ARM64_MAC, strict=True, reason=(
    "reference recorded from R on arm64 macOS (vecLib ddot, fused daxpy); with every yi equal the slope's z is a ratio of rounding "
    "errors, and the rounding of x86-64 gives another number (eq10/vi: -1.278 vs R -1.687)"))


@pytest.mark.parametrize("cid", [pytest.param(k, marks=pytest.mark.xfail(reason="R1: R's own z is rounding noise (jit_eq.json)", strict=True) if k in R1_EQ6
                                              else _EQ10 if k in EQ10_OFF_ARM64 else ())
                                 for k, c in CASES.items() if "error" not in c])
def test_regtest_lm_values(cid):
    c = CASES[cid]
    d = DATA[c["d"]]
    r = mf.regtest(np.array(d["yi"]), vi=np.array(d["vi"]), ni=np.array(d["ni"]), model="lm", predictor=c["predictor"], ret_fit=True)
    if c["zval"] is None:       # k = 2: no residual degrees of freedom, R's statistics are NaN
        assert np.isnan(r.zval) and np.isnan(r.pval)
        return
    assert rel(r.zval, c["zval"]), (cid, r.zval, c["zval"])
    assert rel(r.pval, c["pval"]), (cid, r.pval, c["pval"])
    assert r.dfs == c["dfs"]
    if c["est"] is not None:
        assert rel(r.est, c["est"]) and rel(r.ci_lb, c["ci.lb"]) and rel(r.ci_ub, c["ci.ub"]), cid
    fit = r.fit
    assert np.allclose(fit["coef"], c["coef"], rtol=1e-10, atol=1e-12)
    assert all(rel(a, b) for a, b in zip(fit["se"], c["se"])), (cid, list(fit["se"]), c["se"])
    assert all(rel(a, b) for a, b in zip(fit["t"], c["t"])), (cid, list(fit["t"]), c["t"])


@pytest.mark.parametrize("cid", [k for k, c in CASES.items() if "error" in c])
def test_regtest_lm_stops_on_a_zero_variance_as_r(cid):
    c = CASES[cid]
    d = DATA[c["d"]]
    with pytest.raises(Exception) as ei:
        mf.regtest(np.array(d["yi"]), vi=np.array(d["vi"]), ni=np.array(d["ni"]), model="lm", predictor=c["predictor"])
    assert str(ei.value) == c["error"]
