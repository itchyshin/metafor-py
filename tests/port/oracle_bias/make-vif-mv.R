# Oracle for vif() with rma.mv: reestimate=TRUE and sim= with a known correlation matrix (metafor 5.3-4).
# Run: R_LIBS=~/metafor-work/Rlib-5.3-4 Rscript make-vif-mv.R <out.json>
library(metafor, lib.loc="~/metafor-work/Rlib-5.3-4"); library(jsonlite)
args <- commandArgs(TRUE); out <- if (length(args)) args[1] else "oracle-vif-mv.json"
dat <- dat.bcg
dat <- escalc(measure="RR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat)
dat$trial <- seq_len(nrow(dat))
dat$alloc <- factor(dat$alloc)
k <- nrow(dat)
Rm <- outer(1:k, 1:k, function(i, j) 0.5^abs(i - j))
rownames(Rm) <- colnames(Rm) <- dat$trial
num <- function(v) lapply(v, function(z) if (is.na(z)) NULL else z)
grab <- function(v) list(vifs=num(as.numeric(v$vifs)), coefs=lapply(v$vif, function(z) z$coefs), m=lapply(v$vif, function(z) z$m),
                         sif=num(sapply(v$vif, function(z) z$sif)), sim=if (is.null(v$sim)) NULL else lapply(seq_len(nrow(v$sim)), function(i) num(v$sim[i,])),
                         prop=if (is.null(v$prop)) NULL else num(as.numeric(v$prop)))
# R's default nlminb stops short of the optimum on these flat likelihoods (about 2e-6 in sigma2);
# BFGS with a tight tolerance converges fully, so both implementations are compared at the same optimum
# (2026-11-30: the tolerance is now given as control=list(..., reltol=1e-14).  It was nested in a list named
# 'optcontrol' before, a name that neither rma.mv() nor optim() knows, so R ran BFGS with the default reltol)
ctl <- list(optimizer="optim", optmethod="BFGS", reltol=1e-14)
cases <- list()
add <- function(id, expr) { r <- tryCatch(expr, error=function(e) NULL); cases[[length(cases)+1]] <<- list(id=id, out=if (is.null(r)) NULL else grab(r)) }
m1 <- rma.mv(yi, vi, mods=~ablat + year + alloc, random=~1|trial, R=list(trial=Rm), data=dat, method="REML", control=ctl)
m2 <- rma.mv(yi, vi, mods=~ablat + year, random=~1|trial, data=dat, method="REML", control=ctl)
m3 <- rma.mv(yi, vi, mods=~ablat + year + alloc, random=~1|trial, R=list(trial=Rm), data=dat, method="ML", control=ctl)
add("R-reest", suppressWarnings(vif(m1, reestimate=TRUE)))
add("R-reest-btt", suppressWarnings(vif(m1, btt=list(2,3:4), reestimate=TRUE)))
add("R-reest-ML", suppressWarnings(vif(m3, reestimate=TRUE)))
add("nR-reest", suppressWarnings(vif(m2, reestimate=TRUE)))
add("R-sim", suppressWarnings(vif(m1, sim=25, seed=11, progbar=FALSE)))
add("R-sim-reest", suppressWarnings(vif(m1, sim=15, seed=5, reestimate=TRUE, progbar=FALSE)))
writeLines(toJSON(list(data=list(yi=dat$yi, vi=dat$vi, ablat=dat$ablat, year=dat$year, alloc=as.character(dat$alloc)), R=R.version.string, metafor=as.character(packageVersion("metafor", lib.loc="~/metafor-work/Rlib-5.3-4")), cases=cases), auto_unbox=TRUE, digits=NA, null="null", na="null"), out)
