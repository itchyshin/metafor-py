# R 5.3-4 oracle: weights() for rma.mh and rma.peto (all measures, missing values, na.action), coef() of summary()
# and permutest() results.  Simulated data only.  Run: Rscript make_misc_methods.R  (writes misc_methods.json)
.libPaths(c("~/metafor-work/Rlib-5.3-4", .libPaths()))
suppressMessages({library(metafor, lib.loc="~/metafor-work/Rlib-5.3-4"); library(jsonlite)})
stopifnot(as.character(packageVersion("metafor")) == "5.3.4")
set.seed(7)
k <- 8
n1 <- sample(40:120, k); n2 <- sample(40:120, k)
ai <- rbinom(k, n1, .12); ci <- rbinom(k, n2, .2); bi <- n1 - ai; di <- n2 - ci
ai[k] <- NA   # one missing study
t1 <- round(runif(k, 20, 60), 1); t2 <- round(runif(k, 20, 60), 1)
x1 <- rpois(k, 4); x2 <- rpois(k, 6)
tab <- data.frame(ai, bi, ci, di, t1, t2, x1, x2, slab = paste0("s", 1:k))
out <- list(tab = as.list(tab))
w <- function(x, ...) { r <- weights(x, ...); if (is.matrix(r)) list(dim = dim(r), v = unname(as.vector(r)), rn = rownames(r)) else list(v = unname(as.vector(r)), names = names(r)) }
fits <- list(
  mh_OR  = rma.mh(ai=ai, bi=bi, ci=ci, di=di, data=tab, slab=slab, measure="OR"),
  mh_RR  = rma.mh(ai=ai, bi=bi, ci=ci, di=di, data=tab, slab=slab, measure="RR"),
  mh_RD  = rma.mh(ai=ai, bi=bi, ci=ci, di=di, data=tab, slab=slab, measure="RD"),
  mh_IRR = rma.mh(x1i=x1, x2i=x2, t1i=t1, t2i=t2, data=tab, slab=slab, measure="IRR"),
  mh_IRD = rma.mh(x1i=x1, x2i=x2, t1i=t1, t2i=t2, data=tab, slab=slab, measure="IRD"),
  peto   = rma.peto(ai=ai, bi=bi, ci=ci, di=di, data=tab, slab=slab))
wl <- list()
for (nm in names(fits)) {
  f <- fits[[nm]]
  wl[[nm]] <- list(omit = w(f), matrix = w(f, type="matrix"))
  op <- options(na.action = "na.exclude")
  wl[[nm]]$exclude <- w(f); wl[[nm]]$exclude_matrix <- w(f, type="matrix")
  options(na.action = "na.fail")
  wl[[nm]]$fail <- tryCatch(w(f), error = function(e) conditionMessage(e))
  options(op)
}
out$weights <- wl
# coef of summary / permutest
set.seed(11)
kk <- 9
yi <- round(rnorm(kk, .3, .3), 3); vi <- round(runif(kk, .02, .08), 3); xm <- round(rnorm(kk), 3)
dd <- data.frame(yi, vi, xm)
tb <- function(z) lapply(as.list(z), function(c) as.numeric(c))
cf <- function(z) if (is.data.frame(z)) list(rn = rownames(z), cols = tb(z)) else lapply(z, function(q) list(rn = rownames(q), cols = tb(q)))
res <- list(
  dl_z      = rma(yi, vi, data=dd, method="DL"),
  reml_knha = rma(yi, vi, data=dd, method="REML", test="knha"),
  mods_z    = rma(yi, vi, mods=~xm, data=dd, method="ML"),
  mods_t    = rma(yi, vi, mods=~xm, data=dd, method="REML", test="t"),
  fe        = rma(yi, vi, data=dd, method="FE"))
cs <- list()
for (nm in names(res)) {
  f <- res[[nm]]
  s <- summary(f)
  cs[[nm]] <- list(coef = cf(coef(s)), type_beta = cf(coef(s, type="beta")))
}
out$coef_summary <- cs
dd2 <- dd[1:7, ]
pm <- list(
  mods_exact = permutest(rma(yi, vi, mods=~xm, data=dd2, method="REML"), exact=TRUE),
  int_exact  = permutest(rma(yi, vi, data=dd2, method="DL"), exact=TRUE),
  knha_exact = permutest(rma(yi, vi, mods=~xm, data=dd2, method="REML", test="knha"), exact=TRUE))
cp <- list()
for (nm in names(pm)) cp[[nm]] <- list(coef = cf(coef(pm[[nm]])))
out$coef_permutest <- cp
out$data <- as.list(dd)
write(toJSON(out, auto_unbox = TRUE, digits = NA, na = "null", null = "null"), "misc_methods.json")
cat("ok\n")
