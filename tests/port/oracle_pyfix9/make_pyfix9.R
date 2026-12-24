# Oracle for test_pyfix9.py in the folder above (metafor 5.3-4).
#   (1) predict() under the four settings of options(na.action=) for location-scale fits (rma() with scale=) and
#       for rma.mv() fits, with the fit under one setting and predict() under another.
#   (2) poly() in a formula: one column (no suffix in the coefficient name), x= by name, simple=, several
#       variables (polym), and the two forms where R stops; I() with a division (R writes "a/b" without spaces).
#   (3) residuals(type=) of a rma.glmm() fit: R's match.arg() texts.
# Run from this folder:  ORACLE_LIB=<R library holding metafor 5.3-4> Rscript make_pyfix9.R
# Writes pyfix9.json.  Takes a few seconds.  Infinite values are written as +-1e300.
.libPaths(c(Sys.getenv("ORACLE_LIB"), .libPaths()))
suppressMessages(library(metafor)); stopifnot(as.character(packageVersion("metafor")) == "5.3.4")
suppressMessages(library(jsonlite))
num <- function(x) { x <- as.numeric(x); x[is.infinite(x)] <- sign(x[is.infinite(x)]) * 1e300; ifelse(is.na(x), NA, x) }
v <- function(expr) tryCatch(expr, error=function(c) list(error=conditionMessage(c)))
NAS <- c("na.omit", "na.exclude", "na.pass")
PAIRS <- list(c("na.omit", "na.exclude"), c("na.omit", "na.pass"), c("na.exclude", "na.omit"),
              c("na.exclude", "na.pass"), c("na.pass", "na.omit"), c("na.pass", "na.exclude"))

# ---- data: 12 effect sizes in 4 groups; yi of study 3, x of study 6 and z of study 10 are missing
dd <- data.frame(yi=c(.12, -.31, NA, .08, -.2, .51, .03, .27, -.11, .4, .22, -.05),
                 vi=c(.02, .05, .03, .04, .06, .02, .05, .03, .04, .025, .035, .045),
                 x=c(1, 3, 2, 5, 4, NA, 7, 6, 2.5, 4.5, 1.5, 6.5),
                 z=c(.3, -.2, .5, .1, -.4, .2, .6, -.1, .4, NA, -.3, 0),
                 g=rep(1:4, each=3), id=1:12, arm=rep(c("a", "b", "c"), 4))

# ---- (1) predict ----
pfits <- list(
   ls_x   = function() rma(yi, vi, mods = ~ x, scale = ~ x, data=dd),
   ls_xz  = function() rma(yi, vi, mods = ~ x, scale = ~ z, data=dd, method="ML"),
   ls_i   = function() rma(yi, vi, scale = ~ x, data=dd),
   ls_xt  = function() rma(yi, vi, mods = ~ x + z, scale = ~ x, data=dd, test="t"),
   mv     = function() rma.mv(yi, vi, random = ~ 1 | id, data=dd),
   mv_x   = function() rma.mv(yi, vi, mods = ~ x, random = ~ 1 | id, data=dd),
   mv_xg  = function() rma.mv(yi, vi, mods = ~ x + z, random = ~ 1 | g/id, data=dd, test="t"),
   mv_hcs = function() rma.mv(yi, vi, mods = ~ x, random = ~ arm | g, struct="HCS", data=dd, method="ML"))
isls <- function(nm) substr(nm, 1, 2) == "ls"
pcalls <- list(
   plain  = function(r) predict(r),
   transf = function(r) predict(r, transf=exp),
   level  = function(r) predict(r, level=90, addx=TRUE),
   newm   = function(r) if (r$p == 2) predict(r, newmods=c(0.5, 2)) else predict(r, newmods=cbind(c(0.5, 2), c(0, .3))),
   vcov   = function(r) predict(r, vcov=TRUE),
   addz   = function(r) predict(r, addx=TRUE, addz=TRUE),
   news   = function(r) predict(r, newscale=c(0.5, 2)),
   newsv  = function(r) predict(r, newscale=c(0.5, 2), vcov=TRUE),
   newms  = function(r) if (r$p == 2) predict(r, newmods=c(0.5, 2), newscale=c(1, 3), addx=TRUE, addz=TRUE) else
                           predict(r, newmods=cbind(c(0.5, 2), c(0, .3)), newscale=c(1, 3), addx=TRUE, addz=TRUE))
pq <- function(p) {
   vc <- NULL
   if (!is.null(p$vcov) && is.matrix(p$vcov)) { vc <- p$vcov; p <- p$pred }
   o <- list(pred=num(p$pred), se=num(p$se), ci_lb=num(p$ci.lb), ci_ub=num(p$ci.ub), slab=as.character(p$slab))
   if (!is.null(p$pi.lb)) { o$pi_lb <- num(p$pi.lb); o$pi_ub <- num(p$pi.ub) }
   if (!is.null(p$X)) o$X <- num(t(p$X))
   if (!is.null(p$Z)) o$Z <- num(t(p$Z))
   if (!is.null(vc)) o$vcov <- num(t(vc))
   o
}
pone <- function(nm, cl, nafit, nacall) {
   op <- options(na.action=nafit); on.exit(options(op))
   r <- suppressWarnings(pfits[[nm]]())
   options(na.action=nacall)
   if (cl %in% c("newm", "newms") && r$int.only) return(NULL)
   if (cl %in% c("addz", "news", "newsv", "newms") && !isls(nm)) return(NULL)
   suppressWarnings(v(pq(pcalls[[cl]](r))))
}
pgrid <- function(f) { o <- list()
   for (nm in names(pfits)) for (cl in names(pcalls)) { r <- f(nm, cl); if (!is.null(r)) o[[paste(nm, cl, sep=":")]] <- r }
   o }
psame <- lapply(setNames(NAS, NAS), function(na) pgrid(function(nm, cl) pone(nm, cl, na, na)))
pcross <- setNames(lapply(PAIRS, function(p) pgrid(function(nm, cl) pone(nm, cl, p[1], p[2]))), sapply(PAIRS, paste, collapse=">"))
# na.fail at call time on fits with missing studies (fit under na.omit and under na.exclude)
pfail <- lapply(setNames(c("na.omit", "na.exclude"), c("na.omit", "na.exclude")), function(na)
   pgrid(function(nm, cl) pone(nm, cl, na, "na.fail")))
# na.fail when nothing is missing: the fit and predict() both run
ddc <- dd[-c(3, 6, 10), ]
# (a location-scale fit itself stops in R under na.fail with "object 'out' not found", see
# planning/overnight/POSSIBLE-R-ISSUES.md, so that fit is made under na.omit and only predict() runs under na.fail)
pok <- { rls <- suppressWarnings(rma(yi, vi, mods = ~ x, scale = ~ x, data=ddc))
   op <- options(na.action="na.fail")
   o <- list(ls_x=pq(predict(rls)), ls_x_news=pq(predict(rls, newscale=c(0.5, 2))),
             mv_x=pq(predict(rma.mv(yi, vi, mods = ~ x, random = ~ 1 | id, data=ddc))),
             ls_fit=v({ rma(yi, vi, mods = ~ x, scale = ~ x, data=ddc); list(ok=TRUE) }))
   options(op); o }

# ---- (2) poly() ----
bcg <- escalc(measure="RR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg)
polyf <- c(deg1raw="~ poly(ablat, degree=1, raw=TRUE)", pos1="~ poly(ablat, 1)", bare="~ poly(ablat)", deg1="~ poly(ablat, degree=1)",
   xnamed="~ poly(x=ablat, degree=2, raw=TRUE)", simple="~ poly(ablat, degree=2, raw=TRUE, simple=TRUE)",
   simpleorth="~ poly(ablat, 2, simple=TRUE)", simple1="~ poly(ablat, 1, simple=TRUE)", two="~ poly(ablat, year, degree=2)",
   tworaw="~ poly(ablat, year, degree=2, raw=TRUE)", twosame="~ poly(ablat, ablat, degree=2)", two1="~ poly(ablat, year, degree=1)",
   twopos="~ poly(ablat, year, 2)", degfirst="~ poly(degree=2, x=ablat)", three="~ poly(ablat, year, ablat, degree=2)",
   deg="~ poly(ablat, deg=2)", simpleT="~ poly(ablat, 2, raw=TRUE, simple=T)", twosimple="~ poly(ablat, year, degree=2, simple=TRUE)",
   twobare="~ poly(ablat, year)", inter1="~ poly(ablat, 1):year", twofac="~ poly(ablat, year, degree=2) + alloc",
   coefs="~ poly(ablat, degree=2, coefs=NULL)", twolog="~ poly(log(ablat), year, degree=3)",
   tworawF="~ poly(ablat, year, degree=2, raw=FALSE)", twox="~ poly(x=ablat, year, degree=2)",
   twoscaled="~ poly(I(ablat/10), I((year-1900)/10), degree=2, raw=TRUE)", plus1="~ poly(ablat, 1) + year",
   Idiv="~ I(ablat/10)", Idiv2="~ I((year-1900)/10*2) + I(ablat^2/100)")
pf <- function(f) v({ r <- suppressWarnings(rma(yi, vi, mods = as.formula(f), data=bcg))
   list(names=rownames(r$beta), beta=num(r$beta), se=num(r$se), QM=num(r$QM), tau2=num(r$tau2)) })
poly <- list(formulas=as.list(polyf), res=lapply(polyf, pf))
# a location-scale fit and a rma.mv fit with a one-column and a two-variable poly() term
poly$ls <- v({ r <- suppressWarnings(rma(yi, vi, mods = ~ poly(ablat, 1), scale = ~ poly(year, degree=1, raw=TRUE), data=bcg))
   list(names=rownames(r$beta), beta=num(r$beta), se=num(r$se), anames=rownames(r$alpha), alpha=num(r$alpha)) })
poly$mv <- v({ r <- suppressWarnings(rma.mv(yi, vi, mods = ~ poly(ablat, year, degree=1) + poly(x=ablat, 1), random = ~ 1 | trial, data=bcg))
   list(names=rownames(r$beta), beta=num(r$beta), se=num(r$se)) })
bcgl <- list(tpos=bcg$tpos, tneg=bcg$tneg, cpos=bcg$cpos, cneg=bcg$cneg, ablat=bcg$ablat, year=bcg$year,
             alloc=as.character(bcg$alloc), trial=bcg$trial)

# ---- (3) residuals(type=) of rma.glmm() fits ----
tab <- data.frame(a=c(12, 5, 20, 9, 15, 6), b=c(88, 60, 180, 51, 85, 54), c=c(18, 9, 31, 14, 22, 4), d=c(82, 51, 169, 46, 78, 56),
                  x=c(.2, .5, 1.1, -.4, .1, .9))
gfits <- list(or   = function() rma.glmm(measure="OR", ai=a, bi=b, ci=c, di=d, data=tab, model="UM.FS"),
              or_x = function() rma.glmm(measure="OR", ai=a, bi=b, ci=c, di=d, mods = ~ x, data=tab, model="UM.FS"),
              plo  = function() rma.glmm(measure="PLO", xi=a, ni=a+b, data=tab))
gtypes <- c("foo", "r", "rs", "", "Response", "resp", "response", "p", "pearson", "c", "chol", "rstandard", "rstudent", "rstan", "rstu")
gres <- lapply(gfits, function(f) { r <- suppressWarnings(f())
   lapply(setNames(gtypes, paste0("t_", gtypes)), function(ty) v(list(value=num(residuals(r, type=ty))))) })

out <- list(psame=psame, pcross=pcross, pfail=pfail, pok=pok, poly=poly, bcg=bcgl, gres=gres, gtypes=gtypes,
            dd=as.list(dd), tab=as.list(tab))
writeLines(toJSON(out, auto_unbox=TRUE, digits=NA, null="null", na="null", pretty=TRUE), "pyfix9.json")
