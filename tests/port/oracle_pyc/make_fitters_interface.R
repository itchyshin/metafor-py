.libPaths(c("/Users/z3437171/metafor-work/Rlib-5.3-4", .libPaths()))  # R 5.3-4 private library first
suppressMessages(library(metafor)); stopifnot(packageVersion("metafor") == "5.3.4", startsWith(find.package("metafor"), "/Users/z3437171/metafor-work/Rlib-5.3-4"))
# Golden values for the fitter and interface fixes (Py-C lane of planning/overnight/ROSE-GAPS.md). Simulated data only.
# Run from this folder: Rscript make_fitters_interface.R  ->  fitters_interface.json
suppressMessages(library(jsonlite))
out <- list()
num <- function(x) if (is.null(x)) NULL else as.numeric(x)
warns <- function(expr) {          # value plus the warning messages, in order
  w <- character(0)
  val <- withCallingHandlers(tryCatch(expr, error = function(e) structure(conditionMessage(e), class = "err")),
                             warning = function(cond) { w <<- c(w, conditionMessage(cond)); invokeRestart("muffleWarning") })
  list(value = val, warnings = w)
}
capt <- function(expr) {           # stdout lines and message (stderr) lines
  msg <- NULL
  so <- capture.output(msg <- capture.output(invisible(suppressWarnings(expr)), type = "message"))
  list(stdout = so, messages = msg)
}

# ---- data ------------------------------------------------------------------------------------------------------
set.seed(4242); k <- 14
x <- round(rnorm(k), 3); vi <- round(runif(k, .01, .08), 4)
yi <- round(rnorm(k, .2 + .3 * x, sqrt(vi + exp(-2 + 1.2 * x))), 4)
sei <- round(sqrt(vi), 4)
dat <- data.frame(yi = yi, vi = vi, sei = sei, stderr = sei, vse = sei, x = x, study = rep(1:7, each = 2), one = 1)

n1 <- c(40, 55, 61, 80, 47, 90, 66, 52); n2 <- c(42, 50, 63, 77, 49, 88, 70, 51)
ai <- c(5, 9, 7, 15, 4, 20, 11, 6); ci <- c(9, 12, 14, 22, 10, 27, 15, 12)
tab <- data.frame(ai = ai, bi = n1 - ai, ci = ci, di = n2 - ci,
                  alloc = c("random", "alternate", "random", "systematic", "random", "alternate", "random", "random"))
esc <- escalc("RR", ai = ai, bi = bi, ci = ci, di = di, data = tab)

# ---- EWM-01: verbose output of rma() ----------------------------------------------------------------------------
v <- list()
v$reml1 <- capt(rma(yi, vi, data = dat, verbose = TRUE))
v$reml2 <- capt(rma(yi, vi, data = dat, verbose = 2))
v$ml_mods <- capt(rma(yi, vi, mods = ~ x, data = dat, method = "ML", verbose = TRUE))
v$pm <- capt(rma(yi, vi, data = dat, method = "PM", verbose = TRUE))
v$sjit <- capt(rma(yi, vi, data = dat, method = "SJIT", verbose = TRUE))
v$dlit <- capt(rma(yi, vi, data = dat, method = "DLIT", verbose = TRUE))
v$dl <- capt(rma(yi, vi, data = dat, method = "DL", verbose = 2))
tabNA <- tab; tabNA$ai[2] <- NA
x1i <- c(5, 9, 7, 15, 4, 20); x2i <- c(9, 12, 14, 22, 10, 27); t1i <- c(400, 550, 610, 800, 470, 900); t2i <- c(420, 500, 630, 770, 490, 880)
v$mh <- capt(rma.mh(ai = ai, bi = bi, ci = ci, di = di, data = tab, verbose = TRUE))
v$mh_na <- capt(rma.mh(ai = ai, bi = bi, ci = ci, di = di, data = tabNA, verbose = TRUE))
v$mh_irr <- capt(rma.mh(x1i = x1i, x2i = x2i, t1i = t1i, t2i = t2i, measure = "IRR", verbose = TRUE))
v$peto <- capt(rma.peto(ai = ai, bi = bi, ci = ci, di = di, data = tab, verbose = TRUE))
v$peto_na <- capt(rma.peto(ai = ai, bi = bi, ci = ci, di = di, data = tabNA, verbose = TRUE))
out$verbose <- v
out$rates <- list(x1i = x1i, x2i = x2i, t1i = t1i, t2i = t2i)

# ---- EWM-03: .chkviarg (R checks once per session; reset between cases) ---------------------------------------
reset <- function() assign("runvicheck", TRUE, envir = metafor:::.metafor)
chk <- list()
for (nm in c("sei", "stderr", "vse", "vi")) {
  reset()
  r <- warns(eval(bquote(rma(yi, .(as.name(nm)), data = dat))))
  chk[[nm]] <- list(warnings = r$warnings, beta = num(r$value$beta), tau2 = num(r$value$tau2))
}
reset()
first <- warns(rma(yi, sei, data = dat))$warnings
second <- warns(rma(yi, sei, data = dat))$warnings
chk$once <- list(first = first, second = second)
reset()
out$chkviarg <- chk

# ---- IF-10: ni carried from escalc into the fit; P21: measure carried too ---------------------------------------
f_esc <- rma(yi, vi, data = esc)
f_meas <- rma(measure = "RR", ai = ai, bi = bi, ci = ci, di = di, data = tab)
escNA <- esc; escNA$yi[3] <- NA
f_na <- suppressWarnings(rma(yi, vi, data = escNA))
rt <- regtest(f_esc, predictor = "ni")
rt_inv <- regtest(f_esc, predictor = "ninv")
f_mv <- rma.mv(yi, vi, random = ~ 1 | alloc, data = esc)
out$ni <- list(esc = num(f_esc$ni), meas = num(f_meas$ni), na_ni = num(f_na$ni), na_ni_f = num(f_na$ni.f),
               measure_esc = f_esc$measure, measure_meas = f_meas$measure, measure_mv = f_mv$measure, mv_ni = num(f_mv$ni),
               regtest_ni = list(zval = rt$zval, pval = rt$pval, est = num(rt$est)),
               regtest_ninv = list(zval = rt_inv$zval, pval = rt_inv$pval, est = num(rt_inv$est)))

# ---- IF-14: na.action ---------------------------------------------------------------------------------------------
datNA <- dat; datNA$yi[2] <- NA
op <- options(na.action = "na.fail")
e_uni <- tryCatch(rma(yi, vi, data = datNA), error = function(e) conditionMessage(e))
e_mv <- tryCatch(rma.mv(yi, vi, random = ~ 1 | study, data = datNA), error = function(e) conditionMessage(e))
options(na.action = "na.exclude")
f_ex <- warns(rma(yi, vi, data = datNA))
f_ex_mv <- warns(rma.mv(yi, vi, random = ~ 1 | study, data = datNA))
options(op)
out$na_action <- list(fail_uni = e_uni, fail_mv = e_mv,
                      exclude_uni = list(beta = num(f_ex$value$beta), tau2 = num(f_ex$value$tau2), k = f_ex$value$k, warnings = f_ex$warnings),
                      exclude_mv = list(beta = num(f_ex_mv$value$beta), sigma2 = num(f_ex_mv$value$sigma2), logLik = as.numeric(logLik(f_ex_mv$value)),
                                        k = f_ex_mv$value$k, warnings = f_ex_mv$warnings))

# ---- BOTH-rma.ls-alpha-bounds-ignored (Py), EWM-13 -----------------------------------------------------------------
ls0 <- rma(yi, vi, scale = ~ x, data = dat)
ls1 <- warns(rma(yi, vi, scale = ~ x, data = dat, control = list(alpha.min = c(-10, -10), alpha.max = c(10, 10))))
ls2 <- warns(rma(yi, vi, scale = ~ x, data = dat, control = list(alpha.min = c(-10, -10), alpha.max = c(10, 0.5))))
ls3 <- warns(rma(yi, vi, scale = ~ x, data = dat, control = list(alpha.min = c(-10, -Inf), alpha.max = c(10, 0.5))))
out$alpha_bounds <- list(
  free = list(alpha = num(ls0$alpha), se = num(ls0$se.alpha)),
  wide = list(alpha = num(ls1$value$alpha), se = num(ls1$value$se.alpha), warnings = ls1$warnings),
  binding = list(alpha = num(ls2$value$alpha), se = num(ls2$value$se.alpha), tau2 = num(ls2$value$tau2),
                 beta = num(ls2$value$beta), warnings = ls2$warnings, print = capture.output(print(ls2$value))),
  onesided = list(error = as.character(ls3$value)))

# ---- PY-rma_mv-control-key-spelling, BOTH-rma_mv-optimizer-control-discarded (Py) -----------------------------------
m_one <- warns(rma.mv(yi, vi, random = ~ 1 | one, data = dat))
m_one_f <- warns(rma.mv(yi, vi, random = ~ 1 | one, data = dat, control = list(check.k.gtr.1 = FALSE)))
m_remlf <- rma.mv(yi, vi, random = ~ 1 | study, data = dat, control = list(REMLf = FALSE))
m_opt <- rma.mv(yi, vi, random = ~ 1 | study, data = dat, control = list(iter.max = 1000, rel.tol = 1e-10))
out$mv_control <- list(one = list(sigma2 = num(m_one$value$sigma2), warnings = m_one$warnings),
                       one_free = list(sigma2 = num(m_one_f$value$sigma2), warnings = m_one_f$warnings),
                       remlf = list(logLik = as.numeric(logLik(m_remlf)), sigma2 = num(m_remlf$sigma2)),
                       opt = list(sigma2 = num(m_opt$sigma2), beta = num(m_opt$beta), logLik = as.numeric(logLik(m_opt))))
out$uni_control <- list(tau2_init = num(rma(yi, vi, data = dat, control = list(tau2.init = 0.1, tua2.max = 5))$tau2))

# ---- PY-rma_glmm-control-subsets-ignored ----------------------------------------------------------------------------
xi <- c(5, 9, 7, 15, 4, 20, 11, 6); ni <- n1
g0 <- rma.glmm(measure = "PLO", xi = xi, ni = ni)
g1 <- warns(rma.glmm(measure = "PLO", xi = xi, ni = ni, control = list(glmerCtrl = list(calc.derivs = FALSE), optCtrl = list(maxit = 500))))
out$glmm_control <- list(beta = num(g0$beta), tau2 = num(g0$tau2), beta_ctrl = num(g1$value$beta), tau2_ctrl = num(g1$value$tau2),
                         warnings = g1$warnings)

# ---- EWM-16: escalc ZCOR with |ri| = 1 ------------------------------------------------------------------------------
z <- warns(escalc("ZCOR", ri = c(1, .5, -1, .3), ni = c(20, 30, 40, 25)))
out$zcor <- list(yi = num(z$value$yi), vi = num(z$value$vi), warnings = z$warnings)

# ---- IF-16: escalc result used as a data frame ---------------------------------------------------------------------
df <- as.data.frame(esc)
rd <- dfround(esc, 2)
out$escalc_frame <- list(names = names(df), alloc = as.character(esc$alloc), yi = num(df$yi), vi = num(df$vi),
                         round_yi = num(rd$yi), round_vi = num(rd$vi), round_ai = num(rd$ai), nrow = nrow(df))

out$inputs <- list(dat = dat, tab = tab, datNA_row = 2, escNA_row = 3, xi = xi, ni = ni, zcor_ri = c(1, .5, -1, .3), zcor_ni = c(20, 30, 40, 25))
writeLines(toJSON(out, digits = NA, auto_unbox = TRUE, null = "null", na = "null"), "fitters_interface.json")
