"""W5 Phase 2 (Python fix lane 5, fits): regression tests with values from R 5.3-4 (R 4.6.0; clubSandwich 0.6.1 under
R 4.5.2 for the robust print).  Each test fails on the code before the fix and passes after.

1 print(robust(..., clubSandwich=TRUE)) with a t-test: the df column is paste0()ed cell by cell ("3.3", not "3.30")
"""
import warnings

import numpy as np

import metafor as mf


def _quiet(f, *a, **k):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return f(*a, **k)


def _columns(name):
    """Columns of a metadat dataset as arrays: the metadat package if it is installed, else the copy bundled with
    metafor (src/metafor/data, metadat 1.6-0: same values and column types as R's dataset, compared exactly)."""
    try:
        import metadat
    except ImportError:
        return {k: np.asarray(v) for k, v in mf.load_dataset(name).items()}
    return {k: np.asarray(v) for k, v in getattr(metadat, name.replace(".", "_")).items()}


def _kon():
    d = _columns("dat.konstantopoulos2011")
    d["yearc"] = d["year"].astype(float) - 1976
    return d


def test_robust_club_print_df_column_is_pasted_per_cell():
    # R: res <- rma(yi, vi, mods=~yearc, data=kon); print(robust(res, cluster=district, clubSandwich=TRUE))
    # print.rma.uni: .addfootsym(res.table, 2:7, footsym[1]) paste0()s the numeric df column, so 3.3 stays "3.3"
    fit = _quiet(mf.rma, "yi", "vi", mods="~ yearc", data=_kon())
    rob = _quiet(mf.robust, fit, cluster="district", clubSandwich=True)
    lines = [l.rstrip() for l in str(rob).split("\n")]
    assert "intrcpt    0.0557  0.1669   0.3337   1.64   0.7763   -0.8368   0.9482" in lines
    assert "yearc      0.0052  0.0090   0.5740    3.3   0.6028   -0.0221   0.0324" in lines


def test_mv_lbfgsb_is_R_optim_lbfgsb():
    # R: rma.mv(yi, vi, random = ~ 1 | district/school, data=dat.konstantopoulos2011, control=list(optimizer="L-BFGS-B"))
    # optim(method="L-BFGS-B") with its finite-difference gradient (ndeps 1e-3), factr 1e7: R stops at the values below.
    # The scipy stand-in went on to the exact optimum (sigma2 0.0650619.., pval 0.0289248666): relative 4.3e-6 in pval.
    d = _kon()
    fit = _quiet(mf.rma_mv, "yi", "vi", random="~ 1 | district/school", data=d, control={"optimizer": "L-BFGS-B"})
    np.testing.assert_allclose(np.ravel(fit.sigma2), [0.0650618016794147, 0.0327365623723988], rtol=1e-6, atol=1e-8)
    np.testing.assert_allclose(np.ravel(fit.beta), [0.184713149816441], rtol=1e-6, atol=1e-8)
    np.testing.assert_allclose(np.ravel(fit.se), [0.0845558465481359], rtol=1e-6, atol=1e-8)
    np.testing.assert_allclose(np.ravel(fit.pval), [0.0289247433851188], rtol=1e-6, atol=1e-8)
