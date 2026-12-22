# SPDX-License-Identifier: GPL-2.0-or-later
# Oracle for tests/port/test_rclass_objects_r.py: class() of the objects that metafor.reshape.rclass() maps.
#   Rscript tests/port/make_rclass_objects_oracle.R tests/port/data/rclass_objects_r534.json
suppressMessages({library(metafor); library(jsonlite)})
options(warn = -1)
dat <- escalc(measure = "RR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg)
res <- rma(yi, vi, data = dat, method = "ML")
mv <- rma.mv(yi, vi, random = ~ 1 | trial, data = dat)
ls <- rma(yi, vi, scale = ~ ablat, data = dat)
mh <- rma.mh(ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg)
peto <- rma.peto(ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg)
glmm <- rma.glmm(measure = "OR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg)
sel <- selmodel(res, type = "beta")
tf <- trimfill(res)
rob <- robust(res, cluster = trial)
robmv <- robust(mv, cluster = trial)
cl <- function(x) as.list(class(x))
out <- list(
  rma.uni = cl(res), rma.mv = cl(mv), rma.ls = cl(ls), rma.mh = cl(mh), rma.peto = cl(peto), rma.glmm = cl(glmm),
  selmodel = cl(sel), trimfill = cl(tf), robust.uni = cl(rob), robust.mv = cl(robmv),
  robust.ls = tryCatch(cl(robust(ls, cluster = trial)), error = function(e) list(error = conditionMessage(e))),
  summary.uni = cl(summary(res)), summary.mv = cl(summary(mv)), summary.ls = cl(summary(ls)), summary.mh = cl(summary(mh)),
  summary.peto = cl(summary(peto)), summary.glmm = cl(summary(glmm)), summary.selmodel = cl(summary(sel)),
  summary.trimfill = cl(summary(tf)), summary.robust.uni = cl(summary(rob)), summary.robust.mv = cl(summary(robmv)),
  logLik.uni = cl(logLik(res)), logLik.uni.REML = cl(logLik(res, REML = TRUE)), logLik.mv = cl(logLik(mv)), logLik.ls = cl(logLik(ls)),
  logLik.mh = cl(logLik(mh)), logLik.glmm = cl(logLik(glmm)), logLik.selmodel = cl(logLik(sel)), logLik.robust = cl(logLik(rob)),
  col.alloc = cl(dat$alloc), col.author = cl(dat$author), col.yi = cl(dat$yi), col.year = cl(dat$year), col.trial = cl(dat$trial),
  escalc = cl(dat), AIC = cl(AIC(res)), coef = cl(coef(res)), vcov = cl(vcov(res)), nobs = cl(nobs(res)),
  session = list(R = R.version.string, metafor = as.character(packageVersion("metafor"))))
write_json(out, commandArgs(TRUE)[1], auto_unbox = TRUE, pretty = TRUE)
