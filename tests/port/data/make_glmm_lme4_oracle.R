# Oracle for tests/port/test_glmm_lme4.py: lme4 2.0-1 (Nelder_Mead, deriv12, glmer deviance function) with metafor 5.3-4.
# Run: Rscript make_glmm_lme4_oracle.R <out.json>   (R library with metafor 5.3-4 and lme4 first on .libPaths())
lib <- Sys.getenv("METAFOR_RLIB", "~/metafor-work/Rlib-5.3-4")
.libPaths(c(lib, .libPaths()))
suppressMessages({library(metafor); library(lme4); library(jsonlite)})
out <- list(versions=list(R=R.version.string, metafor=as.character(packageVersion("metafor")), lme4=as.character(packageVersion("lme4"))))

# 1. lme4::Nelder_Mead on plain functions
rosen <- function(x) 100 * (x[2] - x[1]^2)^2 + (1 - x[1])^2
quad4 <- function(x) sum((x - c(0.3, -1.2, 2, 0.01))^2 * c(1, 10, 0.5, 3)) + 0.1 * x[1] * x[2]
nm <- function(fn, par, lower, upper, control=list()) {
   r <- lme4::Nelder_Mead(fn, par, lower=lower, upper=upper, control=control)
   list(par=r$par, fval=r$fval, feval=r$feval, par0=par, lower=as.character(lower), upper=as.character(upper), control=control)
}
out$nm <- list(
   rosen       = nm(rosen, c(-1.2, 1), c(-Inf, -Inf), c(Inf, Inf)),
   rosen_xst   = nm(rosen, c(-1.2, 1), c(-Inf, -Inf), c(Inf, Inf), list(xst=c(0.1, 0.2), xt=c(1e-6, 1e-6))),
   rosen_bound = nm(rosen, c(0.2, 0.1), c(0, 0), c(0.5, Inf)),
   quad4       = nm(quad4, c(0, 0, 0, 0), rep(-Inf, 4), rep(Inf, 4)),
   quad4_lower = nm(quad4, c(1, 0, 1, 0.005), c(0, -Inf, 0, 0), rep(Inf, 4)),
   rosen_maxfun = tryCatch(nm(rosen, c(-1.2, 1), c(-Inf, -Inf), c(Inf, Inf), list(maxfun=30, warnOnly=TRUE)), warning=function(w) NULL))

# 2. lme4:::deriv12
x0 <- c(0.4, -0.9, 1.5, 0.2)
d <- lme4:::deriv12(quad4, x0)
out$deriv12 <- list(x=x0, gradient=d$gradient, hessian=as.vector(d$Hessian))

# 3. glmer deviance function and fit of the conditional model with approximate likelihood (CM.AL) on dat.bcg
dd <- suppressWarnings(rma.glmm(measure="OR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg, model="CM.AL", retdat=TRUE))
pts <- list(c(0.5355, -0.7138), c(0.6, -0.7), c(0.3, -0.9), c(0.5373, -0.7221), c(0.5374, -0.7221), c(1.2, -0.2), c(0.05, -0.75))
out$glmer <- list(pts=pts)
for (nq in c(1, 7)) {
   df <- glmer(dd$dat.grp ~ 0 + dd$X.fit + (1 | dd$study), offset=dd$dat.off, family=binomial, nAGQ=nq, devFunOnly=TRUE)
   e  <- environment(df)
   lp0 <- as.vector(e$lp0)
   vals <- sapply(pts, df)
   m0 <- glmer(dd$dat.grp ~ 0 + dd$X.fit + (1 | dd$study), offset=dd$dat.off, family=binomial, nAGQ=0)
   m  <- glmer(dd$dat.grp ~ 0 + dd$X.fit + (1 | dd$study), offset=dd$dat.off, family=binomial, nAGQ=nq)
   out$glmer[[paste0("nAGQ", nq)]] <- list(lp0=lp0, vals=vals, stage1_theta=m0@theta, stage1_beta=m0@beta,
      stage1_betaSD=sqrt(diag(m0@pp$unsc())), par=m@optinfo$val, feval=m@optinfo$feval, vcov=as.vector(as.matrix(vcov(m))),
      vcov_rx=as.vector(as.matrix(suppressWarnings(vcov(m, use.hessian=FALSE)))), logLik=c(logLik(m)), deviance=deviance(m))
}
write_json(out, commandArgs(TRUE)[1], digits=NA, auto_unbox=TRUE, pretty=TRUE)
