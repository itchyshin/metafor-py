# PYFIX19 oracle (fresh R runs): R 4.6.0, metafor 5.3-4 (Rlib-5.3-4), lme4 2.0-1, BiasedUrn 2.0.12, vecLib BLAS.
# Run: R_LIBS=/Users/z3437171/metafor-work/Rlib-5.3-4 Rscript make_pyfix19.R
suppressMessages(library(metafor))
f17 <- function(x) if (is.null(x)) NULL else sprintf("%.17g", x)
out <- list(meta = list(R = R.version.string, metafor = as.character(packageVersion("metafor")),
                        BiasedUrn = as.character(packageVersion("BiasedUrn")), blas = extSoftVersion()[["BLAS"]]))
## 1. scale(), colMeans(), sd() on new columns
set.seed(1919)
cols <- list(dat.li2007$year[!is.na(dat.li2007$year)], dat.collins1985a$nti / 7, dat.anand1999$year,
             rexp(17, 0.3), rnorm(23, 1e4, 3), round(runif(11, 0, 100), 1), c(1e-3, 2e-3, 5e-3, 1e-2, 3e-2, 7e-2))
out$scale <- lapply(cols, function(v) list(v = f17(v), mean = f17(colMeans(cbind(v))), sd = f17(sd(v)), scale = f17(c(scale(v)))))
## 2. CM.EL fits (R defaults: optimizer nlminb, integrate(), numDeriv r = 16)
dsets <- list(
  li2007 = dat.li2007[complete.cases(dat.li2007[, c("ai", "n1i", "ci", "n2i")]), c("ai", "n1i", "ci", "n2i", "year")],
  egger2001 = dat.egger2001[, c("ai", "n1i", "ci", "n2i", "year")],
  hine1989 = dat.hine1989[, c("ai", "n1i", "ci", "n2i")],
  anand1999 = dat.anand1999[, c("ai", "n1i", "ci", "n2i", "year")],
  lao2015 = dat.laopaiboon2015[, c("ai", "n1i", "ci", "n2i")],
  collins1985a = with(dat.collins1985a, data.frame(ai = d.xti, n1i = nti, ci = d.xci, n2i = nci, year = year)),
  yusuf1985 = dat.yusuf1985[dat.yusuf1985$table == "6", c("ai", "n1i", "ci", "n2i")],
  lee2004 = dat.lee2004[, c("ai", "n1i", "ci", "n2i")])
out$data <- lapply(dsets, function(d) lapply(d, function(x) if (is.numeric(x)) x else as.character(x)))
calls <- list(
  list(id = "li2007.ML", d = "li2007", args = list()),
  list(id = "egger2001.ML", d = "egger2001", args = list()),
  list(id = "hine1989.ML", d = "hine1989", args = list()),
  list(id = "anand1999.ML", d = "anand1999", args = list()),
  list(id = "lao2015.ML", d = "lao2015", args = list()),
  list(id = "collins1985a.ML", d = "collins1985a", args = list()),
  list(id = "yusuf1985.ML", d = "yusuf1985", args = list()),
  list(id = "lee2004.ML", d = "lee2004", args = list()),
  list(id = "li2007.ML.year", d = "li2007", args = list(mods = "year")),
  list(id = "egger2001.ML.year", d = "egger2001", args = list(mods = "year")),
  list(id = "anand1999.ML.year", d = "anand1999", args = list(mods = "year")),
  list(id = "egger2001.FE", d = "egger2001", args = list(method = "FE")),
  list(id = "hine1989.FE", d = "hine1989", args = list(method = "FE")),
  list(id = "lee2004.FE", d = "lee2004", args = list(method = "FE")),
  list(id = "anand1999.FE.iter2", d = "anand1999", args = list(method = "FE", optCtrl = list(iter.max = 2))),
  list(id = "hine1989.ML.iter3", d = "hine1989", args = list(optCtrl = list(iter.max = 3))),
  list(id = "lee2004.ML.eval5", d = "lee2004", args = list(optCtrl = list(eval.max = 5))),
  list(id = "li2007.FE.eval3", d = "li2007", args = list(method = "FE", optCtrl = list(eval.max = 3))),
  list(id = "collins1985a.ML.iter1", d = "collins1985a", args = list(optCtrl = list(iter.max = 1))),
  list(id = "li2007.ML.reltol", d = "li2007", args = list(optCtrl = list(rel.tol = 1e-4))),
  list(id = "egger2001.ML.intsub", d = "egger2001", args = list(intCtrl = list(subdivisions = 50L, rel.tol = 1e-6))))
out$cases <- lapply(calls, function(cl) {
  d <- dsets[[cl$d]]
  ctrl <- list()
  if (!is.null(cl$args$optCtrl)) ctrl$optCtrl <- cl$args$optCtrl
  if (!is.null(cl$args$intCtrl)) ctrl$intCtrl <- cl$args$intCtrl
  ws <- character(0)
  res <- withCallingHandlers(tryCatch(
    do.call(rma.glmm, c(list(measure = "OR", ai = d$ai, n1i = d$n1i, ci = d$ci, n2i = d$n2i, model = "CM.EL",
             method = if (is.null(cl$args$method)) "ML" else cl$args$method, control = ctrl),
             if (is.null(cl$args$mods)) list() else list(mods = d[[cl$args$mods]]))),
    error = function(e) e), warning = function(w) { ws <<- c(ws, conditionMessage(w)); invokeRestart("muffleWarning") })
  r <- list(id = cl$id, d = cl$d, args = cl$args, warnings = ws)
  if (inherits(res, "error")) { r$error <- conditionMessage(res); return(r) }
  r$beta <- f17(c(res$beta)); r$se <- f17(res$se); r$tau2 <- f17(res$tau2); r$se.tau2 <- f17(res$se.tau2)
  r$ll <- f17(logLik(res)); r$method <- res$method
  r
})
writeLines(jsonlite::toJSON(out, auto_unbox = TRUE, null = "null", digits = NA, pretty = TRUE), "oracle-pyfix19.json")
