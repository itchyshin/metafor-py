# Oracle for test_pyfix13.py (metafor 5.3-4):
# 1. conv.delta() and conv.wald() writing into var.names that are not yet in the data (all replace modes), and
#    transforms that give Inf (function(x) 1/x at 0), and
# 2. the 'ni' attribute that the bundled escalc data sets carry on yi (rma, rma.mv, selmodel, regtest).
# Run from this folder:  ORACLE_LIB=<R library holding metafor 5.3-4> Rscript make_pyfix13.R   (writes pyfix13.json)
.libPaths(c(Sys.getenv("ORACLE_LIB"), .libPaths()))
suppressMessages(library(metafor)); stopifnot(as.character(packageVersion("metafor")) == "5.3.4")
suppressMessages(library(jsonlite))
num <- function(x) { if (is.null(x)) return(NULL); x <- as.numeric(x); ifelse(is.na(x), NA, x) }
v <- function(expr) {
   w <- character(0)
   r <- tryCatch(withCallingHandlers(expr, warning=function(c) { w <<- c(w, conditionMessage(c)); invokeRestart("muffleWarning") }),
                 error=function(c) list(error=conditionMessage(c)))
   if (is.list(r) && !is.null(r$error)) return(r)
   list(value=r, warnings=w)
}
out1 <- function(r, nms) {
   if (!is.null(r$error)) return(r)
   x <- r$value
   res <- list(names=names(x), warnings=r$warnings)
   for (nm in nms) { res[[nm]] <- num(x[[nm]]); res[[paste0(nm, "_ni")]] <- num(attr(x[[nm]], "ni")) }
   res
}
# ---- conv.delta ----
cdd <- list(
   A=data.frame(yi=c(.2, .4, .6, .8), vi=c(NA, .02, NA, NA)),
   B=data.frame(yi=c(.2, .4, .6, NA), vi=c(.01, .02, .03, .04)),
   C=data.frame(yi=c(NA, .4, .6, .8, 1.0), vi=c(.01, NA, .03, .04, NA)),
   D=data.frame(yi=c(NA_real_, NA, NA), vi=c(.01, .02, .03)),
   E=data.frame(yi=c(0, .5, -.2, 1), vi=c(.01, .02, .03, .04)),
   F=data.frame(yi=c(.1, NA, .3, .5, -.7, NA), vi=c(.02, .03, NA, .05, .06, .07), ni=c(20, NA, 40, 50, 60, 70)),
   G=data.frame(yi=c(NA_real_, NA), vi=c(.1, .2), ni=c(10, 20)))
tfs <- list(exp=exp, inv=function(x) 1/x, log=log, tanh=tanh, ztor=transf.ztor)
vns <- list(new=c("y2", "v2"), own=c("yi", "vi"), mix=c("yi", "v2"))
cd <- list()
for (dn in names(cdd)) for (tn in names(tfs)) for (rp in c("ifna", "all", "complete")) for (vn in names(vns)) {
   d <- cdd[[dn]]
   r <- if (dn %in% c("F", "G")) v(conv.delta(yi, vi, ni=ni, data=d, transf=tfs[[tn]], replace=rp, var.names=vns[[vn]]))
        else v(conv.delta(yi, vi, data=d, transf=tfs[[tn]], replace=rp, var.names=vns[[vn]]))
   cd[[paste(dn, tn, rp, vn, sep="_")]] <- out1(r, unique(c(vns[[vn]], "yi", "vi")))
}
# without data: an Inf from the transform
cdn <- list()
for (tn in names(tfs)) cdn[[tn]] <- out1(v(conv.delta(c(0, .5, -.2, NA), c(.1, .2, .3, .4), transf=tfs[[tn]])), c("yi", "vi"))
# ---- conv.wald ----
cwd <- list(
   W1=data.frame(out=c(.5, .8, NA, 1.2), lb=c(.3, .5, NA, .9), ub=c(.8, 1.3, NA, 1.6), p=NA_real_, n=c(30, NA, 50, 60)),
   W2=data.frame(out=c(.5, .8, 1.1, NA), lb=c(.3, .5, .7, NA), ub=c(.8, 1.3, 1.7, NA), p=NA_real_, n=NA_real_),
   W3=data.frame(out=c(.5, NA, .9, .4), lb=NA_real_, ub=NA_real_, p=c(.04, .2, NA, .5), n=c(10, 20, 30, NA)),
   W4=data.frame(out=c(NA_real_, NA, NA), lb=c(.3, .5, .7), ub=c(.8, 1.3, 1.7), p=NA_real_, n=NA_real_),
   W5=data.frame(out=c(0, .5, 2, 1), lb=c(-.2, .3, 1, .5), ub=c(.2, .7, 3, 2), p=NA_real_, n=c(12, 14, 16, 18)))
cwt <- list(none=FALSE, log=log, inv=function(x) 1/x)
cw <- list()
for (dn in names(cwd)) for (tn in names(cwt)) for (rp in c("ifna", "all", "complete")) for (vn in names(vns)) {
   d <- cwd[[dn]]
   if (vn != "new") { d$yi <- c(.1, NA, .3, NA)[seq_len(nrow(d))]; d$vi <- c(NA, .02, .03, NA)[seq_len(nrow(d))] }
   r <- v(conv.wald(out=out, ci.lb=lb, ci.ub=ub, pval=p, n=n, data=d, transf=cwt[[tn]], replace=rp, var.names=vns[[vn]]))
   cw[[paste(dn, tn, rp, vn, sep="_")]] <- out1(r, unique(c(vns[[vn]], if (vn != "new") c("yi", "vi"))))
}
cdd_l <- lapply(cdd, as.list); cwd_l <- lapply(cwd, as.list)
# ---- 2. data sets with attr(yi, "ni") ----
dsn <- c("dat.assink2016", "dat.bangertdrowns2004", "dat.berkey1998", "dat.raudenbush1985")
dni <- list()
for (nm in dsn) dni[[nm]] <- num(attr(get(nm)$yi, "ni"))
dat <- dat.bangertdrowns2004
fit <- rma(yi, vi, data=dat)
ni_fit <- list(
   bd_rma=num(fit$ni),
   bd_rma_sub=num(rma(yi, vi, data=dat, subset=c(1:10, 13:30))$ni),
   bd_rma_vec=num(rma(dat$yi, dat$vi)$ni),
   bd_rma_sorted=num(rma(yi, vi, data=dat[order(dat$yi),])$ni),
   bd_rma_rows=num(rma(yi, vi, data=dat[c(5, 2, 9, 30, 41, 1, 17, 23),])$ni),
   rb_rma=num(rma(yi, vi, data=dat.raudenbush1985)$ni),
   as_mv=num(rma.mv(yi, vi, random=~1|study/esid, data=dat.assink2016)$ni),
   bk_rma=num(rma(yi, vi, data=dat.berkey1998)$ni))
sel <- list()
for (pr in c("ninv", "sqrtninv")) for (ty in c("power", "negexp")) {
   r <- v(selmodel(fit, type=ty, prec=pr))
   sel[[paste(pr, ty, sep="_")]] <- if (!is.null(r$error)) r else list(beta=num(r$value$beta), delta=num(r$value$delta), tau2=num(r$value$tau2), ll=num(logLik(r$value)))
}
r <- v(selmodel(rma(yi, vi, data=dat.raudenbush1985), type="power", prec="sqrtninv"))
sel[["rb_sqrtninv_power"]] <- if (!is.null(r$error)) r else list(beta=num(r$value$beta), delta=num(r$value$delta), tau2=num(r$value$tau2), ll=num(logLik(r$value)))
rg <- list()
for (pr in c("ni", "ninv", "sqrtni", "sqrtninv")) for (md in c("rma", "lm")) {
   r <- v(regtest(fit, predictor=pr, model=md))
   rg[[paste("bd", pr, md, sep="_")]] <- if (!is.null(r$error)) r else list(zval=num(r$value$zval), pval=num(r$value$pval), warnings=r$warnings)
   r <- v(regtest(rma(yi, vi, data=dat.raudenbush1985), predictor=pr, model=md))
   rg[[paste("rb", pr, md, sep="_")]] <- if (!is.null(r$error)) r else list(zval=num(r$value$zval), pval=num(r$value$pval), warnings=r$warnings)
   r <- v(regtest(dat$yi, dat$vi, predictor=pr, model=md))
   rg[[paste("bdvec", pr, md, sep="_")]] <- if (!is.null(r$error)) r else list(zval=num(r$value$zval), pval=num(r$value$pval), warnings=r$warnings)
}
# conv.delta on a data set keeps the ni attribute
cdds <- num(attr(conv.delta(yi, vi, data=dat.raudenbush1985, transf=exp, var.names=c("y2", "v2"))$y2, "ni"))
write(toJSON(list(cdd=cdd_l, cd=cd, cdn=cdn, cwd=cwd_l, cw=cw, dni=dni, ni_fit=ni_fit, sel=sel, rg=rg, cdds=cdds),
             auto_unbox=TRUE, digits=NA, na="null", null="null"), "pyfix13.json")
