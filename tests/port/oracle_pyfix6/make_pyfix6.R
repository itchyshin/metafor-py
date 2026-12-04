# Oracle for test_pyfix6.py in the folder above (metafor 5.3-4).
#   (1) An infinite sampling variance: which tau^2 estimators stop, and with which message.
#   (2) verbose=2 with a subset: the order of the stage messages.
#   (3) options(na.action="na.exclude") / "na.pass" set before the fit: length and values of the diagnostics.
#   (4) control names: an exact name wins over an abbreviation of the same name, whatever the order.
#   (5) update() with abbreviated argument names; two ambiguous names in one call; text of the
#       'Extra argument' warning of rma.mh(), rma.peto() and escalc().
# Run from this folder:  ORACLE_LIB=<R library holding metafor 5.3-4> Rscript make_pyfix6.R
# Writes pyfix6.json.  Takes a few seconds.
.libPaths(c(Sys.getenv("ORACLE_LIB"), .libPaths()))
suppressMessages(library(metafor)); stopifnot(as.character(packageVersion("metafor")) == "5.3.4")
suppressMessages(library(jsonlite))
num <- function(x) { x <- as.numeric(x); ifelse(is.finite(x), x, NA) }

# ---- (1) vi = Inf ----
yi <- c(.1, .3, .5, .2, .9, -.2)
vi <- c(Inf, .04, .06, .05, .1, .03)
methods <- c("ML", "REML", "DLIT", "DL", "HE", "HS", "HSk", "SJ", "SJIT", "PM", "MP", "PMM", "EB")
runfit <- function(expr) {
   w <- character()
   r <- tryCatch(withCallingHandlers(expr, warning=function(c) { w <<- c(w, conditionMessage(c)); invokeRestart("muffleWarning") }),
                 error=function(c) list(error=conditionMessage(c)))
   if (!is.null(r$error)) return(list(error=r$error))
   list(beta=num(r$beta), se=num(r$se), tau2=num(r$tau2), warnings=w)
}
inf <- lapply(setNames(methods, methods), function(m) runfit(rma(yi, vi, method=m)))
inf$ML_noll0   <- runfit(rma(yi, vi, method="ML", control=list(ll0check=FALSE)))
inf$REML_noll0 <- runfit(rma(yi, vi, method="REML", control=list(ll0check=FALSE)))
inf$REML_fix   <- runfit(rma(yi, vi, method="REML", tau2=0.05))
inf$DLIT_fix   <- runfit(rma(yi, vi, method="DLIT", tau2=0.05))

# ---- (2) verbose stage messages ----
e <- escalc(measure="RR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg)
stage <- function(expr) { x <- capture.output(invisible(expr), type="message"); x[nzchar(x)] }
verbose <- list(
   subset      = stage(rma(yi, vi, data=e, subset=2:13, method="DL", verbose=2)),
   subset_slab = stage(rma(yi, vi, data=e, subset=2:13, slab=paste(author, year), method="DL", verbose=2)),
   nosubset    = stage(rma(yi, vi, data=e, method="DL", verbose=2)))

# ---- (3) na.action set before the fit ----
e2 <- e; e2$yi[3] <- NA
diag <- function(na) {
   op <- options(na.action=na); on.exit(options(op))
   r  <- rma(yi, vi, data=e2, method="REML")
   rm <- rma(yi, vi, mods = ~ ablat, data=e2, method="REML")
   rs <- rstandard(r); rt <- rstudent(r); bl <- blup(r); inf <- influence(r)
   l1 <- leave1out(r); cu <- cumul(r)
   list(resid=num(residuals(r)), resid_pearson=num(residuals(r, type="pearson")), fitted=num(fitted(r)),
        hat=num(hatvalues(r)), weights=num(weights(r)), cooks=num(cooks.distance(r)),
        rstandard_resid=num(rs$resid), rstandard_z=num(rs$z), rstudent_resid=num(rt$resid), rstudent_z=num(rt$z),
        blup_pred=num(bl$pred), dfbetas=num(dfbetas(r)[[1]]),
        infl_hat=num(inf$inf$hat), infl_cook=num(inf$inf$cook.d),
        l1_estimate=num(l1$estimate), cumul_estimate=num(cu$estimate),
        mods_resid=num(residuals(rm)), mods_hat=num(hatvalues(rm)), mods_rstandard_z=num(rstandard(rm)$z),
        mods_dfbetas_ablat=num(dfbetas(rm)$ablat), mods_fitted=num(fitted(rm)),
        beta=num(r$beta), k=r$k, k_f=r$k.f)
}
na <- list(na.omit=diag("na.omit"), na.exclude=diag("na.exclude"), na.pass=diag("na.pass"))
mvdiag <- function(na) {
   op <- options(na.action=na); on.exit(options(op))
   e2$id <- seq_len(nrow(e2))
   r <- rma.mv(yi, vi, random = ~ 1 | id, data=e2)
   list(resid=num(residuals(r)), hat=num(hatvalues(r)), weights=num(weights(r)), rstandard_z=num(rstandard(r)$z),
        fitted=num(fitted(r)), cooks=num(cooks.distance(r)))
}
mv <- list(na.omit=mvdiag("na.omit"), na.exclude=mvdiag("na.exclude"))

# ---- (4) control names ----
ctl <- function(...) { r <- rma(yi, vi, data=e, method="ML", control=list(...)); list(tau2=num(r$tau2), fs_iter=r$fit.stats, beta=num(r$beta)) }
tau2of <- function(...) { r <- tryCatch(rma(yi, vi, data=e, method="DLIT", control=list(...)), error=function(c) list(error=conditionMessage(c)))
   if (!is.null(r$error)) return(list(error=r$error)); list(tau2=num(r$tau2), beta=num(r$beta)) }
# maxiter=1 makes DLIT stop ("did not converge"), so which value was used shows as an error or a fit
control <- list(
   exact_last   = tau2of(maxi=1, maxiter=100),
   exact_first  = tau2of(maxiter=100, maxi=1),
   exact_last2  = tau2of(maxi=100, maxiter=1),
   exact_first2 = tau2of(maxiter=1, maxi=100),
   partial_only = tau2of(maxi=1),
   two_partial  = tau2of(maxi=1, maxit=100),
   two_partial2 = tau2of(maxit=100, maxi=1),
   pmatch = list(
      a = pmatch(c("tau2.i", "tau2.init"), c("tau2.init", "tau2.min", "tau2.max")),
      b = pmatch(c("tau2.init", "tau2.i"), c("tau2.init", "tau2.min", "tau2.max")),
      c = pmatch(c("tau2.m", "tau2.mi"), c("tau2.init", "tau2.min", "tau2.max")),
      d = pmatch(c("tau2.i", "tau2.in"), c("tau2.init", "tau2.min", "tau2.max")),
      e = pmatch(c("tau2.in", "tau2.i", "tau2.init"), c("tau2.init", "tau2.min", "tau2.max"))))

# ---- (5) update() with abbreviated names; two ambiguous names at once; extra arguments ----
d <- dat.bcg[c("trial", "tpos", "tneg", "cpos", "cneg", "ablat")]
q <- function(expr) {
   w <- character()
   r <- tryCatch(withCallingHandlers(expr, warning=function(c) { w <<- c(w, conditionMessage(c)); invokeRestart("muffleWarning") }),
                 error=function(c) list(error=conditionMessage(c)))
   if (!is.null(r$error)) return(list(error=r$error))
   list(beta=num(r$beta)[1], se=num(r$se)[1], ci.lb=num(r$ci.lb)[1], ci.ub=num(r$ci.ub)[1], level=r$level, method=r$method,
        add=num(r$add), correct=r$correct, warnings=I(w), argnames=names(as.list(r$call))[-1])
}
r1 <- rma(measure="OR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=d, meth="DL", ad=0.25, to="all")
r2 <- rma.mh(ai=tpos, bi=tneg, ci=cpos, di=cneg, data=d, lev=90)
r3 <- rma.peto(ai=tpos, bi=tneg, ci=cpos, di=cneg, data=d)
r4 <- rma(yi, vi, data=e, method="DL")
upd <- list(
   base      = q(r1),
   meth      = q(update(r1, meth="FE")),
   method    = q(update(r1, method="FE")),
   ad        = q(update(r1, ad=0.1)),
   add_lev   = q(update(r1, add=0.1, lev=90)),
   t         = q(update(r1, t="only0")),
   lev_twice = q(update(update(r1, lev=90), lev=80)),
   dig_meas  = q(update(r1, meas="RR", dig=3)),
   mh_base   = q(r2),
   mh_level  = q(update(r2, level=99)),
   mh_corr   = q(update(r2, corr=FALSE)),
   mh_c      = q(update(r2, c=FALSE)),
   mh_zz     = q(update(r2, zz=1)),
   peto_lev  = q(update(r3, lev=90)),
   peto_d    = q(update(r3, d=3)),
   yv_lev    = q(update(r4, lev=90, meth="HE")),
   yv_v      = q(update(r4, v=TRUE)),
   yv_w      = q(update(r4, w=1/vi)))
w9 <- rep(1, 13)
amb <- list(
   meas_me   = q(rma(meas="RR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=d, me="FE")),
   wei_weigh = q(rma(yi, vi, wei=w9, weigh=w9, data=e)),
   x_n       = q(rma(measure="PLO", x=tpos, n=tpos+tneg, data=d)),
   n_x       = q(rma(measure="PLO", n=tpos+tneg, x=tpos, data=d)),
   glmm_x_n  = q(rma.glmm(measure="PLO", x=tpos, n=tpos+tneg, data=d)),
   t_s       = q(rma(yi, vi, data=e, t="z", s=1:13)),
   s_t       = q(rma(yi, vi, data=e, s=1:13, t="z")),
   lev_le    = q(rma(yi, vi, data=e, lev=90, le=80)),
   m_alone   = q(rma(yi, vi, data=e, m="DL")),
   mh_d_dr   = q(rma.mh(ai=tpos, bi=tneg, ci=cpos, di=cneg, data=d, d=1, dr=FALSE)),
   mh_n_x    = q(rma.mh(ai=tpos, bi=tneg, ci=cpos, di=cneg, data=d, n=1, x=2)),
   mh_le_lev = q(rma.mh(ai=tpos, bi=tneg, ci=cpos, di=cneg, data=d, le=90, lev=80)),
   peto_s    = q(rma.peto(ai=tpos, bi=tneg, ci=cpos, di=cneg, data=d, s=1:13, n=3)),
   mv_r_s    = q(rma.mv(yi, vi, data=e, r = ~ 1 | trial, s="CS")),
   mv_t_te   = q(rma.mv(yi, vi, data=e, random = ~ 1 | trial, te="t", t=1)))
extra <- list(
   mh_one    = q(rma.mh(ai=tpos, bi=tneg, ci=cpos, di=cneg, data=d, zz=1)),
   mh_two    = q(rma.mh(ai=tpos, bi=tneg, ci=cpos, di=cneg, data=d, zz=1, qq=2)),
   peto_one  = q(rma.peto(ai=tpos, bi=tneg, ci=cpos, di=cneg, data=d, zz=1)),
   peto_two  = q(rma.peto(ai=tpos, bi=tneg, ci=cpos, di=cneg, data=d, zz=1, qq=2)),
   escalc_one = { w <- character(); withCallingHandlers(escalc(measure="RR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=d, zz=1),
                     warning=function(c) { w <<- c(w, conditionMessage(c)); invokeRestart("muffleWarning") }); list(warnings=I(w)) },
   escalc_two = { w <- character(); withCallingHandlers(escalc(measure="RR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=d, zz=1, qq=2),
                     warning=function(c) { w <<- c(w, conditionMessage(c)); invokeRestart("muffleWarning") }); list(warnings=I(w)) })
formals5 <- lapply(c(rma_uni="rma.uni", rma_mh="rma.mh", rma_peto="rma.peto", rma_glmm="rma.glmm", rma_mv="rma.mv"),
                   function(f) setdiff(names(formals(f)), "..."))
bcg <- as.list(d)

out <- list(inf=inf, verbose=verbose, na=na, mv=mv, control=control, upd=upd, amb=amb, extra=extra, formals=formals5, bcg=bcg,
            data=list(yi=num(e2$yi), vi=num(e2$vi), ablat=e2$ablat, yi_full=num(e$yi)),
            slab=paste(e$author, e$year))
writeLines(toJSON(out, auto_unbox=TRUE, digits=NA, null="null", na="null", pretty=TRUE), "pyfix6.json")
