# Oracle: what R 5.3-4 does (error message / warning messages / fine) for argument combinations of metafor functions.
# Reads data/cov_badargs_<group>.txt  (lines "name ;; R code ;; Python code"), writes data/cov_badargs_<group>_R.json.
# Run from tests/port:  R_LIBS=<lib with metafor 5.3-4> Rscript data/make_cov_badargs_oracle.R <group>   (group = mv, uni, ...)
suppressMessages({library(metafor); library(jsonlite)}); stopifnot(as.character(packageVersion("metafor")) == "5.3.4")
grp <- commandArgs(TRUE)[1]
kon <- dat.konstantopoulos2011; kon$school_na <- ifelse(kon$school == 3, NA, kon$school); kon <- as.data.frame(kon)
ber <- as.data.frame(dat.berkey1998); ber$one <- 1; ber$id <- seq_len(nrow(ber)); ber$outcome2 <- ber$outcome; ber$outcome2[1] <- NA
ber2 <- ber; ber2$district <- rep(1:2, 5)
bcg <- as.data.frame(escalc(measure="RR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg)); bcg$slab <- paste0("T", bcg$trial)
resD <- rma(yi, vi, data=bcg, method="DL", slab=slab); resR <- rma(yi, vi, data=bcg, method="REML", slab=slab)
resM <- rma(yi, vi, mods=~ablat, data=bcg, method="REML", slab=slab)
resmv <- rma.mv(yi, vi, random=~1|school, data=kon)
resUN <- rma.mv(yi, vi, random=~outcome|trial, struct="UN", data=ber)
lines <- readLines(sprintf("data/cov_badargs_%s.txt", grp)); lines <- lines[nzchar(lines) & !startsWith(lines, "#")]
out <- list()
for (ln in lines) {
  p <- strsplit(ln, " ;; ", fixed=TRUE)[[1]]; nm <- p[1]; code <- p[2]
  warns <- character(0); err <- NULL
  withCallingHandlers(tryCatch(eval(parse(text=code)), error=function(e) err <<- conditionMessage(e)),
    warning=function(w) { warns <<- c(warns, conditionMessage(w)); invokeRestart("muffleWarning") })
  cat(nm, if (!is.null(err)) paste("ERROR:", err) else if (length(warns)) paste("WARN:", paste(warns, collapse=" | ")) else "ok", "\n")
  out[[nm]] <- list(err=err, warns=as.list(warns))
}
dd <- list(kon=as.list(kon), ber=as.list(ber), ber2=as.list(ber2), bcg=as.list(bcg))
write_json(list(data=dd, cases=out), sprintf("data/cov_badargs_%s_R.json", grp), auto_unbox=TRUE, digits=NA, null="null", na="string")
