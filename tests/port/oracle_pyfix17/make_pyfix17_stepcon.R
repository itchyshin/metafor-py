# Oracle for test_pyfix17_stepcon.py (metafor 5.3-4, Rsolnp 2.0.1):
# selmodel(type = "stepcon") fitted with Rsolnp::solnp (the default for this type), plus selmodel(optimizer = "solnp")
# for other types, and the warnings / errors around them.  Each fit stores yi, vi and the moderator matrix so the
# Python test can rebuild the rma.uni model.
# Run from this folder:  ORACLE_LIB=<R library> Rscript make_pyfix17_stepcon.R   (writes pyfix17_stepcon.json)
.libPaths(c(Sys.getenv("ORACLE_LIB"), .libPaths()))
suppressMessages(library(metafor)); stopifnot(as.character(packageVersion("metafor")) == "5.3.4")
suppressMessages(library(jsonlite))
stopifnot(as.character(packageVersion("Rsolnp")) == "2.0.1")
num <- function(x) { if (is.null(x)) return(NULL); x <- as.numeric(x); ifelse(is.na(x), NA, x) }
v <- function(expr) {
   w <- character(0)
   r <- tryCatch(withCallingHandlers(expr, warning=function(c) { w <<- c(w, conditionMessage(c)); invokeRestart("muffleWarning") }),
                 error=function(c) list(error=conditionMessage(c)))
   if (is.list(r) && !is.null(r$error)) return(list(error=r$error, warnings=w))
   list(value=r, warnings=w)
}
bcg  <- escalc(measure="RR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg)
hack <- dat.hackshaw1998
raud <- dat.raudenbush1985
bang <- dat.bangertdrowns2004
mol  <- escalc(measure="ZCOR", ri=ri, ni=ni, data=dat.molloy2014)
models <- list(
   bcg      = list(d=bcg,  mods=NULL,   method="REML"),
   bcg_ml   = list(d=bcg,  mods=NULL,   method="ML"),
   bcg_mod  = list(d=bcg,  mods="ablat", method="REML"),
   hack     = list(d=hack, mods=NULL,   method="REML"),
   hack_ee  = list(d=hack, mods=NULL,   method="EE"),
   raud     = list(d=raud, mods=NULL,   method="REML"),
   bang     = list(d=bang, mods=NULL,   method="REML"),
   mol      = list(d=mol,  mods=NULL,   method="REML"))
fitm <- function(m) {
   if (is.null(m$mods)) rma(yi, vi, data=m$d, method=m$method)
   else rma(yi, vi, mods=as.formula(paste0("~", m$mods)), data=m$d, method=m$method)
}
cases <- list(
   list(id="bcg/2",          model="bcg",     args=list(type="stepcon", steps=c(0.025, 1))),
   list(id="bcg/4",          model="bcg",     args=list(type="stepcon", steps=c(0.025, 0.10, 0.50, 1))),
   list(id="bcg_ml/3",       model="bcg_ml",  args=list(type="stepcon", steps=c(0.05, 0.5, 1))),
   list(id="bcg_mod/2",      model="bcg_mod", args=list(type="stepcon", steps=c(0.05, 1))),
   list(id="hack/3",         model="hack",    args=list(type="stepcon", steps=c(0.025, 0.5, 1))),
   list(id="hack/4",         model="hack",    args=list(type="stepcon", steps=c(0.01, 0.05, 0.5, 1))),
   list(id="hack/two",       model="hack",    args=list(type="stepcon", steps=c(0.05, 0.5, 1), alternative="two.sided")),
   list(id="hack/less",      model="hack",    args=list(type="stepcon", steps=c(0.05, 0.5, 1), alternative="less")),
   list(id="hack_ee/3",      model="hack_ee", args=list(type="stepcon", steps=c(0.025, 0.5, 1))),
   list(id="raud/3",         model="raud",    args=list(type="stepcon", steps=c(0.025, 0.25, 1))),
   list(id="bang/3",         model="bang",    args=list(type="stepcon", steps=c(0.025, 0.5, 1))),
   list(id="mol/3",          model="mol",     args=list(type="stepcon", steps=c(0.025, 0.5, 1))),
   list(id="hack/prec",      model="hack",    args=list(type="stepcon", steps=c(0.025, 0.5, 1), prec="sei")),
   list(id="hack/nlminbreset", model="hack",  args=list(type="stepcon", steps=c(0.025, 0.5, 1), control=list(optimizer="nlminb"))),
   list(id="hack/fixdelta",  model="hack",    args=list(type="stepcon", steps=c(0.025, 0.5, 1), delta=c(1, NA, 0.5))),
   list(id="hack/tol",       model="hack",    args=list(type="stepcon", steps=c(0.025, 0.5, 1), control=list(tol=1e-10))),
   list(id="hack/nosteps",   model="hack",    args=list(type="stepcon")),
   list(id="hack/stepfun_solnp", model="hack", args=list(type="stepfun", steps=c(0.025, 0.5, 1), control=list(optimizer="solnp"))),
   list(id="hack/beta_solnp",    model="hack", args=list(type="beta", control=list(optimizer="solnp"))),
   list(id="bcg/halfnorm_solnp", model="bcg",  args=list(type="halfnorm", control=list(optimizer="solnp"))),
   list(id="hack/beta_constr",   model="hack", args=list(type="beta", control=list(optimizer="constrOptim.nl"))))
nm <- c("beta","se","tau2","se.tau2","delta","se.delta","pval.delta","ci.lb.delta","ci.ub.delta","ll","LRT","LRTdf","LRTp","LRT.tau2","LRTp.tau2")
out <- list()
for (cs in cases) {
   m <- models[[cs$model]]
   x <- fitm(m)
   r <- v(do.call(selmodel, c(list(x), cs$args)))
   o <- list(id=cs$id, model=cs$model, args=cs$args, warnings=r$warnings, error=r$error)
   if (is.null(r$error)) for (q in nm) o[[q]] <- num(r$value[[q]])
   out[[length(out) + 1]] <- o
}
mdat <- lapply(models, function(m) list(yi=num(m$d$yi), vi=num(m$d$vi), mods=if (is.null(m$mods)) NULL else num(m$d[[m$mods]]),
                                         method=m$method))
writeLines(toJSON(list(models=mdat, cases=out), auto_unbox=TRUE, digits=I(17), null="null", na="null"), "pyfix17_stepcon.json")
