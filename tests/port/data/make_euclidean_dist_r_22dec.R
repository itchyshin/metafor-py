# Record for tests/port/test_euclidean_dist_r_22dec.py: R's dist() and four rma.mv(struct="SPLIN") fits, inputs read as hexadecimal doubles.
suppressMessages({library(metafor); library(jsonlite)}); options(warn=1)
D <- fromJSON("euclidean_dist_r_22dec_inputs.json", simplifyVector=TRUE); tag <- commandArgs(TRUE)[1]
out <- list(R=R.version.string, platform=R.version$platform, metafor=as.character(packageVersion("metafor")), blas=unname(extSoftVersion()["BLAS"]))
d <- D[["SPLIN-526"]]; px <- as.numeric(d$px)[1:12]; py <- as.numeric(d$py)[1:12]
Dm <- as.matrix(dist(cbind(px, py), method="euclidean", diag=TRUE, upper=TRUE))
out$dist12 <- list(px=d$px[1:12], py=d$py[1:12], lower=sprintf("%a", Dm[lower.tri(Dm)]))
g <- D[["SPLIN-186"]]; num <- function(v) as.numeric(v)
X9 <- cbind(num(g$px)[1:30], num(g$py)[1:30], num(g$yi)[1:30], num(g$vi)[1:30], num(g$px)[13:42], num(g$py)[13:42], num(g$yi)[13:42], num(g$vi)[13:42], num(g$px)[7:36]); X5 <- X9[1:10, 1:5]
out$dist5 <- list(x=sprintf("%a", X5), lower=sprintf("%a", as.matrix(dist(X5))[lower.tri(diag(10))]))
out$dist9 <- list(x=sprintf("%a", X9), lower=sprintf("%a", as.matrix(dist(X9))[lower.tri(diag(30))]))
fits <- list()
for (nm in c("SPLIN-186", "SPLIN-237", "SPLIN-526", "SPLIN-303")) { d <- D[[nm]]
  dat <- data.frame(yi=as.numeric(d$yi), vi=as.numeric(d$vi), px=as.numeric(d$px), py=as.numeric(d$py), grp=1)
  n <- 0; ns <- asNamespace("metafor"); orig <- get(".ll.rma.mv", ns)
  wrapped <- function(par, ...) { n <<- n + 1; orig(par, ...) }
  unlockBinding(".ll.rma.mv", ns); assign(".ll.rma.mv", wrapped, ns)
  r <- tryCatch(rma.mv(yi, vi, random = ~ px + py | grp, struct="SPLIN", data=dat), error=function(e) conditionMessage(e))
  assign(".ll.rma.mv", orig, ns)
  fits[[nm]] <- if (is.character(r)) list(error=r, evaluations=n) else list(evaluations=n, logLik=sprintf("%a", as.numeric(logLik(r))), tau2=sprintf("%a", as.numeric(r$tau2)),
      rho=sprintf("%a", as.numeric(r$rho)), beta=sprintf("%a", as.numeric(r$beta)), se=sprintf("%a", as.numeric(r$se)))
  fits[[nm]]$inputs <- list(yi=d$yi, vi=d$vi, px=d$px, py=d$py)
}
out$fits <- fits
writeLines(toJSON(out, auto_unbox=TRUE, pretty=TRUE), paste0("rec_", tag, ".json")); cat("done", tag, "\n")
