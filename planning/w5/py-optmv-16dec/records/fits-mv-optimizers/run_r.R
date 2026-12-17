# Run every case of spec.json with real R metafor 5.3.4 and write the out file.  Usage: Rscript run_r.R [club|main]
# main: all cases except group "club" (R 4.6.0 + Rlib-5.3-4); club: only group "club" (run with R 4.5 + clubSandwich, see rerun.sh)
.libPaths(c("/Users/z3437171/metafor-work/Rlib-5.3-4", .libPaths()))
suppressMessages({library(metafor); library(jsonlite)})
MODE <- { a <- commandArgs(TRUE); if (length(a)) a[1] else "main" }
if (MODE == "club") suppressMessages(library(clubSandwich))
options(width = 200, warn = 1)
stopifnot(as.character(packageVersion("metafor")) == "5.3.4")
spec <- fromJSON("spec.json", simplifyVector = FALSE)
inp <- fromJSON("inputs.json", simplifyVector = FALSE)
isnum1 <- function(z) is.null(z) || is.numeric(z) || (is.character(z) && z %in% c("Inf", "-Inf", "NaN"))
tonum <- function(z) if (is.null(z)) NA_real_ else if (is.character(z)) as.numeric(z) else as.numeric(z)
asvec <- function(v) {
  if (!length(v)) return(numeric(0))
  if (all(vapply(v, function(z) is.null(z) || is.logical(z), NA)) && !all(vapply(v, is.null, NA))) return(vapply(v, function(z) if (is.null(z)) NA else z, NA))
  if (all(vapply(v, isnum1, NA))) return(vapply(v, tonum, 0))
  vapply(v, function(z) if (is.null(z)) NA_character_ else as.character(z), "")
}
asmat <- function(m) { M <- do.call(rbind, lapply(m$matrix, function(r) as.numeric(unlist(lapply(r, tonum))))); if (!is.null(m$names)) dimnames(M) <- list(unlist(m$names), unlist(m$names)); M }
frame <- function(name) { d <- inp$data[[name]]; as.data.frame(lapply(d, asvec), stringsAsFactors = FALSE) }
results <- list()
dec <- function(v, dat, steps) {
  if (is.list(v) && !is.null(names(v))) {
    if (!is.null(v$col)) return(dat[[v$col]])
    if (!is.null(v$mat)) return(asmat(inp$mats[[v$mat]]))
    if (!is.null(v$sym)) return(as.name(v$sym))
    if (!is.null(v$vec)) return(asvec(v$vec))
    if (!is.null(v$fml)) return(as.formula(v$fml))
    if (!is.null(v$ref)) return(steps[[v$ref + 1]])
    if (!is.null(v$list)) return(lapply(v$list, dec, dat = dat, steps = steps))
    if (!is.null(v$nlist)) return(lapply(v$nlist, dec, dat = dat, steps = steps))
    if (!is.null(v$flist)) return(lapply(unlist(v$flist), as.formula))
    if (!is.null(v$nul)) return(NULL)
    if (!is.null(v$int)) return(as.integer(unlist(v$int)))
    stop("bad arg encoding")
  }
  if (is.list(v)) return(asvec(v))
  if (is.character(v) && length(v) == 1 && v %in% c("Inf", "-Inf", "NaN")) return(as.numeric(v))
  v
}
ser1 <- function(x) {
  if (is.null(x)) return(list(t = "null"))
  if (is.list(x) && !is.data.frame(x)) {
    if (length(x) && all(vapply(x, function(z) (is.numeric(z) || is.logical(z)) && length(z) == 1, NA))) { y <- unlist(x); return(ser1(y)) }
    return(list(t = "list", items = lapply(unname(x), ser1), names = if (!is.null(names(x))) as.list(names(x)) else NULL))
  }
  cn <- NULL
  if (is.data.frame(x)) x <- as.matrix(x)
  if (is.matrix(x) && !is.null(colnames(x))) cn <- as.list(colnames(x))
  if (is.factor(x)) x <- as.character(x)
  d <- if (!is.null(dim(x))) as.list(dim(x)) else NULL
  if (is.character(x)) return(list(t = "s", v = as.list(as.vector(x)), dim = d, names = cn))
  if (is.logical(x)) x <- as.numeric(x)
  if (is.numeric(x)) {
    v <- as.vector(x)
    return(list(t = "n", dim = d, names = cn, v = lapply(v, function(z) if (is.nan(z)) "NaN" else if (is.na(z)) NULL else if (is.infinite(z)) (if (z > 0) "Inf" else "-Inf") else z)))
  }
  list(t = "other", cls = class(x)[1])
}
getq <- function(obj, nm) {
  if (grepl("#", nm, fixed = TRUE)) { p <- strsplit(nm, "#", fixed = TRUE)[[1]]; return(as.vector(getq(obj, p[1]))[as.integer(p[2])]) }
  if (nm == "$") return(obj)
  if (nm == "$print") return(paste(capture.output(print(obj)), collapse = "\n"))
  if (nm == "$summary") return(paste(capture.output(print(summary(obj))), collapse = "\n"))
  if (startsWith(nm, "fs:")) { p <- strsplit(nm, ":", fixed = TRUE)[[1]]; return(obj$fit.stats[p[3], p[2]]) }
  if (startsWith(nm, "len:")) return(length(getq(obj, substring(nm, 5))))
  if (startsWith(nm, "dim:")) return(dim(getq(obj, substring(nm, 5))))
  if (grepl(":", nm, fixed = TRUE)) { p <- strsplit(nm, ":", fixed = TRUE)[[1]]; return(do.call(p[1], list(obj))[[p[2]]]) }
  if (is.list(obj) || inherits(obj, "list")) obj[[nm]] else NULL
}
t0 <- Sys.time()
for (cs in spec$cases) {
  options(na.action = "na.omit")  # rma.uni/rma.mv leave na.pass set after a failed model-matrix build; reset before every case
  options(width = if (is.null(cs$width)) 200 else cs$width)  # one case is printed at width 80, see build_spec.py
  if ((MODE == "club") != (cs$group == "club")) next
  dat <- if (!is.null(cs$data)) frame(cs$data) else NULL
  steps <- list(); warns <- character(0); err <- NULL; res <- NULL
  r <- withCallingHandlers(tryCatch({
    for (st in cs$steps) {
      if (!is.null(st$seed)) set.seed(st$seed)
      pos <- lapply(st$pos, dec, dat = dat, steps = steps)
      args <- lapply(st$args, dec, dat = dat, steps = steps)
      if (isTRUE(st$usedata)) args$data <- dat
      cl <- as.call(c(list(as.name(st$fn)), pos, args))
      steps[[length(steps) + 1]] <- eval(cl)
    }
    "ok"
  }, error = function(e) { err <<- conditionMessage(e); "err" }),
  warning = function(w) { warns <<- c(warns, conditionMessage(w)); invokeRestart("muffleWarning") })
  out <- list(id = cs$id, error = err, warnings = as.list(warns))
  if (is.null(err)) {
    obj <- steps[[length(steps)]]
    q <- list()
    for (nm in unlist(cs$get)) q[[nm]] <- tryCatch(ser1(getq(obj, nm)), error = function(e) list(t = "err", msg = conditionMessage(e)))
    out$q <- q
  }
  results[[length(results) + 1]] <- out
}
cat(sprintf("R: %d cases in %.1f s\n", length(results), as.numeric(difftime(Sys.time(), t0, units = "secs"))))
meta <- list(R = R.version.string, metafor = as.character(packageVersion("metafor")), lib = "/Users/z3437171/metafor-work/Rlib-5.3-4")
meta$R <- R.version.string; meta$mode <- MODE; if (MODE == "club") meta$clubSandwich <- as.character(packageVersion("clubSandwich"))
writeLines(toJSON(list(meta = meta, results = results), na = "null", digits = NA, auto_unbox = TRUE, null = "null"), if (MODE == "club") "out-r-club.json" else "out-r.json")
