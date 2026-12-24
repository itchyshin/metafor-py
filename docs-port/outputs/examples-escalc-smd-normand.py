from metafor import load_dataset, escalc, summary_escalc, rma, predict

dat = load_dataset("dat.normand1999")
e = escalc("SMD", m1i="m1i", m2i="m2i", sd1i="sd1i", sd2i="sd2i",
           n1i="n1i", n2i="n2i", data=dat, append=False)   # only yi and vi
print(e)
print(summary_escalc(e))   # adds sei, zi, pval, ci.lb, ci.ub
res = rma(e["yi"], e["vi"], method="REML",
          control={"threshold": 1e-12, "maxiter": 1000})
print(res)
print(predict(res))