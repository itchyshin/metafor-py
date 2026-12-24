# Live-R oracle for anova() and predict() on robust(..., clubSandwich = TRUE) fits (metafor 5.3-4, clubSandwich 0.6.1).
# Reads cases.json (made by make_cases.py), writes oracle.json: for every case the R error message or the result
# (every numeric element with 17 significant digits), the warnings in order, the printed result, and R's own
# sensitivity of every numeric field: the largest relative change of the field when yi, vi (v1i, v2i) are multiplied by
# 1 + 1e-12 * z, z standard normal (10 draws), the variance components held at their estimates.
# Run from this folder:
#   R_LIBS_SITE= R_LIBS=/Users/z3437171/metafor-work/Rlib-5.3-4 Rscript make_oracle.R
suppressMessages({library(metafor); library(clubSandwich); library(jsonlite)})
spec <- fromJSON("cases.json", simplifyVector = FALSE)
g <- function(x) { x <- as.numeric(x); ifelse(is.na(x), NA_character_, sprintf("%.17g", x)) }
gl <- function(x) as.list(g(x))
mat <- function(m) list(dim = dim(m), data = gl(m))

dats0 <- list(bcg = escalc(measure = "RR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg),
              kon = dat.konstantopoulos2011, assink = dat.assink2016, berkey = dat.berkey1998)
dats0$assink$deltype <- as.character(dats0$assink$deltype)
dumpdata <- lapply(dats0, function(d) lapply(as.list(d), function(col) if (is.numeric(col)) gl(col) else as.list(as.character(col))))
dats <- dats0
mkV <- function(d) bldiag(lapply(split(d[, c("v1i", "v2i")], d$trial), as.matrix))

fitmodel <- function(nm, ...) {
  d <- dats[[spec$models[[nm]][[1]]]]
  switch(nm,
    bcg_uni_abyr = rma(yi, vi, mods = ~ ablat + year, data = d, ...),
    bcg_uni_ablat = rma(yi, vi, mods = ~ ablat, data = d, ...),
    bcg_uni_int = rma(yi, vi, data = d, ...),
    bcg_uni_noint = rma(yi, vi, mods = ~ ablat - 1, data = d, ...),
    bcg_uni_w = rma(yi, vi, mods = ~ ablat + year, data = d, weights = tpos + tneg, ...),
    bcg_uni_unw = rma(yi, vi, mods = ~ ablat + year, data = d, weighted = FALSE, ...),
    bcg_uni_wint = rma(yi, vi, data = d, weights = tpos + tneg, ...),
    bcg_uni_wnoint = rma(yi, vi, mods = ~ ablat - 1, data = d, weights = tpos + tneg, ...),
    bcg_mv_wint = rma.mv(yi, vi, W = tpos + tneg, random = ~ 1 | trial, data = d, ...),
    bcg_uni_alloc = rma(yi, vi, mods = ~ ablat, data = d, ...),
    bcg_uni_abyr_alloc = rma(yi, vi, mods = ~ ablat + year, data = d, ...),
    kon_uni_year = rma(yi, vi, mods = ~ year, data = d, ...),
    bcg_mv_abyr = rma.mv(yi, vi, mods = ~ ablat + year, random = ~ 1 | trial, data = d, ...),
    bcg_mv_ablat = rma.mv(yi, vi, mods = ~ ablat, random = ~ 1 | trial, data = d, ...),
    bcg_mv_int = rma.mv(yi, vi, random = ~ 1 | trial, data = d, ...),
    bcg_mv_noint = rma.mv(yi, vi, mods = ~ ablat - 1, random = ~ 1 | trial, data = d, ...),
    bcg_mv_w = rma.mv(yi, vi, W = tpos + tneg, mods = ~ ablat + year, random = ~ 1 | trial, data = d, ...),
    bcg_mv_fac = rma.mv(yi, vi, mods = ~ ablat + factor(alloc), random = ~ 1 | trial, data = d, ...),
    kon_mv_year = rma.mv(yi, vi, mods = ~ year, random = ~ 1 | district / school, data = d, ...),
    kon_mv_int = rma.mv(yi, vi, random = ~ 1 | district / school, data = d, ...),
    kon_mv_w = rma.mv(yi, vi, W = 1 / vi, mods = ~ year, random = ~ 1 | district / school, data = d, ...),
    assink_mv_year = rma.mv(yi, vi, mods = ~ year, random = ~ 1 | study / esid, data = d, ...),
    assink_mv_dt = rma.mv(yi, vi, mods = ~ year + deltype, random = ~ 1 | study / esid, data = d, ...),
    assink_mv_int = rma.mv(yi, vi, random = ~ 1 | study / esid, data = d, ...),
    berkey_mv = rma.mv(yi, mkV(d), mods = ~ 0 + outcome, random = ~ outcome | trial, struct = "DIAG", data = d, ...),
    berkey_mv_int = rma.mv(yi, mkV(d), random = ~ 1 | trial, data = d, ...),
    stop("unknown model ", nm))
}
# the variance components of a fit, to hold them fixed in the jittered fits
fixargs <- function(res, nm) {
  if (inherits(res, "rma.mv")) { if (nm == "berkey_mv") list(tau2 = res$tau2) else list(sigma2 = res$sigma2) }
  else list(tau2 = res$tau2)
}

clusterof <- function(nm) dats[[spec$models[[nm]][[1]]]][[spec$models[[nm]][[2]]]]

flat <- function(r) {
  out <- list()
  for (nm in names(r)) {
    v <- r[[nm]]
    if (is.null(v) || is.function(v)) next
    if (is.data.frame(v)) { out[[nm]] <- list(chr = as.list(as.character(v[[1]]))); next }
    if (is.matrix(v) && is.numeric(v)) { out[[nm]] <- mat(v); next }
    if (is.numeric(v) || is.logical(v)) { out[[nm]] <- list(num = gl(v)); next }
    if (is.character(v)) { out[[nm]] <- list(chr = as.list(v)); next }
    if (is.list(v)) { out[[nm]] <- list(sub = flat(v)); next }
  }
  out
}

tomat <- function(a) if (is.list(a) && length(a) > 0 && is.list(a[[1]])) do.call(rbind, lapply(a, unlist)) else if (is.list(a)) unlist(a) else a
conv <- function(args) {
  out <- list()
  for (nm in names(args)) {
    a <- args[[nm]]
    if (nm == "btt" && is.list(a)) { out[[nm]] <- if (is.list(a[[1]])) lapply(a, unlist) else unlist(a); next }
    if (is.list(a)) a <- tomat(a)
    if (nm == "transf") a <- get(a)
    out[[nm]] <- a
  }
  out
}

fits <- list()
getfit <- function(c, store = TRUE, fx = NULL) {
  key <- paste(c$model, toJSON(c$robust, auto_unbox = TRUE))
  if (store && !is.null(fits[[key]])) return(fits[[key]])
  res <- if (is.null(fx)) fitmodel(c$model) else do.call(fitmodel, c(list(c$model), fx))
  cl <- clusterof(c$model)
  args <- c(list(res, cluster = cl, clubSandwich = TRUE), c$robust)
  ws <- character()
  rb <- withCallingHandlers(tryCatch(do.call(robust, args), error = function(e) e),
                            warning = function(w) { ws <<- c(ws, conditionMessage(w)); invokeRestart("muffleWarning") })
  out <- list(res = res, rb = rb, warnings = ws)
  if (store) fits[[key]] <<- out
  out
}

runcase <- function(c, f) {
  rec <- list(id = c$id)
  if (inherits(f$rb, "error")) { rec$robust_error <- conditionMessage(f$rb); return(rec) }
  rb <- f$rb
  args <- conv(c$args)
  ws <- character()
  r <- withCallingHandlers(
    tryCatch({
      if (c$fun == "anova") do.call(anova, c(list(rb), args)) else do.call(predict, c(list(rb), args))
    }, error = function(e) e),
    warning = function(w) { ws <<- c(ws, conditionMessage(w)); invokeRestart("muffleWarning") })
  rec$warnings <- as.list(ws)
  if (inherits(r, "error")) {
    rec$error <- conditionMessage(r)
  } else {
    rec$result <- if (c$fun == "anova" && inherits(r, "list.anova.rma")) lapply(r, function(z) list(sub = flat(z))) else flat(r)
    rec$print <- as.list(capture.output(print(r)))
  }
  rec
}

results <- list()
for (c in spec$cases) results[[c$id]] <- runcase(c, getfit(c))

# R's sensitivity: relative change of each numeric field under a 1e-12 jitter of the data, variance components fixed
fixed <- list()
for (nm in names(spec$models)) {
  res <- fitmodel(nm)
  fixed[[nm]] <- list(tau2 = gl(res$tau2), sigma2 = if (is.null(res$sigma2)) NULL else gl(res$sigma2),
                      rho = if (is.null(res$rho)) NULL else gl(res$rho), beta = gl(res$beta), k = res$k, parms = res$parms)
}
fxargs <- lapply(names(spec$models), function(nm) fixargs(fitmodel(nm), nm)); names(fxargs) <- names(spec$models)
numfields <- function(fl, path = "") {
  out <- list()
  for (nm in names(fl)) {
    v <- fl[[nm]]
    if (!is.null(v$sub)) out <- c(out, numfields(v$sub, paste0(path, nm, ".")))
    else if (!is.null(v$num) || !is.null(v$data)) out[[paste0(path, nm)]] <- suppressWarnings(as.numeric(unlist(if (!is.null(v$num)) v$num else v$data)))
  }
  out
}
jitter <- lapply(spec$cases, function(c) list())
names(jitter) <- sapply(spec$cases, function(c) c$id)
for (seed in 1:10) {
  set.seed(seed)
  dats <- lapply(dats0, function(d) {
    for (col in intersect(c("yi", "vi", "v1i", "v2i"), names(d))) d[[col]] <- d[[col]] * (1 + 1e-12 * rnorm(nrow(d)))
    d
  })
  for (c in spec$cases) {
    base <- results[[c$id]]
    if (is.null(base$result)) next
    jr <- tryCatch(runcase(c, getfit(c, store = FALSE, fx = fxargs[[c$model]])), error = function(e) NULL)
    if (is.null(jr) || is.null(jr$result)) next
    nb <- numfields(base$result); nj <- numfields(jr$result)
    for (nm in names(nb)) {
      if (is.null(nj[[nm]]) || length(nj[[nm]]) != length(nb[[nm]])) next
      a <- nb[[nm]]; b <- nj[[nm]]
      ok <- !is.na(a) & !is.na(b) & a != b
      if (!any(ok)) next
      ch <- max(abs(a[ok] - b[ok]) / pmax(abs(a[ok]), abs(b[ok])))
      jitter[[c$id]][[nm]] <- max(c(jitter[[c$id]][[nm]], ch))
    }
  }
}
dats <- dats0
for (id in names(results)) results[[id]]$jitter <- jitter[[id]]

robfields <- list()
for (c in spec$cases) {
  key <- paste(c$model, toJSON(c$robust, auto_unbox = TRUE))
  f <- fits[[key]]
  if (is.null(robfields[[key]]) && !inherits(f$rb, "error")) {
    rb <- f$rb
    robfields[[key]] <- list(warnings = as.list(f$warnings), beta = gl(rb$beta), vb = mat(rb$vb), ddf = gl(rb$ddf), QM = g(rb$QM), QMdf = gl(rb$QMdf), QMp = g(rb$QMp))
  }
}
meta <- list(R = R.version.string, metafor = as.character(packageVersion("metafor")),
             clubSandwich = as.character(packageVersion("clubSandwich")), platform = R.version$platform)
write_json(list(meta = meta, data = dumpdata, fixed = fixed, robust = robfields, results = results), "oracle.json",
           auto_unbox = TRUE, null = "null", na = "null", digits = NA)
cat("wrote", length(results), "cases\n")
