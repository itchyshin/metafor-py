# E2 (17 Dec 2026): the argsweep row gosh.rma/g6/cl, run for real.  R: gosh(model, parallel = "snow", cl = <PSOCK cluster of 2>) on three models fitted to the first six studies of dat.bcg
# (k = 6: every one of the 63 subsets is fitted, no random draw).  Writes gosh_cl_r.json.  Run: R_LIBS_SITE= R_LIBS=<Rlib-5.3-4> Rscript gosh_cl_r.R (from this folder).
.libPaths(c("/Users/z3437171/metafor-work/Rlib-5.3-4", .libPaths()))
suppressMessages({library(metafor); library(jsonlite); library(parallel)})
stopifnot(as.character(packageVersion("metafor")) == "5.3.4")
d <- fromJSON("data.json", simplifyVector = TRUE)$bcg
d6 <- data.frame(yi = d$yi[1:6], vi = d$vi[1:6], ablat = d$ablat[1:6], slab = d$slab[1:6], stringsAsFactors = FALSE)
models <- list(
  m1_DL      = rma(yi, vi, data = d6, method = "DL"),
  m2_DL_mods = rma(yi, vi, mods = ~ ablat, data = d6, method = "DL"),
  m3_FE      = rma(yi, vi, data = d6, method = "FE"))
cl <- makeCluster(2)
out <- list()
for (nm in names(models)) {
  r <- gosh(models[[nm]], parallel = "snow", cl = cl, progbar = FALSE)
  r0 <- gosh(models[[nm]], progbar = FALSE)
  out[[nm]] <- list(res = r$res, incl = r$incl, serial_equal = isTRUE(all.equal(r$res, r0$res, tolerance = 0)) && identical(r$incl, r0$incl), nsub = nrow(r$res), cols = names(r$res))
}
stopCluster(cl)
meta <- list(R = R.version.string, metafor = as.character(packageVersion("metafor")), parallel_snow_cluster_nodes = 2)
writeLines(toJSON(list(meta = meta, out = out), digits = NA, auto_unbox = TRUE, na = "null"), "gosh_cl_r.json")
cat("done\n")
