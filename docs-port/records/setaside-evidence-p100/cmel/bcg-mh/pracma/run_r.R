# Run every case of spec.json with R metafor 5.3.4 and write out-r.json.  Usage: Rscript run_r.R   (about 1 minute)
.libPaths(c("/Users/z3437171/metafor-work/Rlib-5.3-4", .libPaths()))
suppressMessages({library(metafor); library(jsonlite)})
stopifnot(as.character(packageVersion("metafor")) == "5.3.4")
Sys.setenv(OPENBLAS_NUM_THREADS = "1")
spec <- fromJSON("spec.json", simplifyVector = FALSE)
ds <- fromJSON("datasets.json", simplifyVector = FALSE)

col2vec <- function(v) {
  isn <- vapply(v, is.null, NA)
  if (all(vapply(v[!isn], is.character, NA)) && any(!isn)) return(vapply(v, function(z) if (is.null(z)) NA_character_ else z, ""))
  vapply(v, function(z) if (is.null(z)) NA_real_ else as.numeric(z), 0)
}
getdata <- function(name) as.data.frame(lapply(ds$data[[name]], col2vec), stringsAsFactors = FALSE)
mat <- function(rows) do.call(rbind, lapply(rows, function(r) as.numeric(unlist(r))))
fixname <- function(n) n   # spec uses R names already
dec <- function(v, d) {
  if (is.character(v) && length(v) == 1) {
    if (startsWith(v, "@")) return(d[[substring(v, 2)]])
    if (startsWith(v, "~")) return(as.formula(v))
    if (startsWith(v, "$f:")) return(get(substring(v, 4), envir = globalenv()))
    return(v)
  }
  if (is.list(v) && !is.null(names(v))) {
    if (!is.null(v$M)) return(mat(ds$matrices[[v$M]]))
    if (!is.null(v$matrix)) return(mat(v$matrix))
    return(lapply(v, dec, d = d))
  }
  if (is.list(v)) { if (all(vapply(v, function(z) is.numeric(z) || is.null(z), NA))) return(col2vec(v)); return(lapply(v, dec, d = d)) }
  v
}
decargs <- function(a, d) { r <- lapply(a, dec, d = d); names(r) <- names(a); r }

# ---- canonical leaves
enc1 <- function(z) { if (is.na(z)) NULL else if (is.infinite(z)) (if (z > 0) "Inf" else "-Inf") else as.numeric(z) }
SKIP <- c("digits", "transf", "targs", "class", "call", "ddd", "class.f", "class.r", "class_f", "class_r", "type")
leaf <- function(x, d) {
  nm <- NULL; rn <- NULL; cn <- NULL; dim <- length(x)
  if (is.matrix(x) || is.array(x)) { dim <- dim(x); dn <- dimnames(x); if (!is.null(dn)) { rn <- dn[[1]]; if (length(dn) > 1) cn <- dn[[2]] }
    if (length(dim) == 2) x <- as.vector(t(x)) else x <- as.vector(x) }
  else nm <- names(x)
  if (is.character(x)) list(t = "s", v = as.list(unname(x)), d = as.list(dim), n = as.list(nm), rn = as.list(rn), cn = as.list(cn))
  else { x <- unname(as.numeric(x)); list(t = "n", v = lapply(x, enc1), d = as.list(dim), n = as.list(nm), rn = as.list(rn), cn = as.list(cn)) }
}
canon <- function(x, path = "", out = list()) {
  if (is.null(x) || is.function(x) || inherits(x, "rma")) return(out)
  if (is.factor(x)) x <- as.character(x)
  if (inherits(x, "logLik")) x <- as.numeric(x)
  if (is.list(x)) {
    x <- unclass(x)
    nms <- names(x); if (is.null(nms)) nms <- as.character(seq_along(x)); nms[nms == ""] <- as.character(seq_along(x))[nms == ""]
    for (i in seq_along(x)) { n <- nms[i]; if (n %in% SKIP) next
      out <- canon(x[[i]], if (path == "") gsub(".", "_", n, fixed = TRUE) else paste0(path, "/", gsub(".", "_", n, fixed = TRUE)), out) }
    if (is.data.frame(x)) { rr <- attr(x, "row.names"); if (is.character(rr)) out[[paste0(path, "#rownames")]] <- leaf(rr) }
    return(out)
  }
  if (is.atomic(x)) { out[[if (path == "") "value" else path]] <- leaf(x); return(out) }
  out
}
FITKEYS <- c("beta","se","zval","pval","ci.lb","ci.ub","vb","tau2","se.tau2","QE","QEp","QM","QMdf","QMp","I2","H2","R2","k","k.f","k.eff","k.all","p","p.eff","m","btt",
             "yi","vi","X","weights","sigma2","rho","gamma2","phi","s.nlevels","g.nlevels","MH","MHp","TA","TAp","BD","BDp","CO","COp","alpha","se.alpha","zval.alpha","pval.alpha",
             "ci.lb.alpha","ci.ub.alpha","va","QS","QSp","QSdf","ddf","dfs","fit.stats","measure","method","test","level","int.only","coef.na","not.na","tau2.fix","sigma2.fix","k.yi","k.pos")

call_op <- function(fn, f, others, args) {   # several fits: pass them as symbols obj1, obj2, ... so row/column names are obj1, obj2 (as in the Python port) and not deparsed data
  if (!length(others)) return(do.call(fn, c(list(f), args)))
  env <- new.env(); env$obj1 <- f; nm <- "obj1"
  for (i in seq_along(others)) { env[[paste0("obj", i + 1)]] <- others[[i]]; nm <- c(nm, paste0("obj", i + 1)) }
  eval(as.call(c(list(fn), lapply(nm, as.name), args)), env)
}
oplist <- function(f, op, args, others) {
  if (op == "print") return(list(kind = "text", lines = capture.output(print(f))))
  if (op == "summary") return(list(kind = "text", lines = capture.output(print(summary(f)))))
  if (op == "fit") { l <- list(); for (k in FITKEYS) if (!is.null(f[[k]])) l[[k]] <- f[[k]]; return(list(kind = "value", value = canon(l))) }
  fn <- switch(op, "df.residual" = df.residual, "model.matrix" = model.matrix, get(op, envir = globalenv()))
  r <- call_op(fn, f, others, args)
  if (op == "fitstats" && length(others)) r <- as.matrix(r)   # several fits: a table with one column per model (the port returns a matrix)
  v <- canon(r)
  list(kind = "value", value = v)
}
runcase <- function(cs, fits, M) {
  wrn <- character(0); res <- NULL
  if (!is.null(M[[cs$model]]$na_action)) options(na.action = M[[cs$model]]$na_action)
  on.exit(options(na.action = "na.omit"))
  r <- tryCatch(withCallingHandlers({
    f <- fits[[cs$model]]
    if (inherits(f, "error")) stop(conditionMessage(f))
    d <- getdata(M[[cs$model]]$data)
    others <- if (!is.null(cs$with_)) lapply(cs$with_, function(id) fits[[id]]) else list()
    oplist(f, cs$op, decargs(cs$args, d), others)
  }, warning = function(w) { wrn <<- c(wrn, conditionMessage(w)); invokeRestart("muffleWarning") }), error = function(e) list(kind = "error", message = conditionMessage(e)))
  r$warnings <- as.list(wrn); r
}
M <- setNames(spec$models, vapply(spec$models, function(m) m$id, ""))
fits <- list(); fitwarn <- list()
for (m in spec$models) {
  d <- getdata(m$data); a <- decargs(m$args, d); a$data <- d
  w <- character(0)
  if (!is.null(m$na_action)) options(na.action = m$na_action)
  fits[[m$id]] <- tryCatch(withCallingHandlers(do.call(m$fn, a), warning = function(z) { w <<- c(w, conditionMessage(z)); invokeRestart("muffleWarning") }), error = function(e) structure(list(message = conditionMessage(e)), class = c("error", "condition")))
  options(na.action = "na.omit")
  fitwarn[[m$id]] <- as.list(w)
}
results <- list()
for (cs in spec$cases) {
  if (cs$op == "fit") {
    f <- fits[[cs$model]]
    if (inherits(f, "error")) r <- list(kind = "error", message = conditionMessage(f), warnings = fitwarn[[cs$model]])
    else { r <- runcase(cs, fits, M); r$warnings <- c(fitwarn[[cs$model]], r$warnings) }
  } else r <- runcase(cs, fits, M)
  results[[cs$id]] <- r
}
meta <- list(R = R.version.string, metafor = as.character(packageVersion("metafor")), lib = "/Users/z3437171/metafor-work/Rlib-5.3-4")
write_json(list(meta = meta, results = results), "out-r.json", auto_unbox = TRUE, digits = NA, null = "null", na = "null")
cat("R cases:", length(results), " errors:", sum(vapply(results, function(r) r$kind == "error", NA)), "\n")
