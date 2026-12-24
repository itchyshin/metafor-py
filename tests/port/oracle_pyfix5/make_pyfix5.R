# Oracle for test_pyfix5.py in the folder above (metafor 5.3-4).
#   Abbreviated argument names in the model-fitting functions.  R matches a name that is not the exact name of a
#   formal argument to the one formal argument that starts with it (ad=0.5 is add=0.5), stops when several fit,
#   and leaves a name that fits none in '...'.  Also: a vector 'add' of length 1 or 2 in rma() (the first value
#   is used and stored).
# Run from this folder:  ORACLE_LIB=<R library holding metafor 5.3-4> Rscript make_pyfix5.R
# Writes pyfix5.json.  Takes a few seconds.
.libPaths(c(Sys.getenv("ORACLE_LIB"), .libPaths()))
suppressMessages(library(metafor)); stopifnot(as.character(packageVersion("metafor")) == "5.3.4")
suppressMessages(library(jsonlite))
d <- dat.bcg[c("trial", "tpos", "tneg", "cpos", "cneg", "ablat")]
e <- escalc(measure="RR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=d)
run <- function(expr) {
   w <- character()
   r <- tryCatch(withCallingHandlers(expr, warning=function(c) { w <<- c(w, conditionMessage(c)); invokeRestart("muffleWarning") }),
                 error=function(c) list(error=conditionMessage(c)))
   if (!is.null(r$error)) return(list(error=r$error))
   list(beta=as.numeric(r$beta), se=as.numeric(r$se), ci.lb=as.numeric(r$ci.lb), tau2=as.numeric(r$tau2), sigma2=as.numeric(r$sigma2),
        add=as.numeric(r$add), method=r$method, k=r$k, argnames=names(as.list(r$call))[-1], warnings=w)
}
out <- list(
   as_dflt     = run(rma(measure="AS", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=d, to="all", method="DL")),
   as_add      = run(rma(measure="AS", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=d, to="all", method="DL", add=0.5)),
   as_ad       = run(rma(measure="AS", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=d, to="all", method="DL", ad=0.5)),
   as_add_len1 = run(rma(measure="AS", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=d, to="all", method="DL", add=c(0.5))),
   as_add_len2 = run(rma(measure="AS", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=d, to="all", method="DL", add=c(0.5, 0))),
   as_a        = run(rma(measure="AS", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=d, a=0.5)),
   as_add_ad   = run(rma(measure="AS", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=d, to="all", method="DL", add=0, ad=0.5)),
   as_many     = run(rma(meas="AS", ai=tpos, bi=tneg, ci=cpos, di=cneg, dat=d, meth="DL", lev=90, t="all", ad=0.5)),
   as_many2    = run(rma(meas="AS", ai=tpos, bi=tneg, ci=cpos, di=cneg, dat=d, meth="DL", lev=90, to="all", ad=0.5)),
   me          = run(rma(me="AS", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=d)),
   rd_n1_n2    = run(rma(measure="RD", ai=tpos, n1=tpos+tneg, ci=cpos, n2=cpos+cneg, data=d, method="DL")),
   v_named     = run(rma(yi=yi, vi=vi, data=e, method="DL", v=FALSE)),
   v_pos       = run(rma(yi, vi, data=e, v=FALSE)),
   twice       = run(rma(yi, vi, data=e, meth="DL", metho="HE")),
   dots        = run(rma(yi, vi, data=e, method="DL", kn=TRUE)),
   mods        = run(rma(yi, vi, mod = ~ ablat, data=e, method="DL", int=FALSE)),
   mh_ad       = run(rma.mh(measure="OR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=d, ad=0.3, to="all")),
   mh_add      = run(rma.mh(measure="OR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=d, add=0.3, to="all")),
   mh_dflt     = run(rma.mh(measure="OR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=d, to="all")),
   mh_a        = run(rma.mh(measure="OR", a=tpos, bi=tneg, ci=cpos, di=cneg, data=d)),
   peto_ad     = run(rma.peto(ai=tpos, bi=tneg, ci=cpos, di=cneg, data=d, ad=0.3, to="all")),
   peto_dflt   = run(rma.peto(ai=tpos, bi=tneg, ci=cpos, di=cneg, data=d, to="all")),
   mv_rand     = run(rma.mv(yi, vi, rand = ~ 1 | trial, dat=e, meth="ML")),
   mv_r        = run(rma.mv(yi, vi, r = ~ 1 | trial, data=e)))
out$data <- c(as.list(d), list(yi=as.numeric(e$yi), vi=as.numeric(e$vi)))
write_json(out, "pyfix5.json", digits=NA, auto_unbox=FALSE, pretty=TRUE)
for (n in setdiff(names(out), "data")) cat(n, if (!is.null(out[[n]]$error)) paste("ERROR:", out[[n]]$error) else paste(format(out[[n]]$beta[1], digits=10), "add", paste(out[[n]]$add, collapse=","), "|", paste(out[[n]]$warnings, collapse=" / "), "|", paste(out[[n]]$argnames, collapse=",")), "\n")
