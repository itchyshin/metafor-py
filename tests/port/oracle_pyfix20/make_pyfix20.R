# PYFIX20 oracle (fresh R runs): R 4.6.0, metafor 5.3-4 (Rlib-5.3-4), BiasedUrn 2.0.12, arm64 macOS, vecLib BLAS.
# Run: R_LIBS=/Users/z3437171/metafor-work/Rlib-5.3-4 Rscript make_pyfix20.R
suppressMessages(library(metafor))
f17 <- function(x) if (is.null(x)) NULL else sprintf("%.17g", x)
out <- list(meta = list(R = R.version.string, arch = R.version$arch, sizeof.longdouble = .Machine$sizeof.longdouble,
                        metafor = as.character(packageVersion("metafor")),
                        BiasedUrn = as.character(packageVersion("BiasedUrn"))))
## 1. sd() (stats cov.c), colMeans(), scale() on 600 new columns: n from 2 to 120 (both sides of the 8-wide vector loop
##    of arm64 R's cov.c) and a few long columns; values of several kinds and magnitudes
set.seed(2020)
cols <- lapply(1:600, function(i) {
  n <- if (i %% 50 == 0) sample(200:3000, 1) else sample(2:120, 1)
  t <- i %% 6
  if (t == 0) round(runif(n, 1950, 2025))
  else if (t == 1) rnorm(n, 10^sample(-3:8, 1), 10^sample(-2:2, 1))
  else if (t == 2) round(rexp(n, 0.05), sample(0:3, 1))
  else if (t == 3) runif(n, -1, 1) * 10^sample(-5:5, 1)
  else if (t == 4) round(rlnorm(n, 2, 1.5), 2)
  else sample(c(3.3, 7.1, 0.1, 0.2, 0.3, 1/3, 2/3, 1e6 + 0.1), n, replace = TRUE)
})
out$sd <- lapply(cols, function(v) list(v = f17(v), mean = f17(colMeans(cbind(v))), sd = f17(sd(v)),
                                        scale = f17(c(scale(v)))))
## 2. R's own spread of the CM.EL ML Hessian-derived fields under settings that leave the model unchanged
##    (dnchgprec, density routine), next to the default fit
bcg <- dat.bcg
fits <- list(
  bcg = list(mods = NULL),
  alloc = list(mods = ~ factor(alloc)))
cfg <- list(default = list(), prec1e8 = list(dnchgprec = 1e-8), prec1e6 = list(dnchgprec = 1e-6),
            exactdens = list(dnchgcalc = "dnoncenhypergeom"))
out$spread <- lapply(names(fits), function(fn) {
  res <- lapply(names(cfg), function(g) {
    a <- list(measure = "OR", ai = bcg$tpos, bi = bcg$tneg, ci = bcg$cpos, di = bcg$cneg, model = "CM.EL",
              control = cfg[[g]])
    if (!is.null(fits[[fn]]$mods)) a$mods <- model.matrix(fits[[fn]]$mods, data = bcg)[, -1]
    r <- suppressWarnings(do.call(rma.glmm, a))
    list(cfg = g, beta = f17(c(r$beta)), se = f17(r$se), tau2 = f17(r$tau2), se.tau2 = f17(r$se.tau2),
         ll = f17(logLik(r)))
  })
  list(id = fn, alloc = as.character(bcg$alloc), fits = res)
})
## 3. estmeansd::bc.mean.sd / mln.mean.sd est.sd (sd() of 1,000+ simulated values; set.seed(7) before each call),
##    inputs of tests/port/test_pyfix17_fivenum.py's "direct" rows that fit in R
suppressMessages(library(estmeansd))
em_in <- list(c(mn=1, md=5, mx=20, n=50), c(q1=4, md=6, q3=9, n=100), c(mn=2, q1=4, md=6, q3=8, mx=10, n=40),
              c(mn=0.5, q1=1.5, md=2.5, q3=4, mx=9, n=80), c(mn=3, md=4, mx=7, n=25), c(q1=20, md=30, q3=45, n=200),
              c(mn=0.01, md=0.5, mx=100, n=1000), c(mn=10, q1=12, md=15, q3=19, mx=40, n=33))
nm_map <- c(mn = "min.val", q1 = "q1.val", md = "med.val", q3 = "q3.val", mx = "max.val", n = "n")
out$estmeansd <- lapply(em_in, function(v) {
  args <- as.list(v); names(args) <- nm_map[names(v)]
  set.seed(7); b <- suppressWarnings(do.call(bc.mean.sd, args)); set.seed(7); m <- suppressWarnings(do.call(mln.mean.sd, args))
  list(args = as.list(v), bc.sd = f17(b$est.sd), bc.mean = f17(b$est.mean), mln.sd = f17(m$est.sd), mln.mean = f17(m$est.mean))
})
out$meta$estmeansd <- as.character(packageVersion("estmeansd"))
out$data <- list(bcg = lapply(bcg[, c("tpos", "tneg", "cpos", "cneg")], function(x) x))
writeLines(jsonlite::toJSON(out, auto_unbox = TRUE, null = "null", digits = NA, pretty = TRUE), "oracle-pyfix20.json")
