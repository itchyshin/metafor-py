# Oracle for test_pyfix7.py in the folder above (metafor 5.3-4).
#   (1) Text of the 'Extra argument' warning of rma(), with one and with two unknown names.
#   (2) options(na.action=) set before a rma.mh(), rma.peto() or rma.glmm() fit: length, NA positions and values
#       of the diagnostics under na.omit, na.exclude and na.pass; the fit under one setting and the diagnostics
#       under another; na.fail at fit time.
# Run from this folder:  ORACLE_LIB=<R library holding metafor 5.3-4> Rscript make_pyfix7.R
# Writes pyfix7.json.  Takes a few seconds.
.libPaths(c(Sys.getenv("ORACLE_LIB"), .libPaths()))
suppressMessages(library(metafor)); stopifnot(as.character(packageVersion("metafor")) == "5.3.4")
suppressMessages(library(jsonlite))
num <- function(x) { x <- as.numeric(x); ifelse(is.finite(x), x, NA) }
q <- function(expr) {
   w <- character()
   r <- tryCatch(withCallingHandlers(expr, warning=function(c) { w <<- c(w, conditionMessage(c)); invokeRestart("muffleWarning") }),
                 error=function(c) list(error=conditionMessage(c)))
   if (!is.null(r$error)) return(list(error=r$error))
   list(beta=num(r$beta), se=num(r$se), k=r$k, k_f=r$k.f, warnings=I(w))
}

# ---- data: 9 two-by-two tables (studies 2 and 6 incomplete), 8 pairs of rates (studies 1 and 5 incomplete) ----
tab <- data.frame(a=c(12, NA, 7, 20, 3, 9, 15, 6, 11), b=c(88, 60, 43, 180, 47, NA, 85, 54, 69),
                  c=c(18, 9, 12, 31, 5, 14, 22, 4, 19), d=c(82, 51, 38, 169, 45, 46, 78, 56, 61),
                  x=c(.2, .5, -.3, 1.1, .7, -.4, .1, .9, -.8))
rat <- data.frame(x1=c(NA, 14, 9, 30, 6, 11, 17, 8), x2=c(10, 21, 15, 41, NA, 19, 26, 5),
                  t1=c(410, 620, 390, 1500, 280, 505, 760, 330), t2=c(400, 610, 420, 1480, 300, 490, 750, 345))
yv <- data.frame(yi=c(.12, -.31, .44, .08, -.2, .51, .03), vi=c(.02, .05, .03, .04, .06, .02, .05))

# ---- (1) extra arguments of rma() ----
extra <- list(
   one    = q(rma(yi, vi, data=yv, method="DL", kn=TRUE)),
   two    = q(rma(yi, vi, data=yv, method="DL", zz=1, qq=2)),
   update = { r <- rma(yi, vi, data=yv, method="DL", level=90); q(update(r, lev=80)) })

# ---- (2) diagnostics ----
mhq <- function(r) {
   rs <- rstandard(r); rt <- rstudent(r); l1 <- leave1out(r); cu <- cumul(r)
   list(resid=num(residuals(r)), resid_rstandard=num(residuals(r, type="rstandard")),
        resid_rstudent=num(residuals(r, type="rstudent")), fitted=num(fitted(r)), weights=num(weights(r)),
        rstandard_resid=num(rs$resid), rstandard_se=num(rs$se), rstandard_z=num(rs$z),
        rstudent_resid=num(rt$resid), rstudent_se=num(rt$se), rstudent_z=num(rt$z),
        l1_estimate=num(l1$estimate), l1_Q=num(l1$Q), cumul_estimate=num(cu$estimate), cumul_se=num(cu$se))
}
glq <- function(r) list(resid=num(residuals(r)), fitted=num(fitted(r)))
fits <- list(
   mh_or   = function() rma.mh(ai=a, bi=b, ci=c, di=d, data=tab),
   mh_rd   = function() rma.mh(measure="RD", ai=a, bi=b, ci=c, di=d, data=tab, subset=-1),
   mh_irr  = function() rma.mh(measure="IRR", x1i=x1, x2i=x2, t1i=t1, t2i=t2, data=rat),
   peto    = function() rma.peto(ai=a, bi=b, ci=c, di=d, data=tab),
   glmm    = function() rma.glmm(measure="OR", ai=a, bi=b, ci=c, di=d, data=tab, model="UM.FS"),
   glmm_x  = function() rma.glmm(measure="OR", ai=a, bi=b, ci=c, di=d, mods = ~ x, data=tab, model="UM.FS"))
quant <- function(nm, r) if (startsWith(nm, "glmm")) glq(r) else mhq(r)
NAS <- c("na.omit", "na.exclude", "na.pass")
one <- function(nm, nafit, nadiag) {
   op <- options(na.action=nafit); on.exit(options(op))
   r <- suppressWarnings(fits[[nm]]())
   options(na.action=nadiag)
   c(suppressWarnings(quant(nm, r)), list(beta=num(r$beta), se=num(r$se), k=r$k, k_f=r$k.f))
}
# same[[fit]][[na]]: the setting holds for the fit and the diagnostics
same <- lapply(setNames(names(fits), names(fits)), function(nm) lapply(setNames(NAS, NAS), function(na) one(nm, na, na)))
# cross[[fit]][["A>B"]]: fitted under A, options(na.action=B) set before the diagnostics
pairs <- list(c("na.omit", "na.exclude"), c("na.omit", "na.pass"), c("na.exclude", "na.omit"),
              c("na.exclude", "na.pass"), c("na.pass", "na.omit"), c("na.pass", "na.exclude"))
cross <- lapply(setNames(names(fits), names(fits)), function(nm)
   setNames(lapply(pairs, function(p) one(nm, p[1], p[2])), sapply(pairs, paste, collapse=">")))
# na.fail at fit time, and a fit without missing values under na.fail
fail <- lapply(setNames(names(fits), names(fits)), function(nm) { op <- options(na.action="na.fail"); on.exit(options(op)); q(fits[[nm]]()) })
full <- tab[-c(2, 6), ]
okfail <- { op <- options(na.action="na.fail")
   r <- list(mh=q(rma.mh(ai=a, bi=b, ci=c, di=d, data=full)), peto=q(rma.peto(ai=a, bi=b, ci=c, di=d, data=full)),
             mh_resid=num(residuals(rma.mh(ai=a, bi=b, ci=c, di=d, data=full))))
   options(op); r }
# the diagnostics under na.fail for a fit with missing studies (fitted under na.omit)
difail <- { r <- suppressWarnings(rma.mh(ai=a, bi=b, ci=c, di=d, data=tab)); p <- suppressWarnings(rma.peto(ai=a, bi=b, ci=c, di=d, data=tab))
   op <- options(na.action="na.fail")
   e <- function(expr) tryCatch({ expr; NA_character_ }, error=function(c) conditionMessage(c))
   o <- list(mh_resid=e(residuals(r)), mh_fitted=e(fitted(r)), mh_weights=e(weights(r)), mh_rstandard=e(rstandard(r)),
             mh_rstudent=e(rstudent(r)), mh_leave1out=e(leave1out(r)), mh_cumul=e(cumul(r)),
             peto_resid=e(residuals(p)), peto_weights=e(weights(p)), peto_rstandard=e(rstandard(p)),
             peto_leave1out=e(leave1out(p)), peto_cumul=e(cumul(p)))
   options(op); o }
bad <- { op <- options(na.action="na.foo")
   o <- list(mh=q(rma.mh(ai=a, bi=b, ci=c, di=d, data=tab)), peto=q(rma.peto(ai=a, bi=b, ci=c, di=d, data=tab)),
             glmm=q(rma.glmm(measure="OR", ai=a, bi=b, ci=c, di=d, data=tab)))
   options(op); o }

out <- list(extra=extra, same=same, cross=cross, fail=fail, okfail=okfail, difail=difail, bad=bad,
            tab=as.list(tab), rat=as.list(rat), yv=as.list(yv))
writeLines(toJSON(out, auto_unbox=TRUE, digits=NA, null="null", na="null", pretty=TRUE), "pyfix7.json")
