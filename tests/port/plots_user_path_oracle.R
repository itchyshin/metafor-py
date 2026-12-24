# SPDX-License-Identifier: GPL-2.0-or-later
# R oracle for tests/port/test_plots_user_path.py: plots called through the R generics (forest, funnel, addpoly,
# regplot, plot) on simulated data, recorded with the W3 trace harness (every graphics primitive and its arguments,
# in R's order).  Warnings that R raises during each call are kept in `warnings`.
#
# Run from this folder:
#   ORACLE_LIB=/Users/z3437171/metafor-work/Rlib-5.3-4 Rscript plots_user_path_oracle.R
# Writes plots_user_path_oracle.json.gz next to this file.
source("/Users/z3437171/Dropbox/Github Local/metafor-py/planning/w3/trace-lib.R"); E <- mk_env()
set.seed(20261128)
k <- 14
cl <- rep(1:7, each = 2); es <- 1:k
x1 <- round(rnorm(k), 4)
vi <- round(runif(k, 0.01, 0.12), 5)
yi <- round(0.3 + 0.2 * x1 + rnorm(k, 0, sqrt(vi + 0.05)), 5)
slab <- paste0("S", 1:k)
dat <- data.frame(yi, vi, x1, cl, es, slab)
# asymmetric data for trim-and-fill (small studies with large effects)
vit <- round(seq(0.005, 0.2, length.out = 12), 5)
yit <- round(0.2 + 1.8 * sqrt(vit) * runif(12, 0.6, 1.4), 5)
# 2x2 tables
ai <- c(12, 5, 8, 20, 3, 15, 9, 11); n1i <- c(40, 30, 35, 60, 25, 50, 45, 38)
ci <- c(8, 7, 5, 14, 6, 9, 10, 6);  n2i <- c(42, 28, 36, 58, 27, 49, 44, 40)
CT <- list(threshold = 1e-12, maxiter = 1000)

res  <- rma(yi, vi, data = dat, method = "DL", slab = slab)
resR <- rma(yi, vi, data = dat, method = "REML", slab = slab, control = CT)
resM <- rma(yi, vi, mods = ~ x1, data = dat, method = "DL", slab = slab)
mv   <- rma.mv(yi, vi, random = ~ 1 | cl/es, data = dat, slab = slab, control = list(rel.tol = 1e-10))
mvM  <- rma.mv(yi, vi, mods = ~ x1, random = ~ 1 | cl/es, data = dat, slab = slab, control = list(rel.tol = 1e-10))
# small fits for the forest plots of meta-regressions (one 10000-point polygon per study)
d6   <- dat[1:6, ]
resM6 <- rma(yi, vi, mods = ~ x1, data = d6, method = "DL", slab = slab)
mvM6 <- rma.mv(yi, vi, mods = ~ x1, random = ~ 1 | cl/es, data = d6, slab = slab, control = list(rel.tol = 1e-10))
ls   <- rma(yi, vi, mods = ~ x1, scale = ~ x1, data = dat, slab = slab)
mh   <- rma.mh(ai = ai, n1i = n1i, ci = ci, n2i = n2i, measure = "OR")
peto <- rma.peto(ai = ai, n1i = n1i, ci = ci, n2i = n2i)
rt   <- rma(yit, vit, method = "FE")
tf   <- trimfill(rt)
sub1 <- rma(yi, vi, data = dat, subset = x1 < 0, method = "DL")
sub2 <- rma(yi, vi, data = dat, subset = x1 >= 0, method = "DL")
glmm <- rma.glmm(ai = ai, n1i = n1i, ci = ci, n2i = n2i, measure = "OR")
sel  <- selmodel(resR, type = "stepfun", steps = c(0.05, 1))
cu   <- cumul(res)
inf  <- influence(res)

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
# S3 dispatch to the traced copies of the methods (UseMethod() would find the untraced namespace originals)
G <- function(fn) function(x, ...) {
  for (cl in c(class(x), "default")) {
    m <- paste0(fn, ".", cl)
    if (exists(m, envir = E, inherits = FALSE)) return(E[[m]](x, ...))
  }
  stop("no method")
}

# forest(): every class R's forest.rma() accepts, numbers, cumul objects
add("forest.mv",        G("forest"), mv)
add("forest.mv.w",      G("forest"), mv, showweights = TRUE)
add("forest.mv.rowsum", G("forest"), mv, showweights = "rowsum")
add("forest.mv.pred",   G("forest"), mv, addpred = TRUE)
add("forest.mvM6",      G("forest"), mvM6)
add("forest.mh",        G("forest"), mh)
add("forest.peto",      G("forest"), peto, atransf = exp)
add("forest.ls",        G("forest"), ls)
add("forest.yivi",      G("forest"), yi, vi, slab = slab)
add("forest.yisei",     G("forest"), yi, sei = sqrt(vi))
add("forest.cumul",     G("forest"), cu)
add("forest.mods.dist", G("forest"), resM6, predstyle = "dist")
add("forest.annosym",   G("forest"), res, annosym = c(" (", " to ", ")"))
add("forest.xlim1",     G("forest"), res, xlim = 1)
add("forest.header1",   G("forest"), res, header = 1)
esc  <- escalc(measure = "OR", ai = ai, n1i = n1i, ci = ci, n2i = n2i)
add("forest.escalc",    G("forest"), esc)
add("funnel.escalc",    G("funnel"), esc)
add("forest.glmm",      G("forest"), glmm)
add("forest.glmm.w",    G("forest"), glmm, showweights = TRUE)
add("forest.sel",       G("forest"), sel)
add("forest.sel.w",     G("forest"), sel, showweights = TRUE)
add("forest.tabfig1",   G("forest"), res, tabfig = 1)
add("forest.predlim",   G("forest"), resR, predstyle = "dist", predlim = c(-1, 1.5), fonts = "sans")
add("forest.yivi.tabfig3", G("forest"), yi, vi, tabfig = 3)
# addpoly() after forest(): subgroup polygons on the open plot
add("addpoly.sub", function() {
  G("forest")(res, addfit = FALSE, ylim = c(-2, k + 3), rows = (k + 2):3)
  G("addpoly")(sub1, row = 2, mlab = "x1 < 0")
  G("addpoly")(sub2, row = 1, mlab = "x1 >= 0")
})
add("addpoly.mv", function() {
  G("forest")(res, addfit = FALSE, ylim = c(-1, k + 3), rows = (k + 1):2)
  G("addpoly")(mv, row = 1)
})
# funnel(): trim-and-fill, numbers, rma.mv / rma.ls, the addtau2 warnings
add("funnel.tf",        G("funnel"), tf)
add("funnel.tf.legend", G("funnel"), tf, legend = TRUE)
add("funnel.tf.opts",   G("funnel"), tf, pch.fill = 1, col = "blue", bg = "gray75")
add("funnel.yivi",      G("funnel"), yi, vi)
add("funnel.mv",        G("funnel"), mv, addtau2 = TRUE)
add("funnel.mods.tau2", G("funnel"), resM, addtau2 = TRUE)
add("funnel.ls",        G("funnel"), ls)
add("funnel.colours",   G("funnel"), resR, shade = "gray75", back = "gray95", hlines = "gray55")
# regplot(): rma.mv and rma.ls, the prediction-interval warning
add("regplot.mvM",      G("regplot"), mvM)
add("regplot.mvM.pi",   G("regplot"), mvM, pi = TRUE)
add("regplot.ls",       G("regplot"), ls)
add("regplot.ls.pi",    G("regplot"), ls, pi = TRUE)
# qqnorm(): the default simulated envelope (random in R: compared in distribution), rma.ls, selmodel
add("qqnorm.env",       G("qqnorm"), res)
add("qqnorm.env.big",   G("qqnorm"), resR, reps = 20000, smooth = FALSE, seed = 1)
add("qqnorm.env.bonf",  G("qqnorm"), resR, reps = 20000, smooth = FALSE, bonferroni = TRUE, envelope = "pink", seed = 2)
add("qqnorm.ls",        G("qqnorm"), ls, envelope = FALSE)
add("qqnorm.sel",       G("qqnorm"), sel)
# plot() of cumul() and influence() results
add("plot.cumul",       G("plot"), cu)
add("plot.infl",        G("plot"), inf)

# gosh(): all 2^14 - 1 subsets (the random-subset results of Python are looked up in this table)
gx <- gosh(res, progbar = FALSE)
cases[["gosh.exact"]] <- list(res = conv(as.list(gx$res)), incl = conv(unname(as.matrix(gx$incl)) * 1))
# stats::supsmu(), which smooths the qqnorm() envelope (deterministic: compared at 1e-10)
sup <- list()
for (i in 1:12) {
  n <- c(5, 8, 14, 14, 20, 50, 200, 11, 14, 30, 9, 60)[i]
  xs <- if (i %% 4 == 0) round(rnorm(n), 1) else rnorm(n)
  ys <- sin(xs) + rnorm(n, 0, 0.3)
  bass <- if (i %% 3 == 0) 5 else 0
  span <- if (i == 7) 0.3 else "cv"
  sm <- supsmu(xs, ys, span = span, bass = bass)
  sup[[i]] <- list(x = xs, y = ys, bass = bass, span = span, sx = sm$x, sy = sm$y)
}
cases[["supsmu"]] <- sup
inp <- list(yi = num(yi), vi = num(vi), x1 = num(x1), cl = num(cl), es = num(es), slab = slab,
            yit = num(yit), vit = num(vit), ai = num(ai), n1i = num(n1i), ci = num(ci), n2i = num(n2i),
            mv_sigma2 = num(mv$sigma2), mvM_sigma2 = num(mvM$sigma2), mvM6_sigma2 = num(mvM6$sigma2), ls_alpha = num(ls$alpha),
            tf_k0 = tf$k0, glmm_tau2 = num(glmm$tau2), glmm_beta = num(glmm$beta), glmm_vb = num(glmm$vb),
            sel_delta = num(sel$delta), sel_tau2 = num(sel$tau2), sel_beta = num(sel$beta), sel_vb = num(sel$vb))
write_json(list(meta = list(R = R.version.string, metafor = as.character(packageVersion("metafor"))),
                data = inp, cases = cases),
           gzfile("plots_user_path_oracle.json.gz"), auto_unbox = TRUE, digits = NA, na = "string", pretty = FALSE, null = "null")
cat("done", length(cases), "cases;", sum(sapply(cases, function(z) !is.null(z$error))), "errors\n")
