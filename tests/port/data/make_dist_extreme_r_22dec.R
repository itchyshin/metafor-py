# Record for tests/port/test_dist_extreme_r_22dec.py: dist() and spatial rma.mv() fits on extreme coordinates; inputs are hexadecimal doubles.
# Run in this folder with R 4.6.0 and metafor 5.3-4 on arm64 macOS:  Rscript make_dist_extreme_r_22dec.R
suppressMessages({library(metafor); library(jsonlite)}); options(warn=1)
D <- fromJSON("dist_extreme_r_22dec_inputs.json", simplifyVector=TRUE)
hx <- function(v) { v <- as.numeric(v); ifelse(is.na(v), "nan", ifelse(is.infinite(v), ifelse(v > 0, "inf", "-inf"), sprintf("%a", v))) }
rd <- function(s) { o <- rep(NA_real_, length(s)); o[s == "nan"] <- NaN; o[s == "inf"] <- Inf; o[s == "-inf"] <- -Inf; i <- !(s %in% c("nan","inf","-inf")); o[i] <- as.numeric(s[i]); o }
out <- list(R=R.version.string, platform=R.version$platform, metafor=as.character(packageVersion("metafor")), dist=list(), fits=list())
for (nm in names(D$dist)) { d <- D$dist[[nm]]; X <- matrix(rd(d$x), d$n, d$nc)
  r <- list(n=d$n, nc=d$nc, x=d$x)
  for (m in c("euclidean", "manhattan", "maximum")) { Dm <- suppressWarnings(as.matrix(dist(X, method=m))); r[[m]] <- hx(Dm[lower.tri(Dm)]) }
  out$dist[[nm]] <- r }
for (nm in names(D$fits)) { d <- D$fits[[nm]]; dat <- data.frame(yi=as.numeric(d$yi), vi=as.numeric(d$vi), px=as.numeric(d$px), py=as.numeric(d$py), grp=1)
  r <- list(inputs=d)
  for (st in c("SPEXP", "SPGAU", "SPLIN", "SPRAT", "SPSPH")) for (ds in c("euclidean", "manhattan", "maximum")) {
    w <- character(0)
    o <- withCallingHandlers(tryCatch({f <- rma.mv(yi, vi, random = ~ px + py | grp, struct=st, dist=ds, data=dat)
       list(out="fit", ll=sprintf("%a", as.numeric(logLik(f))), tau2=sprintf("%a", f$tau2), rho=sprintf("%a", f$rho), beta=sprintf("%a", as.numeric(f$beta)))},
       error=function(e) list(out="ERR", msg=conditionMessage(e))), warning=function(w0) { w <<- c(w, conditionMessage(w0)); invokeRestart("muffleWarning") })
    o$warnings <- as.list(w); r[[paste(st, ds, sep="/")]] <- o }
  out$fits[[nm]] <- r }
writeLines(toJSON(out, auto_unbox=TRUE, pretty=TRUE), "dist_extreme_r_22dec.json"); cat("done\n")
