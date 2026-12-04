# Page 2: equal-effects versus random-effects on standardised mean differences (Python)
import numpy as np
from common import *

d = m.load_dataset("dat.normand1999")
dat = m.escalc(measure="SMD", m1i=d["m1i"], sd1i=d["sd1i"], n1i=d["n1i"],
               m2i=d["m2i"], sd2i=d["sd2i"], n2i=d["n2i"], data=d)
yi, vi = np.asarray(dat["yi"]), np.asarray(dat["vi"])

ee = m.rma(yi, vi, method="EE")      # equal-effects model
re = m.rma(yi, vi, method="REML")    # random-effects model

# percentage weight each study receives under the two models
wpct = lambda v: 100 * (1 / v) / np.sum(1 / v)
w_ee = wpct(vi)
w_re = wpct(vi + re.tau2)

pr = m.predict(re)
out = dict(language="Python", ee=grab(ee), re=grab(re),
           weights=dict(ee_min=w_ee.min(), ee_max=w_ee.max(), re_min=w_re.min(), re_max=w_re.max()),
           pred=dict(pred=pr.pred, ci_lb=pr.ci_lb, ci_ub=pr.ci_ub, pi_lb=pr.pi_lb, pi_ub=pr.pi_ub))
save_json(out, "results-p2-ee-vs-re-smd-py.json")
