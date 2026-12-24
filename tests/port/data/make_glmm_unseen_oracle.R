# Oracle for tests/port/test_glmm_unseen.py: rma.glmm() of metafor 5.3-4 with lme4 2.0-1 on data sets that were not
# used while the glmer() sequence was written (dat.egger2001, dat.li2007), plus the optimizer stages of glmer()
# (start, end and number of evaluations of every lme4:::optwrap() call) on those and on dat.bcg / dat.pritz1997.
# Run: Rscript make_glmm_unseen_oracle.R <out.json>   (R library with metafor 5.3-4 and lme4 first on .libPaths())
lib <- Sys.getenv("METAFOR_RLIB", "~/metafor-work/Rlib-5.3-4")
.libPaths(c(lib, .libPaths()))
suppressMessages({library(metafor); library(lme4); library(jsonlite)})
args <- commandArgs(trailingOnly=TRUE)
LOG <- list()
suppressMessages(trace("optwrap", where=asNamespace("lme4"), print=FALSE, exit=quote({
   e <- environment(fn)
   assign("LOG", c(get("LOG", globalenv()), list(list(opt=optName, start=as.numeric(par), end=as.numeric(opt$par),
      feval=opt$feval, xst=as.numeric(control$xst)))), globalenv())
})))
num <- function(x) if (is.null(x)) NA else as.numeric(x)
run <- function(id, data, call) {
   LOG <<- list()
   w <- character(0)
   r <- withCallingHandlers(eval(parse(text=call)[[1]]), warning=function(c) { w <<- c(w, conditionMessage(c)); invokeRestart("muffleWarning") })
   f <- c("beta", "se", "zval", "pval", "ci.lb", "ci.ub", "tau2", "sigma2", "QE.Wld", "QEp.Wld", "QE.LRT", "QEp.LRT", "QM", "QMp")
   list(id=id, data=data, call=call, warnings=w, stages=LOG, fields=c(setNames(lapply(f, function(n) num(r[[n]])), f),
      list(ll=as.numeric(r$fit.stats["ll", "ML"]))))
}
egger <- dat.egger2001; li <- dat.li2007; bcg <- dat.bcg; pritz <- dat.pritz1997
OR <- 'rma.glmm(measure="OR", ai=ai, n1i=n1i, ci=ci, n2i=n2i, data=%s, %s)'
cases <- list(
   run("egger.OR.CM.AL",          "egger", sprintf(OR, "egger", 'model="CM.AL"')),
   run("egger.OR.CM.AL.year",     "egger", sprintf(OR, "egger", 'model="CM.AL", mods=~year')),
   run("egger.OR.UM.RS.ML",       "egger", sprintf(OR, "egger", 'model="UM.RS"')),
   run("li.OR.UM.RS.ML",          "li",    sprintf(OR, "li", 'model="UM.RS"')),
   run("li.OR.UM.RS.EE",          "li",    sprintf(OR, "li", 'model="UM.RS", method="EE"')),
   run("egger.OR.UM.RS.cor",      "egger", sprintf(OR, "egger", 'model="UM.RS", cor=TRUE')),
   run("egger.IRR.CM.EL",         "egger", 'rma.glmm(measure="IRR", x1i=ai, t1i=n1i, x2i=ci, t2i=n2i, data=egger, model="CM.EL")'),
   run("egger.IRR.UM.RS.ML",      "egger", 'rma.glmm(measure="IRR", x1i=ai, t1i=n1i, x2i=ci, t2i=n2i, data=egger, model="UM.RS")'),
   run("li.PLO",                  "li",    'rma.glmm(measure="PLO", xi=ci, ni=n2i, data=li)'),
   run("li.PLO.year.nAGQ1",       "li",    'rma.glmm(measure="PLO", xi=ci, ni=n2i, data=li, mods=~year, nAGQ=1)'),
   run("li.IRLN",                 "li",    'rma.glmm(measure="IRLN", xi=ci, ti=n2i, data=li)'),
   run("pritz.PLO",               "pritz", 'rma.glmm(measure="PLO", xi=xi, ni=ni, data=pritz)'),
   run("pritz.PLO.nAGQ15",        "pritz", 'rma.glmm(measure="PLO", xi=xi, ni=ni, data=pritz, nAGQ=15)'),
   run("pritz.PLO.ni",            "pritz", 'rma.glmm(measure="PLO", xi=xi, ni=ni, data=pritz, mods=~ni)'),
   run("bcg.OR.CM.AL",            "bcg",   'rma.glmm(measure="OR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=bcg, model="CM.AL")'),
   run("bcg.OR.CM.AL.alloc",      "bcg",   'rma.glmm(measure="OR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=bcg, model="CM.AL", mods=~factor(alloc))'),
   run("bcg.OR.CM.AL.ablat",      "bcg",   'rma.glmm(measure="OR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=bcg, model="CM.AL", mods=~ablat)'),
   run("bcg.OR.UM.RS.FE.ablat",   "bcg",   'rma.glmm(measure="OR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=bcg, model="UM.RS", method="FE", mods=~ablat)'),
   run("bcg.OR.UM.RS.ML",         "bcg",   'rma.glmm(measure="OR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=bcg, model="UM.RS")'))
df <- function(d) lapply(as.list(d), function(v) if (is.factor(v)) as.character(v) else v)
out <- list(versions=list(R=R.version.string, metafor=as.character(packageVersion("metafor")), lme4=as.character(packageVersion("lme4"))),
   data=list(egger=df(egger), li=df(li), bcg=df(bcg), pritz=df(pritz)), cases=cases)
write(toJSON(out, digits=NA, auto_unbox=TRUE, na="null"), args[1])
for (o in cases) cat(o$id, sapply(o$stages, function(l) paste(l$opt, l$feval)), "|", length(o$warnings), "warnings\n")
