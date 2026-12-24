# Shared helpers for the W2 oracle scripts (run from planning/ : Rscript w2/make-w2-*.R)
.libPaths(c(Sys.getenv("ORACLE_LIB"), .libPaths()))
suppressMessages(library(metafor)); stopifnot(as.character(packageVersion("metafor")) == "5.3.4")
library(jsonlite)
num <- function(x) if (is.null(x)) NULL else if (is.list(x)) lapply(x, num) else unname(as.numeric(x))
chr <- function(x) if (is.null(x)) NULL else unname(as.character(x))
bcg <- escalc(measure="RR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg)
bcg$sei <- sqrt(bcg$vi); bcg$wts <- c(2,1,3,1,2,4,1,2,3,1,5,1,2)
bcg$sub <- !(seq_len(13) %in% c(2,7)); bcg$slab <- paste(dat.bcg$author, dat.bcg$year)
bcg$alloc <- as.character(bcg$alloc)
nor <- escalc(measure="SMD", n1i=n1i, m1i=m1i, sd1i=sd1i, n2i=n2i, m2i=m2i, sd2i=sd2i, data=dat.normand1999)
nor$source <- as.character(nor$source); nor$x <- c(1,3,2,5,4,6,8,7,9); nor$grp <- rep(c("a","b","c"), 3); nor$sei <- sqrt(nor$vi)
zt <- data.frame(ai=c(0,3,5,0,2,1), bi=c(20,17,15,25,18,19), ci=c(2,0,4,0,3,1), di=c(18,20,16,25,17,19), g=c("a","b","a","b","a","b"))
DATASETS <- list(bcg=bcg, norm=nor, zt=zt)
# oracle copy of the data (plain lists) so the ports use the very same numbers
dump_data <- function() lapply(DATASETS, function(d) { d <- as.data.frame(d); l <- lapply(d, function(v) if (is.numeric(v)) num(v) else if (is.logical(v)) as.logical(v) else chr(v)); l })
# resolve a JSON-style argument list: "@col" -> data column, "~..." -> formula
resolve <- function(args, d) {
  out <- list()
  for (n in names(args)) { v <- args[[n]]
    if (is.character(v) && length(v) == 1 && startsWith(v, "@")) out[[n]] <- d[[substring(v, 2)]]
    else if (is.character(v) && length(v) == 1 && startsWith(v, "~")) out[[n]] <- as.formula(v)
    else if (is.list(v) && !is.null(names(v)) && n != "control") out[[n]] <- resolve(v, d)
    else out[[n]] <- v }
  out
}
prep_data <- function(sp) {
  d <- as.data.frame(DATASETS[[sp$data]])
  if (is.factor(d$alloc)) d$alloc <- as.character(d$alloc)
  if (!is.null(sp$na)) for (z in sp$na) d[[z$col]][z$idx] <- NA
  if (!is.null(sp$set)) for (z in sp$set) d[[z$col]][z$idx] <- z$val
  d
}
sumry <- function(f) {
  l <- list(class=class(f), k=f$k, k.f=f$k.f, k.eff=f$k.eff, k.all=f$k.all, p=f$p, p.eff=f$p.eff, parms=f$parms,
    beta=num(f$beta), se=num(f$se), zval=num(f$zval), pval=num(f$pval), ci.lb=num(f$ci.lb), ci.ub=num(f$ci.ub),
    vb=num(f$vb), tau2=num(f$tau2), se.tau2=num(f$se.tau2), tau2.fix=f$tau2.fix, QE=num(f$QE), QEp=num(f$QEp),
    QM=num(f$QM), QMdf=num(f$QMdf), QMp=num(f$QMp), I2=num(f$I2), H2=num(f$H2), R2=num(f$R2),
    dfs=num(f$dfs), ddf=num(f$ddf), test=f$test, method=f$method, weighted=f$weighted, level=f$level,
    int.only=f$int.only, int.incl=f$int.incl, btt=num(f$btt), coef.na=as.logical(f$coef.na), not.na=as.logical(f$not.na),
    weights=num(f$weights), slab=chr(f$slab), slab.null=f$slab.null, s2w=num(f$s2w),
    coefnames=chr(rownames(f$beta)), fit=lapply(as.data.frame(f$fit.stats), num), measure=f$measure)
  if (inherits(f, "rma.ls")) {
    l <- c(l, list(alpha=num(f$alpha), se.alpha=num(f$se.alpha), zval.alpha=num(f$zval.alpha), pval.alpha=num(f$pval.alpha),
      ci.lb.alpha=num(f$ci.lb.alpha), ci.ub.alpha=num(f$ci.ub.alpha), vb.alpha=num(f$va), va=num(f$va), QS=num(f$QS), QSdf=num(f$QSdf), QSp=num(f$QSp),
      att=num(f$att), link=f$link, alpha.fix=f$alpha.fix, beta.fix=f$beta.fix, q=f$q, ll=num(logLik(f)),
      alphanames=chr(rownames(f$alpha)), dfs.alpha=num(f$ddf.alpha), optbeta=f$optbeta))
  }
  l
}
runcase <- function(sp, fn=rma) {
  d <- prep_data(sp); args <- resolve(sp$args, d)
  warns <- character(0)
  res <- withCallingHandlers(
    tryCatch(do.call(fn, c(args, list(data=d))), error=function(e) e),
    warning=function(w) { warns <<- c(warns, conditionMessage(w)); invokeRestart("muffleWarning") })
  out <- list(id=sp$id, spec=sp, warnings=as.list(warns))
  if (inherits(res, "error")) { out$error <- conditionMessage(res); return(list(out=out, fit=NULL)) }
  list(out=c(out, sumry(res)), fit=res)
}
# person-time data for rma.mh IRR / IRD
DATASETS$pt <- data.frame(x1i=c(10,5,0,8,12,3,6), x2i=c(14,9,2,6,15,0,9), t1i=c(100,80,60,120,150,40,90), t2i=c(110,85,70,100,140,45,95), g=c("a","b","a","b","a","b","a"))
DATASETS$zt2 <- data.frame(ai=c(0,3,5,0,2,1,0,4), bi=c(20,17,15,25,18,19,10,16), ci=c(2,0,4,0,3,1,0,5), di=c(18,20,16,25,17,19,12,15))
sumry_mh <- function(f) {
  l <- list(class=class(f), k=f$k, k.f=f$k.f, k.yi=f$k.yi, k.pos=f$k.pos, k.eff=f$k.eff, k.all=f$k.all, p=f$p, parms=f$parms,
    beta=num(f$beta), se=num(f$se), zval=num(f$zval), pval=num(f$pval), ci.lb=num(f$ci.lb), ci.ub=num(f$ci.ub), vb=num(f$vb),
    tau2=num(f$tau2), I2=num(f$I2), H2=num(f$H2), QE=num(f$QE), QEp=num(f$QEp), CO=num(f$CO), COp=num(f$COp), MH=num(f$MH), MHp=num(f$MHp),
    BD=num(f$BD), BDp=num(f$BDp), TA=num(f$TA), TAp=num(f$TAp), measure=f$measure, method=f$method, test=f$test, dfs=num(f$dfs), ddf=num(f$ddf), level=f$level,
    add=num(f$add), to=chr(f$to), drop00=f$drop00, correct=f$correct,
    yi=num(f$yi), vi=num(f$vi), yi.f=num(f$yi.f), vi.f=num(f$vi.f), not.na=as.logical(f$not.na), slab=chr(f$slab), slab.null=f$slab.null,
    ni=num(f$ni), ni.f=num(f$ni.f), int.only=f$int.only, coef.na=as.logical(f$coef.na), btt=num(f$btt),
    fit=if (is.null(f$fit.stats)) NULL else lapply(as.data.frame(f$fit.stats), num), weighted=f$weighted)
  l
}
runcase_mh <- function(sp) {
  d <- prep_data(sp); args <- resolve(sp$args, d); fn <- if (sp$fn == "mh") rma.mh else rma.peto
  warns <- character(0)
  res <- withCallingHandlers(tryCatch(do.call(fn, c(args, list(data=d))), error=function(e) e), warning=function(w) { warns <<- c(warns, conditionMessage(w)); invokeRestart("muffleWarning") })
  out <- list(id=sp$id, spec=sp, warnings=as.list(warns))
  if (inherits(res, "error")) { out$error <- conditionMessage(res); return(list(out=out, fit=NULL)) }
  list(out=c(out, sumry_mh(res)), fit=res)
}
