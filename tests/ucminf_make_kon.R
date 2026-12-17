# Oracle for tests/test_ucminf_r.py (kon case): the calls of .ll.rma.mv made by ucminf::ucminf inside
# rma.mv(yi, vi, random = ~ 1 | district/school, data = dat.konstantopoulos2011, control = list(optimizer = "ucminf")),
# and ucminf's return value.  Run from the tests folder with the metafor 5.3-4 library (see ucminf_make_oracle.R).
suppressMessages(library(metafor)); library(jsonlite)
REC <- new.env(); REC$l <- list(); REC$res <- NULL
trace(".ll.rma.mv", where=asNamespace("metafor"), exit=quote({v <- returnValue(); REC$l[[length(REC$l)+1]] <- c(par, v)}), print=FALSE)
trace(ucminf::ucminf, exit=quote({REC$res <- returnValue()}), print=FALSE, where=asNamespace("ucminf"))
d <- dat.konstantopoulos2011
e <- tryCatch(rma.mv(yi, vi, random = ~ 1 | district/school, data=d, control=list(optimizer="ucminf")), error=function(e) conditionMessage(e))
r <- REC$res
out <- list(calls=do.call(rbind, REC$l), error=e, par=unname(r$par), value=r$value, convergence=r$convergence,
            message=r$message, invhessian_lt=r$invhessian.lt, info=as.list(r$info))
writeLines(toJSON(out, digits=I(17), auto_unbox=TRUE), "ucminf_r_kon.json")
cat(nrow(out$calls), "calls;", e, "\n")
