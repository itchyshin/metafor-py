# py-predict-confint-allclasses oracle: every case of spec.json run with real R metafor 5.3.4.
# Usage: Rscript run_r.R  (writes out-r.json);  JITTER=1 Rscript run_r.R  (adds 1e-12 to the first yi / ai of the datasets, writes out-r-jitter.json only).
# Design, kinds and tolerances: TOLERANCE.md (fixed before the first run).  Python twin: run_py.py (reads the same spec.json).
.libPaths(c("/Users/z3437171/metafor-work/Rlib-5.3-4", .libPaths()))
suppressMessages({library(metafor); library(jsonlite)})
stopifnot(as.character(packageVersion("metafor")) == "5.3.4")
options(width = 80, warn = 1, show.signif.stars = TRUE)
args0 <- commandArgs(trailingOnly = FALSE)
here <- dirname(normalizePath(sub("^--file=", "", args0[grep("^--file=", args0)])))
JIT <- Sys.getenv("JITTER") == "1"
J <- if (JIT) 1e-12 else 0
spec <- fromJSON(file.path(here, "spec.json"), simplifyVector = FALSE)

# ---------------------------------------------------------------- data
num <- function(col) vapply(col, function(z) if (is.null(z)) NA_real_ else as.numeric(z), 0)
DS <- lapply(spec$data, function(d) {
  df <- lapply(d, function(col) if (length(col) && is.character(col[[1]])) unlist(col) else num(col))
  as.data.frame(df, stringsAsFactors = FALSE)
})
for (n in spec$jitter_datasets) { DS[[n]]$yi[1] <- DS[[n]]$yi[1] + J }
for (n in spec$jitter_counts) { DS[[n]]$ai[1] <- DS[[n]]$ai[1] + J }
MATS <- lapply(spec$mats, function(m) do.call(rbind, lapply(m, function(r) as.numeric(unlist(r)))))

# ---------------------------------------------------------------- serialisation (same structure as the Python twin)
ser1 <- function(x) {
  d <- if (!is.null(dim(x))) as.list(dim(x)) else NULL
  if (is.character(x)) return(list(t = "s", v = as.list(as.vector(x)), dim = d))
  if (is.logical(x)) x <- as.numeric(x)
  v <- as.vector(x)
  list(t = "n", dim = d, v = lapply(v, function(z) if (is.nan(z)) "NaN" else if (is.na(z)) NULL else if (is.infinite(z)) (if (z > 0) "Inf" else "-Inf") else z))
}
put <- function(q, key, x, flat = FALSE) {
  if (is.null(x)) return(q)
  if (is.data.frame(x)) x <- as.matrix(x)
  if (is.list(x)) {
    nm <- names(x)
    for (i in seq_along(x)) q <- put(q, paste0(key, "$", if (!is.null(nm) && nzchar(nm[i])) nm[i] else i), x[[i]], flat)
    return(q)
  }
  if (is.factor(x)) x <- as.character(x)
  if (!is.numeric(x) && !is.logical(x) && !is.character(x)) return(q)
  if (is.matrix(x)) {
    if (!is.null(rownames(x))) q[[paste0(key, ".rownames")]] <- ser1(rownames(x))
    if (!is.null(colnames(x))) q[[paste0(key, ".colnames")]] <- ser1(colnames(x))
    xx <- unname(x); if (flat) { xx <- as.vector(xx) }
    q[[key]] <- ser1(xx)
  } else {
    if (!is.null(names(x))) q[[paste0(key, ".names")]] <- ser1(names(x))
    q[[key]] <- ser1(unname(as.vector(x)))
  }
  q
}
getel <- function(o, nm) tryCatch(o[[nm]], error = function(e) NULL)
PF <- c("pred", "se", "ci.lb", "ci.ub", "pi.lb", "pi.ub", "cr.lb", "cr.ub", "X", "Z")
predq <- function(res) {
  q <- list()
  inner <- res
  if (!is.null(getel(res, "vcov")) && is.list(getel(res, "pred"))) inner <- res$pred
  for (nm in PF) q <- put(q, nm, getel(inner, nm), TRUE)
  if (!is.null(getel(res, "vcov"))) q <- put(q, "vcov", res$vcov)
  q
}
ciparts <- function(res) {
  if (!is.null(getel(res, "random")) || !is.null(getel(res, "fixed"))) return(list(res))
  Filter(function(z) is.list(z), unclass(res)[names(unclass(res)) != "digits"])
}
ciq <- function(res) {
  q <- list(); parts <- ciparts(res)
  for (i in seq_along(parts)) {
    q <- put(q, sprintf("ci%d.random", i), getel(parts[[i]], "random"))
    q <- put(q, sprintf("ci%d.fixed", i), getel(parts[[i]], "fixed"))
  }
  q
}
anovaq <- function(res) {
  q <- list()
  for (nm in names(res)) {
    if (nm %in% c("digits", "hyp", "call", "ci.null", "lb.sign", "ub.sign", "slab")) next
    x <- res[[nm]]
    if (is.character(x) && !(nm %in% c("test", "type", "method", "class.f", "class.r"))) next
    q <- put(q, nm, x, TRUE)
  }
  q
}
FQ <- list(uni = c("beta", "se", "zval", "pval", "ci.lb", "ci.ub", "tau2", "se.tau2", "I2", "H2", "R2", "QE", "QEp", "QM", "QMp", "k", "p"),
           ls = c("beta", "se", "zval", "pval", "ci.lb", "ci.ub", "alpha", "se.alpha", "zval.alpha", "pval.alpha", "ci.lb.alpha", "ci.ub.alpha", "tau2", "QE", "QEp", "QM", "QMp", "k", "p", "q"),
           mh = c("beta", "se", "zval", "pval", "ci.lb", "ci.ub", "QE", "QEp", "I2", "H2", "CMH", "CMHp", "TA", "TAp", "k"),
           peto = c("beta", "se", "zval", "pval", "ci.lb", "ci.ub", "QE", "QEp", "I2", "H2", "k"),
           glmm = c("beta", "se", "zval", "pval", "ci.lb", "ci.ub", "tau2", "QE.Wld", "QEp.Wld", "QE.LRT", "QEp.LRT", "I2", "H2", "k", "p"),
           mv = c("beta", "se", "zval", "pval", "ci.lb", "ci.ub", "sigma2", "tau2", "rho", "gamma2", "phi", "QE", "QEp", "QM", "QMp", "k", "p"))
sumq <- function(res, cls) { q <- list(); for (nm in FQ[[cls]]) q <- put(q, nm, getel(res, nm), TRUE); q }

# ---------------------------------------------------------------- build fits
resolve <- function(v, dsname) {
  if (is.list(v) && !is.null(names(v)) && length(v) == 1 && names(v) %in% c("col", "fml", "mat", "vec", "fn")) {
    k <- names(v); x <- v[[1]]
    if (k == "col") return(DS[[dsname]][[x]])
    if (k == "fml") return(as.formula(x, env = globalenv()))
    if (k == "mat") return(if (is.character(x)) MATS[[x]] else do.call(rbind, lapply(x, function(r) as.numeric(unlist(r)))))
    if (k == "vec") return(as.numeric(unlist(x)))
    if (k == "fn") return(get(x))
  }
  if (is.list(v) && !is.null(names(v))) return(lapply(v, resolve, dsname))
  if (is.list(v)) { u <- unlist(v); return(u) }
  v
}
FITS <- list(); FITERR <- list(); FITWARN <- list()
for (f in spec$fits) {
  a <- lapply(f$args, resolve, f$data)
  if (!is.null(a$random)) { r <- lapply(unlist(f$args$random), as.formula, env = globalenv()); a$random <- if (length(r) == 1) r[[1]] else r }
  if (!is.null(a$struct)) a$struct <- unlist(f$args$struct)
  if (!is.null(a$sigma2)) a$sigma2 <- unlist(f$args$sigma2)
  a$data <- DS[[f$data]]
  w <- character(0)
  fit <- tryCatch(withCallingHandlers(do.call(f$fn, a), warning = function(w_) { w <<- c(w, conditionMessage(w_)); invokeRestart("muffleWarning") }),
                  error = function(e) structure(list(msg = conditionMessage(e)), class = "fiterr"))
  if (inherits(fit, "fiterr")) FITERR[[f$id]] <- fit$msg else FITS[[f$id]] <- fit
  FITWARN[[f$id]] <- w
}

# ---------------------------------------------------------------- cases
# harness repair HF1 (see REPORT.md): AIC/BIC/fitstats name the rows after the deparsed arguments, so a model pair is called with the symbols f1 and f2
# (do.call put the whole fit objects into the call and the row names became their deparsed text); the Python twin passes names = ["f1", "f2"].
paircall <- function(fn, fit, fit2, a) {
  if (is.null(fit2)) return(do.call(fn, c(list(fit), a)))
  e <- list(f1 = fit, f2 = fit2)
  eval(as.call(c(list(as.name(fn), quote(f1), quote(f2)), a)), e)
}
results <- list()
for (cs in spec$cases) {
  t0 <- Sys.time()
  w <- character(0)
  fid <- cs$fit; fid2 <- cs$fit2
  res <- list(id = cs$id, fn = cs$fn, kind = cs$kind, group = cs$group)
  err <- if (!is.null(FITERR[[fid]])) FITERR[[fid]] else if (!is.null(fid2) && !is.null(FITERR[[fid2]])) FITERR[[fid2]] else NULL
  if (!is.null(err)) { res$error <- err; res$fit_error <- TRUE; res$warnings <- list(); results[[length(results) + 1]] <- res; next }
  fit <- FITS[[fid]]; fit2 <- if (!is.null(fid2)) FITS[[fid2]] else NULL
  a <- lapply(cs$args, resolve, NULL)
  names(a) <- gsub("_", ".", names(a))
  out <- tryCatch(withCallingHandlers({
    setTimeLimit(elapsed = 600, transient = TRUE)
    obj <- switch(cs$fn,
      predict = do.call(predict, c(list(fit), a)),
      confint = do.call(confint, c(list(fit), a)),
      anova = do.call(anova, c(list(fit), if (!is.null(fit2)) list(fit2), a)),
      coef = do.call(coef, c(list(fit), a)),
      vcov = do.call(vcov, c(list(fit), a)),
      fitstats = paircall("fitstats", fit, fit2, a),
      logLik = do.call(logLik, c(list(fit), a)),
      AIC = paircall("AIC", fit, fit2, a),
      BIC = paircall("BIC", fit, fit2, a),
      summary = do.call(summary, c(list(fit), a)),
      stop("unknown fn"))
    q <- switch(cs$fn,
      predict = predq(obj), confint = ciq(obj), anova = anovaq(obj),
      coef = put(list(), "coef", obj), vcov = put(list(), "vcov", obj),
      fitstats = put(list(), "fitstats", obj), logLik = put(list(), "logLik", as.numeric(obj)),
      AIC = put(list(), "AIC", obj), BIC = put(list(), "BIC", obj), summary = sumq(obj, cs$group))
    txt <- if (isTRUE(cs$text)) paste(capture.output(print(obj)), collapse = "\n") else NULL
    list(q = q, txt = txt)
  }, warning = function(w_) { w <<- c(w, conditionMessage(w_)); invokeRestart("muffleWarning") }),
  error = function(e) structure(list(msg = conditionMessage(e)), class = "caseerr"))
  if (inherits(out, "caseerr")) res$error <- out$msg else { res$q <- out$q; if (!is.null(out$txt)) res$q$txt <- ser1(out$txt) }
  res$warnings <- as.list(w)
  res$secs <- as.numeric(difftime(Sys.time(), t0, units = "secs"))
  results[[length(results) + 1]] <- res
}
meta <- list(R = R.version.string, metafor = as.character(packageVersion("metafor")), date = format(Sys.time(), "%Y-%m-%d %H:%M"), jitter = JIT,
             fit_errors = FITERR, fit_warnings = FITWARN)
fn <- if (JIT) "out-r-jitter.json" else "out-r.json"
write(toJSON(list(meta = meta, results = results), auto_unbox = TRUE, null = "null", digits = NA, na = "null"), file.path(here, fn))
cat("cases", length(results), "errors", sum(vapply(results, function(r) !is.null(r$error), TRUE)), "fit errors", length(FITERR), "\n")
