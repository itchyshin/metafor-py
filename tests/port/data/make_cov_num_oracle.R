# Oracle: numeric results of R 5.3-4 metafor for calls listed in data/cov_num_<group>.txt, to cover model-level branches of the port.
# Lines: "name ;; R code ;; Python code"; "@R code" and "@P code" lines are R / Python preludes (run once, in order).
# R code returns a numeric vector (use G(obj, "field field ...") or as.numeric(...)); the oracle records the values, or the error
# message, or the warnings.  Run from tests/port:  R_LIBS=<lib with metafor 5.3-4> Rscript data/make_cov_num_oracle.R <group>
suppressMessages({library(metafor); library(jsonlite)}); stopifnot(as.character(packageVersion("metafor")) == "5.3.4")
grp <- commandArgs(TRUE)[1]
bcg <- as.data.frame(escalc(measure="RR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg)); bcg$slab <- paste0("T", bcg$trial)
bcg$alloc <- as.character(bcg$alloc); bcg$ni <- with(bcg, tpos+tneg+cpos+cneg)
ber <- as.data.frame(dat.berkey1998); ber$id <- seq_len(nrow(ber)); kon <- as.data.frame(dat.konstantopoulos2011)
G <- function(o, f) { o <- unclass(o); v <- o[strsplit(f, " ")[[1]]]
  as.numeric(unlist(lapply(v, function(z) if (is.matrix(z)) as.vector(t(z)) else as.numeric(z)))) }
lines <- readLines(sprintf("data/cov_num_%s.txt", grp)); lines <- lines[nzchar(lines) & !startsWith(lines, "#")]
out <- list()
for (ln in lines) {
  if (startsWith(ln, "@P ")) next
  if (startsWith(ln, "@R ")) { eval(parse(text=substring(ln, 4)), globalenv()); next }
  p <- strsplit(ln, " ;; ", fixed=TRUE)[[1]]; nm <- p[1]; code <- p[2]
  warns <- character(0); err <- NULL; val <- NULL
  withCallingHandlers(tryCatch(val <- as.numeric(eval(parse(text=code), globalenv())), error=function(e) err <<- conditionMessage(e)),
    warning=function(w) { warns <<- c(warns, conditionMessage(w)); invokeRestart("muffleWarning") })
  cat(nm, if (!is.null(err)) paste("ERROR:", err) else paste(length(val), "values", if (length(warns)) paste("WARN:", paste(warns, collapse=" | ")) else ""), "\n")
  out[[nm]] <- list(err=err, warns=as.list(warns), val=if (is.null(val)) NULL else as.list(val))
}
write_json(list(data=list(bcg=as.list(bcg), ber=as.list(ber), kon=as.list(kon)), cases=out), sprintf("data/cov_num_%s_R.json", grp), auto_unbox=TRUE, digits=NA, null="null", na="string")
