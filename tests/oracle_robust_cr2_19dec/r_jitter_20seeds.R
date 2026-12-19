# How far R's own robust(clubSandwich = TRUE) values move when yi and vi are changed by 1e-12 relative (20 seeds), Hackshaw data, yi ~ year,
# cluster = design.  Jitter as in the comparison lanes: every non-integer double x becomes x * (1 + 1e-12 * runif(-1, 1)).
# Run from this folder with R 4.6.0, metafor 5.3-4, clubSandwich 0.6.0:  Rscript r_jitter_20seeds.R > r_jitter_20seeds.out
suppressMessages({library(metafor); library(clubSandwich)})
d0 <- read.csv("hack.csv")
keys <- c("se", "zval", "pval", "ci.lb", "ci.ub", "vb", "QM", "QMp", "dfs", "tau2", "beta")
run <- function(d) { res <- rma(yi, vi, mods = ~ year, data = d, method = "REML"); r <- robust(res, cluster = d$design, clubSandwich = TRUE); unlist(lapply(keys, function(k) setNames(as.numeric(r[[k]]), paste0(k, "[", seq_along(r[[k]]) - 1, "]")))) }
b <- run(d0)
mv <- sapply(1:20, function(s) { set.seed(s); d <- d0; for (v in c("yi", "vi")) d[[v]] <- d[[v]] * (1 + 1e-12 * runif(nrow(d), -1, 1)); abs(run(d) - b) / abs(b) })
cat(R.version.string, "metafor", as.character(packageVersion("metafor")), "clubSandwich", as.character(packageVersion("clubSandwich")), "\n")
cat("largest relative move of R's value over 20 seeds (relative jitter 1e-12 on yi and vi)\n")
for (n in rownames(mv)) cat(sprintf("%-10s %.3g\n", n, max(mv[n, ])))
