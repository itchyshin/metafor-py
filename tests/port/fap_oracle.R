# Oracle for forest.rma / addpoly / regplot predictive-distribution and pred= features (metafor 5.3-4).
# Run:  cd tests/port; ORACLE_LIB=<path to the R library holding metafor 5.3-4> Rscript fap_oracle.R
# Writes fap_oracle.json.gz.  Long numeric vectors (> 400 elements) are stored as summaries (length, head, tail, sum,
# sum of squares, every 37th element) to keep the file small; the test summarises the Python values the same way.
source("fap_trace_lib.R"); E <- mk_env()
b <- dat.bcg; b$slab <- paste0("T", b$trial)
dat <- escalc(measure="RR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=b)
CT <- list(threshold=1e-12, maxiter=1000)
resR <- rma(yi, vi, data=dat, method="REML", slab=slab, control=CT)
resK <- rma(yi, vi, data=dat, method="REML", test="knha", slab=slab, control=CT)
resM <- rma(yi, vi, mods=~ablat, data=dat, method="REML", slab=slab, control=CT)
vs  <- c(.05,.08,.04,.06,.05,.09,.07,.04,.06,.05)
ys1 <- c(-1.3,-0.9,-0.4,-0.1,0.2,0.5,0.8,-0.6,0.1,0.35)     # logit-type scale, both signs
ys2 <- c(0.2,0.35,0.5,0.28,0.6,0.42,0.3,0.55,0.45,0.25)     # positive scale (arcsine, Freeman-Tukey type)
res1 <- rma(ys1, vs, method="REML", control=CT)
res2 <- rma(ys2, vs, method="REML", control=CT)
res2k <- rma(ys2, vs, method="REML", test="knha", control=CT)
samples <- qnorm(ppoints(400), mean=0.1, sd=0.5)
# step 1/64: exactly representable, so ties with thresholds are the same in every language
gx <- seq(-2, 2, length.out=257); gy <- dnorm(gx, 0, 0.6)
pdlist <- list(gx, gy)
pdlev <- list(gx, gy, level=0.10)
pdbnd <- list(gx, gy, pi.lb=-1, pi.ub=1.125)
samp2 <- exp(qnorm(ppoints(300), mean=-0.3, sd=0.4))
predR <- predict(resR); pred1 <- predict(res1); pred2k <- predict(res2k)
predM <- predict(resM, newmods=c(15, 30, 45))
cases <- list()
THIN <- 400L
thin <- function(v) {
  if (is.list(v) && length(v) > THIN || (is.atomic(v) && length(v) > THIN)) {
    u <- unlist(v); n <- length(u)
    nv <- suppressWarnings(as.numeric(u)); isnum <- !all(is.na(nv) & !(u %in% c("NA","NaN")))
    idx <- seq(1, n, by=37)
    if (is.numeric(u) || (isnum && !is.character(u))) {
      return(list(`__long__`=TRUE, n=n, head=as.list(head(u,5)), tail=as.list(tail(u,5)), sum=sum(as.numeric(u), na.rm=TRUE),
                  sumsq=sum(as.numeric(u)^2, na.rm=TRUE), nna=sum(is.na(u)), samp=as.list(u[idx])))
    }
    if (is.character(u)) {
      nvv <- suppressWarnings(as.numeric(u))
      if (all(!is.na(nvv) | u %in% c("NA","NaN","Inf","-Inf"))) {
        nvv[u == "Inf"] <- Inf; nvv[u == "-Inf"] <- -Inf
        fin <- is.finite(nvv)
        back <- function(z) lapply(z, function(e) if (e %in% c("NA","NaN","Inf","-Inf")) e else as.numeric(e))
        return(list(`__long__`=TRUE, n=n, head=back(head(u,5)), tail=back(tail(u,5)), sum=sum(nvv[fin]), sumsq=sum(nvv[fin]^2),
                    nna=sum(!is.finite(nvv)), samp=back(u[idx])))
      }
      return(list(`__long__`=TRUE, n=n, head=as.list(head(u,5)), tail=as.list(tail(u,5)), samp=as.list(u[idx]), str=TRUE))
    }
  }
  v
}
thin_trace <- function(tr) lapply(tr, function(r) {
  r$args <- lapply(r$args, thin)
  if (!is.null(r$ret)) r$ret <- lapply(r$ret, thin)
  r })
run2 <- function(f) {
  E$.trace <- list(); E$.mark <- 0L; pdf(NULL); on.exit(dev.off())
  ret <- f()
  list(ret=ret, trace=E$.trace[(E$.mark + 1L):length(E$.trace)], usr=num(par("usr")))
}
mark <- function() E$.mark <- length(E$.trace)
add <- function(name, f) {
  cat("case", name, "\n")
  r <- tryCatch(run2(f), error=function(e) list(error=conditionMessage(e)))
  if (!is.null(r$error)) { cat("  ERROR:", r$error, "\n"); cases[[name]] <<- r; return(invisible()) }
  r$ret <- NULL
  r$trace <- thin_trace(r$trace)
  cases[[name]] <<- r
}
FR <- function(...) { E$forest.rma(...); mark() }
## forest.rma: predictive distribution
add("f.dist.id",        function() E$forest.rma(resR, addpred=TRUE, predstyle="dist"))
add("f.dist.exp",       function() E$forest.rma(resR, predstyle="dist", transf=exp))
add("f.shade.exp",      function() E$forest.rma(resR, predstyle="shade", transf=exp))
add("f.dist.exp.k",     function() E$forest.rma(resK, predstyle="dist", transf=exp))
add("f.shade.exp.k",    function() E$forest.rma(resK, predstyle="shade", transf=exp))
add("f.dist.tanh",      function() E$forest.rma(res1, predstyle="dist", transf=tanh))
add("f.dist.ztor",      function() E$forest.rma(res1, predstyle="dist", transf=transf.ztor))
add("f.dist.ilogit",    function() E$forest.rma(res1, predstyle="dist", transf=transf.ilogit))
add("f.shade.ilogit",   function() E$forest.rma(res1, predstyle="shade", transf=transf.ilogit))
add("f.dist.plogis",    function() E$forest.rma(res1, predstyle="dist", transf=plogis))
add("f.dist.iarcsin",   function() E$forest.rma(res2, predstyle="dist", transf=transf.iarcsin))
add("f.shade.iarcsin",  function() E$forest.rma(res2, predstyle="shade", transf=transf.iarcsin))
add("f.dist.iprobit",   function() E$forest.rma(res1, predstyle="dist", transf=transf.iprobit))
add("f.dist.pnorm",     function() E$forest.rma(res1, predstyle="dist", transf=pnorm))
add("f.shade.pnorm",    function() E$forest.rma(res1, predstyle="shade", transf=pnorm))
add("f.dist.iahw",      function() E$forest.rma(res2, predstyle="dist", transf=transf.iahw))
add("f.shade.iahw",     function() E$forest.rma(res2, predstyle="shade", transf=transf.iahw))
add("f.dist.iabt",      function() E$forest.rma(res2, predstyle="dist", transf=transf.iabt))
add("f.dist.iabt.k",    function() E$forest.rma(res2k, predstyle="dist", transf=transf.iabt))
add("f.dist.predlim",   function() E$forest.rma(resR, predstyle="dist", predlim=c(-2,1.5)))
add("f.dist.predlim.exp", function() E$forest.rma(resR, predstyle="dist", transf=exp, predlim=c(0.1,4)))
add("f.dist.predlim.ilogit", function() E$forest.rma(res1, predstyle="dist", transf=transf.ilogit, predlim=c(0.05,0.9)))
add("f.dist.predlim.tanh", function() E$forest.rma(res1, predstyle="dist", transf=tanh, predlim=c(-0.8,0.8)))
add("f.dist.predlim.k", function() E$forest.rma(resK, predstyle="dist", predlim=c(-3,2)))
add("f.shade.predlim",  function() E$forest.rma(resR, predstyle="shade", predlim=c(-2,1.5)))
add("f.dist.tail.lt",   function() E$forest.rma(resR, predstyle="dist", predtail="<log(0.5)"))
add("f.dist.tail.gt",   function() E$forest.rma(resR, predstyle="dist", predtail=">-0.5"))
add("f.dist.tail.exp",  function() E$forest.rma(resR, predstyle="dist", transf=exp, predtail="<-1"))
add("f.dist.tail.bad",  function() E$forest.rma(resR, predstyle="dist", predtail="<zzz"))
add("f.dist.col",       function() E$forest.rma(resR, predstyle="dist", col=c("black","gray50","lightblue","pink"), border=c("black","red"), efac=c(1,1,1,3)))
add("f.dist.alim",      function() E$forest.rma(resR, predstyle="dist", alim=c(-2,1), xlim=c(-3,2)))
add("f.dist.olim",      function() E$forest.rma(resR, predstyle="dist", olim=c(-1.5,1)))
add("f.dist.level",     function() E$forest.rma(resR, predstyle="dist", level=90))
add("f.dist.mlab",      function() E$forest.rma(resR, predstyle="dist", mlab="RE"))
## preddist
add("f.pd.vec.dist",    function() E$forest.rma(resR, predstyle="dist", preddist=samples))
add("f.pd.vec.shade",   function() E$forest.rma(resR, predstyle="shade", preddist=samples))
add("f.pd.vec.line",    function() E$forest.rma(resR, addpred=TRUE, preddist=samples))
add("f.pd.vec.exp",     function() E$forest.rma(resR, predstyle="dist", preddist=samples, transf=exp))
add("f.pd.vec.shade.exp", function() E$forest.rma(resR, predstyle="shade", preddist=samples, transf=exp))
add("f.pd.vec.predlim", function() E$forest.rma(resR, predstyle="dist", preddist=samples, predlim=c(-0.5,0.6)))
add("f.pd.list.dist",   function() E$forest.rma(resR, predstyle="dist", preddist=pdlist))
add("f.pd.list.shade",  function() E$forest.rma(resR, predstyle="shade", preddist=pdlist))
add("f.pd.list.level",  function() E$forest.rma(resR, predstyle="dist", preddist=pdlev))
add("f.pd.list.bounds", function() E$forest.rma(resR, predstyle="dist", preddist=pdbnd))
add("f.pd.list.bounds.shade", function() E$forest.rma(resR, predstyle="shade", preddist=pdbnd))
add("f.pd.list.tail",   function() E$forest.rma(resR, predstyle="dist", preddist=pdlist, predtail=">0.25"))
add("f.pd.list.ilogit.predlim", function() E$forest.rma(res1, predstyle="dist", preddist=pdlist, transf=transf.ilogit, predlim=c(0.1,0.9)))
add("f.err.transf",     function() E$forest.rma(resR, predstyle="dist", transf=function(x) x*2))
add("f.err.pd.chr",     function() E$forest.rma(resR, predstyle="dist", preddist="a"))
add("f.err.pd.len",     function() E$forest.rma(resR, predstyle="dist", preddist=list(1:3, 1:2)))
add("f.err.pd.short",   function() E$forest.rma(resR, predstyle="dist", preddist=list(1:3)))
add("f.err.predlim",    function() E$forest.rma(resR, predstyle="dist", predlim=1))
## addpoly
FA <- function(...) { E$forest.rma(res1, addfit=FALSE, ylim=c(-2.5,13), rows=3:12, ...); mark() }
add("a.dist.default", function() { FA(); E$addpoly.default(0.1, ci.lb=-0.3, ci.ub=0.5, pi.lb=-1.2, pi.ub=1.4, rows=1, predstyle="dist", mlab="X") })
add("a.dist.rma",     function() { FA(); E$addpoly.rma(res1, row=1, predstyle="dist") })
add("a.dist.rma.k",   function() { FA(); E$addpoly.rma(res2k, row=1, predstyle="dist") })
add("a.dist.rma.exp", function() { FA(); E$addpoly.rma(resR, row=1, predstyle="dist", transf=exp) })
add("a.shade.rma.exp",function() { FA(); E$addpoly.rma(resR, row=1, predstyle="shade", transf=exp) })
add("a.shade.rma.ilogit", function() { FA(); E$addpoly.rma(res1, row=1, predstyle="shade", transf=transf.ilogit) })
add("a.dist.rma.ilogit", function() { FA(); E$addpoly.rma(res1, row=1, predstyle="dist", transf=transf.ilogit) })
add("a.dist.rma.tanh", function() { FA(); E$addpoly.rma(res1, row=1, predstyle="dist", transf=tanh) })
add("a.dist.rma.iarcsin", function() { FA(); E$addpoly.rma(res2, row=1, predstyle="dist", transf=transf.iarcsin) })
add("a.dist.rma.iabt", function() { FA(); E$addpoly.rma(res2, row=1, predstyle="dist", transf=transf.iabt) })
add("a.dist.rma.pnorm", function() { FA(); E$addpoly.rma(res1, row=1, predstyle="dist", transf=pnorm) })
add("a.dist.predlim", function() { FA(); E$addpoly.rma(res1, row=1, predstyle="dist", predlim=c(-2,2)) })
add("a.dist.predlim.exp", function() { FA(); E$addpoly.rma(resR, row=1, predstyle="dist", predlim=c(0.1,4), transf=exp) })
add("a.dist.predtail", function() { FA(); E$addpoly.rma(res1, row=1, predstyle="dist", predtail="<-0.5") })
add("a.dist.predtail.gt", function() { FA(); E$addpoly.rma(res1, row=1, predstyle="dist", predtail=">0.5", col=c("black","gray50","lightblue","pink")) })
add("a.dist.pred",    function() { FA(); E$addpoly.predict.rma(pred1, rows=1, predstyle="dist") })
add("a.dist.pred2k",  function() { FA(); E$addpoly.predict.rma(pred2k, rows=1, predstyle="dist", mlab="Q") })
add("a.dist.level",   function() { FA(); E$addpoly.rma(res1, row=1, predstyle="dist", level=90) })
add("a.pd.vec",       function() { FA(); E$addpoly.rma(res1, row=1, predstyle="dist", preddist=samples) })
add("a.pd.vec.shade", function() { FA(); E$addpoly.rma(res1, row=1, predstyle="shade", preddist=samples) })
add("a.pd.vec.exp",   function() { FA(); E$addpoly.rma(res1, row=1, predstyle="dist", preddist=samples, transf=exp) })
add("a.err.transf.log", function() { FA(); E$addpoly.rma(res1, row=1, predstyle="dist", preddist=samp2, transf=log) })
add("a.pd.list",      function() { FA(); E$addpoly.rma(res1, row=1, predstyle="dist", preddist=pdlist) })
add("a.pd.list.lev",  function() { FA(); E$addpoly.rma(res1, row=1, predstyle="dist", preddist=pdlev) })
add("a.pd.list.bnd",  function() { FA(); E$addpoly.rma(res1, row=1, predstyle="shade", preddist=pdbnd) })
add("a.pd.default",   function() { FA(); E$addpoly.default(0.1, ci.lb=-0.3, ci.ub=0.5, rows=1, predstyle="dist", preddist=pdlist) })
add("a.pd.default.line", function() { FA(); E$addpoly.default(0.1, ci.lb=-0.3, ci.ub=0.5, rows=1, preddist=pdlist) })
add("a.pd.default.piuser", function() { FA(); E$addpoly.default(0.1, ci.lb=-0.3, ci.ub=0.5, pi.lb=-0.75, pi.ub=0.875, rows=1, predstyle="dist", preddist=pdlist) })
add("a.pd.predlim",   function() { FA(); E$addpoly.rma(res1, row=1, predstyle="dist", preddist=samples, predlim=c(-0.5,0.7)) })
add("a.pd.k2",        function() { FA(); E$addpoly.default(c(0.1,0.2), ci.lb=c(-0.3,-0.2), ci.ub=c(0.5,0.6), rows=c(2,1), preddist=pdlist) })
add("a.err.noSE",     function() { FA(); E$addpoly.default(0.1, ci.lb=-0.3, ci.ub=0.5, pi.lb=-1.2, pi.ub=1.4, rows=1, predstyle="shade") })
add("a.err.transf",   function() { FA(); E$addpoly.default(0.1, ci.lb=-0.3, ci.ub=0.5, pi.lb=-1.2, pi.ub=1.4, rows=1, predstyle="dist", transf=function(x) x*2, preddist=pdlist) })
add("a.err.k2",       function() { FA(); E$addpoly.default(c(0.1,0.2), ci.lb=c(-0.3,-0.2), ci.ub=c(0.5,0.6), rows=c(2,1), predstyle="dist", pi.lb=c(-1,-1), pi.ub=c(1,1)) })
add("a.constarea",    function() { FA(); E$addpoly.default(c(0.1,0.2,-0.4), sei=c(0.2,0.05,0.4), rows=c(2,1,0), constarea=TRUE, mlab=c("a","b","c")) })
add("a.constarea.rma", function() { FA(); E$addpoly.rma(res1, row=1, constarea=TRUE) })
add("a.constarea.pred", function() { FA(); E$addpoly.predict.rma(predM, rows=c(2,1,0), constarea=TRUE, mlab=c("a","b","c")) })
## regplot with a predict() object
add("r.pred.basic", function() E$regplot.rma(resM, mod="ablat", pred=predM, xvals=c(15,30,45)))
add("r.pred.pi",    function() E$regplot.rma(resM, mod="ablat", pred=predM, xvals=c(15,30,45), pi=TRUE))
add("r.pred.noci",  function() E$regplot.rma(resM, mod="ablat", pred=predM, xvals=c(15,30,45), ci=FALSE, shade=FALSE, grid=TRUE))
add("r.pred.label", function() E$regplot.rma(resM, mod="ablat", pred=predM, xvals=c(15,30,45), label="all", offset=c(1,1)))
add("r.pred.ciout", function() E$regplot.rma(resM, mod="ablat", pred=predM, xvals=c(15,30,45), label="ciout"))
add("r.pred.legend",function() E$regplot.rma(resM, mod="ablat", pred=predM, xvals=c(15,30,45), pi=TRUE, legend=TRUE, psize=1.2))
add("r.pred.transf",function() E$regplot.rma(resM, mod="ablat", pred=predM, xvals=c(15,30,45), transf=exp))
add("r.pred.olim",  function() E$regplot.rma(resM, mod="ablat", pred=predM, xvals=c(15,30,45), olim=c(-1.2,0.2), ylim=c(-1.5,0.5)))
add("r.err.noxvals",function() E$regplot.rma(resM, mod="ablat", pred=predM))
add("r.err.xvalslen",function() E$regplot.rma(resM, mod="ablat", pred=predM, xvals=c(15,30)))
inp <- list(samples=num(samples), gx=num(gx), gy=num(gy), samp2=num(samp2), yi=num(dat$yi), vi=num(dat$vi), ablat=num(b$ablat), slab=b$slab)
write_json(list(meta=list(R=R.version.string, metafor=as.character(packageVersion("metafor"))), inputs=inp, cases=cases),
           gzfile("fap_oracle.json.gz"), auto_unbox=TRUE, digits=NA, na="string", pretty=FALSE, null="null")
cat("done", length(cases), "cases;", sum(sapply(cases, function(z) !is.null(z$error))), "errors\n")
