# Binary data: three ways to pool 13 BCG vaccine trials (2 x 2 tables)
import metafor as mf

dat = mf.load_dataset("dat.bcg")
cells = dict(ai=dat["tpos"], bi=dat["tneg"], ci=dat["cpos"], di=dat["cneg"])

# Inverse variance: turn each table into a log odds ratio / log risk ratio, then pool
d_or = mf.escalc("OR", data=dat, **cells)
d_rr = mf.escalc("RR", data=dat, **cells)
iv_or = mf.rma_uni(d_or["yi"], d_or["vi"], method="FE")
iv_rr = mf.rma_uni(d_rr["yi"], d_rr["vi"], method="FE")

# Mantel-Haenszel and Peto: pool the tables directly from the cell counts
mh_or = mf.rma_mh(measure="OR", **cells)
mh_rr = mf.rma_mh(measure="RR", **cells)
peto = mf.rma_peto(**cells)

# Pooled log odds ratio and log risk ratio from each method
for name, fit in dict(iv_or=iv_or, mh_or=mh_or, peto=peto, iv_rr=iv_rr, mh_rr=mh_rr).items():
    print(name, float(fit.beta[0]))
