suppressMessages(library(metafor)); library(ucminf)
d <- dat.konstantopoulos2011
trace(ucminf::ucminf, exit=quote({v<-returnValue(); print(v[c("par","value","convergence","message","invhessian.lt")]); print(v$info)}), print=FALSE, where=asNamespace("ucminf"))
r <- tryCatch(rma.mv(yi, vi, random = ~ 1 | district/school, data=d, control=list(optimizer="ucminf")), error=function(e) e)
print(conditionMessage(r))
