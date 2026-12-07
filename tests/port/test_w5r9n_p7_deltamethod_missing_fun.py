"""w5r9n package 7: deltamethod() without 'fun' stops with R's own missing-argument text.

R 4.6.0 + metafor 5.3-4 (checked by running R, 6 Dec 2026), x <- c(1, 2); V <- diag(2):
  deltamethod(x, V)             -> argument "fun" is missing, with no default
  deltamethod(x, V, order = 5)  -> argument "fun" is missing, with no default   (is.function(fun) is the first check)
  deltamethod(x)                -> argument "fun" is missing, with no default
  deltamethod(x, V, fun = NULL) -> Argument 'fun' must be a function.
  deltamethod(x, V, fun = 3)    -> Argument 'fun' must be a function.
"""
import numpy as np
import pytest

import metafor as mf

X = np.array([1.0, 2.0])
V = np.eye(2)
MISSING = 'argument "fun" is missing, with no default'
NOTFUN = "Argument 'fun' must be a function."


@pytest.mark.parametrize("kw", [dict(vcov=V), dict(vcov=V, order=5), dict(), dict(vcov=V, level=2), dict(vcov=V, digits=-1)])
def test_fun_missing_text(kw):
    with pytest.raises(ValueError) as e:
        mf.deltamethod(X, **kw)
    assert str(e.value) == MISSING


@pytest.mark.parametrize("fun", [None, 3])
def test_fun_not_a_function_text(fun):
    with pytest.raises(ValueError) as e:
        mf.deltamethod(X, V, fun=fun)
    assert str(e.value) == NOTFUN
    with pytest.raises(ValueError) as e:
        mf.deltamethod(X, fun=fun)
    assert str(e.value) == NOTFUN


def test_fun_given_still_works():
    r = mf.deltamethod(X, V, fun=lambda b: b[0] * b[1])
    assert np.allclose(np.asarray(mf.coef_deltamethod(r), dtype=float), [2.0])
