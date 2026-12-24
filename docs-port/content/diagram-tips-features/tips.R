# Generated from tips_spec.py. Uses the private R library; prints one result line per tip.
.libPaths(c(path.expand(file.path(Sys.getenv("METAFOR_WORK", "~/metafor-work"), "Rlib-5.3-4")), .libPaths()))
suppressMessages(library(metafor))
cat("@@ version R metafor", as.character(packageVersion("metafor")), "\n")

# ---- column-names
r <- tryCatch({ e <- new.env(); out <- suppressWarnings(suppressMessages(eval(parse(text="library(metafor)
dat <- escalc(measure=\"RR\", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg)
c(dat$yi[1], dat$vi[1])"), e))); paste(sprintf("%.10g", as.numeric(out)), collapse=" ") }, error=function(err) paste("ERROR", conditionMessage(err)))
cat("@@", "column-names", r, "\n")

# ---- effect-size-measure
r <- tryCatch({ e <- new.env(); out <- suppressWarnings(suppressMessages(eval(parse(text="library(metafor)
sapply(c(\"RR\", \"OR\", \"RD\"), function(m)
  coef(rma(yi, vi, data=escalc(measure=m, ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg))))"), e))); paste(sprintf("%.10g", as.numeric(out)), collapse=" ") }, error=function(err) paste("ERROR", conditionMessage(err)))
cat("@@", "effect-size-measure", r, "\n")

# ---- tau2-estimator
r <- tryCatch({ e <- new.env(); out <- suppressWarnings(suppressMessages(eval(parse(text="library(metafor)
dat <- escalc(measure=\"RR\", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg)
sapply(c(\"DL\", \"REML\", \"ML\", \"PM\", \"EB\", \"HE\"), function(m) rma(yi, vi, data=dat, method=m)$tau2)"), e))); paste(sprintf("%.10g", as.numeric(out)), collapse=" ") }, error=function(err) paste("ERROR", conditionMessage(err)))
cat("@@", "tau2-estimator", r, "\n")

# ---- moderator-formula
r <- tryCatch({ e <- new.env(); out <- suppressWarnings(suppressMessages(eval(parse(text="library(metafor)
dat <- escalc(measure=\"RR\", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg)
res <- rma(yi, vi, mods = ~ ablat, data=dat)
c(coef(res), res$QMp)"), e))); paste(sprintf("%.10g", as.numeric(out)), collapse=" ") }, error=function(err) paste("ERROR", conditionMessage(err)))
cat("@@", "moderator-formula", r, "\n")

# ---- categorical-moderator
r <- tryCatch({ e <- new.env(); out <- suppressWarnings(suppressMessages(eval(parse(text="library(metafor)
dat <- escalc(measure=\"RR\", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg)
coef(rma(yi, vi, mods = ~ factor(alloc) - 1, data=dat))"), e))); paste(sprintf("%.10g", as.numeric(out)), collapse=" ") }, error=function(err) paste("ERROR", conditionMessage(err)))
cat("@@", "categorical-moderator", r, "\n")

# ---- subset-one-based
r <- tryCatch({ e <- new.env(); out <- suppressWarnings(suppressMessages(eval(parse(text="library(metafor)
dat <- escalc(measure=\"RR\", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg)
res <- rma(yi, vi, data=dat, subset=1:5)
c(res$k, coef(res))"), e))); paste(sprintf("%.10g", as.numeric(out)), collapse=" ") }, error=function(err) paste("ERROR", conditionMessage(err)))
cat("@@", "subset-one-based", r, "\n")

# ---- missing-values
r <- tryCatch({ e <- new.env(); out <- suppressWarnings(suppressMessages(eval(parse(text="library(metafor)
dat <- escalc(measure=\"RR\", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg)
yi <- dat$yi; yi[2] <- NA
res <- rma(yi, dat$vi)
c(res$k, coef(res))"), e))); paste(sprintf("%.10g", as.numeric(out)), collapse=" ") }, error=function(err) paste("ERROR", conditionMessage(err)))
cat("@@", "missing-values", r, "\n")

# ---- knapp-hartung
r <- tryCatch({ e <- new.env(); out <- suppressWarnings(suppressMessages(eval(parse(text="library(metafor)
dat <- escalc(measure=\"RR\", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg)
res <- rma(yi, vi, data=dat, test=\"knha\")
c(res$ci.lb, res$ci.ub)"), e))); paste(sprintf("%.10g", as.numeric(out)), collapse=" ") }, error=function(err) paste("ERROR", conditionMessage(err)))
cat("@@", "knapp-hartung", r, "\n")

# ---- predict-transf
r <- tryCatch({ e <- new.env(); out <- suppressWarnings(suppressMessages(eval(parse(text="library(metafor)
dat <- escalc(measure=\"RR\", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg)
res <- rma(yi, vi, data=dat)
p <- predict(res, transf=exp)
c(p$pred, p$ci.lb, p$ci.ub, p$pi.lb, p$pi.ub)"), e))); paste(sprintf("%.10g", as.numeric(out)), collapse=" ") }, error=function(err) paste("ERROR", conditionMessage(err)))
cat("@@", "predict-transf", r, "\n")

# ---- plotting
r <- tryCatch({ e <- new.env(); out <- suppressWarnings(suppressMessages(eval(parse(text="library(metafor)
dat <- escalc(measure=\"RR\", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg)
res <- rma(yi, vi, data=dat)
png(\"forest.png\"); lay <- forest(res); invisible(dev.off())
c(length(lay$rows), lay$xlim)"), e))); paste(sprintf("%.10g", as.numeric(out)), collapse=" ") }, error=function(err) paste("ERROR", conditionMessage(err)))
cat("@@", "plotting", r, "\n")

# ---- optimizers
r <- tryCatch({ e <- new.env(); out <- suppressWarnings(suppressMessages(eval(parse(text="library(metafor)
m <- function(...) rma.mv(yi, vi, random = ~ 1 | district/school, data=dat.konstantopoulos2011, ...)$sigma2
c(m(control=list(optimizer=\"nlminb\")), m(control=list(optimizer=\"optim\", optmethod=\"BFGS\")))"), e))); paste(sprintf("%.10g", as.numeric(out)), collapse=" ") }, error=function(err) paste("ERROR", conditionMessage(err)))
cat("@@", "optimizers", r, "\n")

# ---- cluster-robust
r <- tryCatch({ e <- new.env(); out <- suppressWarnings(suppressMessages(eval(parse(text="library(metafor)
dat <- dat.konstantopoulos2011
res <- rma.mv(yi, vi, random = ~ 1 | district/school, data=dat)
robust(res, cluster=dat$district)$se"), e))); paste(sprintf("%.10g", as.numeric(out)), collapse=" ") }, error=function(err) paste("ERROR", conditionMessage(err)))
cat("@@", "cluster-robust", r, "\n")

# ---- moving-r-script
r <- tryCatch({ e <- new.env(); out <- suppressWarnings(suppressMessages(eval(parse(text="library(metafor)
dat <- escalc(measure=\"RR\", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg)
res <- rma.uni(yi, vi, data=dat, method=\"DL\", test=\"knha\", level=90)
c(res$tau2, res$I2, res$ci.lb, res$ci.ub)"), e))); paste(sprintf("%.10g", as.numeric(out)), collapse=" ") }, error=function(err) paste("ERROR", conditionMessage(err)))
cat("@@", "moving-r-script", r, "\n")

# ---- funnel-asymmetry
r <- tryCatch({ e <- new.env(); out <- suppressWarnings(suppressMessages(eval(parse(text="library(metafor)
dat <- escalc(measure=\"RR\", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg)
res <- rma(yi, vi, data=dat)
c(regtest(res)$pval, trimfill(res)$k0)"), e))); paste(sprintf("%.10g", as.numeric(out)), collapse=" ") }, error=function(err) paste("ERROR", conditionMessage(err)))
cat("@@", "funnel-asymmetry", r, "\n")

# ---- leave-one-out
r <- tryCatch({ e <- new.env(); out <- suppressWarnings(suppressMessages(eval(parse(text="library(metafor)
dat <- escalc(measure=\"RR\", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg)
res <- rma(yi, vi, data=dat)
range(leave1out(res)$estimate)"), e))); paste(sprintf("%.10g", as.numeric(out)), collapse=" ") }, error=function(err) paste("ERROR", conditionMessage(err)))
cat("@@", "leave-one-out", r, "\n")
