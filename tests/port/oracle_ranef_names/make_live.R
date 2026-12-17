# Live-R oracle for the column names and values of ranef(<rma.mv>); writes JSON to the path in argv[1].
suppressMessages(library(metafor)); library(jsonlite)
out <- list()
tab <- function(r) lapply(r, function(d) list(names = names(d), rownames = rownames(d), cols = lapply(as.list(d), as.numeric)))
kon <- dat.konstantopoulos2011
f1 <- rma.mv(yi, vi, mods = ~ year, random = ~ 1 | district/school, data = kon)
V <- bldiag(lapply(split(dat.berkey1998[, c("v1i", "v2i")], dat.berkey1998$trial), as.matrix))
f2 <- rma.mv(yi, V, mods = ~ outcome - 1, random = ~ outcome | trial, struct = "UN", data = dat.berkey1998)
out$kon <- tab(ranef(f1)); out$kon_l90 <- tab(ranef(f1, level = 90)); out$kon_exp <- tab(ranef(f1, transf = exp))
out$berkey <- tab(ranef(f2))
out$data <- list(kon = kon, berkey = dat.berkey1998, V = V)
write(toJSON(out, digits = NA, auto_unbox = TRUE, na = "null", dataframe = "columns", matrix = "rowmajor"), argv <- commandArgs(TRUE)[1])
