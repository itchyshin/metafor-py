# SPDX-License-Identifier: GPL-2.0-or-later
"""rma_mv(): great-circle distances (dist="gcd"), a character inner variable in the spatial structures, and
predict() for struct "GEN" / "GDIAG", against R metafor 5.3-4 with sp::spDists(longlat=TRUE)
(oracle_pygap3/mv_structs.json, make_mv_structs.R; simulated data only).

Tolerances: distances rtol 1e-13; fits rtol 1e-5 on the estimates (the spatial range is weakly identified in these
small data sets and nlminb stops on the change of the objective) and atol 1e-8 on the log-likelihood; predicted values
of the GEN / GDIAG fits rtol 1e-6.  Printed predictions: R's text, numbers within one unit of the last digit.
Run: python tests/port/test_mv_structs.py   (also collected by pytest)."""
import json
import os
import sys
import warnings

import numpy as np

import metafor as mf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from test_ls_options import close, num, text_matches  # noqa: E402

O = json.load(open(os.path.join(HERE, "oracle_pygap3", "mv_structs.json")))
SP = {k: np.array(v) for k, v in O["sp"].items()}
GEN = {k: np.array(v) for k, v in O["gen"].items()}

CALLS = {
    "gcd-SPEXP": dict(random="~ lon + lat | grp", struct="SPEXP", dist="gcd"),
    "gcd-SPGAU-ML": dict(random="~ lon + lat | grp", struct="SPGAU", dist="gcd", method="ML"),
    "char-SPEXP": dict(random="~ site | grp", struct="SPEXP"),
    "char-SPLIN-man": dict(random="~ site | grp", struct="SPLIN", dist="manhattan"),
    "dist-unknown": dict(random="~ lon + lat | grp", struct="SPEXP", dist="geodesic"),
}


def fit(cid):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return mf.rma_mv("yi", "vi", data=SP, **CALLS[cid])


def test_gcd_distances_match_sp():
    m = sys.modules["metafor.rma_mv"]
    D = m._gcd_matrix(np.column_stack([SP["lon"], SP["lat"]])[:6].astype(float))
    assert np.allclose(D, np.array(O["gcd_matrix"], dtype=float), rtol=1e-13, atol=1e-9)
    assert (np.diag(D) == 0).all()


def _check_fit(cid):
    e = O["cases"][cid]
    if "error" in e:
        try:
            fit(cid)
        except Exception as err:  # noqa: BLE001
            assert str(err) == e["error"], (cid, str(err))
            return
        raise AssertionError("%s: R stops with %r" % (cid, e["error"]))
    r = fit(cid)
    ll = float(r.fit_stats["ML" if r.method == "ML" else "REML"]["ll"])
    assert abs(ll - float(num(e["ll"])[0])) < 1e-8, (cid, ll, e["ll"])
    for nm in ("beta", "se", "tau2", "rho", "QE"):
        assert close(getattr(r, nm), e[nm], 1e-5), (cid, nm, getattr(r, nm), e[nm])


def test_gcd_fits():
    for cid in ("gcd-SPEXP", "gcd-SPGAU-ML", "dist-unknown"):
        _check_fit(cid)


def test_character_inner_variable_in_spatial_structures():
    for cid in ("char-SPEXP", "char-SPLIN-man"):
        _check_fit(cid)


def test_predict_gen_gdiag():
    P = O["predict"]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        g1 = mf.rma_mv("yi", "vi", random="~ x | study", struct="GEN", data=GEN)
        g2 = mf.rma_mv("yi", "vi", mods="~ x", random="~ x | study", struct="GEN", data=GEN)
        g3 = mf.rma_mv("yi", "vi", mods="~ x", random="~ x | study", struct="GDIAG", data=GEN, test="t")
        got = {"gen_int": mf.predict(g1), "gen_mods": mf.predict(g2), "gen_newmods": mf.predict(g2, newmods=[-1, 0, 2]),
               "gdiag_mods": mf.predict(g3), "gdiag_newmods": mf.predict(g3, newmods=0.5, level=90),
               "gen_transf": mf.predict(g2, newmods=[0, 1], transf=np.exp)}
    for key, p in got.items():
        e = P[key]
        for nm in ("pred", "se", "ci.lb", "ci.ub"):
            assert close(getattr(p, nm.replace(".", "_")), e[nm], 1e-6), (key, nm)
        # R drops the prediction interval for these structures
        assert "pi.lb" not in e["names"] and not hasattr(p, "pi_lb") and not hasattr(p, "cr_lb"), key
        t = text_matches(p, e["print"], 1e-6)
        assert not t, (key, t)


if __name__ == "__main__":
    fails = 0
    for name, fn in list(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print("PASS", name)
            except Exception as err:  # noqa: BLE001
                fails += 1
                print("FAIL", name, repr(err)[:1800])
    sys.exit(1 if fails else 0)
