# Oracle for test_pyfix3.py in the folder above (metafor 5.3-4):
#   1. permutest(): permutations whose refit fails are dropped from the p-values (mean(..., na.rm=TRUE));
#   2. labbe() for rma() fits given as ai, n1i, ci, n2i (rma() derives bi and di);
#   3. plot(profile(<rma.mv>)): title and x-axis label name the profiled component;
#   4. forest(): ilab.lab given as one string;
#   5. qqnorm() for rma.mh / rma.peto fits stops when lty is given;
#   6. influence(): an unknown argument is disregarded with a warning.
# Run from this folder:  ORACLE_LIB=<R library holding metafor 5.3-4> Rscript make_pyfix3.R
# Writes pyfix3.json.  Takes about 5 minutes (five exact permutation tests of 20160 refits each).
# Vectors longer than 400 elements are stored as summaries (see thin()).
source("../fap_trace_lib.R"); E <- mk_env()
# the panels of a profile with several components are drawn through plot(x[[j]], ...): send them to the traced copy
tplot <- E$plot
E$plot <- function(x, ...) if (!missing(x) && inherits(x, "profile.rma")) E$plot.profile.rma(x, ...) else tplot(x, ...)
THIN <- 400L
thin <- function(v) {
  if (is.numeric(v) && length(v) > THIN) {
    idx <- seq(1, length(v), by=37)
    return(list(`__long__`=TRUE, n=length(v), head=as.list(head(v,5)), tail=as.list(tail(v,5)), sum=sum(v, na.rm=TRUE),
                sumsq=sum(v^2, na.rm=TRUE), nna=sum(is.na(v)), samp=as.list(v[idx])))
  }
  v
}
cases <- list()
add <- function(name, f) {
  E$.trace <- list(); pdf(NULL)
  r <- tryCatch(suppressWarnings({ f(); list(trace=lapply(E$.trace, function(r) { r$args <- lapply(r$args, thin); r$ret <- NULL; r })) }),
                error=function(e) list(error=conditionMessage(e)))
  dev.off()
  cat(sprintf("%-18s %s\n", name, if (is.null(r$error)) paste(length(r$trace), "calls") else paste("ERROR:", r$error)))
  cases[[name]] <<- r
}
warn_of <- function(expr) { w <- character(0)
  v <- withCallingHandlers(expr, warning=function(c) { w <<- c(w, conditionMessage(c)); invokeRestart("muffleWarning") })
  list(value=v, warnings=w) }

## 1. permutest
H  <- dat.hackshaw1998
h8 <- H[c(2,5,9,14,21,28,33,36),]
r8 <- rma(yi, vi, mods = ~ year, data=h8)
pt <- function(...) { p <- permutest(r8, exact=TRUE, progbar=FALSE, ...)
  list(pval=unname(p$pval), QMp=p$QMp, nfail=sum(is.na(p$QM.perm)), iter=p$exact.iter,
       nfail_z=unname(colSums(is.na(p$zval.perm)))) }
perm <- list(
  default = pt(),
  px2     = pt(control=list(p2defn="px2")),
  coef    = pt(control=list(stat="coef")),
  less    = pt(control=list(alternative="less")),
  greater = pt(control=list(alternative="greater", stat="coef")))
str(perm$default)

## 2. labbe
N <- dat.nielweise2007; L <- dat.lee2004
rNd  <- rma(measure="OR", ai=ai, n1i=n1i, ci=ci, n2i=n2i, data=N, method="DL")
rNrr <- rma(measure="RR", ai=ai, n1i=n1i, ci=ci, n2i=n2i, data=N, method="DL", subset=3:16)
rL   <- rma(measure="RD", ai=ai, n1i=n1i, ci=ci, n2i=n2i, data=L, method="DL")
rLas <- rma(measure="AS", ai=ai, n1i=n1i, ci=ci, n2i=n2i, data=L, method="HS")
rMix <- rma(measure="OR", ai=ai, bi=n1i-ai, ci=ci, n2i=n2i, data=N, method="DL")
N$cl <- rep(1:6, 3)
robN <- robust(rNd, cluster=N$cl)
outdat <- function(x) lapply(x$outdat.f[c("ai","bi","ci","di")], function(v) if (is.null(v)) NULL else unname(v))
labbe_outdat <- list(rNd=outdat(rNd), rNrr=outdat(rNrr), rL=outdat(rL), rLas=outdat(rLas), rMix=outdat(rMix))
add("labbe.or",     function() E$labbe.rma(rNd, main="L1", las=1))
add("labbe.rr.sub", function() E$labbe.rma(rNrr, transf=exp, grid=TRUE))
add("labbe.rd",     function() E$labbe.rma(rL, ci=TRUE, pi=TRUE, main="RD"))
add("labbe.as",     function() E$labbe.rma(rLas, psize=1.5, flip=TRUE))
add("labbe.mix",    function() E$labbe.rma(rMix, legend=TRUE))
add("labbe.robust", function() E$labbe.rma(robN, ci=TRUE))

## 3. plot(profile(<rma.mv>))
K <- dat.konstantopoulos2011[1:24,]
B <- dat.berkey1998
mv2 <- rma.mv(yi, vi, random = ~ 1 | district/school, data=K)
mv1 <- rma.mv(yi, vi, random = ~ 1 | district, data=K)
mvU <- rma.mv(yi, vi, mods = ~ outcome - 1, random = ~ outcome | trial, struct="UN", data=B)
mvC <- rma.mv(yi, vi, mods = ~ outcome - 1, random = ~ outcome | trial, struct="CS", data=B)
p2  <- profile(mv2, plot=FALSE, progbar=FALSE, steps=4)
p1  <- profile(mv1, plot=FALSE, progbar=FALSE, steps=4)
p2b <- profile(mv2, sigma2=2, plot=FALSE, progbar=FALSE, steps=3)
pU  <- profile(mvU, plot=FALSE, progbar=FALSE, steps=3)
pC  <- profile(mvC, plot=FALSE, progbar=FALSE, steps=3)
pu  <- profile(rma(yi, vi, data=dat.raudenbush1985, method="ML"), plot=FALSE, progbar=FALSE, steps=5)
dp  <- function(v) paste(deparse(v), collapse="")
labs <- function(p) if (p$comps == 1) list(list(name=names(p)[1], xlab=dp(p$xlab), title=dp(p$title))) else
  lapply(seq_len(p$comps), function(j) list(name=names(p[[j]])[1], xlab=dp(p[[j]]$xlab), title=dp(p[[j]]$title)))
profile_labs <- list(p2=labs(p2), p1=labs(p1), p2b=labs(p2b), pU=labs(pU), pC=labs(pC))
add("profile.mv2",      function() E$plot.profile.rma(p2, las=1))
add("profile.mv1",      function() E$plot.profile.rma(p1, cline=TRUE))
add("profile.mv2.one",  function() E$plot.profile.rma(p2b))
add("profile.mv2.labs", function() E$plot.profile.rma(p2, xlab=c("a","b"), main="M"))
add("profile.err.type", function() E$plot.profile.rma(pu, type="l"))
add("profile.dots.bty", function() E$plot.profile.rma(pu, bty="n"))   # no error in R: the later bty is used
add("profile.err.type.mv", function() E$plot.profile.rma(p2, type="l"))

## 4. forest(): ilab.lab as one string
rhD <- rma(yi, vi, data=H, method="DL", slab=paste(author, year))
add("forest.ilab1",    function() E$forest.rma(rhD, ilab=H$cases, ilab.xpos=-4, ilab.lab="Cases", header=TRUE))
add("forest.ilab1.d",  function() E$forest.default(H$yi, H$vi, ilab=H$cases, ilab.xpos=-4, ilab.lab="Cases", ilab.pos=2))
add("forest.ilab1.c",  function() E$forest.cumul.rma(cumul(rhD), ilab=H$cases, ilab.xpos=-3, ilab.lab="Cases"))
add("forest.ilab.err", function() E$forest.rma(rhD, ilab=H$cases, ilab.xpos=-4, ilab.lab=c("a","b")))

## 5. qqnorm(): lty for rma.mh / rma.peto
petoN <- rma.peto(ai=ai, n1i=n1i, ci=ci, n2i=n2i, data=N)
mhN   <- rma.mh(measure="RR", ai=ai, n1i=n1i, ci=ci, n2i=n2i, data=N)
add("qqnorm.peto.lty",  function() E$qqnorm.rma.peto(petoN, grid=TRUE, bg="orange", col="red", lty="dashed"))
add("qqnorm.peto.lty2", function() E$qqnorm.rma.peto(petoN, lty=c("solid", "dotted")))
add("qqnorm.mh.lty",    function() E$qqnorm.rma.mh(mhN, lty="dashed"))
add("qqnorm.peto.ok",   function() E$qqnorm.rma.peto(petoN, grid=TRUE, bg="orange", col="red"))
add("qqnorm.uni.lty",   function() E$qqnorm.rma.uni(rNd, lty="dashed", envelope=FALSE))

## 6. influence(): unknown argument
R19 <- dat.raudenbush1985
rr  <- rma(yi, vi, data=R19)
i0 <- influence(rr)
i1 <- warn_of(influence(rr, infonly=TRUE))
i2 <- warn_of(influence(rr, infonly=TRUE, foo=1, measure="all"))
stopifnot(identical(i0, i1$value), identical(i0, i2$value))
infl <- list(warn1=i1$warnings, warn2=i2$warnings, is_infl=unname(i0$is.infl), cook_d=unname(i0$inf$cook.d),
             rstudent=unname(i0$inf$rstudent))

out <- list(perm=perm, labbe_outdat=labbe_outdat, profile_labs=profile_labs, infl=infl, cases=cases)
writeLines(toJSON(out, auto_unbox=TRUE, digits=NA, null="null", na="string"), "pyfix3.json")
cat("cases:", length(cases), "\n")
