# Oracle for test_pyfix8.py in the folder above (metafor 5.3-4).
#   (1) rma.mh() / rma.peto() fits whose data hold a study without yi (no events in either arm) and a study with
#       a missing cell or person-time: the diagnostics under na.omit, na.exclude and na.pass, with the fit under
#       one setting and the diagnostic under another.
#   (2) cumul(order=) and a fit of one study when that study has no events.
#   (3) predict() under the four settings of options(na.action=) for rma(), rma.mh(), rma.peto(), rma.glmm().
#   (4) Texts of cumul() and residuals(type=) for a rma.glmm() fit.
#   (5) rstandard() / rstudent() of rma.mh() / rma.peto() under na.fail when no study is missing.
#   (6) Findings of the documentation audit: study labels of escalc(), digits= of rma.mh() / rma.peto(), names in
#       permutest(btt=), getmfopt(), abbreviated names in predict(newmods=), poly() with named arguments,
#       vif(table=TRUE), the fit kept by regtest(), rma.glmm() with PLN / PR.
# Run from this folder:  ORACLE_LIB=<R library holding metafor 5.3-4> Rscript make_pyfix8.R
# Writes pyfix8.json.  Takes a few seconds.  Infinite values are written as +-1e300.
.libPaths(c(Sys.getenv("ORACLE_LIB"), .libPaths()))
suppressMessages(library(metafor)); stopifnot(as.character(packageVersion("metafor")) == "5.3.4")
suppressMessages(library(jsonlite))
num <- function(x) { x <- as.numeric(x); x[is.infinite(x)] <- sign(x[is.infinite(x)]) * 1e300; ifelse(is.na(x), NA, x) }
e <- function(expr) tryCatch({ expr; NA_character_ }, error=function(c) conditionMessage(c))
v <- function(expr) tryCatch(expr, error=function(c) list(error=conditionMessage(c)))
NAS <- c("na.omit", "na.exclude", "na.pass")
PAIRS <- list(c("na.omit", "na.exclude"), c("na.omit", "na.pass"), c("na.exclude", "na.omit"),
              c("na.exclude", "na.pass"), c("na.pass", "na.omit"), c("na.pass", "na.exclude"))

# ---- data: 9 two-by-two tables (study 3 without events, study 5 incomplete), 8 pairs of rates (study 2 without
#      events, study 6 without one person-time), 8 effect sizes with a moderator (yi of study 3 and x of study 6 missing)
tab <- data.frame(a=c(12, 5, 0, 20, NA, 9, 15, 6, 11), b=c(88, 60, 43, 180, 47, 51, 85, 54, 69),
                  c=c(18, 9, 0, 31, 5, 14, 22, 4, 19), d=c(82, 51, 38, 169, 45, 46, 78, 56, 61),
                  x=c(.2, .5, -.3, 1.1, .7, -.4, .1, .9, -.8))
rat <- data.frame(x1=c(7, 0, 9, 30, 6, 11, 17, 8), x2=c(10, 0, 15, 41, 12, 19, 26, 5),
                  t1=c(410, 620, 390, 1500, 280, NA, 760, 330), t2=c(400, 610, 420, 1480, 300, 490, 750, 345))
yv <- data.frame(yi=c(.12, -.31, NA, .08, -.2, .51, .03, .27), vi=c(.02, .05, .03, .04, .06, .02, .05, .03),
                 x=c(1, 3, 2, 5, 4, NA, 7, 6))

# ---- (1) diagnostics ----
mhq <- function(r) {
   rs <- rstandard(r); rt <- rstudent(r); l1 <- leave1out(r); cu <- cumul(r)
   list(resid=num(residuals(r)), resid_rstandard=num(residuals(r, type="rstandard")),
        resid_rstudent=num(residuals(r, type="rstudent")), resid_pearson=num(residuals(r, type="pearson")),
        fitted=num(fitted(r)), weights=num(weights(r)),
        rstandard_resid=num(rs$resid), rstandard_se=num(rs$se), rstandard_z=num(rs$z),
        rstudent_resid=num(rt$resid), rstudent_se=num(rt$se), rstudent_z=num(rt$z),
        l1_estimate=num(l1$estimate), l1_se=num(l1$se), l1_Q=num(l1$Q),
        cumul_estimate=num(cu$estimate), cumul_se=num(cu$se))
}
fits <- list(
   mh_or    = function() rma.mh(ai=a, bi=b, ci=c, di=d, data=tab),
   mh_or_s  = function() rma.mh(ai=a, bi=b, ci=c, di=d, data=tab, subset=-2),
   mh_rr    = function() rma.mh(measure="RR", ai=a, bi=b, ci=c, di=d, data=tab),
   mh_rd    = function() rma.mh(measure="RD", ai=a, bi=b, ci=c, di=d, data=tab),
   mh_irr   = function() rma.mh(measure="IRR", x1i=x1, x2i=x2, t1i=t1, t2i=t2, data=rat),
   mh_ird   = function() rma.mh(measure="IRD", x1i=x1, x2i=x2, t1i=t1, t2i=t2, data=rat),
   mh_ird_s = function() rma.mh(measure="IRD", x1i=x1, x2i=x2, t1i=t1, t2i=t2, data=rat, subset=c(1:6, 8)),
   peto     = function() rma.peto(ai=a, bi=b, ci=c, di=d, data=tab),
   peto_s   = function() rma.peto(ai=a, bi=b, ci=c, di=d, data=tab, subset=-9))
one <- function(nm, nafit, nadiag) {
   op <- options(na.action=nafit); on.exit(options(op))
   r <- suppressWarnings(fits[[nm]]())
   options(na.action=nadiag)
   c(suppressWarnings(mhq(r)), list(beta=num(r$beta), se=num(r$se), k=r$k, k_f=r$k.f, k_yi=r$k.yi))
}
same <- lapply(setNames(names(fits), names(fits)), function(nm) lapply(setNames(NAS, NAS), function(na) one(nm, na, na)))
cross <- lapply(setNames(names(fits), names(fits)), function(nm)
   setNames(lapply(PAIRS, function(p) one(nm, p[1], p[2])), sapply(PAIRS, paste, collapse=">")))
# residuals(type=) under na.fail at call time (fit under na.omit)
rfail <- lapply(setNames(names(fits), names(fits)), function(nm) {
   r <- suppressWarnings(fits[[nm]]()); op <- options(na.action="na.fail"); on.exit(options(op))
   list(rstandard=e(residuals(r, type="rstandard")), rstudent=e(residuals(r, type="rstudent"))) })

# ---- (2) a first study without events ----
ord <- c(2, 3, 1, 4, 5, 6, 7, 8, 9)   # study 3 comes first
ordr <- c(3, 1, 2, 4, 5, 6, 7, 8)     # study 2 comes first
cuq <- function(r, o) { cu <- suppressWarnings(cumul(r, order=o))
   list(estimate=num(cu$estimate), se=num(cu$se), zval=num(cu$zval), pval=num(cu$pval), ci_lb=num(cu$ci.lb),
        ci_ub=num(cu$ci.ub), Q=num(cu$Q), Qp=num(cu$Qp)) }
cuord <- lapply(setNames(names(fits), names(fits)), function(nm) lapply(setNames(NAS, NAS), function(na) {
   op <- options(na.action=na); on.exit(options(op))
   r <- suppressWarnings(fits[[nm]]())
   o <- if (nm %in% c("mh_irr", "mh_ird", "mh_ird_s")) ordr else ord
   v(cuq(r, o)) }))
fq <- function(expr) {
   w <- character()
   r <- tryCatch(withCallingHandlers(expr, warning=function(c) { w <<- c(w, conditionMessage(c)); invokeRestart("muffleWarning") }),
                 error=function(c) list(error=conditionMessage(c)))
   if (!is.null(r$error)) return(list(error=r$error))
   list(beta=num(r$beta), se=num(r$se), zval=num(r$zval), pval=num(r$pval), ci_lb=num(r$ci.lb), ci_ub=num(r$ci.ub),
        QE=num(r$QE), QEp=num(r$QEp), k=r$k, k_f=r$k.f, k_yi=r$k.yi, warnings=I(w))
}
t1 <- tab[3, ]; r1 <- rat[2, ]
t2 <- data.frame(a=c(0, 0), b=c(43, 30), c=c(0, 0), d=c(38, 35))
single <- list(
   mh_or  = fq(rma.mh(ai=a, bi=b, ci=c, di=d, data=t1)),
   mh_rr  = fq(rma.mh(measure="RR", ai=a, bi=b, ci=c, di=d, data=t1)),
   mh_rd  = fq(rma.mh(measure="RD", ai=a, bi=b, ci=c, di=d, data=t1)),
   mh_rd2 = fq(rma.mh(measure="RD", ai=a, bi=b, ci=c, di=d, data=t2)),
   mh_irr = fq(rma.mh(measure="IRR", x1i=x1, x2i=x2, t1i=t1, t2i=t2, data=r1)),
   mh_ird = fq(rma.mh(measure="IRD", x1i=x1, x2i=x2, t1i=t1, t2i=t2, data=r1)),
   peto   = fq(rma.peto(ai=a, bi=b, ci=c, di=d, data=t1)))

# ---- (3) predict ----
pfits <- list(
   uni     = function() rma(yi, vi, data=yv, method="DL"),
   uni_x   = function() rma(yi, vi, mods = ~ x, data=yv, method="DL"),
   uni_xk  = function() rma(yi, vi, mods = ~ x, data=yv, method="REML", test="knha"),
   mh      = function() rma.mh(ai=a, bi=b, ci=c, di=d, data=tab),
   peto    = function() rma.peto(ai=a, bi=b, ci=c, di=d, data=tab),
   glmm    = function() rma.glmm(measure="OR", ai=a, bi=b, ci=c, di=d, data=tab, model="UM.FS"),
   glmm_x  = function() rma.glmm(measure="OR", ai=a, bi=b, ci=c, di=d, mods = ~ x, data=tab, model="UM.FS"))
pcalls <- list(
   plain  = function(r) predict(r),
   transf = function(r) predict(r, transf=exp),
   level  = function(r) predict(r, level=90, addx=TRUE),
   newm   = function(r) predict(r, newmods=c(0.5, 2)),
   vcov   = function(r) predict(r, vcov=TRUE))
pq <- function(p) {
   vc <- NULL
   if (!is.null(p$vcov) && is.matrix(p$vcov)) { vc <- p$vcov; p <- p$pred }
   o <- list(pred=num(p$pred), se=num(p$se), ci_lb=num(p$ci.lb), ci_ub=num(p$ci.ub), slab=as.character(p$slab))
   if (!is.null(p$pi.lb)) { o$pi_lb <- num(p$pi.lb); o$pi_ub <- num(p$pi.ub) }
   if (!is.null(p$X)) o$X <- num(t(p$X))
   if (!is.null(vc)) o$vcov <- num(t(vc))
   o
}
pone <- function(nm, cl, nafit, nacall) {
   op <- options(na.action=nafit); on.exit(options(op))
   r <- suppressWarnings(pfits[[nm]]())
   options(na.action=nacall)
   if (cl == "newm" && r$int.only) return(NULL)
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
yvc <- yv[-c(3, 6), ]; tabc <- tab[-c(3, 5), ]
pok <- { op <- options(na.action="na.fail")
   o <- list(uni_x=pq(predict(rma(yi, vi, mods = ~ x, data=yvc, method="DL"))),
             uni=pq(predict(rma(yi, vi, data=yvc, method="DL"))),
             mh=pq(predict(suppressWarnings(rma.mh(ai=a, bi=b, ci=c, di=d, data=tabc)))),
             peto=pq(predict(suppressWarnings(rma.peto(ai=a, bi=b, ci=c, di=d, data=tabc)))))
   options(op); o }

# ---- (4) texts for rma.glmm ----
g <- suppressWarnings(rma.glmm(measure="OR", ai=a, bi=b, ci=c, di=d, data=tab, model="UM.FS"))
gtext <- list(cumul=e(cumul(g)), resid_rstudent=e(residuals(g, type="rstudent")),
              resid_rstandard=e(residuals(g, type="rstandard")), resid_pearson=e(residuals(g, type="pearson")),
              resid_cholesky=e(residuals(g, type="cholesky")), leave1out=e(leave1out(g)))

# ---- (5) na.fail, no study missing ----
tabn <- tab[-c(3, 5), ]
nf <- { rm <- rma.mh(ai=a, bi=b, ci=c, di=d, data=tabn); rp <- rma.peto(ai=a, bi=b, ci=c, di=d, data=tabn)
   ref <- function(r) { rs <- rstandard(r); rt <- rstudent(r)
      list(rstandard_resid=num(rs$resid), rstandard_se=num(rs$se), rstandard_z=num(rs$z),
           rstudent_resid=num(rt$resid), rstudent_se=num(rt$se), rstudent_z=num(rt$z)) }
   o <- list(mh=ref(rm), peto=ref(rp))   # values under na.omit
   op <- options(na.action="na.fail")
   o$r_text <- list(mh_rstandard=e(rstandard(rm)), mh_rstudent=e(rstudent(rm)), peto_rstandard=e(rstandard(rp)),
                    peto_rstudent=e(rstudent(rp)), mh_resid_rstandard=e(residuals(rm, type="rstandard")),
                    mh_resid=e(residuals(rm)), mh_weights=e(weights(rm)))
   options(op); o }

# ---- (6) findings of the documentation audit (dat.bcg) ----
bcg <- dat.bcg[, c("author", "year", "tpos", "tneg", "cpos", "cneg", "ablat", "alloc")]
labs <- paste(bcg$author, bcg$year)
des <- escalc(measure="RR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=bcg, slab=labs)
des$id <- seq_len(nrow(des))
out_txt <- function(expr) paste(capture.output(expr), collapse="\n")
A <- list(bcg=as.list(bcg), labs=labs)
# (a) study labels given to escalc() are those of the fit
ru <- rma(yi, vi, data=des); rs <- rma(yi, vi, data=des, subset=c(2, 3, 7)); rv <- rma.mv(yi, vi, random = ~ 1 | id, data=des)
rl <- rma(yi, vi, data=des, slab=paste0("s", id))
A$slab <- list(uni=as.character(ru$slab), uni_null=ru$slab.null, sub=as.character(rs$slab), mv=as.character(rv$slab),
               mv_null=rv$slab.null, given=as.character(rl$slab), cumul=as.character(cumul(ru)$slab),
               leave1out=as.character(leave1out(ru)$slab), cumul_print=out_txt(print(cumul(ru))))
# (b) digits= of rma.mh() / rma.peto()
m3 <- rma.mh(ai=tpos, bi=tneg, ci=cpos, di=cneg, data=bcg, measure="RR", digits=3)
m2 <- rma.mh(ai=tpos, bi=tneg, ci=cpos, di=cneg, data=bcg, digits=2)
p2 <- rma.peto(ai=tpos, bi=tneg, ci=cpos, di=cneg, data=bcg, digits=2)
A$digits <- list(mh3=out_txt(print(m3)), mh2=out_txt(print(m2)), peto2=out_txt(print(p2)), mh3_cumul=out_txt(print(cumul(m3))),
                 mh3_leave1out=out_txt(print(leave1out(m3))), peto2_cumul=out_txt(print(cumul(p2))),
                 mh3_call5=out_txt(print(m3, digits=5)))
# (c) permutest(btt=): names of the coefficients
rx <- rma(yi, vi, mods = ~ ablat + alloc, data=des)
pt <- permutest(rx, btt=3:4, iter=50, seed=1, progbar=FALSE)
A$permutest <- list(names=rownames(pt$beta), print=out_txt(print(pt)), pval=num(pt$pval), QMp=num(pt$QMp))
# (d) getmfopt() of a session in which no option was set
A$mfopt <- list(all=getmfopt(), space=getmfopt("space"), check=getmfopt("check"), silent=getmfopt("silent"), theme=getmfopt("theme"))
# (e) abbreviated names in predict(newmods=)
pe <- function(nm) v(pq(predict(rx, newmods=nm)))
A$abbrev <- list(ok=pe(c(sys=0, ran=0, abl=30)), full=pe(c(ablat=30, allocrandom=0, allocsystematic=0)),
                 order=pe(c(abl=30, allocr=1, systematic=0)), dup=pe(c(a=0, ran=0, abl=30)),
                 none=pe(c(zz=0, ran=0, abl=30)), one=pe(c(ablat=30, allocrandom=0)), two=pe(c(ablat=30)),
                 tie=pe(c(al=1, ran=0, abl=30)),
                 mat=v(pq(predict(rx, newmods=cbind(sys=c(0, 1), ran=c(0, 0), abl=c(30, 40))))))
# (f) poly() with named arguments in a formula
pf <- function(f) { r <- rma(yi, vi, mods = as.formula(f), data=des); list(names=names(coef(r)), beta=num(coef(r)), se=num(r$se)) }
A$poly <- lapply(c(named="~ poly(ablat, degree=2, raw=TRUE)", pos="~ poly(ablat, 2, raw=TRUE)", orth="~ poly(ablat, degree=2)",
                   swapped="~ poly(ablat, raw=TRUE, degree=3)", posorth="~ poly(ablat, 2)"), pf)
# (g) vif(table=TRUE)
vt <- vif(rx, table=TRUE); rk <- rma(yi, vi, mods = ~ ablat + alloc, data=des, test="knha"); vk <- vif(rk, table=TRUE)
A$vif <- list(z=c(lapply(as.list(vt$table), num), list(rownames=rownames(vt$table), names=names(vt$table), print=out_txt(print(vt)))),
              t=c(lapply(as.list(vk$table), num), list(rownames=rownames(vk$table), names=names(vk$table), print=out_txt(print(vk)))))
# (h) regtest() keeps the fit
rg <- function(...) { r <- regtest(...); f <- r$fit
   o <- list(names=names(r), class=class(f)[1], coef_names=names(coef(f)), coef=num(coef(f)), zval=num(r$zval), pval=num(r$pval), ret_fit=r$ret.fit)
   if (inherits(f, "lm")) o <- c(o, list(residuals=num(f$residuals), fitted_values=num(f$fitted.values), effects=num(f$effects),
                                         weights=num(f$weights), rank=f$rank, df_residual=f$df.residual))
   o }
mhb <- rma.mh(ai=tpos, bi=tneg, ci=cpos, di=cneg, data=bcg, measure="RR")
A$regtest <- list(rma=rg(ru), rma_mods=rg(rx), rma_raw=rg(des$yi, des$vi), rma_ni=rg(ru, predictor="ni"),
                  rma_sqrtni=rg(ru, predictor="sqrtni"), rma_sqrtninv=rg(ru, predictor="sqrtninv"), rma_ninv=rg(ru, predictor="ninv"),
                  rma_vi=rg(ru, predictor="vi"), lm=rg(ru, model="lm"), lm_mods=rg(rx, model="lm"),
                  lm_raw=rg(des$yi, des$vi, model="lm"), lm_sqrtni=rg(ru, model="lm", predictor="sqrtni"), lm_mh=rg(mhb, model="lm"),
                  lm_retfit=rg(ru, model="lm", ret.fit=TRUE))
# (i) rma.glmm() with measure PLN and PR fits in R (recorded; not implemented in Python)
gq <- function(m) { w <- character()
   r <- withCallingHandlers(rma.glmm(measure=m, xi=xi, ni=ni, data=dat.debruin2009),
                            warning=function(c) { w <<- c(w, conditionMessage(c)); invokeRestart("muffleWarning") })
   list(beta=num(r$beta), se=num(r$se), tau2=num(r$tau2), warnings=I(w)) }
A$glmm <- list(PLN=gq("PLN"), PR=gq("PR"))

out <- list(same=same, cross=cross, rfail=rfail, cuord=cuord, ord=ord, ordr=ordr, single=single,
            psame=psame, pcross=pcross, pfail=pfail, pok=pok, gtext=gtext, nf=nf, audit=A,
            tab=as.list(tab), rat=as.list(rat), yv=as.list(yv))
writeLines(toJSON(out, auto_unbox=TRUE, digits=NA, null="null", na="null", pretty=TRUE), "pyfix8.json")
