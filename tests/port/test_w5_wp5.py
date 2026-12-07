# SPDX-License-Identifier: GPL-2.0-or-later
"""Work package 5 of planning/w5/PARITY-PLAN.md: small differences from R found by the counted comparison of 5 December 2026
(planning/w5/py-wp5), fixed in src.  The R texts were read from metafor 5.3-4 (R 4.6.0, arm64 macOS) on 2026-12-05.

1. The matreg methods name the argument in the class-check message, as R's .chkclass() does:
   R: metafor:::summary.matreg(1), metafor:::confint.matreg(1), metafor:::predict.matreg(1, newmods=...)
        -> Argument 'object' must be an object of class "matreg".
   R: metafor:::print.matreg(1) -> Argument 'x' must be an object of class "matreg".
   The port said: Argument must be an object of class "matreg".
2. formula(fit, type="mods") of a fit given as a formula for yi: R returns the formula ~x1, which deparses to "~x1";
   formula_rma() returned the text "~ x1" (the generic formula() already returned "~x1")."""
import warnings

import numpy as np
import pytest

import metafor as mf

OBJECT_MSG = "Argument 'object' must be an object of class \"matreg\"."
X_MSG = "Argument 'x' must be an object of class \"matreg\"."


@pytest.mark.parametrize("call,msg", [
    (lambda: mf.summary_matreg(1), OBJECT_MSG),
    (lambda: mf.confint_matreg(1), OBJECT_MSG),
    (lambda: mf.predict_matreg(1, newmods=np.array([[0.5, -1.0, 1.0]])), OBJECT_MSG),
    (lambda: mf.format_matreg(1), X_MSG),
    (lambda: mf.print_matreg(1), X_MSG),
])
def test_matreg_methods_class_check_names_the_argument(call, msg):
    with pytest.raises(TypeError) as e:
        call()
    assert str(e.value) == msg


def test_matreg_methods_still_work_on_a_matreg_fit():       # control: passes before and after
    R4 = np.array([[1, .5, .3, .2], [.5, 1, .2, .1], [.3, .2, 1, .25], [.2, .1, .25, 1]])
    f = mf.matreg(1, [2, 3, 4], R=(R4, ["y", "x1", "x2", "x3"]), n=60)
    assert mf.confint_matreg(f)["rownames"] == ["x1", "x2", "x3"]
    assert mf.format_matreg(f).startswith("\n")


def _fits():
    d = {"yi": np.array([0.12, -0.31, 0.45, 0.08, 0.27, -0.05]), "vi": np.array([0.040, 0.025, 0.060, 0.015, 0.032, 0.048]),
         "x1": np.array([1.2, 0.4, 2.1, 0.9, 1.6, 0.2])}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return (mf.fit_call(mf.rma_uni, "yi ~ x1", "vi", data=d, method="DL"), mf.fit_call(mf.rma_uni, "yi", "vi", mods="~ x1", data=d, method="DL"))


def test_formula_rma_mods_of_a_yi_formula_fit_is_r_deparse():
    # R: deparse(formula(rma(yi ~ x1, vi, method="DL"), type="mods")) -> "~x1";  type="yi" -> "yi ~ x1"
    fyi, _ = _fits()
    assert mf.formula_rma(fyi, type="mods") == "~x1"
    assert mf.formula_rma(fyi, type="yi") == "yi ~ x1"
    assert mf.formula(fyi, type="mods") == "~x1"


def test_formula_rma_spacing_of_a_typed_mods_formula_is_r_deparse():
    # R: deparse(formula(rma(yi, vi, mods = ~ x1, method="DL"))) -> "~x1" (a formula has no spacing of its own)
    _, fm = _fits()
    assert mf.formula_rma(fm) == "~x1"
    assert mf.formula_rma(fm, type="yi") is None


# ---- second part of the comparison (5 December 2026, after the restart) ---------------------------------------------
# 3. The render_* functions (R: the print methods) check the class of their argument as R's .chkclass() does.
#    R: metafor:::print.fsn(1) -> Argument 'x' must be an object of class "fsn".   (same form for the others)
#    The port raised unrelated errors (TypeError from float(None), ...) and render_ranktest(1) / render_hc(1) returned text.
RENDER = [("render_fsn", "fsn"), ("render_regtest", "regtest"), ("render_ranktest", "ranktest"), ("render_tes", "tes"), ("render_hc", "hc.rma.uni"),
          ("render_hettest", "hettest"), ("render_vif", "vif.rma"), ("render_infl", "infl.rma.uni"), ("render_rma_mv", "rma.mv")]


@pytest.mark.parametrize("fn,cls", RENDER)
def test_render_class_check(fn, cls):
    with pytest.raises(TypeError) as e:
        getattr(mf, fn)(1)
    assert str(e.value) == "Argument 'x' must be an object of class \"%s\"." % cls


def _d6():
    return {"yi": np.array([1.05, 0.55, -0.35, -0.85, 0.75, 0.25]), "vi": np.array([0.040, 0.025, 0.060, 0.015, 0.032, 0.048]),
            "cl": np.array([1.0, 1.0, 2.0, 2.0, 3.0, 3.0]), "id": np.arange(1, 7, dtype=float)}


def test_render_still_works_on_results():        # control: passes before and after
    d = _d6()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        h = mf.rma_uni("yi", "vi", data=d, method="DL")
        assert "Fail-safe N" in mf.render_fsn(mf.fsn("yi", "vi", data=d))
        assert "Rank Correlation" in mf.render_ranktest(mf.ranktest(h))
        assert "rstudent" in mf.render_infl(mf.influence(h))
        assert mf.render_bias_result(mf.hc(h)) == mf.render_hc(mf.hc(h))


# 4. cooks.distance.rma.mv and dfbetas.rma.mv name their first argument 'model':
#    R: metafor:::cooks.distance.rma.mv(rma(yi, vi)) -> Argument 'model' must be an object of class "rma.mv".
@pytest.mark.parametrize("fn", ["cooks_distance_mv", "dfbetas_mv"])
def test_mv_diagnostics_class_check_says_model(fn):
    d = _d6()
    with pytest.raises(TypeError) as e:
        getattr(mf, fn)(mf.rma_uni("yi", "vi", data=d, method="DL"))
    assert str(e.value) == "Argument 'model' must be an object of class \"rma.mv\"."


# 5. A numeric cluster variable labels the clusters as R's as.character() does: 1, 2, 3 (not 1.0, 2.0, 3.0).
#    R: names(cooks.distance(rma.mv(yi, vi, random = ~ 1 | cl/id), cluster = cl)) -> "1" "2" "3"
def test_numeric_cluster_labels_are_r_labels():
    d = _d6()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        m = mf.rma_mv("yi", "vi", random="~1 | cl/id", data=d)
        cd = mf.cooks_distance_mv(m, cluster=d["cl"], reestimate=False).to_dict()
        db = mf.dfbetas_mv(m, cluster=d["cl"], reestimate=False).to_dict()
    assert [str(s) for s in cd["names"]] == ["1", "2", "3"]
    assert [str(s) for s in db["rownames"]] == ["1", "2", "3"]
