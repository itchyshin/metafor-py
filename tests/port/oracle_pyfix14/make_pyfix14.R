# SPDX-License-Identifier: GPL-2.0-or-later
# Oracle for test_pyfix14.py (metafor 5.3-4, R is ground truth):
#  1. rma.uni location-scale options link="identity", optbeta=TRUE, randhet=TRUE (with and without a fixed omega2)
#     and tau2=Inf, on data sets other than dat.bcg (the earlier oracle oracle_pygap3/ls_options.json uses dat.bcg);
#  2. rma.mv optbeta, vccon, lambda1/lambda2 and control nearpd on data sets other than dat.berkey1998 and
#     dat.konstantopoulos2011 (used by oracle_pygap3/mv_options.json);
#  3. deltamethod() with R's own 'calculus' package (finite differences), orders 1 to 3, vectors and model objects.
# Every case is a spec (data name + arguments) that test_pyfix14.py replays in Python.
# Run from this folder:  ORACLE_LIB=<R library holding metafor 5.3-4 and calculus> Rscript make_pyfix14.R
.libPaths(c(Sys.getenv("ORACLE_LIB", "/Users/z3437171/metafor-work/Rlib-5.3-4"), .libPaths()))
suppressPackageStartupMessages(library(metafor))
suppressPackageStartupMessages(library(jsonlite))
stopifnot(as.character(packageVersion("metafor")) == "5.3.4")
stopifnot(requireNamespace("calculus", quietly = TRUE))
options(width = 200)

num <- function(x) { x <- as.numeric(x); lapply(x, function(v) if (is.na(v) && !is.nan(v)) "NA" else if (is.nan(v)) "NaN" else if (is.infinite(v)) (if (v > 0) "Inf" else "-Inf") else v) }
txt <- function(x) capture.output(print(x))

# ---------------- data ----------------
D <- list()
d <- dat.bangertdrowns2004; d <- d[!is.na(d$length) & !is.na(d$grade), ]
D$BD <- data.frame(yi = as.numeric(d$yi), vi = d$vi, length = d$length, grade = d$grade, wic = d$wic)
d <- escalc(measure = "ZCOR", ri = ri, ni = ni, data = dat.molloy2014)
D$MO <- data.frame(yi = as.numeric(d$yi), vi = d$vi, meanage = d$meanage, quality = d$quality)
d <- dat.raudenbush1985
D$RA <- data.frame(yi = as.numeric(d$yi), vi = d$vi, weeks = d$weeks, tester = as.character(d$tester))
d <- dat.hackshaw1998
D$HA <- data.frame(yi = d$yi, vi = d$vi, year = d$year)
d <- escalc(measure = "MD", m1i = m1i, sd1i = sd1i, n1i = n1i, m2i = m2i, sd2i = sd2i, n2i = n2i, data = dat.normand1999)
D$NO <- data.frame(yi = as.numeric(d$yi), vi = d$vi, n1i = d$n1i)
d <- dat.konstantopoulos2011
D$KO <- data.frame(yi = d$yi, vi = d$vi, year = d$year, district = d$district, school = d$school)
d <- dat.assink2016
D$AS <- data.frame(yi = d$yi, vi = d$vi, study = d$study, esid = d$esid, year = d$year, deltype = as.character(d$deltype))
d <- escalc(measure = "ZCOR", ri = ri, ni = ni, data = dat.crede2010)
d <- d[!is.na(d$yi), ]
D$CR <- data.frame(yi = as.numeric(d$yi), vi = d$vi, studyid = d$studyid, sampleid = d$sampleid, criterion = as.character(d$criterion),
                   year = d$year)
d <- dat.kalaian1996
V <- vcalc(vi, cluster = study, type = outcome, rho = 0.66, data = d)
D$KA <- data.frame(yi = d$yi, vi = d$vi, study = d$study, outcome = as.character(d$outcome), hrs = d$hrs)
KAV <- unname(as.matrix(V))
for (nm in c("BD", "MO", "RA", "HA", "KO", "NO")) { D[[nm]]$x <- seq_len(nrow(D[[nm]])); D[[nm]]$lx <- log(D[[nm]]$vi) }

# ---------------- spec -> call ----------------
mkcall <- function(fn, data, args) {
   a <- args
   for (nm in c("mods", "scale", "random")) if (!is.null(a[[nm]])) {
      if (is.list(a[[nm]])) a[[nm]] <- lapply(a[[nm]], as.formula) else a[[nm]] <- as.formula(a[[nm]])
   }
   if (!is.null(a$tau2) && identical(a$tau2, "Inf")) a$tau2 <- Inf
   if (!is.null(a$beta)) a$beta <- sapply(a$beta, function(v) if (identical(v, "NA")) NA_real_ else as.numeric(v))
   dat <- D[[data]]
   if (fn == "rma") {
      do.call(rma, c(list(yi = dat$yi, vi = dat$vi, data = dat), a))
   } else {
      Vm <- if (identical(a$V, "KAV")) KAV else dat$vi
      a$V <- NULL
      do.call(rma.mv, c(list(yi = dat$yi, V = Vm, data = dat), a))
   }
}
grab <- function(r) {
   o <- list(beta = num(r$beta), se = num(r$se), zval = num(r$zval), pval = num(r$pval), ci.lb = num(r$ci.lb), ci.ub = num(r$ci.ub),
             vb = num(r$vb), QE = num(r$QE), QEp = num(r$QEp), QM = num(r$QM), QMp = num(r$QMp), parms = r$parms, method = r$method,
             fit.stats = num(unlist(r$fit.stats)), print = txt(r))
   if (inherits(r, "rma.mv")) {
      o <- c(o, list(sigma2 = num(r$sigma2), tau2 = num(r$tau2), rho = num(r$rho), gamma2 = num(r$gamma2), phi = num(r$phi),
                     optbeta = isTRUE(r$optbeta)))
   } else {
      o <- c(o, list(tau2 = num(r$tau2), I2 = num(r$I2), H2 = num(r$H2)))
      if (!is.null(r$R2)) o$R2 <- num(r$R2)
   }
   if (inherits(r, "rma.ls")) {
      o <- c(o, list(alpha = num(r$alpha), se.alpha = num(r$se.alpha), zval.alpha = num(r$zval.alpha), pval.alpha = num(r$pval.alpha),
                     ci.lb.alpha = num(r$ci.lb.alpha), ci.ub.alpha = num(r$ci.ub.alpha), va = num(r$va), QS = num(r$QS), QSp = num(r$QSp),
                     optbeta = r$optbeta, randhet = r$randhet, link = r$link))
      if (r$randhet) o <- c(o, list(omega2 = num(r$omega2), se.omega2 = num(r$se.omega2), ci.lb.omega2 = num(r$ci.lb.omega2),
                                    ci.ub.omega2 = num(r$ci.ub.omega2)))
   }
   o
}
run <- function(fn, data, args) {
   w <- character(0)
   r <- withCallingHandlers(tryCatch(mkcall(fn, data, args), error = function(e) list(error = conditionMessage(e))),
                            warning = function(c) { w <<- c(w, conditionMessage(c)); invokeRestart("muffleWarning") })
   base <- list(fn = fn, data = data, args = args)
   if (is.list(r) && !is.null(r$error) && !inherits(r, "rma")) return(c(base, list(error = r$error, warnings = w)))
   c(base, grab(r), list(warnings = w))
}

S <- list()
add <- function(id, fn, data, ...) S[[id]] <<- list(fn = fn, data = data, args = list(...))
# ---- 1a. identity link
add("id-BD", "rma", "BD", scale = "~ length", link = "identity")
add("id-BD-2", "rma", "BD", mods = "~ length", scale = "~ grade + length", link = "identity")
add("id-MO", "rma", "MO", mods = "~ meanage", scale = "~ quality", link = "identity")
add("id-RA-ML", "rma", "RA", scale = "~ weeks", link = "identity", method = "ML")
add("id-HA", "rma", "HA", scale = "~ I(year - 1990)", link = "identity")
add("id-KO", "rma", "KO", mods = "~ I(year - 1990)", scale = "~ I(year - 1990)", link = "identity")
add("id-NO", "rma", "NO", scale = "~ n1i", link = "identity")
add("id-RA-tester", "rma", "RA", scale = "~ tester", link = "identity")
add("id-MO-optbeta", "rma", "MO", mods = "~ meanage", scale = "~ meanage", link = "identity", optbeta = TRUE)
add("id-HA-knha", "rma", "HA", scale = "~ year", link = "identity", test = "knha")
# identity link where R cannot invert the Hessian (no standard errors for the scale part, R's warning)
add("id-hes-BD-lx", "rma", "BD", scale = "~ lx", link = "identity")
add("id-hes-BD-vi-ML", "rma", "BD", scale = "~ vi", link = "identity", method = "ML")
add("id-hes-MO-x", "rma", "MO", scale = "~ x", link = "identity")
add("id-hes-RA-vi-ML", "rma", "RA", scale = "~ vi", link = "identity", method = "ML")
add("id-hes-HA-x2", "rma", "HA", mods = "~ year", scale = "~ I(x^2)", link = "identity")
add("id-hes-KO-lx", "rma", "KO", scale = "~ lx", link = "identity")
add("id-hes-NO-x-ML", "rma", "NO", scale = "~ x", link = "identity", method = "ML")
# ---- 1b. optbeta (log link)
add("ob-BD", "rma", "BD", mods = "~ length", scale = "~ length", optbeta = TRUE)
add("ob-MO-ML", "rma", "MO", mods = "~ meanage", scale = "~ meanage", optbeta = TRUE, method = "ML")
add("ob-RA", "rma", "RA", scale = "~ weeks", optbeta = TRUE)
add("ob-KO-knha", "rma", "KO", mods = "~ I(year - 1990)", scale = "~ I(year - 1990)", optbeta = TRUE, test = "knha")
add("ob-HA", "rma", "HA", scale = "~ year", optbeta = TRUE)
add("ob-MO-beta", "rma", "MO", mods = "~ meanage + quality", scale = "~ quality", optbeta = TRUE, beta = list("NA", 0, "NA"))
add("ob-NO", "rma", "NO", scale = "~ n1i", optbeta = TRUE, method = "ML")
# ---- 1c. randhet
add("rh-BD-fix", "rma", "BD", scale = "~ length", randhet = TRUE, omega2 = 0.3)
add("rh-MO-fix", "rma", "MO", mods = "~ meanage", scale = "~ meanage", randhet = TRUE, omega2 = 0.5)
add("rh-HA-fix", "rma", "HA", scale = "~ year", randhet = TRUE, omega2 = 0.1)
add("rh-KO-fix", "rma", "KO", scale = "~ I(year - 1990)", randhet = TRUE, omega2 = 1)
add("rh-RA-free", "rma", "RA", scale = "~ weeks", randhet = TRUE)
add("rh-KO-free", "rma", "KO", mods = "~ I(year - 1990)", scale = "~ I(year - 1990)", randhet = TRUE)
add("rh-BD-free", "rma", "BD", mods = "~ length", scale = "~ 1", randhet = TRUE)
add("rh-identity", "rma", "MO", scale = "~ meanage", randhet = TRUE, link = "identity")
add("rh-omega2-len", "rma", "MO", scale = "~ meanage", randhet = TRUE, omega2 = c(0.1, 0.2))
# ---- 1d. tau2 = Inf
add("inf-BD", "rma", "BD", mods = "~ length", tau2 = "Inf")
add("inf-MO-t", "rma", "MO", mods = "~ meanage + quality", tau2 = "Inf", test = "t")
add("inf-RA-knha", "rma", "RA", mods = "~ weeks", tau2 = "Inf", test = "knha")
add("inf-KO-unw", "rma", "KO", mods = "~ year", tau2 = "Inf", weighted = FALSE)
add("inf-HA-btt", "rma", "HA", mods = "~ I(year - 1990) + I((year - 1990)^2)", tau2 = "Inf", btt = 3)
add("inf-NO-FE", "rma", "NO", mods = "~ n1i", tau2 = "Inf", method = "FE")
# ---- 2. rma.mv
add("mv-ob-AS", "rma.mv", "AS", random = "~ 1 | study/esid", optbeta = TRUE)
add("mv-ob-CR-ML", "rma.mv", "CR", mods = "~ criterion", random = "~ 1 | studyid/sampleid", optbeta = TRUE, method = "ML")
add("mv-ob-KA", "rma.mv", "KA", V = "KAV", mods = "~ outcome - 1", random = "~ outcome | study", struct = "UN", optbeta = TRUE)
add("mv-ob-AS-beta", "rma.mv", "AS", mods = "~ I(year - 2000)", random = "~ 1 | study/esid", optbeta = TRUE, beta = list("NA", 0.01))
add("mv-ob-KA-hrs", "rma.mv", "KA", V = "KAV", mods = "~ outcome + hrs", random = "~ outcome | study", struct = "CS", optbeta = TRUE)
add("mv-vc-AS", "rma.mv", "AS", random = "~ 1 | study/esid", vccon = list(sigma2 = c(1, 1)))
add("mv-vc-CR-ML", "rma.mv", "CR", random = "~ 1 | studyid/sampleid", vccon = list(sigma2 = c(1, 1)), method = "ML")
add("mv-vc-KA-UN", "rma.mv", "KA", V = "KAV", mods = "~ outcome - 1", random = "~ outcome | study", struct = "UN", vccon = list(tau2 = c(1, 1)))
add("mv-vc-KA-HCS", "rma.mv", "KA", V = "KAV", mods = "~ outcome - 1", random = "~ outcome | study", struct = "HCS", vccon = list(tau2 = c(1, 1)))
add("mv-vc-AS-3", "rma.mv", "AS", mods = "~ deltype", random = list("~ 1 | study", "~ 1 | esid", "~ 1 | deltype"), vccon = list(sigma2 = c(1, 2, 2)))
add("mv-l2-AS", "rma.mv", "AS", mods = "~ I(year - 2000)", random = "~ 1 | study/esid", lambda2 = 2)
add("mv-l2-AS-b", "rma.mv", "AS", mods = "~ deltype", random = "~ 1 | study/esid", lambda2 = 0.5)
add("mv-l1-CR", "rma.mv", "CR", mods = "~ criterion", random = "~ 1 | studyid/sampleid", lambda1 = 1)
add("mv-l12-KA", "rma.mv", "KA", V = "KAV", mods = "~ outcome + hrs", random = "~ outcome | study", struct = "UN", lambda1 = 0.5, lambda2 = 1)
add("mv-l1-AS-ML", "rma.mv", "AS", mods = "~ deltype", random = "~ 1 | study/esid", lambda1 = 0.2, method = "ML")
add("mv-l2-CR-noint", "rma.mv", "CR", mods = "~ criterion - 1", random = "~ 1 | studyid/sampleid", lambda2 = 10)
add("mv-np-KA", "rma.mv", "KA", V = "KAV", mods = "~ outcome - 1", random = "~ outcome | study", struct = "UN", control = list(nearpd = TRUE))
add("mv-np-KA-ML", "rma.mv", "KA", V = "KAV", mods = "~ outcome + hrs", random = "~ outcome | study", struct = "UN", method = "ML", control = list(nearpd = TRUE))
add("mv-np-AS", "rma.mv", "AS", random = "~ 1 | study/esid", control = list(nearpd = TRUE))
add("mv-np-CR-UN", "rma.mv", "CR", mods = "~ criterion - 1", random = "~ criterion | studyid", struct = "UN", control = list(nearpd = TRUE))
add("mv-np-AS-UN", "rma.mv", "AS", mods = "~ deltype - 1", random = "~ deltype | study", struct = "UN", control = list(nearpd = TRUE))
add("mv-np-AS-UN-off", "rma.mv", "AS", mods = "~ deltype - 1", random = "~ deltype | study", struct = "UN")

cs <- list()
for (id in names(S)) { t0 <- Sys.time(); cs[[id]] <- run(S[[id]]$fn, S[[id]]$data, S[[id]]$args)
   message(id, " ", round(as.numeric(Sys.time() - t0, units = "secs"), 1), "s", if (!is.null(cs[[id]]$error)) paste(" ERROR:", cs[[id]]$error) else "") }

# ---------------- 3. deltamethod with calculus ----------------
dm <- function(r) list(coef = num(r$tab$coef), se = num(r$tab$se), zval = num(r$tab$zval), pval = num(r$tab$pval),
                       ci.lb = num(r$tab$ci.lb), ci.ub = num(r$tab$ci.ub), vcov = num(r$vcov), names = rownames(r$tab), print = txt(r))
rundm <- function(expr) {
   w <- character(0)
   r <- withCallingHandlers(tryCatch(expr, error = function(e) list(error = conditionMessage(e))),
                            warning = function(c) { w <<- c(w, conditionMessage(c)); invokeRestart("muffleWarning") })
   if (is.list(r) && !is.null(r$error) && !inherits(r, "deltamethod")) return(list(error = r$error, warnings = w))
   c(dm(r), list(warnings = w))
}
b2 <- c(0.4, -1.2); V2 <- matrix(c(0.04, 0.01, 0.01, 0.09), 2)
b3 <- c(1.5, 0.3, 2.2); V3 <- matrix(c(0.10, 0.02, -0.01, 0.02, 0.05, 0.005, -0.01, 0.005, 0.2), 3)
fBD <- rma(yi, vi, mods = ~ length + wic, data = D$BD)
fMO <- rma(yi, vi, mods = ~ meanage, data = D$MO, method = "ML", level = 90)
fKO <- rma.mv(yi, vi, mods = ~ I(year - 1990), random = ~ 1 | district/school, data = D$KO)
dms <- list(
   v_exp1      = rundm(deltamethod(0.5, 0.04, fun = function(x) exp(x))),
   v_ratio     = rundm(deltamethod(b2, V2, fun = function(a, b) a / b)),
   v_two_out   = rundm(deltamethod(b2, V2, fun = function(a, b) c(a + b, a * b))),
   v_vecarg    = rundm(deltamethod(b3, V3, fun = function(x) c(sum(x), x[1] * x[2] / x[3]))),
   v_logit_o2  = rundm(deltamethod(b2, V2, fun = function(a, b) plogis(a + b), order = 2)),
   v_pow_o3    = rundm(deltamethod(b2, V2, fun = function(a, b) c(a^3 * b, exp(a) / (1 + b^2)), order = 3)),
   v_three_o2  = rundm(deltamethod(b3, V3, fun = function(a, b, c) c(a * b * c, log(a) + c^2), order = 2)),
   v_three_o3  = rundm(deltamethod(b3, V3, fun = function(a, b, c) a * exp(b) / c, order = 3)),
   v_H0_level  = rundm(deltamethod(b2, V2, fun = function(a, b) c(a - b, a * b), H0 = c(1, 0), level = 80)),
   v_named     = rundm(deltamethod(b2, V2, fun = function(a, b) c(sum = a + b, prod = a * b))),
   v_digits    = rundm(deltamethod(b2, V2, fun = function(a, b) sqrt(a^2 + b^2), digits = 2)),
   m_BD        = rundm(deltamethod(fBD, fun = function(b0, b1, b2) c(b1 / b2, b0 + 10 * b1))),
   m_MO_o2     = rundm(deltamethod(fMO, fun = function(b0, b1) tanh(b0 + 30 * b1), order = 2)),
   m_KO        = rundm(deltamethod(fKO, fun = function(x) exp(x))),
   m_KO_o3     = rundm(deltamethod(fKO, fun = function(b0, b1) exp(b0 + 5 * b1), order = 3)),
   m_vcov_warn = rundm(deltamethod(fMO, vcov = diag(2), fun = function(b0, b1) b0 * b1)),
   e_nargs     = rundm(deltamethod(b2, V2, fun = function(a, b, c) a)),
   e_order     = rundm(deltamethod(b2, V2, fun = function(a, b) a, order = 4)),
   e_asym      = rundm(deltamethod(b2, matrix(c(1, 2, 3, 4), 2), fun = function(a, b) a)),
   e_dim       = rundm(deltamethod(b3, V2, fun = function(x) x)),
   e_H0        = rundm(deltamethod(b2, V2, fun = function(a, b) c(a, b), H0 = c(1, 2, 3))))

out <- list(meta = list(R = R.version.string, metafor = as.character(packageVersion("metafor")),
                        calculus = as.character(packageVersion("calculus"))),
            data = lapply(D, as.list), KAV = KAV, cases = cs,
            dm_inputs = list(b2 = b2, V2 = V2, b3 = b3, V3 = V3), dm = dms)
writeLines(toJSON(out, auto_unbox = TRUE, digits = NA, null = "null", matrix = "rowmajor"), "pyfix14.json")
