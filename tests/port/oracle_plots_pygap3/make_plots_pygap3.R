# Oracle for tests/port/test_plots_pygap3.py (metafor 5.3-4): fonts in forest()/addpoly(), the automatic cex of
# forest plots with many rows, arguments passed through '...' in baujat(), labbe(), regplot(), qqnorm(),
# plot(gosh) and plot(profile), R's class checks, trimfill objects and gosh() results.
# Run:  cd tests/port/oracle_plots_pygap3; ORACLE_LIB=<R library holding metafor 5.3-4> Rscript make_plots_pygap3.R
# Writes plots_pygap3.json.gz.  Vectors longer than 400 elements are stored as summaries (see thin()).
source("../fap_trace_lib.R"); E <- mk_env()
# text-like calls also record par("family") and par("font") at the time of the call
for (fn in c("text", "mtext", "axis")) local({ fn <- fn; old <- E[[fn]]
  E[[fn]] <- function(...) { rv <- old(...); n <- length(E$.trace)
    E$.trace[[n]]$par <- list(family=par("family"), font=par("font")); invisible(rv) } })
THIN <- 400L
thin <- function(v) {
  if (is.list(v) && length(v) > THIN || (is.atomic(v) && length(v) > THIN)) {
    u <- unlist(v); n <- length(u); idx <- seq(1, n, by=37)
    if (is.numeric(u))
      return(list(`__long__`=TRUE, n=n, head=as.list(head(u,5)), tail=as.list(tail(u,5)), sum=sum(u, na.rm=TRUE),
                  sumsq=sum(u^2, na.rm=TRUE), nna=sum(is.na(u)), samp=as.list(u[idx])))
    if (is.character(u)) {
      nv <- suppressWarnings(as.numeric(u))
      if (all(!is.na(nv) | u %in% c("NA","NaN","Inf","-Inf"))) {
        nv[u == "Inf"] <- Inf; nv[u == "-Inf"] <- -Inf; fin <- is.finite(nv)
        back <- function(z) lapply(z, function(e) if (e %in% c("NA","NaN","Inf","-Inf")) e else as.numeric(e))
        return(list(`__long__`=TRUE, n=n, head=back(head(u,5)), tail=back(tail(u,5)), sum=sum(nv[fin]),
                    sumsq=sum(nv[fin]^2), nna=sum(!is.finite(nv)), samp=back(u[idx])))
      }
      return(list(`__long__`=TRUE, n=n, head=as.list(head(u,5)), tail=as.list(tail(u,5)), samp=as.list(u[idx]), str=TRUE))
    }
  }
  v
}
cases <- list()
add <- function(name, f) {
  E$.trace <- list(); pdf(NULL)
  r <- tryCatch({ f(); list(trace=lapply(E$.trace, function(r) { r$args <- lapply(r$args, thin); r$ret <- NULL; r })) },
                error=function(e) list(error=conditionMessage(e)))
  dev.off()
  cat(sprintf("%-26s %s\n", name, if (is.null(r$error)) paste(length(r$trace), "calls") else paste("ERROR:", r$error)))
  cases[[name]] <<- r
}
b <- dat.bcg
dat <- escalc(measure="RR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=b, slab=paste(author, year))
res   <- rma(yi, vi, data=dat, method="DL")
resM  <- rma(yi, vi, mods=~ablat, data=dat, method="DL")
resC  <- rma(measure="RR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=b, method="DL")   # carries the 2x2 counts
big   <- dat.bangertdrowns2004
resB  <- rma(yi, vi, data=big, method="DL")
mh    <- rma.mh(measure="OR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=b)
peto  <- rma.peto(ai=tpos, bi=tneg, ci=cpos, di=cneg, data=b)
glmm  <- rma.glmm(measure="OR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=b, model="UM.FS")
mv    <- rma.mv(yi, vi, random=~1|trial, data=dat, sigma2=0.3)
mvM   <- rma.mv(yi, vi, mods=~ablat, random=~1|trial, data=dat, sigma2=0.1)
rob   <- robust(res, cluster=dat$trial)
robM  <- robust(resM, cluster=dat$alloc)
robMv <- robust(mvM, cluster=dat$alloc)
sel   <- selmodel(rma(yi, vi, data=dat, method="ML"), type="beta")
tf    <- trimfill(res)
ilab  <- cbind(b$tpos, b$tneg)

## fonts: forest.rma, forest.default, forest.cumul.rma, addpoly
add("f.fonts.mono",   function() E$forest.rma(res, fonts="mono"))
add("f.fonts.two",    function() E$forest.rma(res, fonts=c("serif","mono"), ilab=ilab, ilab.xpos=c(-6,-5)))
add("f.fonts.three",  function() E$forest.rma(res, fonts=c("serif","mono","sans"), ilab=ilab, ilab.xpos=c(-6,-5), ilab.lab=c("a","b")))
add("f.fonts.named",  function() E$forest.rma(res, fonts=c(sans=2, mono=1, serif=3), ilab=ilab, ilab.xpos=c(-6,-5), ilab.lab=c("a","b")))
add("f.fonts.noanno", function() E$forest.rma(res, fonts=c(serif=4), annotate=FALSE, addfit=FALSE))
add("f.fonts.pred",   function() E$forest.rma(res, fonts=c("mono","serif"), addpred=TRUE, predstyle="bar", showweights=TRUE))
add("f.fonts.xlab3",  function() E$forest.rma(res, fonts=c(serif=2), xlab=c("left","mid","right")))
add("f.xlab3",        function() E$forest.rma(res, xlab=c("left","mid","right")))
add("f.xlab3.font",   function() E$forest.rma(res, xlab=c("left","mid","right"), xlabfont=c(3,2)))
add("fd.fonts",       function() E$forest.default(dat$yi, dat$vi, slab=paste(b$author, b$year), fonts=c(mono=2, serif=1), ilab=ilab, ilab.xpos=c(-6,-5), ilab.lab=c("a","b")))
add("fc.fonts",       function() E$forest.cumul.rma(cumul(res), fonts=c("serif","mono")))
add("f.fonts.addpoly",  function() { E$forest.rma(res, fonts=c("mono","serif"), ylim=c(-3,16)); E$addpoly.rma(rob, row=-2) })
add("f.fonts.addpoly2", function() { E$forest.rma(res, fonts=c("mono","serif"), ylim=c(-3,16)); E$addpoly.default(c(0.1,0.2), sei=c(0.1,0.2), rows=c(-1.5,-2.5), fonts="sans") })
add("f.fonts.addpred",  function() { E$forest.rma(res, fonts=c(serif=3, mono=1), ylim=c(-3,16)); E$addpoly.predict.rma(predict(res), rows=-2, addpred=TRUE, predstyle="bar") })
add("a.fonts.named",    function() { E$forest.rma(res, ylim=c(-3,16)); E$addpoly.default(c(0.1,0.2), sei=c(0.1,0.2), rows=c(-1.5,-2.5), fonts=c(serif=3, mono=2)) })
add("a.fonts.keep",     function() { E$forest.rma(res, ylim=c(-4,16)); E$addpoly.default(0.1, sei=0.1, rows=-1.5, fonts="mono"); E$addpoly.default(0.2, sei=0.1, rows=-2.5) })

## automatic cex with many rows (strheight() of the font in use)
add("f.big",           function() E$forest.rma(resB))
add("f.big.serif",     function() E$forest.rma(resB, fonts="serif"))
add("f.big.serifbold", function() E$forest.rma(resB, fonts=c(serif=2)))
add("f.big.serifital", function() E$forest.rma(resB, fonts=c(serif=3, mono=1)))
add("f.big.mono",      function() E$forest.rma(resB, fonts="mono", cex.lab=1))
add("f.big.palatino",  function() E$forest.rma(resB, fonts=c(Palatino=2)))
add("fd.big",          function() E$forest.default(big$yi, big$vi))
add("fd.big.mono",     function() E$forest.default(big$yi, big$vi, fonts="mono"))
add("fc.big",          function() E$forest.cumul.rma(cumul(resB)))
add("fc.big.serif",    function() E$forest.cumul.rma(cumul(resB), fonts=c(serif=4)))

## arguments passed through '...'
add("baujat.dots",    function() E$baujat.rma(res, main="Hello", symbol="slab", grid="gray", cex=0.7, col="red", xlim=c(0,80), ylim=c(0,3)))
add("baujat.sym",     function() E$baujat.rma(resM, symbol=19, bg="blue", las=1, cex.main=2))
add("labbe.dots",     function() E$labbe.rma(mh, main="T", flip=TRUE, grid=TRUE, legend=TRUE, transf=exp, las=1, psize=2, col="red", bg="blue", lty=c("dashed","dotted")))
add("labbe.dots.ci",  function() E$labbe.rma(resC, ci=TRUE, pi=TRUE, grid=TRUE, lwd=2, main="ci"))
add("regplot.dots",   function() E$regplot.rma(resM, main="T", las=1, pi=TRUE, label="piout", legend=TRUE, grid=TRUE, refline=0, shade=c("gray80","gray90"), lcol=c("red","blue","green","black"), lwd=c(2,1,1,2), lty=c("solid","dashed","dotted","solid"), offset=c(1,2), labsize=0.6, at=c(-2,-1,0), atransf=exp, plim=c(0.5,2,0.2), psize="seinv"))
add("regplot.boxlty", function() E$regplot.rma(resM, legend=TRUE, box.lty="dashed", cex.axis=0.8))
add("qqnorm.dots",    function() E$qqnorm.rma.uni(res, main="T", xlab="X", las=1, label="all", offset=0.5, pos=2, envelope=FALSE, grid=TRUE, col="red", bg="blue", pch=22))
add("qqnorm.mh.dots", function() E$qqnorm.rma.mh(mh, main="T", label=3, grid=TRUE))
add("qqnorm.peto.dots", function() E$qqnorm.rma.peto(peto, main="P", label="all", pos=24, cex=0.8))
add("plotgosh.main",  function() { g <- gosh(res, subsets=300, progbar=FALSE, seed=1); E$plot.gosh.rma(g, het="QE", yhist=FALSE, main="x", las=1) })
add("profile.dots",   function() { p <- profile(rma(yi, vi, data=dat), plot=FALSE, progbar=FALSE, steps=10); E$plot.profile.rma(p, main="T", cline=TRUE, xlim=c(0,1), ylim=c(-10,-5), pch=1, xlab="a", ylab="b", refline=FALSE, las=1, cex=0.5) })

## classes: what R accepts and what it refuses
add("regplot.robust",    function() E$regplot.rma(robM, pi=TRUE))
add("regplot.robust.mv", function() E$regplot.rma(robMv))
add("forest.robust",     function() E$forest.rma(rob, addpred=TRUE, showweights=TRUE))
add("labbe.robust",      function() E$labbe.rma(robust(resC, cluster=b$alloc), ci=TRUE))
add("baujat.tf",         function() E$baujat.rma(tf))
add("radial.tf",         function() E$radial.rma(tf))
add("qqnorm.tf",         function() E$qqnorm.rma.uni(tf, envelope=FALSE))
ERR <- list(
  "err.qqnorm.robust"=function() qqnorm(rob), "err.qqnorm.mv"=function() qqnorm(mv), "err.qqnorm.glmm"=function() qqnorm(glmm),
  "err.qqnorm.sel"=function() qqnorm(sel), "err.baujat.robust"=function() baujat(rob), "err.baujat.glmm"=function() baujat(glmm),
  "err.baujat.mv"=function() baujat(mv), "err.baujat.sel"=function() baujat(sel), "err.gosh.robust"=function() gosh(rob),
  "err.gosh.glmm"=function() gosh(glmm), "err.gosh.mv"=function() gosh(mv), "err.gosh.sel"=function() gosh(sel),
  "err.gosh.ncpus"=function() gosh(res, parallel="multicore", ncpus=0, progbar=FALSE),
  "err.labbe.mv"=function() labbe(mv), "err.labbe.sel"=function() labbe(sel), "err.labbe.tf"=function() labbe(tf),
  "err.labbe.noarm"=function() labbe(res), "err.regplot.mh"=function() regplot(mh), "err.regplot.peto"=function() regplot(peto),
  "err.radial.robust"=function() radial(rob), "err.radial.mv"=function() radial(mv), "err.radial.sel"=function() radial(sel),
  "err.plot.robust"=function() plot(rob), "err.plot.mv"=function() plot(mv), "err.plot.glmm"=function() plot(glmm))
for (nm in names(ERR)) add(nm, ERR[[nm]])

## gosh(): results (all subsets), also the reference for the parallel runs
gcols <- function(g) lapply(as.list(g$res), function(v) unname(v))
gosh_out <- list(
  uni  = gcols(gosh(rma(yi, vi, data=dat[1:9,], method="REML"), progbar=FALSE)),
  mods = gcols(gosh(rma(yi, vi, mods=~ablat, data=dat[1:8,], method="DL"), progbar=FALSE)),
  mh   = gcols(gosh(rma.mh(measure="OR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=b[1:8,]), progbar=FALSE)),
  tf   = gcols(gosh(trimfill(rma(yi, vi, data=dat[1:8,], method="DL")), progbar=FALSE)))
out <- list(cases=cases, gosh=gosh_out, strheight=list())
pdf(NULL); plot(1)
for (fam in c("", "sans", "serif", "mono", "Helvetica", "Times", "Courier", "Palatino", "AvantGarde", "Bookman", "NewCenturySchoolbook", "Helvetica-Narrow"))
  for (f in 1:4) { par(family=fam, font=f); out$strheight[[paste0(fam, "|", f)]] <- strheight("O", units="inches") * 72 / 12 }
dev.off()
con <- gzfile("plots_pygap3.json.gz", "w"); writeLines(toJSON(out, auto_unbox=TRUE, digits=NA, null="null", na="string"), con); close(con)
cat("cases:", length(cases), "\n")
