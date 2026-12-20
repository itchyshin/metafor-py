suppressMessages({library(metafor); library(jsonlite)})
o <- fromJSON("oracle-profile2.json", simplifyVector=TRUE)
d <- as.data.frame(lapply(o$datasets$kon, function(v) unlist(lapply(v, function(z) if (is.null(z)) NA else z))))
orig <- metafor:::.ll.rma.mv
LOG <- file("r-evals.txt", "w")
f <- function(par, ...) { v <- orig(par, ...); writeLines(paste(c(sprintf("%a", par), sprintf("%a", v)), collapse=" "), LOG); v }
assignInNamespace(".ll.rma.mv", f, "metafor")
r <- rma.mv(yi, vi, random = ~ year | district, struct="GEN", data=d)
close(LOG)
