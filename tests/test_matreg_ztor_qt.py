"""matreg t-test confidence bounds must use R's accurate qt (scipy's t.isf is off by 1.3e-11 at df = 97)."""
import numpy as np
from metafor.matreg_fit import matreg

R = np.array([[1, 0.440463017080312, 0.279108407343607, 0.152869919477087],
              [0.440463017080312, 1, 0.415437881790665, 0.0858593729809046],
              [0.279108407343607, 0.415437881790665, 1, 0.285653114564722],
              [0.152869919477087, 0.0858593729809046, 0.285653114564722, 1]])


def test_matreg_ztor_bounds_match_r():
    f = matreg(y="y", x=["x1", "x2"], R=(R, ["y", "x1", "x2", "x3"]), n=100, ztor=True)
    t = f["tab"]
    # R 4.6.0 / metafor 5.3-4: ci.lb, ci.ub (17 digits)
    np.testing.assert_allclose(t["ci.lb"], [0.16645072480717737, -0.067432664344660387], rtol=0, atol=1e-13)
    np.testing.assert_allclose(t["ci.ub"], [0.5599440641575909, 0.32606067500575314], rtol=0, atol=1e-13)
