# SPDX-License-Identifier: GPL-2.0-or-later
# Oracle for tests/port/test_lbfgsb_port.py: R 4.6.0 optim(method = "L-BFGS-B") on a set of problems, including the
# quantile-matching least-squares fits of estmeansd::qe.fit (normal, log-normal, gamma, Weibull, beta).
# Run from the repository root:
#   Rscript tests/port/oracle_pyfix17/make_lbfgsb.R
# For the reference-BLAS oracle (the BLAS the Python port reproduces; R on this Mac defaults to vecLib, whose ddot
# can differ in the last bits) run the R binary with the reference BLAS first on the dynamic-library path:
#   mkdir -p /tmp/refblas && ln -sf /Library/Frameworks/R.framework/Versions/4.6/Resources/lib/libRblas.0.dylib /tmp/refblas/libRblas.dylib
#   R_HOME=/Library/Frameworks/R.framework/Resources DYLD_LIBRARY_PATH=/tmp/refblas \
#     /Library/Frameworks/R.framework/Resources/bin/exec/R --no-echo --no-restore --file=tests/port/oracle_pyfix17/make_lbfgsb.R
# Environment variable LBFGSB_OUT overrides the output file name (used to make the vecLib comparison file).
.libPaths(c("/Users/z3437171/metafor-work/Rlib-5.3-4", .libPaths()))
library(jsonlite)
outfile <- Sys.getenv("LBFGSB_OUT", "tests/port/oracle_pyfix17/lbfgsb.json")

hx <- function(v) sprintf("%a", v)
res <- list()
add <- function(name, fn, par, gr = NULL, lower = -Inf, upper = Inf, control = list(), extra = list()) {
  npar <- length(par)
  ctl <- control
  # decimal values in JSON are rounded to 15 significant digits; the *_hex fields carry the exact doubles
  base <- list(name = name, par0 = par, lower = rep_len(lower, npar), upper = rep_len(upper, npar),
               par0_hex = hx(par), lower_hex = hx(rep_len(lower, npar)), upper_hex = hx(rep_len(upper, npar)),
               has_gr = !is.null(gr), control = ctl, f_start = fn(par), f_start_hex = hx(fn(par)))
  r <- tryCatch(optim(par, fn, gr, method = "L-BFGS-B", lower = lower, upper = upper, control = ctl),
                error = function(e) e)
  if (inherits(r, "error")) {   # R stops (e.g. "L-BFGS-B needs finite values of 'fn'"): record the message
    ent <- c(base, list(error = conditionMessage(r)), extra)
  } else {
    ent <- c(base, list(f_par = fn(r$par), f_par_hex = hx(fn(r$par)), par = unname(r$par), value = r$value, par_hex = hx(r$par),
                        value_hex = hx(r$value), counts = unname(r$counts), convergence = r$convergence,
                        message = r$message), extra)
  }
  res[[length(res) + 1]] <<- ent
}

fr  <- function(x) 100 * (x[2] - x[1]^2)^2 + (1 - x[1])^2
grr <- function(x) c(-400 * x[1] * (x[2] - x[1]^2) - 2 * (1 - x[1]), 200 * (x[2] - x[1]^2))
add("rosen_nograd", fr, c(-1.2, 1))
add("rosen_grad", fr, c(-1.2, 1), grr)
add("rosen_bnd_grad", fr, c(-1.2, 1), grr, lower = c(-2, -2), upper = c(0.5, 2))
add("rosen_bnd_nograd", fr, c(-1.2, 1), lower = c(-2, -2), upper = c(0.5, 2))
add("rosen_maxit5", fr, c(-1.2, 1), grr, control = list(maxit = 5))
add("rosen_factr_pgtol_lmm", fr, c(-1.2, 1), grr, control = list(factr = 1e12, pgtol = 1e-3, lmm = 3))
add("rosen_ndeps", fr, c(-1.2, 1), control = list(ndeps = c(1e-5, 1e-5)))

# bounded quadratic hitting two bounds (3-d, analytic gradient), one variable free
cc <- c(3, -2, 0.5); ww <- c(1, 4, 2)
fq <- function(x) sum(ww * (x - cc)^2)
gq <- function(x) 2 * ww * (x - cc)
add("quad_bound3", fq, c(1, 1, 1), gq, lower = c(0, -1, -Inf), upper = c(2, 1, Inf))

# Wood function (4-d), numerical gradient, box bounds
fw <- function(x) 100 * (x[1]^2 - x[2])^2 + (x[1] - 1)^2 + (x[3] - 1)^2 + 90 * (x[3]^2 - x[4])^2 +
  10.1 * ((x[2] - 1)^2 + (x[4] - 1)^2) + 19.8 * (x[2] - 1) * (x[4] - 1)
add("wood4_box", fw, c(-3, -1, -3, -1), lower = rep(-10, 4), upper = rep(10, 4))
add("wood4_unbounded", fw, c(-3, -1, -3, -1))

# extended Rosenbrock, 5-d, numerical gradient, bounds
fr5 <- function(x) sum(100 * (x[-1] - x[-5]^2)^2 + (1 - x[-5])^2)
add("rosen5_box", fr5, c(-1.2, 1, -1.2, 1, -1.2), lower = rep(-2, 5), upper = rep(2, 5))

# parscale and fnscale; one-sided bounds
fps <- function(x) 100 * (x[1] - 0.3)^2 + (x[2] - 30)^2 / 100 + 0.01 * x[1] * x[2]
add("parscale_fnscale", fps, c(1, 5), control = list(parscale = c(0.1, 10), fnscale = 5))
f1s <- function(x) (x[1] - 2)^2 + exp(x[2]) + x[1] * x[2]
add("onesided_lower", f1s, c(0, 2), lower = c(-Inf, 0.5))

# quantile-matching least squares, as in estmeansd::qe.fit
sets <- list(
  A_minmedmax = list(quants = c(1, 5, 20), n = 50, kind = "mmm"),
  B_q1medq3   = list(quants = c(2, 4, 9), n = 100, kind = "q"),
  C_five      = list(quants = c(1, 3, 5, 8, 15), n = 40, kind = "five"))
for (sn in names(sets)) {
  s <- sets[[sn]]; qs <- s$quants; n <- s$n
  probs <- switch(s$kind, mmm = c(1/n, 0.5, 1 - 1/n), q = c(0.25, 0.5, 0.75),
                  five = c(1/n, 0.25, 0.5, 0.75, 1 - 1/n))
  lo <- qs[1]; hi <- qs[length(qs)]
  if (s$kind == "q") { lo <- qs[1]; hi <- qs[3] }
  med <- qs[(length(qs) + 1) / 2]
  ex <- function(fam) list(family = fam, set = sn, probs = probs, quants = qs, n = n,
                           probs_hex = hx(probs), quants_hex = hx(qs))
  # normal
  fN <- function(th) sum((qnorm(probs, th[1], th[2]) - qs)^2)
  add(paste0("qnorm_", sn), fN, c(med, (hi - lo) / 4), lower = c(lo, 0.001), upper = c(hi, 50), extra = ex("norm"))
  # log-normal
  fL <- function(th) sum((qlnorm(probs, th[1], th[2]) - qs)^2)
  add(paste0("qlnorm_", sn), fL, c(log(med), 0.5), lower = c(log(lo), 0.001), upper = c(log(hi), 10), extra = ex("lnorm"))
  # gamma
  fG <- function(th) sum((qgamma(probs, shape = th[1], rate = th[2]) - qs)^2)
  add(paste0("qgamma_", sn), fG, c(2, 2 / med), lower = c(0.001, 0.001), upper = c(100, 100), extra = ex("gamma"))
  # Weibull
  fW <- function(th) sum((qweibull(probs, shape = th[1], scale = th[2]) - qs)^2)
  add(paste0("qweibull_", sn), fW, c(1.5, 1.2 * med), lower = c(0.001, 0.001), upper = c(100, 100), extra = ex("weibull"))
  # the line search can step to a tiny shape where qweibull overflows to Inf (R stops with an error, recorded
  # above for the sets where it happens); the same fit with a guard that returns 1e10 for a non-finite value
  fWg <- function(th) { v <- fW(th); if (is.finite(v)) v else 1e10 }
  add(paste0("qweibullguard_", sn), fWg, c(1.5, 1.2 * med), lower = c(0.001, 0.001), upper = c(100, 100),
      extra = ex("weibullguard"))
  # beta, data scaled into (0,1)
  qb <- qs / (1.05 * hi)
  fB <- function(th) sum((qbeta(probs, th[1], th[2]) - qb)^2)
  add(paste0("qbeta_", sn), fB, c(2, 2), lower = c(0.001, 0.001), upper = c(40, 40),
      extra = c(ex("beta"), list(quants_scaled = qb, quants_scaled_hex = hx(qb))))
}

writeLines(toJSON(list(meta = list(R = R.version.string, platform = R.version$platform,
                                   BLAS = sessionInfo()$BLAS, problems = length(res)),
                       problems = res), digits = NA, auto_unbox = TRUE, pretty = TRUE, na = "string"), outfile)
cat("wrote", outfile, "with", length(res), "problems\n")
