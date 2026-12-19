# Live-R oracle for robust(clubSandwich = TRUE) on the Hackshaw data, model yi ~ year, cluster = design (2 clusters, 2 coefficients).
# Run from this folder with R 4.6.0, metafor 5.3-4 and clubSandwich 0.6.0 on the library path:  Rscript make_oracle.R
# Every number is written with 17 significant digits (the exact double R held).
suppressMessages({library(metafor); library(clubSandwich)})
d <- read.csv("hack.csv")
res <- rma(yi, vi, mods = ~ year, data = d, method = "REML")
g <- function(x) if (is.character(x)) x else sprintf("%.17g", as.numeric(x))
one <- function(r) lapply(r[c("beta", "se", "zval", "pval", "ci.lb", "ci.ub", "vb", "QM", "QMdf", "QMp", "dfs", "ddf", "tau2")], g)
out <- list(meta = list(R = R.version.string, metafor = as.character(packageVersion("metafor")), clubSandwich = as.character(packageVersion("clubSandwich")),
                        BLAS = unname(extSoftVersion()["BLAS"]), LAPACK = La_library(), platform = R.version$platform),
            fit = lapply(res[c("tau2", "beta", "vb")], g),
            cases = list(CR2 = one(robust(res, cluster = d$design, clubSandwich = TRUE)),
                         `adjust-FALSE` = one(robust(res, cluster = d$design, clubSandwich = TRUE, adjust = FALSE)),
                         `wald-HTA` = one(robust(res, cluster = d$design, clubSandwich = TRUE, wald_test = "HTA")),
                         `wald-HTB` = one(robust(res, cluster = d$design, clubSandwich = TRUE, wald_test = "HTB")),
                         `coef-saddlepoint` = one(suppressWarnings(robust(res, cluster = d$design, clubSandwich = TRUE, coef_test = "saddlepoint")))))
writeLines(jsonlite::toJSON(out, auto_unbox = TRUE, pretty = TRUE), "hack_design.json")
