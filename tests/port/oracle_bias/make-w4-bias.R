.libPaths(c(Sys.getenv("ORACLE_LIB"), .libPaths()))
suppressMessages(library(metafor)); stopifnot(as.character(packageVersion("metafor")) == "5.3.4")
suppressMessages(library(jsonlite)); suppressMessages(library(pbapply))
# W4 group "bias": trimfill, regtest, ranktest, fsn, tes, hc, hettest, vif.  Each case = one spec (inputs) + R's result.
num <- function(x) if (is.null(x)) NULL else unname(as.numeric(x))
ctl <- list(threshold=1e-12, maxiter=1000)

# ---------------- datasets (inputs are stored in the JSON) ----------------
egg <- escalc(measure="OR", ai=ai, n1i=n1i, ci=ci, n2i=n2i, data=dat.egger2001)
bcg <- escalc(measure="RR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg)
DS <- list(
  bcg = list(yi=bcg$yi, vi=bcg$vi, ni=dat.bcg$tpos+dat.bcg$tneg+dat.bcg$cpos+dat.bcg$cneg, mods=list(ablat=dat.bcg$ablat, year=dat.bcg$year)),
  egger = list(yi=egg$yi, vi=egg$vi, ni=dat.egger2001$n1i+dat.egger2001$n2i, mods=list(year=dat.egger2001$year)),
  hack = list(yi=dat.hackshaw1998$yi, vi=dat.hackshaw1998$vi, ni=dat.hackshaw1998$cases, mods=list(year=dat.hackshaw1998$year)),
  bd = list(yi=dat.bangertdrowns2004$yi, vi=dat.bangertdrowns2004$vi, ni=dat.bangertdrowns2004$ni,
            mods=list(length=dat.bangertdrowns2004$length, grade=dat.bangertdrowns2004$grade)),
  raud = list(yi=dat.raudenbush1985$yi, vi=dat.raudenbush1985$vi, ni=dat.raudenbush1985$n1i+dat.raudenbush1985$n2i,
              mods=list(weeks=dat.raudenbush1985$weeks)),
  hine = local({ e <- escalc(measure="OR", ai=ai, n1i=n1i, ci=ci, n2i=n2i, data=dat.hine1989); list(yi=e$yi, vi=e$vi, ni=e$vi*0+dat.hine1989$n1i+dat.hine1989$n2i, mods=list(src=seq_len(6))) }),
  mol = local({ e <- escalc(measure="ZCOR", ri=ri, ni=ni, data=dat.molloy2014); list(yi=e$yi, vi=e$vi, ni=dat.molloy2014$ni, mods=list(meanage=dat.molloy2014$meanage)) })
)
DS$bd_small <- list(yi=DS$bd$yi[1:12], vi=DS$bd$vi[1:12], ni=DS$bd$ni[1:12], mods=lapply(DS$bd$mods, function(z) z[1:12]))
DS$bcg_na <- DS$bcg; DS$bcg_na$yi[3] <- NA; DS$bcg_na$ni[5] <- NA
DS$tiny2 <- list(yi=c(0.2, 0.5), vi=c(0.04, 0.09), ni=c(30, 40), mods=list(z=c(1,2)))
DS$one <- list(yi=0.3, vi=0.05, ni=30, mods=list(z=1))
DS$zero_vi <- list(yi=c(0.2, 0.4, 0.1, 0.6), vi=c(0.04, 0, 0.05, 0.02), ni=c(30,40,50,60), mods=list(z=c(1,2,3,4)))
DS$tied <- list(yi=c(0.1,0.1,0.3,0.3,0.5,0.2,0.2,0.4,-0.1,0.6), vi=c(0.05,0.05,0.04,0.04,0.09,0.06,0.03,0.03,0.08,0.07), ni=c(20,20,25,25,30,22,28,28,18,26), mods=list(z=1:10))

# ---------------- model builder ----------------
mkmodel <- function(D, m) {
  a <- list(yi=D$yi, vi=D$vi, method=m$method, control=ctl)
  if (!is.null(m$ni)) a$ni <- D$ni
  if (!is.null(m$mods)) a$mods <- do.call(cbind, D$mods[m$mods])
  for (n in c("test", "weighted", "level", "tau2")) if (!is.null(m[[n]])) a[[n]] <- m[[n]]
  if (!is.null(m$weights)) a$weights <- if (identical(m$weights, "vi")) 1/D$vi else m$weights
  if (identical(m$fn, "rma.mh") || identical(m$fn, "rma.peto")) stop("not here")
  do.call(rma, a)
}
M <- function(method="REML", ...) c(list(method=method), list(...))

# ---------------- extractors ----------------
fitout <- function(f) list(k=f$k, beta=num(f$beta), se=num(f$se), zval=num(f$zval), pval=num(f$pval), ci.lb=num(f$ci.lb), ci.ub=num(f$ci.ub),
                           tau2=num(f$tau2), QE=num(f$QE), I2=num(f$I2), H2=num(f$H2))
ex <- list(
  trimfill = function(r) c(list(k0=r$k0, se.k0=r$se.k0, side=r$side, k0.est=r$k0.est, p.k0=num(r$p.k0), k.all=r$k.all, fill=r$fill,
                                yi=num(r$yi.f), vi=num(r$vi.f), ids=num(r$ids), slab=as.character(r$slab)), fitout(r)),
  regtest = function(r) list(model=r$model, predictor=r$predictor, zval=num(r$zval), pval=num(r$pval), dfs=num(r$dfs), ddf=num(r$ddf),
                             method=if (is.null(r$method)) NULL else r$method, est=num(r$est), ci.lb=num(r$ci.lb), ci.ub=num(r$ci.ub),
                             fit.beta=if (r$model=="rma") num(r$fit$beta) else num(coef(r$fit)),
                             fit.se=if (r$model=="rma") num(r$fit$se) else num(summary(r$fit)$coefficients[,2]),
                             fit.tau2=if (r$model=="rma") num(r$fit$tau2) else NULL),
  ranktest = function(r) list(tau=num(r$tau), pval=num(r$pval)),
  fsn = function(r) list(type=r$type, fsnum=num(r$fsnum), est=num(r$est), tau2=num(r$tau2), meanes=num(r$meanes), pval=num(r$pval), alpha=r$alpha,
                         target=num(r$target), method=if (is.na(r$method)) NULL else r$method, est.fsn=num(r$est.fsn), tau2.fsn=num(r$tau2.fsn),
                         pval.fsn=num(r$pval.fsn), ub.sign=r$ub.sign),
  tes = function(r) list(k=r$k, O=r$O, E=num(r$E), OEratio=num(r$OEratio), test=r$test, X2=num(r$X2), pval=num(r$pval), power=num(r$power),
                         sig=as.logical(r$sig), theta=num(r$theta), theta.lim=num(r$theta.lim), tes.alternative=r$tes.alternative, tes.alpha=r$tes.alpha),
  hc = function(r) list(beta=num(r$beta), se=num(r$se), ci.lb=num(r$ci.lb), ci.ub=num(r$ci.ub), beta.rma=num(r$beta.rma), se.rma=num(r$se.rma),
                        ci.lb.rma=num(r$ci.lb.rma), ci.ub.rma=num(r$ci.ub.rma), method=r$method, method.rma=r$method.rma, tau2=num(r$tau2), tau2.rma=num(r$tau2.rma)),
  hettest = function(r) list(statistic=num(r$statistic), df=num(r$df), pval=num(r$pval), method=r$method, test=r$test, boot=as.logical(r$boot), iter=r$iter,
                             tau2i=num(r$tau2i), se.tau2i=num(r$se.tau2i),
                             statistic.boot=if (is.null(r$statistic.boot)) NULL else lapply(seq_len(ncol(r$statistic.boot)), function(j) num(r$statistic.boot[,j]))),
  vif = function(r) {
    one <- function(v) list(spec=lapply(v$vif, function(z) as.character(z$spec)), coefs=sapply(v$vif, function(z) as.character(z$coefs)), coefname=sapply(v$vif, function(z) as.character(z$coefname)),
                            m=num(sapply(v$vif, function(z) z$m)), vif=num(sapply(v$vif, function(z) z$vif)), sif=num(sapply(v$vif, function(z) z$sif)),
                            names=names(v$vif), bttspec=if (is.null(v$bttspec)) NULL else v$bttspec, attspec=if (is.null(v$attspec)) NULL else v$attspec,
                            table.est=if (is.null(v$table)) NULL else num(v$table$estimate), table.se=if (is.null(v$table)) NULL else num(v$table$se))
    if (!is.null(r$alpha)) list(beta=one(r$beta), alpha=one(r$alpha)) else one(r)
  }
)

neg <- function(x) -x
# ---------------- dispatcher ----------------
build_x <- function(s) {
  D <- DS[[s$ds]]
  if (is.null(s$model)) return(D$yi)
  mkmodel(D, s$model)
}
exec <- function(s) {
  D <- DS[[s$ds]]
  x <- build_x(s)
  a <- if (is.null(s$args)) list() else s$args
  raw <- !is.null(s$raw) && s$raw
  if (is.null(s$model) || raw) {
    if (is.null(s$model)) {
      r <- if (!is.null(s$sei)) list(sei=sqrt(D$vi)) else list(vi=D$vi)
      if (identical(s$fn, "regtest") || (!is.null(s$ni) && s$ni)) r$ni <- D$ni
      if (identical(s$fn, "fsn") && !is.null(s$vi1)) r <- list(vi=s$vi1)
      if (identical(s$fn, "fsn") && !is.null(s$novi)) r <- list()
      if (identical(s$fn, "tes") && !is.null(s$theta_vec)) a$theta <- if (identical(s$theta_vec, "wmean")) rep(sum(D$yi/D$vi)/sum(1/D$vi), length(D$yi)) else s$theta_vec
      a <- c(r, a)
    }
  }
  if (!is.null(s$model) && identical(s$fn, "regtest") && !is.null(s$model_ni)) a$ni <- D$ni
  fn <- get(s$fn)
  if (identical(s$fn, "hc") && is.character(a$transf)) a$transf <- get(a$transf)
  res <- do.call(fn, c(list(x), a))
  res
}
cases <- list(); timeouts <- character()
add <- function(id, fn, ds, model=NULL, args=NULL, ..., extract=NULL) {
  s <- c(list(id=id, fn=fn, ds=ds, model=model, args=args), list(...))
  cat(format(Sys.time(), "%H:%M:%S"), id, "\n", file=stderr())
  warns <- character(); err <- NULL; out <- NULL
  res <- withCallingHandlers(tryCatch({ setTimeLimit(elapsed=40, transient=TRUE); exec(s) }, error=function(e) { err <<- conditionMessage(e); NULL }),
                             warning=function(w) { warns <<- c(warns, conditionMessage(w)); invokeRestart("muffleWarning") })
  if (!is.null(err) && grepl("time limit", err)) { timeouts <<- c(timeouts, id); return(invisible(NULL)) }
  if (!is.null(res)) out <- ex[[if (is.null(extract)) fn else extract]](res)
  cases[[length(cases)+1]] <<- list(id=id, fn=fn, ds=ds, model=model, args=args, extra=list(...), list_args=names(Filter(is.list, as.list(args))), error=err, warnings=warns, out=out)
  invisible(res)
}

dsets <- c("bcg", "egger", "hack", "bd", "raud", "hine", "mol")
# ===================== trimfill =====================
for (d in dsets) for (est in c("L0", "R0", "Q0")) for (sd in c("none", "left", "right")) {
  a <- list(estimator=est); if (sd != "none") a$side <- sd
  add(paste0("tf-", d, "-", est, "-", sd), "trimfill", d, M("REML"), a)
}
for (m in c("FE", "DL", "ML", "HE", "PM", "EB")) for (d in c("bcg", "hack", "egger"))
  add(paste0("tf-method-", m, "-", d), "trimfill", d, M(m))
add("tf-knha-dots", "trimfill", "hack", M("REML"), list(test="knha"))
add("tf-level-dots", "trimfill", "hack", M("REML"), list(level=90))
add("tf-weighted-FALSE", "trimfill", "hack", M("REML", weighted=FALSE))
add("tf-tau2fix", "trimfill", "hack", M("REML", tau2=0.05))
add("tf-ilim", "trimfill", "hack", M("REML"), list(side="left", ilim=c(-0.2, 0.9)))
add("tf-ilim-unsorted", "trimfill", "hack", M("REML"), list(side="left", ilim=c(0.9, -0.2)))
add("tf-ilim-badlen", "trimfill", "hack", M("REML"), list(side="left", ilim=c(0.9, -0.2, 1)))
add("tf-custom-weights", "trimfill", "hack", M("REML", weights="vi"))
add("tf-maxiter-1", "trimfill", "hack", M("REML"), list(side="left", maxiter=1))
add("tf-bad-estimator", "trimfill", "hack", M("REML"), list(estimator="XX"))
add("tf-bad-side", "trimfill", "hack", M("REML"), list(side="up"))
add("tf-partial-estimator", "trimfill", "hack", M("REML"), list(estimator="R"))
add("tf-mods-error", "trimfill", "hack", M("REML", mods="year"))
add("tf-k1-error", "trimfill", "one", M("FE"))
add("tf-k2", "trimfill", "tiny2", M("FE"))
add("tf-ties", "trimfill", "tied", M("REML"))
add("tf-ties-R0", "trimfill", "tied", M("REML"), list(estimator="R0"))
add("tf-na-input", "trimfill", "bcg_na", M("REML"))
for (sd in c("left", "right")) add(paste0("tf-fe-", sd, "-hack"), "trimfill", "hack", M("FE"), list(side=sd, estimator="L0"))
# model classes R rejects


# ===================== regtest =====================
preds <- c("sei", "vi", "ni", "ninv", "sqrtni", "sqrtninv")
for (d in c("bcg", "egger", "hack", "bd", "raud")) for (p in preds) for (mdl in c("rma", "lm")) {
  add(paste0("rt-model-", d, "-", p, "-", mdl), "regtest", d, M("REML", ni=TRUE), list(predictor=p, model=mdl))
}
for (m in c("FE", "DL", "ML", "HE", "PM")) add(paste0("rt-method-", m), "regtest", "egger", M(m), list(predictor="sei"))
add("rt-knha", "regtest", "egger", M("REML", test="knha"), list(predictor="sei"))
add("rt-t", "regtest", "egger", M("REML", test="t"), list(predictor="sei", model="rma"))
add("rt-weighted-FALSE", "regtest", "egger", M("REML", weighted=FALSE), list(predictor="sei"))
add("rt-tau2fix", "regtest", "egger", M("REML", tau2=0.1), list(predictor="sei"))
add("rt-mods-sei", "regtest", "bcg", M("REML", mods="ablat"), list(predictor="sei"))
add("rt-mods-sei-lm", "regtest", "bcg", M("REML", mods="ablat"), list(predictor="sei", model="lm"))
add("rt-mods-ni", "regtest", "bcg", M("REML", mods="ablat"), list(predictor="ni"), model_ni=TRUE)
add("rt-mods-ninv", "regtest", "bcg", M("REML", mods="ablat"), list(predictor="ninv"), model_ni=TRUE)
add("rt-mods-vi-FE", "regtest", "bd", M("FE", mods=c("grade")), list(predictor="vi"))
add("rt-ni-missing-error", "regtest", "egger", M("REML"), list(predictor="ni"))
add("rt-level", "regtest", "egger", M("REML"), list(predictor="sei", level=90))
add("rt-dots-method", "regtest", "egger", M("REML"), list(predictor="sei", method="DL"))
add("rt-dots-test", "regtest", "egger", M("REML"), list(predictor="sei", test="t"))
add("rt-bad-predictor", "regtest", "egger", M("REML"), list(predictor="wi"))
add("rt-bad-model", "regtest", "egger", M("REML"), list(model="rma.alt"))
add("rt-lni-partial", "regtest", "egger", M("REML", ni=TRUE), list(predictor="sqrtn"))
for (p in c("sei", "vi", "ni", "ninv", "sqrtni", "sqrtninv")) for (mdl in c("rma", "lm"))
  add(paste0("rt-raw-hack-", p, "-", mdl), "regtest", "hack", NULL, list(predictor=p, model=mdl))
add("rt-raw-sei-arg", "regtest", "hack", NULL, list(), sei=TRUE)
add("rt-raw-na", "regtest", "bcg_na", NULL, list(predictor="ni"))
add("rt-raw-rank-error", "regtest", "tiny2", NULL, list(predictor="sei"))
add("rt-raw-level", "regtest", "hack", NULL, list(level=90))
add("rt-raw-dots-method", "regtest", "hack", NULL, list(method="DL"))
add("rt-raw-novi", "regtest", "hack", NULL, list(), novi=TRUE)

# ===================== ranktest =====================
for (d in c("bcg", "egger", "hack", "bd", "raud", "hine", "mol")) {
  add(paste0("rk-model-", d), "ranktest", d, M("REML"))
  add(paste0("rk-raw-", d), "ranktest", d, NULL, list())
  add(paste0("rk-raw-nonexact-", d), "ranktest", d, NULL, list(exact=FALSE))
}
for (m in c("FE", "DL")) add(paste0("rk-model-", m), "ranktest", "hack", M(m))
add("rk-model-exactFALSE", "ranktest", "hack", M("REML"), list(exact=FALSE))
add("rk-ties", "ranktest", "tied", NULL, list())
add("rk-ties-model", "ranktest", "tied", M("FE"))
add("rk-ties-nonexact", "ranktest", "tied", NULL, list(exact=FALSE))
add("rk-sei", "ranktest", "hack", NULL, list(), sei=TRUE)
add("rk-na", "ranktest", "bcg_na", NULL, list())
add("rk-mods-error", "ranktest", "bcg", M("REML", mods="ablat"))
add("rk-novi-error", "ranktest", "hack", NULL, list(), novi=TRUE)
add("rk-large", "ranktest", "bd", NULL, list(exact=TRUE))
add("rk-k2", "ranktest", "tiny2", NULL, list())
add("rk-zerovi", "ranktest", "zero_vi", NULL, list())
add("rk-tiny-k4-ties", "ranktest", "zero_vi", NULL, list(exact=FALSE))

# ===================== fsn =====================
for (d in c("bcg", "egger", "hack", "bd", "raud", "mol")) {
  add(paste0("fsn-rosenthal-", d), "fsn", d, NULL, list(type="Rosenthal"))
  add(paste0("fsn-rosenthal-fisher-", d), "fsn", d, NULL, list(type="Rosenthal", pool="fisher"))
  add(paste0("fsn-orwin-", d), "fsn", d, NULL, list(type="Orwin"))
  add(paste0("fsn-orwin-target-", d), "fsn", d, NULL, list(type="Orwin", target=0.05))
  add(paste0("fsn-rosenberg-", d), "fsn", d, NULL, list(type="Rosenberg"))
  add(paste0("fsn-binomial-", d), "fsn", d, NULL, list(type="Binomial"))
}
for (d in c("hack", "egger", "bd")) {
  for (m in c("REML", "DL", "FE", "ML", "HE")) add(paste0("fsn-general-", m, "-", d), "fsn", d, NULL, list(type="General", method=m, exact=TRUE))
  add(paste0("fsn-general-approx-", d), "fsn", d, NULL, list(type="General", exact=FALSE))
  add(paste0("fsn-general-target-", d), "fsn", d, NULL, list(type="General", target=0.05, exact=TRUE))
  add(paste0("fsn-general-target-approx-", d), "fsn", d, NULL, list(type="General", target=0.05, exact=FALSE))
  add(paste0("fsn-general-weightedF-", d), "fsn", d, NULL, list(type="General", weighted=FALSE, exact=TRUE))
  add(paste0("fsn-general-mumiss-", d), "fsn", d, NULL, list(type="General", mumiss=-0.05, exact=TRUE))
  add(paste0("fsn-general-mumiss-approx-", d), "fsn", d, NULL, list(type="General", mumiss=-0.05, exact=FALSE))
  add(paste0("fsn-general-tau2fix-", d), "fsn", d, NULL, list(type="General", tau2=0.02, exact=TRUE))
  add(paste0("fsn-general-ttest-", d), "fsn", d, NULL, list(type="General", test="t"))
  add(paste0("fsn-model-", d), "fsn", d, M("REML"))
}
add("fsn-model-DL", "fsn", "hack", M("DL"))
add("fsn-model-FE", "fsn", "hack", M("FE"))
add("fsn-model-knha", "fsn", "hack", M("REML", test="knha"))
add("fsn-model-weightedF", "fsn", "hack", M("REML", weighted=FALSE))
add("fsn-model-tau2fix", "fsn", "hack", M("REML", tau2=0.02))
add("fsn-model-type-warn", "fsn", "hack", M("REML"), list(type="Rosenthal"))
add("fsn-model-mods-error", "fsn", "hack", M("REML", mods="year"))
add("fsn-model-customweights", "fsn", "hack", M("REML", weights="vi"))
add("fsn-model-target", "fsn", "hack", M("REML"), list(target=0.1))
add("fsn-orwin-novi", "fsn", "hack", NULL, list(type="Orwin"), novi=TRUE)
add("fsn-orwin-weightedT", "fsn", "hack", NULL, list(type="Orwin", weighted=TRUE))
add("fsn-orwin-weightedF", "fsn", "hack", NULL, list(type="Orwin", weighted=FALSE))
add("fsn-orwin-weightedT-novi", "fsn", "hack", NULL, list(type="Orwin", weighted=TRUE), novi=TRUE)
add("fsn-orwin-target0", "fsn", "hack", NULL, list(type="Orwin", target=0))
add("fsn-orwin-target-neg", "fsn", "hack", NULL, list(type="Orwin", target=-0.1))
add("fsn-orwin-vi1", "fsn", "hack", NULL, list(type="Orwin"), vi1=1)
add("fsn-rosenthal-novi-error", "fsn", "hack", NULL, list(type="Rosenthal"), novi=TRUE)
add("fsn-alpha-0.01", "fsn", "hack", NULL, list(type="Rosenthal", alpha=0.01))
add("fsn-rosenberg-alpha", "fsn", "hack", NULL, list(type="Rosenberg", alpha=0.01))
add("fsn-binomial-alpha", "fsn", "hack", NULL, list(type="Binomial", alpha=0.01))
add("fsn-general-alpha", "fsn", "hack", NULL, list(type="General", alpha=0.01, exact=TRUE))
add("fsn-type-partial", "fsn", "hack", NULL, list(type="rosenb"))
add("fsn-type-bad", "fsn", "hack", NULL, list(type="zzz"))
add("fsn-type-gen-lower", "fsn", "hack", NULL, list(type="gen"))
add("fsn-k1", "fsn", "one", NULL, list())
add("fsn-nonpos-vi", "fsn", "zero_vi", NULL, list())
add("fsn-na", "fsn", "bcg_na", NULL, list())
add("fsn-sei", "fsn", "hack", NULL, list(), sei=TRUE)
add("fsn-nonsig", "fsn", "bcg", NULL, list(type="General", exact=TRUE))
add("fsn-nonsig-rosenthal", "fsn", "raud", NULL, list(type="Rosenthal"))
add("fsn-nonsig-binomial", "fsn", "raud", NULL, list(type="Binomial"))
add("fsn-fisher-alpha", "fsn", "bcg", NULL, list(type="Rosenthal", pool="fisher", alpha=0.01))
add("fsn-fisher-ci", "fsn", "bcg", NULL, list(type="Rosenthal", pool="Fisher"))
add("fsn-fisher-bad", "fsn", "bcg", NULL, list(type="Rosenthal", pool="zzz"))
add("fsn-interval", "fsn", "hack", NULL, list(type="General", interval=c(0, 5000), exact=TRUE))
add("fsn-maxint", "fsn", "hack", NULL, list(type="General", maxint=50, exact=FALSE))

# ===================== tes =====================
for (d in c("bcg", "egger", "hack", "bd", "raud")) {
  for (alt in c("two.sided", "greater", "less")) {
    add(paste0("tes-raw-", d, "-", alt), "tes", d, NULL, list(alternative=alt, progbar=FALSE))
    add(paste0("tes-raw-tau2-", d, "-", alt), "tes", d, NULL, list(alternative=alt, tau2=0.05, progbar=FALSE))
  }
  for (ta in c("two.sided", "greater", "less")) add(paste0("tes-tesalt-", d, "-", ta), "tes", d, NULL, list(tes.alternative=ta, progbar=FALSE))
  for (tt in c("chi2", "binom", if (d %in% c("bcg", "egger", "raud")) "exact")) add(paste0("tes-test-", d, "-", tt), "tes", d, NULL, list(test=tt, progbar=FALSE))
  add(paste0("tes-model-", d), "tes", d, M("REML"), list(progbar=FALSE))
  add(paste0("tes-model-FE-", d), "tes", d, M("FE"), list(progbar=FALSE))
  add(paste0("tes-model-tau0-", d), "tes", d, M("DL"), list(progbar=FALSE))
}
add("tes-H0", "tes", "hack", NULL, list(H0=0.1, progbar=FALSE))
add("tes-H0-less", "tes", "hack", NULL, list(H0=0.1, alternative="less", progbar=FALSE))
add("tes-alpha", "tes", "hack", NULL, list(alpha=0.01, progbar=FALSE))
add("tes-tesalpha", "tes", "hack", NULL, list(tes.alpha=0.05, progbar=FALSE))
add("tes-theta", "tes", "hack", NULL, list(theta=0.15, progbar=FALSE))
add("tes-theta-vec", "tes", "hack", NULL, list(progbar=FALSE), theta_vec="wmean")
add("tes-theta-tau2", "tes", "hack", NULL, list(theta=0.15, tau2=0.03, progbar=FALSE))
add("tes-tau2-lb", "tes", "hack", NULL, list(tau2=0.0005, progbar=FALSE, tau2.lb=0.001))
add("tes-correct", "tes", "hack", NULL, list(test="chi2", correct=TRUE, progbar=FALSE))
add("tes-nofindlim", "tes", "hack", NULL, list(find.lim=FALSE, progbar=FALSE))
add("tes-sei", "tes", "hack", NULL, list(progbar=FALSE), sei=TRUE)
add("tes-model-mods", "tes", "bcg", M("REML", mods="ablat"), list(progbar=FALSE))
add("tes-model-mods-FE", "tes", "bcg", M("FE", mods="ablat"), list(progbar=FALSE))
add("tes-na", "tes", "bcg_na", NULL, list(progbar=FALSE))
add("tes-bad-alpha", "tes", "hack", NULL, list(alpha=1.5, progbar=FALSE))
add("tes-bad-H0", "tes", "hack", NULL, list(H0=c(0,1), progbar=FALSE))
add("tes-bad-theta", "tes", "hack", NULL, list(theta=c(0.1, 0.2), progbar=FALSE))
add("tes-novi", "tes", "hack", NULL, list(progbar=FALSE), novi=TRUE)
add("tes-rel.tol", "tes", "hack", NULL, list(tau2=0.05, rel.tol=1e-8, progbar=FALSE))
add("tes-large-exact-chi", "tes", "bd", NULL, list(progbar=FALSE))
add("tes-hine", "tes", "hine", NULL, list(progbar=FALSE))
add("tes-hine-tau2", "tes", "hine", NULL, list(tau2=0.1, progbar=FALSE))

# ===================== hc =====================
for (d in c("bcg", "egger", "hack", "bd", "raud", "hine", "mol")) for (m in c("REML", "DL", "FE"))
  add(paste0("hc-", d, "-", m), "hc", d, M(m))
add("hc-level", "hc", "hack", M("REML", level=90))
add("hc-transf-exp", "hc", "hack", M("REML"), list(transf="exp"))
add("hc-transf-expint", "hc", "hack", M("REML"), list(transf="transf.exp.int"))
add("hc-transf-ilogit", "hc", "mol", M("REML"), list(transf="transf.ilogit"))
add("hc-transf-ztor", "hc", "mol", M("REML"), list(transf="transf.ztor"))
add("hc-transf-neg", "hc", "bcg", M("REML"), list(transf="neg"))
add("hc-control", "hc", "hack", M("REML"), list(control=list(tol=1e-10)))
add("hc-control-maxiter", "hc", "hack", M("REML"), list(control=list(maxiter=2)))
add("hc-mods-error", "hc", "bcg", M("REML", mods="ablat"))
add("hc-k1-error", "hc", "one", M("FE"))
add("hc-k2", "hc", "tiny2", M("DL"))
add("hc-zero-vi", "hc", "zero_vi", M("DL"))
add("hc-tau0", "hc", "raud", M("DL"))
add("hc-ML", "hc", "bcg", M("ML"))
add("hc-tau2fix", "hc", "hack", M("REML", tau2=0.05))
add("hc-knha", "hc", "hack", M("REML", test="knha"))
add("hc-weighted-FALSE", "hc", "hack", M("REML", weighted=FALSE))
add("hc-custom-weights", "hc", "hack", M("REML", weights="vi"))

# ===================== hettest =====================
for (d in c("bcg", "egger", "hack", "bd", "raud", "hine", "mol")) for (m in c("REML", "ML")) {
  add(paste0("ht-", d, "-", m, "-asym"), "hettest", d, NULL, list(method=m, test=c("score", "lrt", "wald"), boot=FALSE, progbar=FALSE))
  add(paste0("ht-", d, "-", m, "-ksad"), "hettest", d, NULL, list(method=m, test=c("ksn", "ksx2", "adn", "adx2"), boot=FALSE, progbar=FALSE, seed=1))
}
add("ht-model-REML", "hettest", "hack", M("REML"), list(test=c("score", "lrt", "wald"), boot=FALSE, progbar=FALSE))
add("ht-model-ML", "hettest", "hack", M("ML"), list(test=c("score", "lrt", "wald"), boot=FALSE, progbar=FALSE))
add("ht-model-DL-warn", "hettest", "hack", M("DL"), list(test="score", boot=FALSE, progbar=FALSE))
add("ht-model-DL-method-ML-warn", "hettest", "hack", M("DL"), list(method="ML", test="score", boot=FALSE, progbar=FALSE))
add("ht-model-method-ignored", "hettest", "hack", M("REML"), list(method="ML", test="score", boot=FALSE, progbar=FALSE))
add("ht-model-mods-error", "hettest", "bcg", M("REML", mods="ablat"), list(boot=FALSE, progbar=FALSE))
add("ht-mom", "hettest", "hack", NULL, list(test=c("lrt", "wald"), mom=TRUE, boot=FALSE, progbar=FALSE))
add("ht-mom-REML-score", "hettest", "hack", NULL, list(test="score", mom=TRUE, boot=FALSE, progbar=FALSE))
add("ht-bad-method", "hettest", "hack", NULL, list(method="DL", boot=FALSE, progbar=FALSE))
add("ht-bad-test", "hettest", "hack", NULL, list(test="zzz", boot=FALSE, progbar=FALSE))
add("ht-test-upper", "hettest", "hack", NULL, list(test="SCORE", boot=FALSE, progbar=FALSE))
add("ht-k1", "hettest", "one", NULL, list(boot=FALSE, progbar=FALSE))
add("ht-k2", "hettest", "tiny2", NULL, list(test=c("score", "lrt", "wald"), boot=FALSE, progbar=FALSE))
add("ht-na", "hettest", "bcg_na", NULL, list(boot=FALSE, progbar=FALSE))
add("ht-control", "hettest", "hack", NULL, list(test=c("lrt", "wald"), boot=FALSE, progbar=FALSE, control=list(threshold=1e-6)))
add("ht-control-init", "hettest", "hack", NULL, list(test=c("lrt", "wald"), boot=FALSE, progbar=FALSE, control=list(tau2i.init=0.1)))
add("ht-control-maxiter", "hettest", "hack", NULL, list(test=c("lrt"), boot=FALSE, progbar=FALSE, control=list(maxiter=2)))
add("ht-sei", "hettest", "hack", NULL, list(boot=FALSE, progbar=FALSE), sei=TRUE)
# bootstrap p-values: depend on R's RNG; used to test the RNG port (seed 1, 50 and 200 iterations)
add("ht-boot-score-50", "hettest", "hack", NULL, list(test="score", boot=50, progbar=FALSE, seed=1))
add("ht-boot-multi-30", "hettest", "bcg", NULL, list(test=c("score", "lrt", "wald"), boot=30, progbar=FALSE, seed=42))
add("ht-boot-ksn-30", "hettest", "raud", NULL, list(test=c("ksn", "adx2"), progbar=FALSE, seed=7, boot=TRUE), iterhint=1000)
add("ht-boot-model", "hettest", "hack", M("REML"), list(test="score", boot=40, progbar=FALSE, seed=3))

# ===================== vif =====================
vifmods <- list(
  bcg2 = M("REML", mods=c("ablat", "year")), bcg2FE = M("FE", mods=c("ablat", "year")), bcg2ML = M("ML", mods=c("ablat", "year")),
  bcg2knha = M("REML", mods=c("ablat", "year"), test="knha"), bcg2DL = M("DL", mods=c("ablat", "year"))
)
for (nm in names(vifmods)) {
  add(paste0("vif-", nm), "vif", "bcg", vifmods[[nm]], list())
  add(paste0("vif-", nm, "-table"), "vif", "bcg", vifmods[[nm]], list(table=TRUE))
}
add("vif-bcg2-reestimate", "vif", "bcg", vifmods$bcg2, list(reestimate=TRUE))
add("vif-bcg2-reestimate-FE", "vif", "bcg", vifmods$bcg2FE, list(reestimate=TRUE))
add("vif-bcg2-btt", "vif", "bcg", vifmods$bcg2, list(btt=2))
add("vif-bcg2-btt-list", "vif", "bcg", vifmods$bcg2, list(btt=list(2, 3, c(2, 3))))
add("vif-bcg2-btt-intercept-error", "vif", "bcg", vifmods$bcg2, list(btt=1))
add("vif-bcg2-intercept", "vif", "bcg", vifmods$bcg2, list(intercept=TRUE))
add("vif-bcg2-intercept-btt", "vif", "bcg", vifmods$bcg2, list(intercept=TRUE, btt=1))
add("vif-bcg2-btt-names", "vif", "bcg", vifmods$bcg2, list(btt=c("ablat", "year")))
add("vif-bcg2-btt-names-fixed", "vif", "bcg", vifmods$bcg2, list(btt=c("ablat", "year"), fixed=TRUE))
add("vif-bcg2-btt-regex", "vif", "bcg", vifmods$bcg2, list(btt="abl"))
add("vif-bcg2-sim-skipped-att-error", "vif", "bcg", vifmods$bcg2, list(att=2))
add("vif-intonly-error", "vif", "bcg", M("REML"), list())
add("vif-single-mod", "vif", "bcg", M("REML", mods="ablat"), list())
add("vif-single-mod-table", "vif", "bcg", M("REML", mods="ablat"), list(table=TRUE))
add("vif-bd3", "vif", "bd", M("REML", mods=c("length", "grade")), list())
add("vif-bd3-reestimate", "vif", "bd", M("REML", mods=c("length", "grade")), list(reestimate=TRUE))
add("vif-bd3-reestimate-btt", "vif", "bd", M("REML", mods=c("length", "grade")), list(reestimate=TRUE, btt=list(2, 3)))
add("vif-bd3-btt-intercept-reest", "vif", "bd", M("REML", mods=c("length", "grade")), list(reestimate=TRUE, intercept=TRUE))
add("vif-sim-bad", "vif", "bcg", vifmods$bcg2, list(sim=1))
add("vif-digits", "vif", "bcg", vifmods$bcg2, list(digits=2))
# rma.mv and rma.ls handled below (need extra builders)
cat("uni/raw cases:", length(cases), "\n")

# ---- rma.mv and rma.ls inputs for vif ----
kon <- dat.konstantopoulos2011
kon$yearc <- kon$year - mean(kon$year)
mvfit <- rma.mv(yi, vi, mods=~yearc, random=~1|district/school, data=kon, method="REML")
mvfit2 <- rma.mv(yi, vi, mods=~yearc + I(yearc^2), random=~1|district/school, data=kon, method="REML")
mvfit3 <- rma.mv(yi, vi, mods=~yearc + I(yearc^2), random=~1|district/school, data=kon, method="ML")
mvsp <- function(f, label) {
  tryCatch({
    list(label=label, beta=num(f$beta), vb=num(f$vb), p=f$p, intercept=f$intercept, X=lapply(seq_len(ncol(f$X)), function(j) num(f$X[,j])),
         colnames=colnames(f$X), sigma2=num(f$sigma2), tau2=num(f$tau2))}, error=function(e) NULL)
}
for (nm in c("mv1", "mv2", "mv2ml")) {
  f <- switch(nm, mv1=mvfit, mv2=mvfit2, mv2ml=mvfit3)
  for (opt in list(list(), list(table=TRUE), list(reestimate=TRUE), list(btt=list(2,3)), list(btt=c(2,3), reestimate=TRUE), list(intercept=TRUE))) {
    if (nm == "mv1" && !is.null(opt$btt)) next
    w <- character(); err <- NULL; out <- NULL
    r <- withCallingHandlers(tryCatch(do.call(vif, c(list(f), opt)), error=function(e) { err <<- conditionMessage(e); NULL }),
                             warning=function(w1) { w <<- c(w, conditionMessage(w1)); invokeRestart("muffleWarning") })
    if (!is.null(r)) out <- ex$vif(r)
    cases[[length(cases)+1]] <- list(id=paste0("vif-", nm, "-", paste(names(opt), unlist(lapply(opt, function(z) paste0(if (is.list(z)) "L" else "", paste(unlist(z), collapse="_")))), sep="=", collapse=",")), fn="vif", ds="kon", model=list(kind=nm),
                                     args=opt, extra=list(), list_args=names(Filter(is.list, opt)), error=err, warnings=w, out=out)
  }
}
rmv_inputs <- list(yi=num(kon$yi), vi=num(kon$vi), district=kon$district, school=kon$school, year=num(kon$year), yearc=num(kon$yearc))
# rma.ls
ls1 <- rma(DS$bcg$yi, DS$bcg$vi, mods=cbind(ablat=DS$bcg$mods$ablat, year=DS$bcg$mods$year), scale=cbind(ablat=DS$bcg$mods$ablat), method="REML", control=ctl)
ls2 <- rma(DS$bcg$yi, DS$bcg$vi, mods=cbind(ablat=DS$bcg$mods$ablat), scale=cbind(ablat=DS$bcg$mods$ablat, year=DS$bcg$mods$year), method="REML", control=ctl)
for (nm in c("ls1", "ls2")) {
  f <- get(nm)
  for (opt in list(list(), list(table=TRUE), list(reestimate=TRUE), list(att=list(2)))) {
    w <- character(); err <- NULL; out <- NULL
    r <- withCallingHandlers(tryCatch(do.call(vif, c(list(f), opt)), error=function(e) { err <<- conditionMessage(e); NULL }),
                             warning=function(w1) { w <<- c(w, conditionMessage(w1)); invokeRestart("muffleWarning") })
    if (!is.null(r)) out <- ex$vif(r)
    cases[[length(cases)+1]] <- list(id=paste0("vif-", nm, "-", paste(names(opt), unlist(lapply(opt, function(z) paste0(if (is.list(z)) "L" else "", paste(unlist(z), collapse="_")))), sep="=", collapse=",")), fn="vif", ds="bcg",
                                     model=list(kind=nm), args=opt, extra=list(), list_args=names(Filter(is.list, opt)), error=err, warnings=w, out=out)
  }
}
# rma.mh / rma.peto
mh <- rma.mh(ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg)
r <- tryCatch(vif(mh), error=function(e) conditionMessage(e))
cases[[length(cases)+1]] <- list(id="vif-rma.mh-error", fn="vif", ds="bcg", model=list(kind="mh"), args=list(), extra=list(), error=if (is.character(r)) r else NULL, warnings=character(), out=NULL)
pt <- rma.peto(ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg)
r <- tryCatch(vif(pt), error=function(e) conditionMessage(e))
cases[[length(cases)+1]] <- list(id="vif-rma.peto-error", fn="vif", ds="bcg", model=list(kind="peto"), args=list(), extra=list(), error=if (is.character(r)) r else NULL, warnings=character(), out=NULL)
# also: ranktest/regtest/trimfill/fsn/hc/tes/hettest on rma.mh and rma.peto objects (cheap)
fm <- function(f, ...) f
for (nm in c("mh", "peto")) {
  mod <- if (nm == "mh") mh else pt
  for (fn in c("regtest", "ranktest", "trimfill", "fsn", "hc", "tes", "hettest")) {
    w <- character(); err <- NULL; out <- NULL
    r <- withCallingHandlers(tryCatch(do.call(fn, c(list(mod), if (fn == "regtest") list() else list())), error=function(e) { err <<- conditionMessage(e); NULL }),
                             warning=function(w1) { w <<- c(w, conditionMessage(w1)); invokeRestart("muffleWarning") })
    if (!is.null(r)) out <- tryCatch(ex[[fn]](r), error=function(e) NULL)
    cases[[length(cases)+1]] <- list(id=paste0(fn, "-rma.", nm), fn=fn, ds="bcg", model=list(kind=nm), args=list(), extra=list(), error=err, warnings=w, out=out)
  }
}
# as.data.frame.vif.rma
asdf <- function(f, opt) { r <- do.call(vif, c(list(f), opt)); d <- as.data.frame(r); list(cols=names(d), spec=if (is.null(d$spec)) NULL else as.character(d$spec),
  coefs=as.character(d$coefs), m=num(d$m), vif=num(d$vif), sif=num(d$sif), rownames=rownames(d)) }
bcgf <- rma(DS$bcg$yi, DS$bcg$vi, mods=cbind(ablat=DS$bcg$mods$ablat, year=DS$bcg$mods$year), method="REML", control=ctl)
asdfs <- list(`default`=asdf(bcgf, list()), `btt=2`=asdf(bcgf, list(btt=2)), `btt=names`=asdf(bcgf, list(btt=c("ablat","year"))), `btt=list`=asdf(bcgf, list(btt=list(2,3,c(2,3)))),
              `intercept`=asdf(bcgf, list(intercept=TRUE)), `reestimate`=asdf(bcgf, list(reestimate=TRUE)))

write_json(list(meta=list(R=R.version.string, metafor=as.character(packageVersion("metafor")), slice="W4-bias",
                          control=ctl, datasets=DS, kon=rmv_inputs, timeouts=timeouts),
                cases=cases, as_data_frame_vif=asdfs),
           "planning/w4/oracle-w4-bias.json", auto_unbox=TRUE, digits=NA, na="null", pretty=FALSE, null="null")
cat("total cases:", length(cases), " errors:", sum(sapply(cases, function(z) !is.null(z$error))), "\n")
