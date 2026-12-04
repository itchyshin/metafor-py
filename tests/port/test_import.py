# SPDX-License-Identifier: GPL-2.0-or-later
"""Package-level check of the effect-size and helper exports: every name in EXPORTS-escalc*.txt, EXPORTS-helpers.txt and
EXPORTS-reshape.txt is importable from ``metafor`` (and in ``__all__``), callable (or a documented non-callable), `escalc` is the escalc function,
and the escalc-class methods ([, $<-, summary, aggregate, cbind, rbind) work on an escalc result."""
import glob
import os

import numpy as np

import metafor as mp

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
__warningregistry__ = {}  # port warnings would otherwise add this key while the runner iterates
NON_CALLABLE = {"NA", "IMPLEMENTED"}      # R's NA_real_ and the tuple/set of implemented measure codes


def _exports():
    names = []
    for f in sorted(sum((glob.glob(os.path.join(ROOT, g)) for g in ("EXPORTS-escalc*.txt", "EXPORTS-helpers.txt", "EXPORTS-reshape.txt")), [])):
        names += open(f).read().split()
    return names


def test_exports_importable_and_callable():
    names = _exports()
    assert len(names) >= 100
    bad = []
    for n in names:
        if not hasattr(mp, n):
            bad.append(n + " (missing)")
        elif n not in NON_CALLABLE and not callable(getattr(mp, n)):
            bad.append(n + " (not callable)")
        elif n not in mp.__all__:
            bad.append(n + " (not in __all__)")
    assert not bad, bad
    for n in mp.__all__:
        assert hasattr(mp, n), n
    assert len(set(mp.__all__)) == len(mp.__all__)


def test_pilot_exports_kept():
    for n in ("rma", "rma_uni", "rma_mv", "rma_mh", "rma_peto", "rma_glmm", "vcalc", "robust", "forest", "funnel",
              "permutest", "selmodel", "predict", "anova", "transf_logit", "transf_ztor"):
        assert callable(getattr(mp, n)), n


def test_escalc_is_escalc_function():
    assert mp.escalc.__module__ == "metafor.escalc"
    assert "RTET" in mp.IMPLEMENTED and "GEN" in mp.IMPLEMENTED       # the escalc function covers all 90 measures
    from metafor.escalc import escalc as old_path
    assert old_path is mp.escalc                                       # pilot-style imports resolve to the same function
    from metafor.rma_mh_peto import escalc as used_by_pilot
    assert used_by_pilot is mp.escalc


def test_no_module_shadows_function():
    # a public function must not share its name with a sibling module that is also meant to be imported
    # as a module by the tests (the pilot bug); `escalc` is the one deliberate case (use importlib for the module)
    import importlib
    for m in ("conv", "fmt", "helpers", "reshape", "escalc_methods", "transf"):
        assert type(getattr(mp, m)).__name__ == "module", m
    assert importlib.import_module("metafor.escalc").NA is mp.NA


def _dat():
    ai = np.array([4., 6, 3, 62, 33]); bi = np.array([119., 300, 228, 13536, 5036])
    ci = np.array([11., 29, 11, 248, 47]); di = np.array([128., 274, 209, 12619, 5761])
    return mp.escalc("RR", ai=ai, bi=bi, ci=ci, di=di, slab=["a", "b", "c", "d", "e"])


def test_escalc_result_methods():
    es = _dat()
    assert isinstance(es, mp.Escalc) and len(es) == 5
    sub = es[np.arange(3), :]                                  # R: dat[1:3, ]
    assert isinstance(sub, mp.Escalc) and len(sub) == 3
    assert es["yi"].shape == (5,)                              # R: dat$yi
    es2 = _dat()
    es2["w"] = np.arange(1., 6.)                               # R: dat$w <- 1:5
    assert "w" in str(es2) or es2["w"][4] == 5.0
    es2["w"] = None                                            # R: dat$w <- NULL
    s = es.summary()
    assert isinstance(s, mp.Escalc) and abs(s["sei"][0] - np.sqrt(es["vi"][0])) < 1e-12
    assert mp.summary_escalc is not None
    ag = es.aggregate(cluster=[1, 1, 2, 2, 3], rho=0.5)
    assert len(ag) == 3
    cb = mp.Escalc.cbind(es, w=np.arange(1., 6.))
    assert isinstance(cb, mp.Escalc) and cb["w"].shape == (5,)
    rb = mp.Escalc.rbind(es[np.arange(2), :], es[np.arange(2, 5), :])
    assert isinstance(rb, mp.Escalc) and len(rb) == 5
    assert np.allclose(rb["yi"], es["yi"], rtol=1e-12)
    assert str(es) and isinstance(mp.print_escalc, type(lambda: 0))
    assert mp.escalc_info is not None
