suppressMessages(library(metafor))
d <- dat.konstantopoulos2011
ll <- function(res) c(res$sigma2, res$beta, res$se, res$ll<-NULL)
for (opt in c("nlminb","nlm","ucminf","nloptr")) {
  cnt <- 0
  r <- tryCatch(rma.mv(yi, vi, random = ~ 1 | district/school, data=d, control=list(optimizer=opt, verbose=FALSE)), error=function(e) e)
  if (inherits(r,"error")) cat(opt,"ERROR",conditionMessage(r),"\n") else cat(opt, sprintf("%.15g", c(r$sigma2, r$beta, r$se, logLik(r))), "\n")
}
