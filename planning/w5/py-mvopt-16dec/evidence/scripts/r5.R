suppressMessages(library(metafor))
d <- dat.konstantopoulos2011
REC <- new.env(); REC$l <- list()
print(names(formals(metafor:::.ll.rma.mv))[1:3])
trace(".ll.rma.mv", where=asNamespace("metafor"), exit=quote({v <- returnValue(); REC$l[[length(REC$l)+1]] <- if (is.numeric(v) && length(par)==6) c(par, v) else NULL}), print=FALSE)
dump1 <- function(nm) { L <- REC$l; cat(nm, length(L), "calls, lengths", paste(unique(lengths(L)), collapse=","), "\n"); writeLines(vapply(L, function(z) paste(sprintf("%.17g", z), collapse="\t"), ""), paste0("trace-", nm, ".tsv")); REC$l <- list() }
for (o in c("nloptr","ucminf","nlm","nlminb")) { r <- tryCatch(rma.mv(yi, vi, random = ~ 1 | district/school, data=d, control=list(optimizer=o)), error=function(e) NULL); dump1(o) }
