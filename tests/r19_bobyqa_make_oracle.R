# Oracle for tests/test_r19_bobyqa_*.py: every point minqa::bobyqa evaluates (R minqa 1.2.8), and the
# stage-1 (bobyqa) and stage-2 (Nelder_Mead) evaluation record of glmer() inside rma.glmm for lane case g_irr.
suppressPackageStartupMessages({library(metafor); library(jsonlite)})
rec <- function(fn, par, lower=-Inf, upper=Inf, control=list()) {
  ev <- list()
  f2 <- function(x) { v <- fn(x); ev[[length(ev)+1]] <<- c(x, v); v }
  r <- minqa::bobyqa(par, f2, lower=lower, upper=upper, control=control)
  E <- do.call(rbind, ev)
  list(par0=par, lower=rep_len(lower, length(par)), upper=rep_len(upper, length(par)), control=control,
       x=unname(E[, seq_along(par), drop=FALSE]), f=unname(E[, length(par)+1]),
       res_par=unname(r$par), fval=r$fval, feval=r$feval, ierr=r$ierr, msg=r$msg)
}
rosen <- function(x) 100*(x[2]-x[1]^2)^2 + (1-x[1])^2
fr3 <- function(x) sum((x - c(0.3, -1.2, 2))^2 * c(1, 3, 0.5)) + 0.4*x[1]*x[2] + 0.1*sin(3*x[3]) + 0.05*x[1]^4
f1 <- function(x) (x - 0.37)^2 + 0.2*x^4 + 0.3*cos(4*x)
fb <- function(x) sum((x + c(1, 2))^2) + x[1]*x[2]
cases <- list(
  one_d          = rec(f1, 1, lower=0),
  one_d_bound    = rec(function(x) (x + 0.5)^2, 1, lower=0),
  rosen_free     = rec(rosen, c(-1.2, 1)),
  rosen_box      = rec(rosen, c(-1.2, 1), lower=c(-2, -1), upper=c(0.8, 2)),
  three_d        = rec(fr3, c(1, 1, 1), lower=c(-0.5, -1, 0)),
  three_d_npt7   = rec(fr3, c(1, 1, 1), lower=c(-0.5, -1, 0), control=list(npt=7)),
  three_d_npt10  = rec(fr3, c(1, 1, 1), lower=c(-0.5, -1, 0), control=list(npt=10)),
  bound_active   = rec(fb, c(0.5, 0.5), lower=c(0, 0), upper=c(3, 3)),
  maxfun_hit     = rec(rosen, c(-1.2, 1), control=list(maxfun=30)),
  zero_start     = rec(f1, 0.001, lower=0)
)
## glmer stage 1 / stage 2 record for g_irr (data RG of lane py-predict-confint-allclasses)
d <- data.frame(x1i=c(10,8,15,3,12,7,9,20), t1i=c(100,120,150,90,110,130,95,200),
                x2i=c(5,9,6,7,4,10,8,12), t2i=c(105,115,140,100,120,125,100,190))
LOG <- new.env(); LOG$bob <- list(); LOG$nm <- list()
ob <- minqa::bobyqa
assignInNamespace("bobyqa", function(par, fn, lower=-Inf, upper=Inf, control=list(), ...) {
  p0 <- par + 0; ev <- list()
  r <- ob(par, function(x, ...) { v <- fn(x, ...); ev[[length(ev)+1]] <<- c(x, v); v }, lower=lower, upper=upper, control=control, ...)
  LOG$bob[[length(LOG$bob)+1]] <- list(par0=p0, r=r, E=do.call(rbind, ev)); r }, ns="minqa")
onm <- lme4::Nelder_Mead  # loads lme4 after the minqa wrapper is in place (lme4 imports bobyqa at load)
assignInNamespace("Nelder_Mead", function(fn, par, lower=rep.int(-Inf, n), upper=rep.int(Inf, n), control=list()) {
  n <- length(par); r <- onm(fn, par, lower, upper, control); LOG$nm[[length(LOG$nm)+1]] <- r; r }, ns="lme4")
fit <- rma.glmm(x1i=x1i, x2i=x2i, t1i=t1i, t2i=t2i, data=d, measure="IRR", model="UM.FS")
b <- LOG$bob[[1]]; nm <- LOG$nm[[1]]
girr <- list(par0=unname(b$par0), theta=unname(b$r$par), fval=b$r$fval, feval=b$r$feval, ierr=b$r$ierr,
             x=unname(b$E[, 1]), f=unname(b$E[, 2]), nm_feval=nm$feval, nm_par=unname(nm$par), nm_fval=nm$fval,
             beta=unname(coef(fit)), logLik=as.numeric(logLik(fit)), tau2=fit$tau2)
writeLines(toJSON(list(minqa=as.character(packageVersion("minqa")), lme4=as.character(packageVersion("lme4")),
                       metafor=as.character(packageVersion("metafor")), R=R.version.string,
                       cases=cases, g_irr=girr), digits=I(17), auto_unbox=TRUE, pretty=FALSE),
           "r19_bobyqa_oracle.json")
cat("g_irr stage1:", sprintf("%.17g", girr$theta), "feval", girr$feval, " NM feval", girr$nm_feval, "\n")
for (nm_ in names(cases)) cat(nm_, "feval", cases[[nm_]]$feval, "ierr", cases[[nm_]]$ierr, "n recorded", length(cases[[nm_]]$f), "\n")
