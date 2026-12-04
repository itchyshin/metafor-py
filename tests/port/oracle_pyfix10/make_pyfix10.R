# Oracle for test_pyfix10.py in the folder above (metafor 5.3-4).
#   (1) fsn(), hettest(), ranktest(), regtest() and tes() with subset= (vector input: a data column, positive and
#       negative positions, a logical vector), the warning for subset= with a model object, and regtest(ni=) on a
#       model fitted with subset=.
#   (2) Unknown arguments: the "Extra argument ('bogus') disregarded." warning (text and count) of the functions
#       whose R code calls .chkdots().
#   (3) confint() and profile() of rma.mv() fits that dropped rows (missing values or subset=): default, UN and HCS
#       structures, a known correlation matrix (R=) and a spatial structure; vif() of such a fit.
#   (4) conv.delta(), conv.wald() and escalc(measure="GEN") with missing values in the inputs or the data.
#   (5) to.long() when the data already holds a column with a name the function creates.
#   (6) summary() of a rma.glmm() fit (printed text).
#   (7) matreg() with dimension names.
# Run from this folder:  ORACLE_LIB=<R library holding metafor 5.3-4> Rscript make_pyfix10.R
# Writes pyfix10.json.  Takes under a minute.  Infinite values are written as +-1e300.
.libPaths(c(Sys.getenv("ORACLE_LIB"), .libPaths()))
suppressMessages(library(metafor)); stopifnot(as.character(packageVersion("metafor")) == "5.3.4")
suppressMessages(library(jsonlite))
options(na.action="na.omit")
num <- function(x) { x <- as.numeric(x); x[is.infinite(x)] <- sign(x[is.infinite(x)]) * 1e300; ifelse(is.na(x), NA, x) }
# value and warnings of an expression; an error is recorded as list(error=)
v <- function(expr) {
   w <- character(0)
   r <- tryCatch(withCallingHandlers(expr, warning=function(c) { w <<- c(w, conditionMessage(c)); invokeRestart("muffleWarning") }),
                 error=function(c) list(error=conditionMessage(c)))
   stopifnot(identical(getOption("na.action"), "na.omit"))
   if (is.list(r) && !is.null(r$error)) return(r)
   list(value=r, warnings=w)
}

# ---- data: 14 studies; yi of study 5 and vi of study 9 are missing ----
set.seed(10)
du <- data.frame(yi=round(rnorm(14, .3, .3), 3), vi=round(runif(14, .02, .12), 3), ni=sample(20:120, 14),
                 m=round(runif(14), 2))
du$yi[5] <- NA; du$vi[9] <- NA
du$sel <- rep(c(TRUE, TRUE, FALSE), length.out=14)

# ---- (1) subset= in the five bias tests ----
SUBS <- list(col="sel", pos=c(1:9, 12:14), neg=-c(2, 7), lgl=du$sel)
bias <- list(
   fsn_ros  = function(s) { f <- fsn(yi, vi, data=du, subset=s); list(fsnum=num(f$fsnum), pval=num(f$pval)) },
   fsn_orw  = function(s) { f <- fsn(yi, vi, data=du, subset=s, type="Orwin", target=.1); list(fsnum=num(f$fsnum), meanes=num(f$meanes)) },
   fsn_rbg  = function(s) { f <- fsn(yi, vi, data=du, subset=s, type="Rosenberg"); list(fsnum=num(f$fsnum), pval=num(f$pval)) },
   fsn_gen  = function(s) { f <- fsn(yi, vi, data=du, subset=s, type="General"); list(fsnum=num(f$fsnum), pval=num(f$pval), est=num(f$est)) },
   het_sc   = function(s) { h <- hettest(yi, vi, data=du, subset=s, boot=FALSE); list(statistic=num(h$statistic), df=num(h$df), pval=num(h$pval)) },
   het_lrt  = function(s) { h <- hettest(yi, vi, data=du, subset=s, test=c("LRT", "Wald"), boot=FALSE, method="ML"); list(statistic=num(h$statistic), df=num(h$df), pval=num(h$pval)) },
   rank     = function(s) { r <- ranktest(yi, vi, data=du, subset=s); list(tau=num(r$tau), pval=num(r$pval)) },
   reg_rma  = function(s) { r <- regtest(yi, vi, data=du, subset=s); list(zval=num(r$zval), pval=num(r$pval), est=num(r$est)) },
   reg_lm   = function(s) { r <- regtest(yi, vi, data=du, subset=s, model="lm"); list(zval=num(r$zval), pval=num(r$pval), dfs=num(r$dfs)) },
   reg_ni   = function(s) { r <- regtest(yi, vi, ni=ni, data=du, subset=s, predictor="ni"); list(zval=num(r$zval), pval=num(r$pval)) },
   tes      = function(s) { r <- tes(yi, vi, data=du, subset=s); list(O=num(r$O), E=num(r$E), pval=num(r$pval), theta_lim=num(r$theta.lim)) })
b1 <- list()
# (the column form, subset="sel" in Python, is the logical column du$sel here)
for (fn in names(bias)) for (sn in names(SUBS))
   b1[[paste0(fn, "_", sn)]] <- v(bias[[fn]](if (sn == "col") du$sel else SUBS[[sn]]))
# a model object with subset=: R warns (fsn, hettest, ranktest, regtest) or ignores it (tes)
u0 <- suppressWarnings(rma(yi, vi, data=du))
b1$m_fsn  <- v({ f <- fsn(u0, subset=1:5); num(f$fsnum) })
b1$m_het  <- v({ h <- hettest(u0, subset=1:5, boot=FALSE); num(h$statistic) })
b1$m_rank <- v({ r <- ranktest(u0, subset=1:5); num(r$pval) })
b1$m_reg  <- v({ r <- regtest(u0, subset=1:5); num(r$zval) })
b1$m_tes  <- v({ r <- tes(u0, subset=1:5); num(r$pval) })
# regtest(ni=) for a model fitted with subset= (ni has the length of the full data)
us <- suppressWarnings(rma(yi, vi, data=du, subset=c(1:9, 12:14)))
b1$reg_fit_ni <- v({ r <- regtest(us, ni=du$ni, predictor="ni"); list(zval=num(r$zval), pval=num(r$pval)) })
b1$reg_fit_ni_mod <- v({ r <- regtest(suppressWarnings(rma(yi, vi, mods = ~ m, data=du, subset=-3)), ni=du$ni, predictor="sqrtninv"); list(zval=num(r$zval), pval=num(r$pval)) })

# ---- (2) unknown arguments ----
b <- dat.bcg
e <- escalc("RR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=b)
fu0 <- rma(yi, vi, data=e); fu <- rma(yi, vi, mods = ~ ablat, data=e); fu2 <- rma(yi, vi, mods = ~ ablat + year, data=e)
fmh <- rma.mh(measure="RR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=b); fpt <- rma.peto(ai=tpos, bi=tneg, ci=cpos, di=cneg, data=b)
fmv <- rma.mv(yi, vi, random = ~ 1 | trial, data=e); fls <- rma(yi, vi, scale = ~ ablat, data=e); fsm <- selmodel(fu0, type="beta")
dots <- list(
   fsn_v = function() fsn(yi, vi, data=e, bogus=1), fsn_m = function() fsn(fu0, bogus=1),
   het_v = function() hettest(yi, vi, data=e, boot=FALSE, bogus=1), het_m = function() hettest(fu0, boot=FALSE, bogus=1),
   rank_v = function() ranktest(yi, vi, data=e, bogus=1), rank_m = function() ranktest(fu0, bogus=1),
   reg_v = function() regtest(yi, vi, data=e, bogus=1), reg_m = function() regtest(fu0, bogus=1),
   tes_v = function() tes(yi, vi, data=e, bogus=1), tes_m = function() tes(fu0, bogus=1),
   tes_2 = function() tes(fu0, bogus=1, other=2),
   ci_uni = function() confint(fu0, bogus=1), ci_mh = function() confint(fmh, bogus=1), ci_peto = function() confint(fpt, bogus=1),
   ci_mv = function() confint(fmv, bogus=1), ci_ls = function() confint(fls, bogus=1), ci_sel = function() confint(fsm, bogus=1),
   vif = function() vif(fu2, bogus=1), anova = function() anova(fu, bogus=1), predict = function() predict(fu, bogus=1),
   predict_ls = function() predict(fls, bogus=1), rcalc = function() rcalc(ri ~ var1 + var2 | study, ni=ni, data=dat.craft2003, bogus=1))
d2 <- lapply(dots, function(f) { r <- v(f()); if (!is.null(r$error)) r else list(warnings=r$warnings[grepl("Extra argument", r$warnings)]) })
d2$fsn_v_value <- v(num(fsn(yi, vi, data=e, bogus=1)$fsnum))

# ---- (3) rma.mv fits that dropped rows ----
set.seed(21)
dm <- data.frame(study=rep(1:6, each=3), es=1:18, yi=round(rnorm(18, .25, .35), 3), vi=round(runif(18, .02, .1), 3),
                 x=round(rnorm(18), 2), g=rep(c("a", "b", "b"), 6), lat=round(runif(18, 0, 10), 2), lon=round(runif(18, 0, 10), 2))
dm$yi[4] <- NA; dm$x[11] <- NA
C <- outer(1:6, 1:6, function(i, j) .6^abs(i - j)); dimnames(C) <- list(paste0("s", 1:6), paste0("s", 1:6))
dm$sp <- paste0("s", dm$study)
mvfits <- list(
   na_x   = function() rma.mv(yi, vi, mods = ~ x, random = ~ 1 | study/es, data=dm),
   sub    = function() rma.mv(yi, vi, random = ~ 1 | study/es, data=dm, subset=es != 7 & es != 8),
   sub_x  = function() rma.mv(yi, vi, mods = ~ x, random = ~ 1 | study/es, data=dm, subset=study != 2, method="ML"),
   un     = function() rma.mv(yi, vi, random = ~ g | study, struct="UN", data=dm),
   hcs    = function() rma.mv(yi, vi, mods = ~ x, random = ~ g | study, struct="HCS", data=dm, method="ML"),
   known  = function() rma.mv(yi, vi, random = list(~ 1 | sp, ~ 1 | es), R=list(sp=C), data=dm),
   spat   = function() rma.mv(yi, vi, random = ~ lat + lon | study, struct="SPEXP", data=dm, subset=es != 2))
cipart <- function(ci) list(random=if (is.null(ci$random)) NULL else num(t(ci$random)),
                            fixed=if (is.null(ci$fixed)) NULL else num(t(ci$fixed)))
cival <- function(ci) if (inherits(ci, "list.confint.rma")) lapply(ci[sapply(ci, inherits, "confint.rma")], cipart) else list(cipart(ci))
mv <- list()
for (nm in names(mvfits)) {
   f <- suppressWarnings(mvfits[[nm]]())
   mv[[nm]] <- list(fit=list(k=f$k, sigma2=num(f$sigma2), tau2=num(f$tau2), rho=num(f$rho), beta=num(f$beta), ll=num(logLik(f))),
                    ci=v(cival(confint(f))), ci_fixed=v(cival(confint(f, fixed=TRUE))))
}
pr <- function(p, comp) list(x=num(p[[comp]]), ll=num(p$ll))
mv$na_x$prof   <- v(pr(profile(suppressWarnings(mvfits$na_x()), sigma2=1, steps=5, progbar=FALSE, plot=FALSE), "sigma2"))
mv$sub$prof    <- v(pr(profile(suppressWarnings(mvfits$sub()), sigma2=2, steps=5, progbar=FALSE, plot=FALSE), "sigma2"))
mv$un$prof     <- v(pr(profile(suppressWarnings(mvfits$un()), rho=1, steps=5, progbar=FALSE, plot=FALSE), "rho"))
mv$hcs$prof    <- v(pr(profile(suppressWarnings(mvfits$hcs()), tau2=2, steps=5, progbar=FALSE, plot=FALSE), "tau2"))
mv$known$prof  <- v(pr(profile(suppressWarnings(mvfits$known()), sigma2=1, steps=5, progbar=FALSE, plot=FALSE), "sigma2"))
mv$vif <- v({ f <- suppressWarnings(rma.mv(yi, vi, mods = ~ x + lat, random = ~ 1 | study/es, data=dm, subset=es != 3))
              list(plain=num(vif(f)$vifs), re=num(vif(f, reestimate=TRUE)$vifs)) })
dmj <- dm

# ---- (4) conv.delta, conv.wald, escalc(GEN) with missing values ----
d4 <- data.frame(yi=c(.1, .2, NA, .4, .3), vi=c(.01, NA, .03, .04, NA))
d4b <- data.frame(y=c(.1, .2, NA, .4, .3), v=c(.01, NA, .03, .04, NA), yi=c(1, NA, 3, NA, 5), vi=c(NA, 2, NA, 4, 5))
cols <- function(x, nm) setNames(lapply(nm, function(n) num(x[[n]])), nm)
cv <- list(
   cd_ab   = v(cols(conv.delta(yi, vi, data=d4, transf=exp, var.names=c("a", "b")), c("a", "b"))),
   cd_ifna = v(cols(conv.delta(yi, vi, data=d4, transf=exp), c("yi", "vi"))),
   cd_all  = v(cols(conv.delta(yi, vi, data=d4, transf=exp, replace=TRUE), c("yi", "vi"))),
   cd_comp = v(cols(conv.delta(yi, vi, data=d4, transf=transf.ztor, replace="complete"), c("yi", "vi"))),
   cd_old_ifna = v(cols(conv.delta(y, v, data=d4b, transf=exp), c("yi", "vi"))),
   cd_old_all  = v(cols(conv.delta(y, v, data=d4b, transf=exp, replace=TRUE), c("yi", "vi"))),
   cd_nodata   = v(cols(conv.delta(c(.1, NA, .3), c(.01, .02, NA), transf=exp), c("yi", "vi"))))
d5 <- data.frame(or=c(1.5, NA, 2.1, NA, .8), lo=c(1.1, .8, NA, NA, .5), hi=c(2.2, 1.9, 3.5, 2.5, 1.3), pv=c(.01, .2, .03, NA, .3), n=c(50, 60, 70, 80, 90))
cv$cw_log   <- v(cols(conv.wald(out=or, ci.lb=lo, ci.ub=hi, data=d5, transf=log), c("yi", "vi")))
cv$cw_pval  <- v(cols(conv.wald(out=or, ci.lb=lo, ci.ub=hi, pval=pv, n=n, data=d5, transf=log), c("yi", "vi")))
cv$cw_plain <- v(cols(conv.wald(out=or, ci.lb=lo, ci.ub=hi, data=d5), c("yi", "vi")))
d6 <- data.frame(yi=c(.1, NA, .3, .2, NA), vi=c(.01, .02, NA, .05, NA))
cv$gen      <- v(cols(escalc("GEN", yi=yi, vi=vi, data=d6), c("yi", "vi")))
cv$gen_sei  <- v(cols(escalc(yi=yi, sei=sqrt(vi), data=d6), c("yi", "vi")))
cv$gen_sum  <- v(cols(summary(escalc("GEN", yi=yi, vi=vi, data=d6)), c("yi", "vi", "sei", "zi", "ci.lb", "ci.ub")))
cv$gen_sub  <- v(cols(escalc("GEN", yi=yi, vi=vi, data=d6)[c(2, 3, 4), ], c("yi", "vi")))

# ---- (5) to.long with a name clash ----
d7 <- data.frame(m1=c(1, 2, 3), sd1=c(1, 1, 2), n1=c(10, 12, 14), m2=c(0, 1, 2), sd2=c(1, 2, 2), n2=c(11, 9, 13),
                 n=c(5, 6, 7), study=c("a", "b", "c"), mean=c(9, 8, 7))
tl <- function(r) { nm <- names(r); un <- make.unique(nm)
   list(names=nm, unique=un, cols=setNames(lapply(seq_along(r), function(j) { c <- r[[j]]; if (is.numeric(c)) num(c) else as.character(c) }), un)) }
lng <- list(
   smd  = v(tl(to.long("SMD", m1i=m1, sd1i=sd1, n1i=n1, m2i=m2, sd2i=sd2, n2i=n2, data=d7))),
   cor  = v(tl(to.long("COR", ri=c(.2, .3, .4), ni=c(10, 20, 30), data=data.frame(r=1:3, n=4:6)))),
   mprd = v(tl(to.long("MPRD", ai=c(1, 2), bi=c(3, 4), ci=c(5, 6), di=c(7, 8), data=data.frame(study=1:2, time=3:4)))),
   mprdv = v(tl(to.long("MPRD", ai=c(1, 2), bi=c(3, 4), ci=c(5, 6), di=c(7, 8), data=data.frame(study=1:2, freq=3:4), vlong=TRUE))),
   or   = v(tl(to.long("OR", ai=c(1, 2), bi=c(3, 4), ci=c(5, 6), di=c(7, 8), data=data.frame(group=c("x", "y"), out1=1:2)))))

# ---- (6) summary() of a rma.glmm fit ----
gl <- suppressWarnings(rma.glmm(measure="OR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg, model="UM.FS"))
glm <- list(summary=capture.output(print(summary(gl))), summary3=capture.output(print(summary(gl, digits=3))),
            print=capture.output(print(gl)))

# ---- (7) matreg with dimension names ----
Cm <- matrix(c(1, .4, .3, .2, .4, 1, .25, .1, .3, .25, 1, .15, .2, .1, .15, 1), 4, 4)
dimnames(Cm) <- list(c("y", "x1", "x2", "x3"), c("y", "x1", "x2", "x3"))
mr <- list(
   named = v({ m <- matreg(y="y", x=c("x1", "x3"), R=Cm, n=100); list(names=rownames(m$tab), beta=num(m$tab$beta), se=num(m$tab$se)) }),
   pos   = v({ m <- matreg(1, 2:4, R=Cm, n=100); list(names=rownames(m$tab), beta=num(m$tab$beta), se=num(m$tab$se)) }),
   nonames = v({ C0 <- unname(Cm); m <- matreg(1, 2:3, R=C0, n=100); list(names=rownames(m$tab), beta=num(m$tab$beta)) }),
   nonames_y = v({ C0 <- unname(Cm); matreg(y="y", x=2, R=C0, n=100) }),
   colonly = v({ C1 <- Cm; rownames(C1) <- NULL; m <- matreg(y="x2", x=c("y", "x1"), R=C1, n=80); list(names=rownames(m$tab), beta=num(m$tab$beta)) }))
Cmat <- unname(Cm)

out <- list(du=as.list(du), b1=b1, dots=d2, dm=as.list(dmj), C=unname(C), Cnames=rownames(C), mv=mv,
            d4=as.list(d4), d4b=as.list(d4b), d5=as.list(d5), d6=as.list(d6), cv=cv, d7=as.list(d7), lng=lng,
            glmm=glm, Cm=Cmat, mr=mr)
writeLines(toJSON(out, auto_unbox=TRUE, digits=NA, null="null", na="null", pretty=TRUE), "pyfix10.json")
