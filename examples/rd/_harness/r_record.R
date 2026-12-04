## Run the Examples section of metafor Rd pages and record NUMERIC outputs only (no dataset rows).
## Usage: Rscript r_record.R <dir with Rd2ex .R files> <out dir> <metadat CSV dir> [topic ...]
## Output: <out>/<topic>.tsv with lines  key <TAB> component <TAB> dims <TAB> values  (key = L<line of expr>)
## and <out>/<topic>.exprs.tsv  key <TAB> first 100 chars of the expression.
.libPaths(c(path.expand(file.path(Sys.getenv("METAFOR_WORK", "~/metafor-work"), "Rlib-5.3-4")), .libPaths()))
suppressPackageStartupMessages({ library(metafor); library(metadat) })
a <- commandArgs(TRUE); srcdir <- a[1]; outdir <- a[2]; csvdir <- a[3]
topics <- if (length(a) > 3) a[-(1:3)] else sub("[.]R$", "", list.files(srcdir, "[.]R$"))
dir.create(outdir, showWarnings = FALSE, recursive = TRUE)
## raw value sets of every exported metadat dataset (used to refuse recording raw columns)
RAW <- list()
for (f in list.files(csvdir, "[.]csv$", full.names = TRUE)) {
  d <- read.csv(f)
  for (nm in names(d)) if (is.numeric(d[[nm]])) RAW[[length(RAW) + 1]] <- list(nm = nm, v = unique(d[[nm]][!is.na(d[[nm]])]))
}
is_raw <- function(v, nm = "") {
  v <- v[!is.na(v)]; if (length(v) < 3) return(FALSE)
  for (r in RAW) if (all(v %in% r$v)) return(TRUE)
  FALSE
}
RMA_KEEP <- c("beta","se","zval","pval","ci.lb","ci.ub","vb","tau2","se.tau2","sigma2","rho","gamma2","phi",
              "I2","H2","R2","QE","QEp","QM","QMp","k","p","fit.stats","alpha","se.alpha","zval.alpha","pval.alpha",
              "delta","se.delta","LRT","LRTp","QEA","QEAp","QEC","QECp","QMS","QMSp","ddf","s2w","tau2.f")
SKIP <- c("data","X","X.f","yi","vi","yi.f","vi.f","ai","bi","ci","di","n1i","n2i","x1i","x2i","t1i","t2i",
          "ai.f","bi.f","ci.f","di.f","n1i.f","n2i.f","x1i.f","x2i.f","t1i.f","t2i.f","mf.r","M","W","ids","slab",
          "not.na","Z","Z.f","outlist","mf.g","mf.h","mf.s","mf.g.f","mf.h.f","mf.s.f","call","formula.yi",
          "formula.mods","formula.scale","control","g.levels.f","h.levels.f","s.levels.f","V","weights","weights.f",
          "mmat","tau2.fix","sigma2.fix","rho.fix","gamma2.fix","phi.fix","g.levels.k","h.levels.k","s.levels",
          "s.nlevels","withG","withH","withS","Rfix","random","struct","dist","dist.f","R")
OUT <- NULL
put <- function(key, comp, v) {
  if (is.logical(v)) v <- as.numeric(v)
  if (!is.numeric(v) || length(v) == 0 || length(v) > 20000) return(invisible())
  if (is_raw(as.vector(v), comp) && !(comp %in% RMA_KEEP)) { OUT <<- c(OUT, paste(key, comp, "SKIPPED_RAW", "", sep = "\t")); return(invisible()) }
  dm <- if (is.null(dim(v))) length(v) else paste(dim(v), collapse = "x")
  vals <- ifelse(is.na(v), "NA", trimws(formatC(as.vector(v), digits = 17, format = "g")))
  OUT <<- c(OUT, paste(key, comp, dm, paste(vals, collapse = " "), sep = "\t"))
}
flat <- function(key, x, depth = 0) {
  if (inherits(x, "rma")) { for (nm in intersect(RMA_KEEP, names(x))) put(key, nm, if (is.data.frame(x[[nm]])) as.matrix(x[[nm]]) else unclass(x[[nm]])); return() }
  if (is.data.frame(x)) { for (nm in names(x)) if (is.numeric(x[[nm]])) put(key, nm, x[[nm]]); return() }
  if (is.list(x)) { if (depth > 1) return()
    nms <- names(x); if (is.null(nms)) nms <- paste0("[[", seq_along(x), "]]")
    for (i in seq_along(x)) { nm <- nms[i]; if (nm %in% SKIP || nm == "") next
      el <- x[[i]]
      if (is.list(el) && !is.data.frame(el)) { if (depth == 0) flat(paste0(key, "$", nm), el, depth + 1) }
      else if (is.data.frame(el)) flat(paste0(key, "$", nm), el, depth + 1)
      else put(key, nm, unclass(el)) }
    return() }
  if (is.numeric(x) || is.logical(x)) put(key, "value", unclass(x))
}
for (tp in topics) {
  f <- file.path(srcdir, paste0(tp, ".R")); OUT <- NULL; EX <- NULL
  ex <- tryCatch(parse(f, keep.source = TRUE), error = function(e) NULL)
  if (is.null(ex)) { writeLines("PARSE_ERROR", file.path(outdir, paste0(tp, ".tsv"))); next }
  sr <- attr(ex, "srcref"); env <- new.env(parent = globalenv())
  pdf(NULL); set.seed(NULL)
  for (i in seq_along(ex)) {
    key <- paste0("L", sr[[i]][1]); e <- ex[[i]]
    EX <- c(EX, paste(key, gsub("[\t\n]", " ", substr(paste(deparse(e), collapse = " "), 1, 100)), sep = "\t"))
    r <- tryCatch(withVisible(eval(e, env)), error = function(err) { OUT <<- c(OUT, paste(key, "ERROR", "", gsub("[\t\n]", " ", conditionMessage(err)), sep = "\t")); NULL })
    if (is.null(r)) next
    val <- r$value
    if (!r$visible && is.call(e) && identical(e[[1]], as.name("print"))) { val <- tryCatch(eval(e[[2]], env), error = function(err) NULL); r$visible <- TRUE }
    if (r$visible) tryCatch(flat(key, val), error = function(err) NULL)
  }
  graphics.off()
  writeLines(as.character(OUT), file.path(outdir, paste0(tp, ".tsv"))); writeLines(as.character(EX), file.path(outdir, paste0(tp, ".exprs.tsv")))
  cat(tp, length(OUT), "\n")
}
