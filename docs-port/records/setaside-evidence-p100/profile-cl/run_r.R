# py-argsweep: R oracle.  Reads spec.json (calls) and data.json (data), runs every row with real R metafor 5.3.4, writes out-r.json.
# JITTER=1 Rscript run_r.R adds 1e-12 to the first outcome value of every data set (bcg: yi[1] and ai[1]; kon, ber: yi[1]; nor: m1i[1]; hart: x1i[1]; mcd: ri[1])
# and writes out-r-jitter.json only (R-noise test).  ONLY=<regex> limits the rows (dry runs while the spec was written, and repros).
# Modes: val (the returned object: atomic leaves by name), print (capture.output(print(x)) at width 80), plot (trace-lib.R: every graphics primitive, par("usr"), returned value).
Sys.setenv(ORACLE_LIB = "/Users/z3437171/metafor-work/Rlib-5.3-4")
args <- commandArgs(trailingOnly = FALSE)
here <- dirname(normalizePath(sub("^--file=", "", args[grep("^--file=", args)])))
source(file.path(here, "trace-lib.R")); E <- mk_env()
options(width = 80, warn = 1, digits = 7)
JIT <- Sys.getenv("JITTER") == "1"; J <- if (JIT) 1e-12 else 0
ONLY <- Sys.getenv("ONLY", "")
spec <- fromJSON(file.path(here, "spec.json"), simplifyVector = FALSE)
dj <- fromJSON(file.path(here, "data.json"), simplifyVector = TRUE)
Vber <- as.matrix(dj$ber$V); dj$ber$V <- NULL
DF <- lapply(dj, function(d) as.data.frame(d, stringsAsFactors = FALSE))
DF$bcg$yi[1] <- DF$bcg$yi[1] + J; DF$bcg$ai[1] <- DF$bcg$ai[1] + J; DF$kon$yi[1] <- DF$kon$yi[1] + J; DF$ber$yi[1] <- DF$ber$yi[1] + J
DF$nor$m1i[1] <- DF$nor$m1i[1] + J; DF$hart$x1i[1] <- DF$hart$x1i[1] + J; DF$mcd$ri[1] <- DF$mcd$ri[1] + J
t0 <- Sys.time()

# ---- set-up, statement by statement (a statement that stops is recorded; rows that use its object then stop with "object not found")
setup_err <- list()
for (ex in parse(text = spec$setup_r)) {
  r <- tryCatch(suppressWarnings(eval(ex, globalenv())), error = function(e) structure(list(msg = conditionMessage(e)), class = "caseerr"))
  if (inherits(r, "caseerr")) setup_err[[paste(deparse(ex[[2]]), collapse = "")]] <- r$msg
}

# ---- serialisation: the atomic leaves of a result, by name
num1 <- function(z) if (is.nan(z)) "NaN" else if (is.na(z)) NULL else if (is.infinite(z)) (if (z > 0) "Inf" else "-Inf") else z
leaf <- function(x) {
  if (is.factor(x) || inherits(x, "Date")) x <- as.character(x)
  d <- if (!is.null(dim(x))) as.list(dim(x)) else NULL
  if (is.character(x)) return(list(t = "s", dim = d, v = lapply(as.vector(x), function(z) if (is.na(z)) NULL else z)))
  if (is.logical(x) || is.numeric(x)) return(list(t = "n", dim = d, v = lapply(as.numeric(as.vector(x)), num1)))
  NULL
}
flat <- function(x, path, env, depth) {
  if (is.null(x) || is.function(x) || is.language(x) || is.environment(x) || inherits(x, "formula")) return(invisible())
  if (is.list(x)) {
    if (depth >= 4) return(invisible())
    x <- unclass(x); nm <- names(x); if (is.null(nm)) nm <- rep("", length(x))
    for (i in seq_along(x)) flat(x[[i]], c(path, if (nzchar(nm[i])) nm[i] else as.character(i)), env, depth + 1)
    return(invisible())
  }
  if (is.atomic(x)) { l <- leaf(x); if (!is.null(l)) env$out[[paste(path, collapse = "$")]] <- l }
  invisible()
}
ser <- function(x, fn) {
  env <- new.env(); env$out <- list()
  if (is.list(x)) {
    x <- unclass(x); nm <- names(x); if (is.null(nm)) nm <- as.character(seq_along(x))
    keep <- if (fn %in% unlist(spec$fitfn)) nm %in% unlist(spec$fitq) else !(nm %in% unlist(spec$exclude))
    for (i in which(keep)) flat(x[[i]], if (nzchar(nm[i])) nm[i] else as.character(i), env, 1)
  } else flat(x, "value", env, 0)
  env$out
}

# ---- plots: S3 dispatch inside the traced environment
G <- function(fn) function(x, ...) {
  for (cl in c(class(x), "default")) { m <- paste0(fn, ".", cl); if (exists(m, envir = E, inherits = FALSE)) return(E[[m]](x, ...)) }
  stop("no method")
}
PE <- new.env(parent = globalenv())
for (g in c("forest", "funnel", "regplot", "baujat", "radial", "labbe")) assign(g, G(g), envir = PE)
retconv <- function(r) {
  if (is.null(r)) return(NULL)
  if (is.data.frame(r)) r <- as.list(r)
  if (is.list(r)) { r <- unclass(r); keep <- vapply(r, function(z) is.atomic(z) || is.factor(z), TRUE); return(lapply(r[keep], function(z) conv(if (is.matrix(z)) as.vector(z) else z))) }
  list(value = conv(as.vector(r)), dim = if (!is.null(dim(r))) dim(r) else NULL)
}

run_row <- function(rw) {
  ex <- parse(text = rw$r)
  if (rw$mode == "plot") {
    r <- run_traced(E, function() eval(ex, PE)); r$ret <- retconv(r$ret); return(r)
  }
  pdf(NULL); on.exit(dev.off())
  v <- NULL
  junk <- capture.output(v <- eval(ex, globalenv()))
  if (rw$mode == "print") return(list(text = paste(capture.output(print(v)), collapse = "\n")))
  list(q = ser(v, rw$fn))
}

out <- list()
for (rw in spec$rows) {
  if (!is.null(rw$notrun)) next
  if (nzchar(ONLY) && !grepl(ONLY, rw$id)) next
  w <- character(0); t1 <- Sys.time()
  setTimeLimit(elapsed = 300, transient = TRUE)
  r <- withCallingHandlers(tryCatch(run_row(rw), error = function(e) list(error = conditionMessage(e))),
                           warning = function(cnd) { w <<- c(w, conditionMessage(cnd)); invokeRestart("muffleWarning") })
  setTimeLimit(elapsed = Inf)
  graphics.off()
  r$id <- rw$id; r$warnings <- as.list(unique(w)); r$seconds <- round(as.numeric(difftime(Sys.time(), t1, units = "secs")), 2)
  out[[length(out) + 1]] <- r
  cat(rw$id, r$seconds, if (!is.null(r$error)) "ERROR" else "", "\n", file = stderr())
}
meta <- list(R = R.version.string, metafor = as.character(packageVersion("metafor")), date = format(Sys.time(), "%Y-%m-%d %H:%M:%S"), jitter = J,
             setup_errors = setup_err, seconds = as.numeric(difftime(Sys.time(), t0, units = "secs")))
writeLines(toJSON(list(meta = meta, results = out), digits = NA, auto_unbox = TRUE, null = "null", na = "string"),
           file.path(here, if (nzchar(ONLY)) "out-r-only.json" else if (JIT) "out-r-jitter.json" else "out-r.json"))
cat(length(out), "rows;", sum(vapply(out, function(z) !is.null(z$error), TRUE)), "R errors;", length(setup_err), "set-up errors;", round(meta$seconds), "s\n")
