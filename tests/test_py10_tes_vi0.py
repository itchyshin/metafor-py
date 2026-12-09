"""R 5.3-4: tes() with a zero sampling variance stops with R's internal error
'missing value where TRUE/FALSE needed' for every test (default, chi2, exact, one-sided)."""
import pytest
import metafor as mf

YI = [0.42, 0.11, 0.68, -0.05, 0.31, 0.93, 0.18, 0.55, -0.12, 0.74]
VI = [0.05, 0.012, 0.09, 0.0, 0.03, 0.15, 0.02, 0.065, 0.015, 0.11]


@pytest.mark.parametrize("kw", [{}, {"test": "chi2"}, {"test": "exact"}, {"alternative": "greater"}])
def test_tes_vi0_stops_like_r(kw):
    with pytest.raises(ValueError, match="missing value where TRUE/FALSE needed"):
        mf.tes(YI, vi=VI, **kw)
