# SPDX-License-Identifier: GPL-2.0-or-later
"""Gap tests for rma_mv() against R metafor 5.3-4: phylogenetic (R=) and multivariate (struct=) fits on hard cases.

Gaps found by the audit (planning/overnight/PARITY-GAPS-REPORT.md): the existing rma_mv oracle (planning/w5, 137 cases) uses
only a well-conditioned R matrix (cond 11) with variance components far from zero and no unbalanced phylo design.  Here:

  phylo-y0      one variance component at the boundary (obs sigma2 = 3.5e-11 in R), R matrix cond 7.6e3 (three sister pairs with
                correlation 0.998 to 0.9995), unbalanced (1 to 4 observations per species, one R species has no data)
  phylo-y1      same R and design, strong phylogenetic signal (sigma2 0.77 / 0.07), REML and ML
  mv-UN/mv-HCS  3 outcomes, 14 studies, some studies missing outcomes, true correlation 0.95: fitted rho 0.96 to 0.99 (UN), 1.0 (HCS)

Fixture: tests/port/data/parity_gaps_phylo_mv_fixture.json (simulated, seed 20261130; make script *_make_fixture.R).
Oracle:  tests/port/data/parity_gaps_phylo_mv_oracle_r534.json (R 5.3-4, nlminb rel.tol 1e-10; *_make_oracle.R), computed from
the same JSON file, so R, Python and Julia read identical numbers.

Tolerances (measured max relative gap in brackets):  phylo: rtol 1e-6, atol 1e-8 (4.7e-8; a near-zero component differs by
7.5e-10 absolute, R stops at 3.5e-11 and Python at 0).  mv-UN: rtol 5e-6 (1.1e-6: the UN likelihood is flat near rho = 1, so
tau2 is the least tightly determined quantity); mv-HCS: rtol 1e-6 (3.8e-9).  loglik: rtol 1e-8.

Run: PYTHONPATH=src python tests/test_parity_gaps_phylo_mv.py   (or pytest; no pytest import is needed)
"""
import json
import os
import warnings

import matplotlib
import numpy as np

matplotlib.use("Agg")

import metafor as mf  # noqa: E402

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "port", "data")
with open(os.path.join(HERE, "parity_gaps_phylo_mv_fixture.json")) as _f:
    FX = json.load(_f)
with open(os.path.join(HERE, "parity_gaps_phylo_mv_oracle_r534.json")) as _f:
    OR = json.load(_f)

_P = FX["phylo"]
_R = np.array(_P["R"], dtype=float)
PHYLO = {k: np.array(_P[k], dtype=object if k == "species" else float) for k in ("species", "obs", "vi", "y0", "y1")}
MV = {k: np.array(v, dtype=object if k == "outcome" else float) for k, v in FX["mv"].items()}
CTL = {"optimizer": "nlminb"}
_CACHE = {}


def _quiet(fn, *a, **kw):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return fn(*a, **kw)


def _phylo(y, method="REML"):
    key = (y, method)
    if key not in _CACHE:
        _CACHE[key] = _quiet(mf.rma_mv, y, "vi", random=["~ 1 | species", "~ 1 | obs"], R={"species": (_R, _P["Rnames"])},
                             data=PHYLO, method=method, control=CTL)
    return _CACHE[key]


def _mv(struct):
    key = ("mv", struct)
    if key not in _CACHE:
        _CACHE[key] = _quiet(mf.rma_mv, "yi", "vi", mods="~ outcome - 1", random="~ outcome | study", struct=struct,
                             data=MV, control=CTL)
    return _CACHE[key]


def _close(name, got, exp, rtol, atol=0.0):
    np.testing.assert_allclose(np.ravel(np.asarray(got, float)), np.ravel(np.asarray(exp, float)), rtol=rtol, atol=atol,
                               err_msg=name)


def _check_phylo(f, o, method):
    _close("beta", f.beta, o["beta"], 1e-6, 1e-8)
    _close("se", f.se, o["se"], 1e-6, 1e-8)
    _close("sigma2", f.sigma2, o["sigma2"], 1e-6, 1e-8)
    _close("ll", f.fit_stats[method]["ll"], o["ll"], 1e-8)
    _close("QE", f.QE, o["QE"], 1e-8)
    assert f.k == o["k"]
    assert list(np.ravel(f.s_nlevels)) == list(np.ravel(o["s.nlevels"]))


def test_phylo_boundary_variance_unbalanced_near_singular_R():
    f = _phylo("y0")
    assert 0.0 <= f.sigma2[1] < 1e-8      # the observation-level component sits on the boundary, as in R
    assert f.sigma2[0] > 1e-2             # the phylogenetic component is still estimated
    _check_phylo(f, OR["phylo-y0"], "REML")


def test_phylo_strong_signal_near_singular_R_reml_and_ml():
    _check_phylo(_phylo("y1"), OR["phylo-y1"], "REML")
    _check_phylo(_phylo("y1", "ML"), OR["phylo-y1-ML"], "ML")


def test_multivariate_unbalanced_strong_correlation():
    for name, struct, rtol in (("mv-UN", "UN", 5e-6), ("mv-HCS", "HCS", 1e-6)):
        f, o = _mv(struct), OR[name]
        _close(name + " beta", f.beta, o["beta"], rtol, 1e-8)
        _close(name + " se", f.se, o["se"], rtol, 1e-8)
        _close(name + " tau2", f.tau2, o["tau2"], rtol, 1e-8)
        _close(name + " rho", f.rho, o["rho"], rtol, 1e-8)
        _close(name + " ll", f.fit_stats["REML"]["ll"], o["ll"], 1e-8)
        _close(name + " QE", f.QE, o["QE"], 1e-8)
        assert np.all(np.asarray(f.rho) > 0.95)


def test_forest_smoke_draws_and_saves(tmp_path=None):
    """Smoke only: the statistical checks come first, then forest() on the fitted model draws and saves a file."""
    import shutil
    import tempfile

    import matplotlib.pyplot as plt

    f = _phylo("y1")
    _close("beta", f.beta, OR["phylo-y1"]["beta"], 1e-6, 1e-8)
    _close("se", f.se, OR["phylo-y1"]["se"], 1e-6, 1e-8)
    d = str(tmp_path) if tmp_path is not None else tempfile.mkdtemp()
    try:
        path = os.path.join(d, "forest_smoke.png")
        plt.close("all")
        _quiet(mf.forest, f)
        plt.gcf().savefig(path)
        plt.close("all")
        assert os.path.getsize(path) > 1000
    finally:
        if tmp_path is None:
            shutil.rmtree(d, ignore_errors=True)     # the folder made here; a folder handed in is the caller's


if __name__ == "__main__":
    for n, fn in sorted(globals().items()):
        if n.startswith("test_") and callable(fn):
            fn()
            print("PASS", n)
