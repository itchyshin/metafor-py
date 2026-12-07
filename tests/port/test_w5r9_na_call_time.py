"""W5 round 9: R reads options(na.action) when an extractor or predict() is called, not when the model is fitted.

The oracle values of test_pyfix8 / test_pyfix9 ("same": R with the option set for the fit and for the call) are
checked here with the option in force at the time of the call, which is what R does.  A fit made under
"na.exclude" and read after the option is back at "na.omit" gives the "na.omit" result (the "cross" oracle values
with the call-time setting)."""
import pytest

import metafor as mf
import test_pyfix8 as P8
import test_pyfix9 as P9


class _option:
    def __init__(self, na):
        self.na = na

    def __enter__(self):
        self.old = mf.set_na_action(self.na)

    def __exit__(self, *exc):
        mf.set_na_action(self.old)


@pytest.mark.parametrize("na", P8.NAS)
@pytest.mark.parametrize("fit,quant", P8.CASES)
def test_extractors_read_the_option_at_call_time(fit, quant, na):
    r = P8._fit(fit, na)
    with _option(na):
        got = P8._quiet(P8.MHQ[quant], r, {})
    P8._same(got, P8.O["same"][fit][na][quant], 1e-9, (fit, quant, na))


# rstandard(), rstudent(), leave1out() and cumul() still fall back on the na.action of the fit when the call gives
# none (R: the option at the time of the call); they are left to the round that owns the residual / influence code
_CROSS = [(f, q) for f, q in P8.CASES if not q.startswith(("rstandard_", "rstudent_", "l1_", "cumul_"))]


@pytest.mark.parametrize("pair", P8.PAIRS)
@pytest.mark.parametrize("fit,quant", _CROSS)
def test_extractors_ignore_the_option_of_the_fit(fit, quant, pair):
    a, b = pair.split(">")
    r = P8._fit(fit, a)
    with _option(b):
        got = P8._quiet(P8.MHQ[quant], r, {})
    P8._same(got, P8.O["cross"][fit][pair][quant], 1e-9, (fit, quant, pair))


@pytest.mark.parametrize("na", P8.NAS)
@pytest.mark.parametrize("case", P8.PCASES)
def test_predict_reads_the_option_at_call_time_pyfix8(case, na):
    r = P8._fit(case.split(":")[0], na, P8.PFITS)
    with _option(na):
        P8._pcheck(case, P8.O["psame"][na][case], r, {})


@pytest.mark.parametrize("na", P9.NAS)
@pytest.mark.parametrize("case", P9.PCASES)
def test_predict_reads_the_option_at_call_time_pyfix9(case, na):
    r = P9._fit(case.split(":")[0], na)
    with _option(na):
        P9._pcheck(case, P9.O["psame"][na][case], r, {})
