# SPDX-License-Identifier: GPL-2.0-only
"""Every transf_* function at infinite, missing and extreme input, against R metafor 5.3-4.

20 inputs (scalars and two vectors) for each of the 58 functions, with four ``targs`` variants for the integral and
mode versions: 2060 calls.  Values, errors and whether a warning is given are compared with
``oracle_round2_post/transf_r.out`` (script ``transf.R``).
"""
import inspect
import math
import os
import warnings

import numpy as np
import pytest

import metafor as mf

inf, nan = np.inf, np.nan
XS = dict(pinf=inf, ninf=-inf, nan=nan, na=nan, zero=0.0, one=1.0, mone=-1.0, half=0.5, mhalf=-0.5, two=2.0, mtwo=-2.0,
          big=1e308, mbig=-1e308, tiny=1e-320, e3=1000.0, me3=-1000.0, e2=40.0, me2=-40.0,
          vec=np.array([-inf, -1, 0, 0.3, 1, inf, nan]), vec2=np.array([0.2, nan, 0.9]))
RV = {}
for _ln in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "oracle_round2_post", "transf_r.out")):
    _f = _ln.rstrip("\n").split("\t")
    RV[_f[0]] = (_f[1].strip(), len(_f) > 2 and _f[2].strip() == "W")


def _variants(fn):
    a = list(inspect.signature(getattr(mf, fn)).parameters)
    extra = {}
    if "targs" in a:
        if fn == "transf_ipft_hm":
            extra = dict(targs=dict(ni=[10, 20, 35]))
        elif fn == "transf_dtomd":
            extra = dict(targs=dict(sd=2))
        else:
            extra = [dict(targs=dict(tau2=0.5)), dict(targs=dict(tau2=0)), dict(targs=dict(tau2=4)),
                     dict(targs=dict(tau2=0.5, lower=-2, upper=3))]
    for nm, val in (("ni", dict(ni=20)), ("ti", dict(ti=20)), ("n1i", dict(n1i=12, n2i=20)), ("pc", dict(pc=0.3)),
                    ("pi", dict(pi=0.3))):
        if nm in a:
            extra = val
    return extra if isinstance(extra, list) else [extra]


FNS = sorted(n for n in dir(mf) if n.startswith("transf_"))
CASES = [(fn, xn, vi) for fn in FNS for xn in XS for vi in range(1, len(_variants(fn)) + 1)]


def test_same_set_of_calls_as_r():
    assert sorted("%s.%s.%d" % (fn.replace("_", "."), xn, vi) for fn, xn, vi in CASES) == sorted(RV)


@pytest.mark.parametrize("fn", FNS)
def test_transf_at_extreme_input(fn):
    bad = []
    for xn, x in XS.items():
        for vi, e in enumerate(_variants(fn), 1):
            tag = "%s.%s.%d" % (fn.replace("_", "."), xn, vi)
            ref, rwarn = RV[tag]
            with warnings.catch_warnings(record=True) as w:
                warnings.simplefilter("always")
                try:
                    got = np.atleast_1d(np.asarray(getattr(mf, fn)(x, **e), float)).ravel()
                except Exception as ex:
                    got = "ERROR: " + str(ex)
            if ref.startswith("ERROR"):
                if not isinstance(got, str):
                    bad.append((tag, "R stops", got))
                continue
            if isinstance(got, str):
                bad.append((tag, ref, got))
                continue
            r = [nan if t in ("NA", "NaN") else float(t) for t in ref.split()]
            ok = len(r) == len(got) and all(
                (math.isnan(b) and math.isnan(a)) or a == b or
                (math.isfinite(a) and math.isfinite(b) and abs(a - b) <= 1e-10 * abs(b)) for a, b in zip(got, r))
            if not ok:
                bad.append((tag, ref, got))
            elif bool(w) != rwarn:
                bad.append((tag, "warning in R: %s" % rwarn, [str(i.message) for i in w]))
    assert not bad, bad
