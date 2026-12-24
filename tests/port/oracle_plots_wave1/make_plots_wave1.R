# SPDX-License-Identifier: GPL-2.0-or-later
# R oracle for tests/port/test_plots_wave1.py (metafor 5.3-4): gosh() with random subsets (R's own draws),
# plot.gosh.rma(trim=) and its pairs() display for models with moderators, qqnorm() with rstudent residuals of
# rma.mh / rma.peto and with the simulated envelope, baujat() for person-time rma.mh fits, labbe(ci=, pi=) for
# rma.mh, plot.profile.rma() for several components, plot.vif.rma() of vif(sim=).  Simulated data only.
#
# Run from this folder (the trace harness lives outside the repository; only this generator needs it):
#   ORACLE_LIB=/Users/z3437171/metafor-work/Rlib-5.3-4 TRACE_LIB=<path to trace-lib.R> Rscript make_plots_wave1.R
# Writes plots_wave1.json.gz next to this file.
source(Sys.getenv("TRACE_LIB")); E <- mk_env()
hex <- function(v) sprintf("%a", v)

set.seed(20261130)
k <- 12
x1 <- round(rnorm(k), 3)
x2 <- round(0.6 * x1 + rnorm(k, 0, 0.6), 3)
vi <- round(runif(k, 0.01, 0.12), 4)
yi <- round(0.3 + 0.25 * x1 + rnorm(k, 0, sqrt(vi + 0.04)), 4)
slab <- paste0("S", 1:k)
cl <- rep(1:6, each = 2); es <- 1:k
ai <- c(12, 5, 8, 20, 3, 15, 9, 11, 7, 14); n1i <- c(40, 30, 35, 60, 25, 50, 45, 38, 33, 52)
ci <- c(8, 7, 5, 14, 6, 9, 10, 6, 9, 8);   n2i <- c(42, 28, 36, 58, 27, 49, 44, 40, 31, 50)
t1i <- n1i * 10 + c(3, 1, 4, 1, 5, 9, 2, 6, 5, 3); t2i <- n2i * 9 + c(2, 7, 1, 8, 2, 8, 1, 8, 2, 8)
slab2 <- paste0("T", 1:10)
dat <- data.frame(yi, vi, x1, x2, cl, es)
data <- list(yi = yi, vi = vi, x1 = x1, x2 = x2, slab = slab, cl = cl, es = es, ai = ai, n1i = n1i, ci = ci, n2i = n2i,
             t1i = t1i, t2i = t2i, slab2 = slab2)

res   <- rma(yi, vi, method = "DL", slab = slab)
resM  <- rma(yi, vi, mods = ~ x1, method = "DL", slab = slab)
res9  <- rma(yi[1:9], vi[1:9], method = "DL", slab = slab[1:9])
resM8 <- rma(yi, vi, mods = ~ x1, data = dat[1:8, ], method = "DL")
resM2 <- rma(yi, vi, mods = ~ x1 + x2, method = "DL")
mhOR  <- rma.mh(ai = ai, n1i = n1i, ci = ci, n2i = n2i, measure = "OR", slab = slab2)
mhRR  <- rma.mh(ai = ai, n1i = n1i, ci = ci, n2i = n2i, measure = "RR", slab = slab2)
mhIRR <- rma.mh(x1i = ai, x2i = ci, t1i = t1i, t2i = t2i, measure = "IRR", slab = slab2)
mhIRD <- rma.mh(x1i = ai, x2i = ci, t1i = t1i, t2i = t2i, measure = "IRD", slab = slab2)
peto  <- rma.peto(ai = ai, n1i = n1i, ci = ci, n2i = n2i, slab = slab2)
mv    <- rma.mv(yi, vi, random = ~ 1 | cl/es, data = dat, control = list(rel.tol = 1e-10))

cases <- list()
add <- function(name, f, ...) {
  cat("case", name, "\n")
  w <- character(0)
  r <- withCallingHandlers(
    tryCatch(run_traced(E, f, ...), error = function(e) list(error = conditionMessage(e))),
    warning = function(cnd) { w <<- c(w, conditionMessage(cnd)); invokeRestart("muffleWarning") })
  if (!is.null(r$error)) { cat("  ERROR:", r$error, "\n"); cases[[name]] <<- r; return(invisible()) }
  r$ret <- conv(if (is.data.frame(r$ret)) as.list(r$ret) else r$ret)
  r$warnings <- w
  cases[[name]] <<- r
}
# pairs(): record the plotted matrix and the arguments (the diagonal panels call traced primitives)
E$pairs <- function(x, ...) {
  a <- list(...)
  rv <- graphics::pairs(x, ...)
  E$.trace[[length(E$.trace) + 1]] <- list(fn = "pairs", args = list(x = conv(c(unname(as.matrix(x)))), ncol = ncol(x),
    pch = conv(a$pch), cex = conv(a$cex), col = conv(a$col),
    labels = unname(sapply(a$labels, function(l) paste(deparse(l), collapse = "")))))
  invisible(rv)
}
# plot() of a profile.rma component inside plot.profile.rma must reach the traced copy
tplot <- E$plot
E$plot <- function(x, ...) if (!missing(x) && inherits(x, "profile.rma")) E$plot.profile.rma(x, ...) else tplot(x, ...)

gdesc <- function(g) list(res = conv(as.list(g$res)), names = colnames(g$res), incl = conv(unname(as.matrix(g$incl)) * 1),
                          nrow = nrow(g$incl), fit = unname(g$fit))

# ---- gosh(): random subsets with R's generator -------------------------------------------------------------------
gosh_cases <- list()
gR  <- gosh(res, subsets = 300, seed = 11, progbar = FALSE)
gosh_cases[["rand.DL"]]  <- c(gdesc(gR), list(fit_name = "res", subsets = 300, seed = 11, prob = hex(dbinom(1:k, k, 0.5))))
gRM <- gosh(resM, subsets = 150, seed = 5, progbar = FALSE)
gosh_cases[["rand.mods"]] <- c(gdesc(gRM), list(fit_name = "resM", subsets = 150, seed = 5, prob = hex(dbinom(2:k, k, 0.5))))
set.seed(77); u0 <- runif(3)
gS <- gosh(res, subsets = 40, progbar = FALSE); u1 <- runif(1)
gosh_cases[["rand.stream"]] <- c(gdesc(gS), list(fit_name = "res", subsets = 40, preseed = 77, predraws = 3, after = hex(u1),
                                                  prob = hex(dbinom(1:k, k, 0.5))))
gMH <- gosh(mhOR, subsets = 60, seed = 3, progbar = FALSE)
gosh_cases[["rand.mh"]] <- c(gdesc(gMH), list(fit_name = "mhOR", subsets = 60, seed = 3, prob = hex(dbinom(1:10, 10, 0.5))))
g9  <- gosh(res9, progbar = FALSE)
gM8 <- gosh(resM8, progbar = FALSE)
gosh_cases[["exact.9"]]  <- c(gdesc(g9), list(fit_name = "res9"))
gosh_cases[["exact.M8"]] <- c(gdesc(gM8), list(fit_name = "resM8"))
msg <- function(expr) { m <- character(0); withCallingHandlers(expr, message = function(c) { m <<- c(m, conditionMessage(c)); invokeRestart("muffleMessage") }); m }
old <- pbapply::pboptions(type = "none")
gosh_msgs <- list(exact = msg(gosh(res9)), random = msg(gosh(res, subsets = 20, seed = 1)),
                  paste0 = sapply(c(1e5, 1e6, 123456, 3e5, 1200000, 4095), function(n) paste0("Fitting ", n, " models")))
pbapply::pboptions(old)

# ---- plot.gosh.rma(): trim and the pairs() display ---------------------------------------------------------------
add("plot.gosh.trim",       "plot.gosh.rma", g9, trim = 0.05)
add("plot.gosh.trim.list",  "plot.gosh.rma", g9, het = "tau2", trim = list(c(0.1, 0.02), 0.03), out = 2)
add("plot.gosh.trim.vec",   "plot.gosh.rma", g9, het = "QE", trim = c(0.02, 0.1), yhist = FALSE)
add("plot.gosh.pairs",      "plot.gosh.rma", gM8)
add("plot.gosh.pairs.out",  "plot.gosh.rma", gM8, het = "QE", out = 3, breaks = 12, adjust = 1.3)
add("plot.gosh.pairs.trim", "plot.gosh.rma", gM8, het = "tau2", trim = 0.02, col = "blue", alpha = c(0.3, 0.4), lwd = 0)
add("plot.gosh.pairs.rand", "plot.gosh.rma", gRM, het = "H2")

# ---- qqnorm(): rstudent for rma.mh / rma.peto, the envelope with R's draws ------------------------------------
add("qqnorm.mh.rstudent",   "qqnorm.rma.mh", mhOR, type = "rstudent")
add("qqnorm.mh.rstudent.l", "qqnorm.rma.mh", mhRR, type = "rstudent", label = 3, grid = TRUE)
add("qqnorm.irr.rstudent",  "qqnorm.rma.mh", mhIRR, type = "rstudent", label = "all", pos = 24)
add("qqnorm.peto.rstudent", "qqnorm.rma.peto", peto, type = "rstudent", label = 2)
add("qqnorm.env.seed",      "qqnorm.rma.uni", res, seed = 4)
add("qqnorm.env.raw",       "qqnorm.rma.uni", resM, reps = 300, smooth = FALSE, bonferroni = TRUE, seed = 2)
add("qqnorm.env.out",       "qqnorm.rma.uni", res, reps = 200, seed = 9, label = "out", level = 60)
add("qqnorm.env.stream",    function() { set.seed(5); E$qqnorm.rma.uni(res, reps = 150) })
add("qqnorm.env.rstudent",  "qqnorm.rma.uni", res, type = "rstudent", reps = 120, seed = 31)

# ---- baujat(): person-time rma.mh fits, progbar ------------------------------------------------------------------
add("baujat.irr",  "baujat.rma", mhIRR)
add("baujat.ird",  "baujat.rma", mhIRD, symbol = "slab", progbar = TRUE)
add("baujat.mh.pb", "baujat.rma", mhOR, progbar = TRUE, symbol = 19)

# ---- labbe(ci=, pi=) beyond rma.uni ------------------------------------------------------------------------------
add("labbe.mhRR.ci",  "labbe.rma", mhRR, ci = TRUE, transf = exp)
add("labbe.irr.ci",   "labbe.rma", mhIRR, ci = "gray80", legend = TRUE)
# predict() of an rma.mh fit has no prediction interval: R stops in polygon() when pi= is requested
add("labbe.mh.pi.err",  "labbe.rma", mhOR, ci = TRUE, pi = TRUE)
add("labbe.ird.pi.err", "labbe.rma", mhIRD, pi = TRUE)
add("labbe.peto.err", "labbe.rma", peto, ci = TRUE)

# ---- plot.profile.rma(): several components ----------------------------------------------------------------------
pm <- profile(mv, steps = 6, progbar = FALSE, plot = FALSE)
pdesc <- function(p) list(sigma2 = p[[1]], ll = p[[2]], xlim = p$xlim, ylim = p$ylim, vc = p$vc, maxll = p$maxll,
                          method = p$method, xlab = conv(p$xlab), title = conv(p$title), exp = isTRUE(p$exp), comps = p$comps)
profile_obj <- list(comps = pm$comps, parts = lapply(seq_len(pm$comps), function(j) pdesc(pm[[j]])),
                    outer_names = names(pm), outer_method = conv(pm$method))
add("plot.profile.multi",       "plot.profile.rma", pm)
add("plot.profile.multi.opts",  "plot.profile.rma", pm, cline = TRUE, xlab = "value", main = c("A", "B"), refline = FALSE, pch = 21)
add("plot.profile.multi.ylab",  "plot.profile.rma", pm, ylab = c("L1", "L2"), cline = 0.9, xlim = c(0, 0.2))

# ---- plot.vif.rma() of vif(sim=) ----------------------------------------------------------------------------------
vM <- vif(resM2, sim = 120, seed = 1, progbar = FALSE)
add("plot.vif.sim",      "plot.vif.rma", vM)
add("plot.vif.sim.opts", "plot.vif.rma", vM, lwd = c(2, 1), breaks = 8, freq = TRUE)

out <- list(data = data, gosh = gosh_cases, gosh_msgs = gosh_msgs, profile_obj = profile_obj, cases = cases,
            meta = list(metafor = as.character(packageVersion("metafor")), R = R.version.string))
con <- gzfile("plots_wave1.json.gz", "w"); writeLines(toJSON(out, auto_unbox = TRUE, digits = NA, null = "null", na = "string"), con); close(con)
cat("wrote plots_wave1.json.gz\n")
