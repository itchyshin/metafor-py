"""R accepts NA inside sigma2 / tau2 / rho (estimate that component). Python accepts None the same way."""
import numpy as np
import metafor as mf


def _dat():
    d = mf.load_dataset("dat.konstantopoulos2011")
    return d


def test_sigma2_none_equals_nan():
    d = _dat()
    kw = dict(yi="yi", V="vi", random="~ 1 | district/school", data=d)
    a = mf.rma_mv(sigma2=[0.0, None], **kw)
    b = mf.rma_mv(sigma2=[0.0, np.nan], **kw)
    assert np.allclose(a.sigma2, b.sigma2) and a.sigma2[0] == 0.0
    assert np.isclose(a.beta[0], b.beta[0]) and np.isclose(a.ll if hasattr(a, "ll") else 0, b.ll if hasattr(b, "ll") else 0)
