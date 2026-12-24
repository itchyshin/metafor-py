import numpy as np
import metafor as m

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

print("ee estimate", ee.beta)
print("ee se", ee.se)
print("ee QE", ee.QE)
print("re estimate", re.beta)
print("re se", re.se)
print("re tau2", re.tau2)
print("re I2", re.I2)
print("weights ee_min", w_ee.min())
print("weights ee_max", w_ee.max())
print("weights re_min", w_re.min())
print("weights re_max", w_re.max())
print("pred pi.lb", pr.pi_lb)
print("pred pi.ub", pr.pi_ub)
