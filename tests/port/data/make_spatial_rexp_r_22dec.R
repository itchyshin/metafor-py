# Record for tests/port/test_spatial_rexp_r_22dec.py: the G matrix of spatial rma.mv() fits with a very large range, R's exp() at small
# arguments, and two fits of the scan of 22 December.  Inputs are hexadecimal doubles.
# Run in this folder with R 4.6.0 and metafor 5.3-4 on arm64 macOS:  Rscript make_spatial_rexp_r_22dec.R
suppressMessages({library(metafor); library(jsonlite)}); options(warn=1)
D <- fromJSON("spatial_rexp_r_22dec_inputs.json", simplifyVector=TRUE); num <- function(v) as.numeric(v)
out <- list(R=R.version.string, platform=R.version$platform, metafor=as.character(packageVersion("metafor")))
x <- c(2^-26, -2^-26, 2^-26 * (1 + 2^-52), -2^-26 * (1 + 2^-52), 2^-27, -2^-27, 1e-9, -1e-9, as.numeric("-0x1.96b11f3ab497bp-27"), as.numeric("-0x1.9edaf8f864003p-27"), 0, 1e-300, -3e-8, 3e-8)
out$exp <- list(x=sprintf("%a", x), value=sprintf("%a", exp(x)), one_plus_x=sprintf("%a", 1 + x))
g <- D$grid; dat <- data.frame(yi=num(g$yi), vi=num(g$vi), px=num(g$px), py=num(g$py), grp=1)
out$G <- list()
for (nm in names(D$cases)) { cs <- D$cases[[nm]]
  r <- rma.mv(yi, vi, random = ~ px + py | grp, struct=cs$struct, tau2=cs$tau2, rho=cs$rho, data=dat)
  Dm <- as.matrix(dist(cbind(dat$px, dat$py))); arg <- if (cs$struct == "SPEXP") -Dm/cs$rho else -Dm^2/cs$rho^2
  out$G[[nm]] <- list(struct=cs$struct, tau2=cs$tau2, rho=cs$rho, G=sprintf("%a", r$G), small=sum(abs(arg) <= 2^-26 & Dm > 0), large=sum(abs(arg) > 2^-26), logLik=sprintf("%a", as.numeric(logLik(r)))) }
fits <- list(); ns <- asNamespace("metafor")
for (nm in names(D$fits)) { d <- D$fits[[nm]]
  dat <- data.frame(yi=num(d$yi), vi=num(d$vi), px=num(d$px), py=num(d$py), grp=1)
  n <- 0; orig <- get(".ll.rma.mv", ns)
  wrapped <- function(par, ...) { n <<- n + 1; orig(par, ...) }
  unlockBinding(".ll.rma.mv", ns); assign(".ll.rma.mv", wrapped, ns)
  r <- tryCatch(rma.mv(yi, vi, random = ~ px + py | grp, struct=d$struct, data=dat), error=function(e) conditionMessage(e))
  assign(".ll.rma.mv", orig, ns)
  fits[[nm]] <- if (is.character(r)) list(error=r, evaluations=n) else list(evaluations=n, logLik=sprintf("%a", as.numeric(logLik(r))), tau2=sprintf("%a", as.numeric(r$tau2)),
      rho=sprintf("%a", as.numeric(r$rho)), beta=sprintf("%a", as.numeric(r$beta)), se=sprintf("%a", as.numeric(r$se))) }
out$fits <- fits
writeLines(toJSON(out, auto_unbox=TRUE, pretty=TRUE), "spatial_rexp_r_22dec.json"); cat("done\n")
