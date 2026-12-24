# R metafor 5.3-4 values for tests/port/test_round2_post06_22dec.py (scale model with a dropped or moved column).
# Run in this folder: Rscript post06.R > post06_r.out
suppressPackageStartupMessages({library(metafor); library(jsonlite)})
D <- lapply(fromJSON("level_data.json", simplifyVector=FALSE), function(v) as.numeric(unlist(v)))
p <- function(tag, expr) { r <- tryCatch(suppressWarnings(expr), error=function(e) paste("ERROR:", substr(conditionMessage(e),1,90)))
  cat(tag, "\t", if (is.character(r)) r else paste(sprintf("%.17g", as.numeric(r)), collapse=" "), "\n", sep="") }
yh <- D$yh; vh <- D$vh; xh <- D$xh; k <- length(yh)
yn <- yh; yn[3] <- NA
des <- list(cst=cbind(cst=rep(3,k)), dup=cbind(a=xh, b=2*xh), intlast=cbind(a=xh, one=1), intmid=cbind(a=xh, one=1, c=xh^2), dupint=cbind(a=xh, b=xh, one=1))
for (n in names(des)) for (yy in c("y", "yna")) { Z <- des[[n]]; y <- if (yy == "y") yh else yn
  f <- tryCatch(suppressWarnings(rma(y, vh, scale=Z)), error=function(e) NULL)
  t <- paste0(n, ".", yy)
  p(paste0("alpha.", t), c(f$alpha))
  p(paste0("fitted.", t), { q <- fitted(f); c(q$location, q$scale) })
  p(paste0("predict.", t), { q <- predict(f); c(q$pred, q$ci.lb, q$pi.ub) })
  p(paste0("Zf.", t), c(dim(f$Z.f), f$Z.f))
  p(paste0("mm.", t), { options(na.action="na.pass"); q <- model.matrix(f); options(na.action="na.omit"); c(q$scale) })
  p(paste0("mmo.", t), { q <- model.matrix(f); c(q$scale) })
  p(paste0("resid.", t), c(residuals(f)))
  p(paste0("pz.", t), { q <- predict(f, addz=TRUE); c(dim(q$Z), q$Z) })
}
dat <- data.frame(yi=yh, vi=vh, cst=3, x=xh, x2=2*xh)
for (fo in c("~ cst", "~ x + x2", "~ cst + x")) { f <- suppressWarnings(rma(yi, vi, scale=as.formula(fo), data=dat)); t <- gsub("[ ~]", "", fo)
  p(paste0("alpha.f", t), c(f$alpha))
  p(paste0("fitted.f", t), { q <- fitted(f); c(q$location, q$scale) })
  p(paste0("mm.f", t), c(model.matrix(f)$scale))
  p(paste0("pz.f", t), { q <- predict(f, addz=TRUE); c(dim(q$Z), q$Z) }) }
