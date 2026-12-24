suppressMessages(library(metafor)); library(jsonlite)
dat <- dat.bcg
dat <- escalc(measure="RR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat)
res <- rma(yi, vi, data=dat)
rec <- list()
tracefn <- function(nm) {
  imp <- parent.env(asNamespace("metafor"))
  f <- get(nm, envir=asNamespace("graphics"))
  if (bindingIsLocked(nm, imp)) unlockBinding(nm, imp)
  assign(nm, function(...) { a <- list(...); rec[[length(rec)+1]] <<- list(fn=nm, zzz=("zzz" %in% names(a))); f(...) },
         envir=imp)
}
out <- list()
for (case in c("rma","default")) {
  rec <- list()
  for (nm in c("plot","abline","segments","axis","polygon","lines","points","rect","text","box")) tracefn(nm)
  pdf(NULL)
  ws <- character()
  withCallingHandlers(
    if (case=="rma") funnel(res, level=c(90,95,99), shade=c("white","gray55","gray75"), zzz=1)
    else funnel(dat$yi, dat$vi, zzz=1),
    warning=function(w) { ws <<- c(ws, conditionMessage(w)); invokeRestart("muffleWarning") })
  dev.off()
  fns <- sapply(rec, `[[`, "fn"); zz <- sapply(rec, `[[`, "zzz")
  out[[case]] <- list(with_zzz=sort(unique(fns[zz])), without_zzz=sort(unique(fns[!zz])), warnings=sort(unique(ws)))
  for (nm in c("plot","abline","segments","axis","polygon","lines","points","rect","text","box")) assign(nm, get(nm, envir=asNamespace("graphics")), envir=parent.env(asNamespace("metafor")))
}
write_json(out, "funnel_dots.json", auto_unbox=TRUE, pretty=TRUE)
