# SPDX-License-Identifier: GPL-2.0-or-later
# R reference for rma.mv(): great-circle distances (dist = "gcd", sp::spDists(longlat = TRUE)) and a character
# inner variable in the spatial structures, and predict() for struct "GEN" / "GDIAG".
# metafor 5.3-4 (Viechtbauer), sp for the distances.  Simulated data only (the data sets syn_sp and syn_gen of
# oracle_mv/oracle-w5-mv.json; longitude and latitude are added here).  Writes mv_structs.json next to this script.
# Run: Rscript make_mv_structs.R   (from this directory)
.libPaths(c("/Users/z3437171/metafor-work/Rlib-5.3-4", .libPaths()))
suppressPackageStartupMessages(library(metafor))
library(jsonlite)
stopifnot(as.character(packageVersion("metafor")) == "5.3.4")
options(width = 200)
args <- commandArgs(trailingOnly = FALSE)
here <- dirname(normalizePath(sub("^--file=", "", args[grep("^--file=", args)])))
src <- fromJSON(file.path(here, "..", "oracle_mv", "oracle-w5-mv.json"))$datasets
sp <- as.data.frame(src$syn_sp$cols); gen <- as.data.frame(src$syn_gen$cols)
sp$lon <- round(-113.5 + sp$px / 20, 4)   # a region of about 30 km by 45 km, so that the spatial range is estimable
sp$lat <- round(  53.5 + sp$py / 20, 4)
sp$site <- paste0("s", sp$pid)
num <- function(x) { x <- as.numeric(x); lapply(x, function(v) if (is.na(v)) "NA" else v) }
grab <- function(r) list(beta = num(r$beta), se = num(r$se), tau2 = num(r$tau2), rho = num(r$rho), sigma2 = num(r$sigma2),
   ll = num(logLik(r)), QE = num(r$QE), print = capture.output(print(r)))
pred <- function(p) { o <- list(pred = num(p$pred), se = num(p$se), ci.lb = num(p$ci.lb), ci.ub = num(p$ci.ub), names = names(p), print = capture.output(print(p)))
   if (!is.null(p$pi.lb)) o$pi.lb <- num(p$pi.lb); o }
run <- function(expr) tryCatch(grab(expr), error = function(e) list(error = conditionMessage(e)))
out <- list(meta = list(R = R.version.string, metafor = as.character(packageVersion("metafor")), sp = as.character(packageVersion("sp"))),
            sp = as.list(sp), gen = as.list(gen))
out$gcd_matrix <- unname(sp::spDists(cbind(sp$lon, sp$lat)[1:6, ], longlat = TRUE))
cs <- list()
cs[["gcd-SPEXP"]]     <- run(rma.mv(yi, vi, random = ~ lon + lat | grp, struct = "SPEXP", data = sp, dist = "gcd"))
cs[["gcd-SPGAU-ML"]]  <- run(rma.mv(yi, vi, random = ~ lon + lat | grp, struct = "SPGAU", data = sp, dist = "gcd", method = "ML"))
cs[["char-SPEXP"]]    <- run(rma.mv(yi, vi, random = ~ site | grp, struct = "SPEXP", data = sp))
cs[["char-SPLIN-man"]] <- run(rma.mv(yi, vi, random = ~ site | grp, struct = "SPLIN", data = sp, dist = "manhattan"))
cs[["dist-unknown"]]  <- run(rma.mv(yi, vi, random = ~ lon + lat | grp, struct = "SPEXP", data = sp, dist = "geodesic"))
out$cases <- cs
g1 <- rma.mv(yi, vi, random = ~ x | study, struct = "GEN", data = gen)
g2 <- rma.mv(yi, vi, mods = ~ x, random = ~ x | study, struct = "GEN", data = gen)
g3 <- rma.mv(yi, vi, mods = ~ x, random = ~ x | study, struct = "GDIAG", data = gen, test = "t")
out$predict <- list(gen_int = pred(predict(g1)), gen_mods = pred(predict(g2)), gen_newmods = pred(predict(g2, newmods = c(-1, 0, 2))),
                    gdiag_mods = pred(predict(g3)), gdiag_newmods = pred(predict(g3, newmods = 0.5, level = 90)),
                    gen_transf = pred(predict(g2, newmods = c(0, 1), transf = exp)))
writeLines(toJSON(out, auto_unbox = TRUE, digits = NA, null = "null"), file.path(here, "mv_structs.json"))
cat("wrote", file.path(here, "mv_structs.json"), "\n")
