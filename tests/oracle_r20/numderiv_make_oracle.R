# SPDX-License-Identifier: GPL-2.0-or-later
# R reference for tests/test_r20_numderiv_*.py: numDeriv::hessian() as rma.glmm(model = "CM.EL", measure = "OR")
# of metafor 5.3-4 calls it (numDeriv 2016.8-1.1, Paul Gilbert and Ravi Varadhan; .dnchg by Wolfgang Viechtbauer).
#  1. trace: every point and function value numDeriv::hessian() used for h.FE and h.ML of the bcg fit, with R's
#     Hessians, in hexadecimal (replayed through metafor._numderiv in Python they must give the same bits);
#  2. fits: se, vb and se.tau2 of the bcg CM.EL ML fit under hesspack = numDeriv / pracma and hessianCtrl settings.
# Run (from this folder):  R_LIBS_SITE= R_LIBS=<library with metafor 5.3-4> Rscript numderiv_make_oracle.R
suppressMessages(library(metafor)); library(jsonlite)
stopifnot(as.character(packageVersion("metafor")) == "5.3.4")
hx <- function(x) sprintf("%a", as.numeric(x))
CAP <- new.env()
trace(metafor::rma.glmm, exit = quote({ for (nm in c("res.FE", "h.FE", "res.ML", "h.ML", "X.fit", "ai", "bi", "ci", "di",
  "hessianCtrl", "con", "intCtrl")) if (exists(nm, inherits = FALSE)) assign(nm, get(nm), envir = CAP) }), print = FALSE)
fit <- function(...) rma.glmm(ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg, measure = "OR", model = "CM.EL", ...)

# ---- 1. traces --------------------------------------------------------------------------------------------------------
traces <- list()
for (meth in c("FE", "ML")) {
  rm(list = ls(CAP), envir = CAP)
  invisible(fit(method = meth)); e <- as.list(CAP)
  rec <- list()
  random <- meth == "ML"
  f <- function(x) { v <- metafor:::.dnchg(x, ai = e$ai, bi = e$bi, ci = e$ci, di = e$di, X.fit = e$X.fit, random = random,
    dnchgcalc = e$con$dnchgcalc, dnchgprec = e$con$dnchgprec, intCtrl = e$intCtrl); rec[[length(rec) + 1]] <<- c(x, v); v }
  x <- if (random) e$res.ML$par else e$res.FE$par
  H <- numDeriv::hessian(f, x = x, method.args = e$hessianCtrl)
  stopifnot(identical(H, if (random) e$h.ML else e$h.FE))
  traces[[meth]] <- list(x = hx(x), method.args = e$hessianCtrl, points = lapply(rec, hx), hessian = hx(H), dim = dim(H))
}

# ---- 2. fits under hesspack / hessianCtrl ----------------------------------------------------------------------------
ctrls <- list(default = list(), pracma = list(hesspack = "pracma"), pracma_h = list(hesspack = "pracma", hessianCtrl = list(h = 1e-3)),
              r8 = list(hessianCtrl = list(r = 8)), d05 = list(hessianCtrl = list(d = 0.05)))
fits <- lapply(ctrls, function(cc) { r <- suppressWarnings(fit(method = "ML", control = cc))
  list(control = cc, beta = hx(r$beta), se = hx(r$se), vb = hx(r$vb), tau2 = hx(r$tau2), se.tau2 = hx(r$se.tau2)) })
meta <- list(R = R.version.string, metafor = as.character(packageVersion("metafor")), numDeriv = as.character(packageVersion("numDeriv")),
             pracma = as.character(packageVersion("pracma")), BiasedUrn = as.character(packageVersion("BiasedUrn")), date = as.character(Sys.Date()))
cat(toJSON(list(meta = meta, traces = traces, fits = fits), auto_unbox = TRUE, digits = NA), "\n", file = "numderiv_oracle.json")
