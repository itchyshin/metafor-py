# R 5.3-4 answers for the cross-language regression tests (tests/crosslang/test_regress_*.py).
# Run from the Python worktree root: Rscript tests/crosslang/make_regress_r534.R
.libPaths(c("/Users/z3437171/metafor-work/Rlib-5.3-4", .libPaths()))
suppressPackageStartupMessages({ library(metafor); library(jsonlite) })
stopifnot(packageVersion("metafor") == "5.3.4")
D <- data.frame(study = c(1, 1, 2, 2, 3, 3, 4, 4), es = 1:8,
                yi = c(0.10, 0.30, 0.20, 0.50, 0.40, 0.00, 0.35, 0.15),
                vi = c(0.02, 0.03, 0.02, 0.04, 0.03, 0.02, 0.05, 0.03),
                x1 = c(-0.5, 0.2, 0.8, -0.1, 0.4, -0.9, 0.6, 0.0))
f0 <- rma.mv(yi, vi, random = ~ 1 | study/es, data = D)
f1 <- rma.mv(yi, vi, mods = ~ x1, random = ~ 1 | study/es, data = D)
p0 <- predict(f0)
p1 <- predict(f1, newmods = c(-1, 0, 1))
out <- list(metafor = as.character(packageVersion("metafor")), data = D,
            p0 = unclass(p0)[c("pred", "se", "ci.lb", "ci.ub", "pi.lb", "pi.ub")],
            p1 = unclass(p1)[c("pred", "se", "ci.lb", "ci.ub", "pi.lb", "pi.ub")])
writeLines(toJSON(out, digits = NA, auto_unbox = FALSE, dataframe = "columns"),
           "tests/crosslang/regress_r534.json")
print(p0); print(p1)
