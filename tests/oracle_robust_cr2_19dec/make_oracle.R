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
# intermediate results of clubSandwich::vcovCR(type = "CR2"), recomputed with the package's own internal functions (same calls, same order)
cs <- asNamespace("clubSandwich")
m <- function(x) { x <- as.matrix(x); list(dim = dim(x), v = sprintf("%.17g", as.numeric(x))) }
cluster <- droplevels(as.factor(d$design))
X <- cs$model_matrix(res); N <- NROW(X)
X_list <- cs$matrix_list(X, cluster, "row")
W_list <- cs$weightMatrix(res, cluster)
XW_list <- Map(function(x, w) as.matrix(t(x) %*% w), x = X_list, w = W_list)
Theta_list <- lapply(W_list, function(w) chol2inv(chol(w)))
UWU <- Reduce("+", Map(function(uw, u) uw %*% u, uw = XW_list, u = X_list))
M_U <- cs$matrix_power(UWU, p = -1)
Theta_chol <- lapply(Theta_list, chol)
IH <- cs$IH_jj_list(M_U, X_list, XW_list)
G_list <- Map(function(a, b, ih) as.matrix(a %*% ih %*% b %*% t(a)), a = Theta_chol, b = Theta_list, ih = IH)
adj <- cs$CR2(M_U, X_list, XW_list, Theta_list, inverse_var = TRUE)
V <- vcovCR(res, cluster = d$design, type = "CR2")
stopifnot(identical(unname(lapply(attr(V, "adjustments"), as.numeric)), unname(lapply(adj, as.numeric))))
out$stages <- list(levels = levels(cluster), w_scale = g(attr(W_list, "w_scale")), UWU = m(UWU), M_U = m(M_U),
                   XW = lapply(unname(XW_list), m), Theta = lapply(unname(Theta_list), m), G = lapply(unname(G_list), m),
                   adjustment_small_cluster = m(adj[["cohort"]]), residuals = g(cs$residuals_CS(res)), bread = m(sandwich::bread(res)))
writeLines(jsonlite::toJSON(out, auto_unbox = TRUE, pretty = FALSE), "hack_design.json")
