# Binary data: three ways to pool 13 BCG vaccine trials (2 x 2 tables)
library(metafor)

dat <- dat.bcg

# Inverse variance: turn each table into a log odds ratio / log risk ratio, then pool
d_or <- escalc(measure = "OR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat)
d_rr <- escalc(measure = "RR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat)
iv_or <- rma(yi, vi, data = d_or, method = "FE")
iv_rr <- rma(yi, vi, data = d_rr, method = "FE")

# Mantel-Haenszel and Peto: pool the tables directly from the cell counts
mh_or <- rma.mh(ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat, measure = "OR")
mh_rr <- rma.mh(ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat, measure = "RR")
peto  <- rma.peto(ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat)

# Pooled log odds ratio and log risk ratio from each method
sapply(list(iv_or = iv_or, mh_or = mh_or, peto = peto, iv_rr = iv_rr, mh_rr = mh_rr), coef)
