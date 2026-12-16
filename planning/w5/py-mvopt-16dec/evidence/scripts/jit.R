suppressMessages(library(metafor))
d0 <- dat.konstantopoulos2011
ref <- c(pval=NA)
q <- function(r) if (is.null(r)) rep(NA_real_, 5) else c(r$beta[1], r$se[1], r$pval[1], r$sigma2)
jit <- function(v, s) { set.seed(s); nz <- is.finite(v) & v != round(v); v[nz] <- v[nz] * (1 + runif(sum(nz), -1, 1) * 1e-12); v }
for (o in c("nlm","nloptr","ucminf")) {
  base <- tryCatch(rma.mv(yi, vi, random = ~ 1 | district/school, data=d0, control=list(optimizer=o)), error=function(e) NULL)
  qb <- q(base); M <- NULL; nerr <- 0
  for (s in 1:20) {
    d <- d0; d$yi <- jit(d0$yi, s); d$vi <- jit(d0$vi, s + 1000)
    r <- tryCatch(rma.mv(yi, vi, random = ~ 1 | district/school, data=d, control=list(optimizer=o)), error=function(e) NULL)
    if (is.null(r)) nerr <- nerr + 1 else M <- rbind(M, q(r))
  }
  cat(o, "seed0:", if (is.null(base)) "ERROR" else "fit", " errors in 20 jittered runs:", nerr, "\n")
  if (!is.null(M)) { mv <- apply(abs(t(t(M) - qb)), 2, max); cat("  max move (beta, se, pval, sigma2_1, sigma2_2):", signif(mv,3), "\n") }
}
