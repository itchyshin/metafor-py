# Oracle for the FMA LINPACK step (S2): a p = 2 weighted least-squares problem (8 studies, a dummy and a continuous moderator) where R's dqrdc2/dqrsl
# (ddot, dnrm2, daxpy of vecLib) differ by one ulp from SciPy's BLAS.  Run: R_LIBS_SITE= R_LIBS=<library with metafor 5.3-4> Rscript make_oracle_qr.R  (writes oracle_qr.json)
suppressMessages(library(metafor))
d <- read.csv("pcA.csv"); k <- nrow(d); yi <- d$yi; vi <- d$vi
X <- cbind(1, d$x1m); Z <- cbind(1, scale(d$x2m)[, 1])
a <- as.numeric(c("-0x1.6fea9e5fa174bp+3", "-0x1.3dd5030ddcd2ap+1"))
h <- function(x) paste0("[", paste(sprintf("\"%a\"", as.vector(x)), collapse = ","), "]")
tau2 <- exp(c(Z %*% a)); wi <- 1 / (vi + tau2); W <- diag(wi, nrow = k, ncol = k)
st <- metafor:::.invcalc(X = X, W = W, k = k)
beta <- st %*% crossprod(X, W) %*% as.matrix(yi)
RSS <- sum(wi * c(yi - X %*% beta)^2)
sWX <- sqrt(W) %*% X
q <- qr(sWX)
ll <- metafor:::.ll.rma.ls(par = a, yi = yi, vi = vi, X = X, Z = Z, reml = TRUE, alpha.arg = rep(NA_real_, 2), beta.arg = rep(NA_real_, 2), omega2.arg = NA_real_, verbose = FALSE, digits = 4, REMLf = TRUE, link = "log", mZ = NULL, alpha.min = rep(-Inf, 2), alpha.max = rep(Inf, 2), alpha.transf = FALSE, omega2.transf = FALSE, tau2.min = 0, tau2.max = Inf, optbeta = FALSE, randhet = FALSE, mfmaxit = 1e5)
writeLines(sprintf("{\"a\":%s,\"Zcol\":%s,\"sWX\":%s,\"qr\":%s,\"qraux\":%s,\"st\":%s,\"beta\":%s,\"RSS\":%s,\"ll\":%s}",
  h(a), h(Z[, 2]), h(sWX), h(q$qr), h(q$qraux), h(st), h(beta), h(RSS), h(ll)), "oracle_qr.json")
