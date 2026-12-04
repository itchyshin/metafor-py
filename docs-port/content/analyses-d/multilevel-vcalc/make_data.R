# Simulated data with the structure of a multilevel meta-analysis: 17 studies, 100 effect sizes, several effects per study.
# No real data are used. Run once; the three languages then read the same file (sim-multilevel.csv).
# Seed 20260101. True values: mean 0.35, study variance 0.08, effect-size variance 0.15, within-study sampling correlation 0.6.
set.seed(20260101)
k_per <- c(6, 6, 4, 8, 3, 9, 5, 7, 4, 10, 6, 3, 8, 5, 7, 4, 5)   # 17 studies, 100 effects
stopifnot(length(k_per) == 17, sum(k_per) == 100)
study <- rep(seq_along(k_per), k_per)
id <- seq_len(100)
vi <- round(exp(rnorm(100, log(0.04), 0.6)), 4)      # known sampling variances
u_study <- rnorm(17, 0, sqrt(0.08))[study]
u_id <- rnorm(100, 0, sqrt(0.15))
e <- numeric(100)
for (s in unique(study)) {                           # sampling errors correlated within a study (rho = 0.6)
  ix <- which(study == s); sd_ <- sqrt(vi[ix]); n <- length(ix)
  Rm <- matrix(0.6, n, n); diag(Rm) <- 1
  e[ix] <- as.numeric(t(chol(Rm * outer(sd_, sd_))) %*% rnorm(n))
}
yi <- round(0.35 + u_study + u_id + e, 4)
dat <- data.frame(study = study, id = id, yi = yi, vi = vi)
write.csv(dat, "sim-multilevel.csv", row.names = FALSE)
cat("rows:", nrow(dat), "studies:", length(unique(dat$study)), "\n")
