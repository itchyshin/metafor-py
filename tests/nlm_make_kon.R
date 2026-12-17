# Oracle for tests/test_nlm_r.py (kon case): the calls of .ll.rma.mv made by nlm inside
# rma.mv(yi, vi, random = ~ 1 | district/school, data = dat.konstantopoulos2011, control = list(optimizer = "nlm")),
# and nlm's return value.  Run from the tests folder with the metafor 5.3-4 library (see nlm_make_oracle.R).
suppressMessages(library(metafor)); library(jsonlite)
REC <- new.env(); REC$on <- FALSE; REC$l <- list(); REC$res <- NULL
trace(".ll.rma.mv", where=asNamespace("metafor"), exit=quote(if (REC$on) {v <- returnValue(); REC$l[[length(REC$l)+1]] <- c(par, v)}), print=FALSE)
trace(nlm, tracer=quote(REC$on <- TRUE), exit=quote({REC$on <- FALSE; REC$res <- returnValue()}), print=FALSE, where=asNamespace("stats"))
d <- dat.konstantopoulos2011
W <- character(0)
e <- withCallingHandlers(tryCatch(rma.mv(yi, vi, random = ~ 1 | district/school, data=d, control=list(optimizer="nlm")), error=function(e) conditionMessage(e)),
                         warning=function(w) { W <<- c(W, conditionMessage(w)); invokeRestart("muffleWarning") })
r <- REC$res
out <- list(calls=do.call(rbind, REC$l), error=if (is.character(e)) e else NULL, warnings=W, minimum=r$minimum, estimate=r$estimate,
            gradient=r$gradient, code=r$code, iterations=r$iterations)
writeLines(toJSON(out, digits=I(17), auto_unbox=TRUE, null="null"), "nlm_r_kon.json")
cat(nrow(out$calls), "calls; code", r$code, "iter", r$iterations, "\n"); print(if (is.character(e)) e else class(e)); print(W)
