suppressMessages(library(metafor)); library(nloptr)
d <- dat.konstantopoulos2011
trace(nloptr::nloptr, tracer=quote({cat("OPTS:\n"); str(opts); cat("x0\n"); print(x0)}), exit=quote({v<-returnValue(); cat("status",v$status,v$message,"iter",v$iterations,"\n"); print(v$solution, digits=15); print(v$objective, digits=15)}), print=FALSE, where=asNamespace("nloptr"))
r <- rma.mv(yi, vi, random = ~ 1 | district/school, data=d, control=list(optimizer="nloptr"))
trace(stats::nlm, exit=quote({v<-returnValue(); cat("NLM code",v$code,"iter",v$iterations,"\n"); print(v$estimate,digits=15); print(v$minimum, digits=15); print(v$gradient)}), print=FALSE, where=asNamespace("stats"))
r <- rma.mv(yi, vi, random = ~ 1 | district/school, data=d, control=list(optimizer="nlm"))
