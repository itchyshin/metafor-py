"""rma_mv() with optim's L-BFGS-B, a variance constraint (vccon) or control nearpd, against R metafor 5.3-4.

R code, for the two data sets of metadat:
  rma.mv(yi, vi, random = ~ 1 | district/school, data = dat.konstantopoulos2011, vccon = list(sigma2 = c(1, 1)),
         control = list(optimizer = "optim", optmethod = "L-BFGS-B"))
  V <- vcalc(vi = 1, cluster = author, rvars = c(v1i, v2i), data = dat.berkey1998)
  rma.mv(yi, V, mods = ~ outcome - 1, random = ~ outcome | trial, struct = "UN", data = dat.berkey1998,
         control = list(optimizer = "optim", optmethod = "L-BFGS-B", nearpd = TRUE))
"""
import numpy as np
from metafor.datasets import load_dataset
from metafor import rma_mv, vcalc

CONTROL = dict(optimizer="optim", optmethod="L-BFGS-B")


def _close(x, y):
    np.testing.assert_allclose(np.ravel(np.asarray(x, float)), y, rtol=0, atol=1e-8)


def test_equal_sigma2():
    f = rma_mv("yi", "vi", random="~ 1 | district/school", data=load_dataset("dat.konstantopoulos2011"),
               vccon=dict(sigma2=[1, 1]), control=CONTROL)
    _close(f.sigma2, [0.0404178830, 0.0404178830])
    _close(f.beta, [0.1811731028])
    _close(f.se, [0.0708749981])


def test_nearpd():
    d = load_dataset("dat.berkey1998")
    V = vcalc(vi=1, cluster="author", rvars=["v1i", "v2i"], data=d)
    f = rma_mv("yi", V, mods="~ outcome - 1", random="~ outcome | trial", struct="UN", data=d,
               control=dict(CONTROL, nearpd=True))
    _close(f.tau2, [0.0326532329, 0.0117337216])
    _close(f.rho, [0.6087977162])
    _close(f.beta, [-0.3392152977, 0.3534289175])
    _close(f.se, [0.0879073894, 0.0588498712])
