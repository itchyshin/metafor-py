# SPDX-License-Identifier: GPL-2.0-or-later
"""control hesspack="pracma" (pracma::hessian in place of numDeriv::hessian) for location-scale models, selection
models and rma_mv(cvvc=), and R's messages for hesspack="calculus" (not installed) and for an unknown name, against
R metafor 5.3-4 with pracma (oracle_pygap3/hesspack.json, make_hesspack.R; dat.bcg, dat.berkey1998).

pracma::hessian() itself: rtol 1e-9 on a test function (central differences, same order of operations).
Model results: the Hessian is taken at the optimum that the optimizer found, which agrees with R's to about 1e-8,
and the differences divide the rounding noise of the likelihood by h^2 (h = 1.2e-4 by default), so the variances are
held to rtol 1e-4 (largest gap measured on arm64 macOS: see PYGAP3-core.md).
Run: python tests/port/test_hesspack.py   (also collected by pytest)."""
import json
import os
import sys
import warnings

import numpy as np

import metafor as mf
from metafor import _numderiv

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from test_ls_options import close, num  # noqa: E402

O = json.load(open(os.path.join(HERE, "oracle_pygap3", "hesspack.json")))
D = {k: np.array(v, dtype=float) for k, v in O["data"].items()}
YI, VI = D["yi"], D["vi"]
HT = 1e-4


def _f(x):
    return float(np.sum(np.exp(x) * np.array([1.0, 2.0, 3.0])) + np.prod(x) + x[0] ** 2 * x[1])


def test_pracma_hessian_function():
    F = O["fun"]
    assert close(_numderiv.pracma_hessian(_f, [0.3, -0.2, 0.7]), F["H3"], 1e-9)
    assert close(_numderiv.pracma_hessian(_f, [0.3, -0.2, 0.7], h=1e-3), F["H3h"], 1e-9)
    assert close(_numderiv.pracma_hessian(lambda x: float(np.exp(2 * x[0]) + x[0] ** 3), [0.4]), F["H1"], 1e-9)


def _ls(**kw):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return mf.rma_uni(YI, VI, data=D, **kw)


def test_location_scale_pracma():
    L = O["ls"]
    fits = {"mods": _ls(mods="~ ablat", scale="~ ablat", control={"hesspack": "pracma"}),
            "scale_h": _ls(scale="~ year", method="ML", control={"hesspack": "pracma", "hessianCtrl": {"h": 1e-3}}),
            "optbeta": _ls(mods="~ ablat", scale="~ year", optbeta=True, control={"hesspack": "pracma"})}
    for key, r in fits.items():
        e = L[key]
        assert close(r.alpha, e["alpha"], 1e-6), key
        for nm in ("se.alpha", "va", "QS", "se"):
            assert close(getattr(r, nm.replace(".", "_")), e[nm], HT), (key, nm, getattr(r, nm.replace(".", "_")), e[nm])
    # the two packages give different numbers, so the option is really used
    r_nd = _ls(mods="~ ablat", scale="~ ablat")
    assert not np.allclose(r_nd.se_alpha, fits["mods"].se_alpha, rtol=1e-9)


def test_hesspack_messages():
    # hesspack = "calculus" for rma.uni(scale=): the oracle's "not installed" message came from an R without the
    # calculus package.  The R used now has it and fits the model, so it is translated since PYGAP4 and compared with
    # R's numbers in test_pygap4_calculus.py.  The message for an unknown name is unchanged.
    for kw, want in ((dict(scale="~ year", control={"hesspack": "stats"}), O["ls"]["err_unknown"]),):
        try:
            _ls(**kw)
        except ValueError as err:
            assert str(err) == want, (str(err), want)
        else:
            raise AssertionError(want)
    # selmodel(): hesspack = "calculus" is translated since PYGAP4 (the oracle's "not installed" message came from an R
    # without the calculus package; the R used for the oracle now has it).  It is compared with R's numbers in
    # test_pygap4_selmodel.py; here only that it runs and is a different method from numDeriv.
    base = _ls(method="ML")
    r_cal = mf.selmodel(base, type="beta", control={"hesspack": "calculus"})
    r_nd = mf.selmodel(base, type="beta")
    assert np.all(np.isfinite(np.ravel(r_cal.se)))
    assert not np.allclose(np.ravel(r_cal.se), np.ravel(r_nd.se), rtol=1e-12, atol=0)


def test_selmodel_pracma():
    S = O["sel"]
    base = _ls(method="ML")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        fits = {"beta": mf.selmodel(base, type="beta", control={"hesspack": "pracma"}),
                "stepfun_h": mf.selmodel(base, type="stepfun", steps=[0.5, 1],
                                         control={"hesspack": "pracma", "hessianCtrl": {"h": 1e-3}})}
    for key, s in fits.items():
        e = S[key]
        for nm in ("beta", "tau2", "delta"):
            assert close(getattr(s, nm), e[nm], 1e-5), (key, nm, getattr(s, nm), e[nm])
        for nm in ("se", "se.tau2", "se.delta", "vb"):
            assert close(getattr(s, nm.replace(".", "_")), e[nm], HT), (key, nm, getattr(s, nm.replace(".", "_")), e[nm])


def test_selmodel_nelder_mead_controls():
    """optim()'s Nelder-Mead coefficients (alpha, gamma) are used, and names that do not change the result (REPORT)
    are accepted, as in R."""
    base = _ls(method="ML")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        s = mf.selmodel(base, type="beta", control={"optimizer": "Nelder-Mead", "alpha": 1.2, "gamma": 2.5, "REPORT": 5,
                                                     "maxit": 2000})
        s0 = mf.selmodel(base, type="beta", control={"optimizer": "Nelder-Mead", "maxit": 2000})
    e = O["sel"]["nm_ctrl"]
    for nm in ("beta", "tau2", "delta"):
        assert close(getattr(s, nm), e[nm], 1e-8), (nm, getattr(s, nm), e[nm])
    for nm in ("se", "se.tau2", "se.delta"):
        assert close(getattr(s, nm.replace(".", "_")), e[nm], 1e-5), (nm, getattr(s, nm.replace(".", "_")), e[nm])
    assert not np.allclose(s.delta, s0.delta, rtol=1e-12)   # the coefficients change the path


def test_rma_mv_cvvc_pracma():
    B = O["berkey"]
    data = dict(yi=np.array(B["yi"], dtype=float), outcome=np.array(B["outcome"]), trial=np.array(B["trial"]))
    kw = dict(yi="yi", V=np.array(B["V"], dtype=float), mods="~ outcome - 1", random="~ outcome | trial", struct="UN", data=data)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        m1 = mf.rma_mv(cvvc=True, control={"hesspack": "pracma"}, **kw)
        m2 = mf.rma_mv(cvvc="transf", control={"hesspack": "pracma", "hessianCtrl": {"h": 1e-3}}, **kw)
        m0 = mf.rma_mv(cvvc=True, **kw)
    assert close(m1.tau2, O["mv"]["varcor"]["tau2"], 1e-6) and close(m1.rho, O["mv"]["varcor"]["rho"], 1e-6)
    assert close(m1.vvc, O["mv"]["varcor"]["vvc"], HT), (np.ravel(m1.vvc), O["mv"]["varcor"]["vvc"])
    assert close(m2.vvc, O["mv"]["transf_h"]["vvc"], HT), (np.ravel(m2.vvc), O["mv"]["transf_h"]["vvc"])
    assert not np.allclose(m0.vvc, m1.vvc, rtol=1e-9)


if __name__ == "__main__":
    fails = 0
    for name, fn in list(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print("PASS", name)
            except Exception as err:  # noqa: BLE001
                fails += 1
                print("FAIL", name, repr(err)[:1500])
    sys.exit(1 if fails else 0)
