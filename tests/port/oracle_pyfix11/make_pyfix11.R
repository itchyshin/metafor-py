# Oracle for test_pyfix11.py (metafor 5.3-4): conv.delta() with a missing yi and transforms that drop the NA payload,
# and regtest(<model>, ni=) with a missing value in ni (with and without subset=).
# Run from this folder:  ORACLE_LIB=<R library holding metafor 5.3-4> Rscript make_pyfix11.R   (writes pyfix11.json)
.libPaths(c(Sys.getenv("ORACLE_LIB"), .libPaths()))
suppressMessages(library(metafor)); stopifnot(as.character(packageVersion("metafor")) == "5.3.4")
suppressMessages(library(jsonlite))
num <- function(x) { x <- as.numeric(x); ifelse(is.na(x), NA, x) }
v <- function(expr) {
   w <- character(0)
   r <- tryCatch(withCallingHandlers(expr, warning=function(c) { w <<- c(w, conditionMessage(c)); invokeRestart("muffleWarning") }),
                 error=function(c) list(error=conditionMessage(c)))
   if (is.list(r) && !is.null(r$error)) return(r)
   list(value=r, warnings=w)
}
d4 <- data.frame(yi=c(NA, .5, .2, NA, -.3, .1), vi=c(.02, NA, .01, NA, .04, .05))
d5 <- data.frame(yi=c(NA, .5, .2, 3, -.3, .1), vi=c(.02, .03, .01, .02, .04, .05))
tf <- list(ztor=transf.ztor, tanh=tanh, exp=exp, sq=function(x) x^2, sqrt=sqrt, log=log)
cd <- list()
for (dn in c("d4", "d5")) for (tn in names(tf)) for (rp in c("ifna", "all", "complete")) {
   r <- v(conv.delta(yi, vi, data=get(dn), transf=tf[[tn]], replace=rp))
   cd[[paste(dn, tn, rp, sep="_")]] <- if (!is.null(r$error)) r else list(yi=num(r$value$yi), vi=num(r$value$vi), warnings=r$warnings)
}
set.seed(31)
dd <- data.frame(yi=round(rnorm(20, .3, .3), 3), vi=round(runif(20, .02, .12), 3), ni=sample(20:200, 20), m=round(runif(20), 2))
dd$ni[17] <- NA; dd$yi[4] <- NA
rg <- list()
fits <- list(plain=rma(yi, vi, data=dd), sub=rma(yi, vi, data=dd, subset=-c(2, 9)), mod=rma(yi, vi, mods=~m, data=dd))
for (fn in names(fits)) for (pr in c("ni", "sqrtni", "ninv", "sqrtninv", "sei")) for (md in c("rma", "lm")) {
   r <- v(regtest(fits[[fn]], ni=dd$ni, predictor=pr, model=md))
   rg[[paste(fn, pr, md, sep="_")]] <- if (!is.null(r$error)) r else list(zval=num(r$value$zval), pval=num(r$value$pval), warnings=r$warnings)
}
write(toJSON(list(dd=as.list(dd), d4=as.list(d4), d5=as.list(d5), cd=cd, rg=rg), auto_unbox=TRUE, digits=NA, na="null"), "pyfix11.json")
