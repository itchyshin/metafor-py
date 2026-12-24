# Oracle for test_pyfix16.py (metafor 5.3-4):
# 1. the rows of the four bundled escalc data sets that share a yi value but not their ni (attr(yi, "ni")), and the
#    ni R carries after reordering such rows (d[p, ]),
# 2. conv.delta() with an infinite or NaN yi for eight transforms (values and R's warnings),
# 3. regtest(...)$fit$ni for rma objects and for the default method.
# Run from this folder:  ORACLE_LIB=<R library holding metafor 5.3-4> Rscript make_pyfix16.R   (writes pyfix16.json)
.libPaths(c(Sys.getenv("ORACLE_LIB"), .libPaths()))
suppressMessages(library(metafor)); stopifnot(as.character(packageVersion("metafor")) == "5.3.4")
suppressMessages(library(jsonlite))
num <- function(x) { if (is.null(x)) return(NULL); x <- as.numeric(x); ifelse(is.na(x), NA, x) }
v <- function(expr) {
   w <- character(0)
   r <- tryCatch(withCallingHandlers(expr, warning=function(c) { w <<- c(w, conditionMessage(c)); invokeRestart("muffleWarning") }),
                 error=function(c) list(error=conditionMessage(c)))
   if (is.list(r) && !is.null(r$error)) return(r)
   list(value=r, warnings=w)
}
# ---- 1. tied yi with different ni ----
dsn <- c("dat.assink2016", "dat.bangertdrowns2004", "dat.berkey1998", "dat.raudenbush1985")
ties <- list()
for (dn in dsn) {
   d <- get(dn)
   ni <- attr(d$yi, "ni")
   grp <- split(seq_len(nrow(d)), d$yi)
   grp <- Filter(function(g) length(g) > 1 && length(unique(ni[g])) > 1, grp)
   swaps <- list()
   for (g in grp) for (a in seq_along(g)) for (b in seq_along(g)) if (a < b) {
      p <- seq_len(nrow(d)); p[c(g[a], g[b])] <- p[c(g[b], g[a])]
      e <- d[p, ]; rownames(e) <- NULL
      swaps[[length(swaps) + 1]] <- list(i=g[a] - 1, j=g[b] - 1, ni=num(attr(e$yi, "ni")),
                                         fit_ni=num(rma(yi, vi, data=e)$ni))
   }
   ties[[dn]] <- list(ni=num(ni), groups=lapply(unname(grp), function(g) g - 1), swaps=swaps)
}
# ---- 2. conv.delta with an infinite / NaN yi ----
tf <- list(rtoz=transf.rtoz, ztor=transf.ztor, logit=transf.logit, ilogit=transf.ilogit, log=log, sqrt=sqrt,
           inv=function(x) 1/x, arcsin=transf.arcsin)
cd <- list()
for (tn in names(tf)) for (xn in c("Inf", "-Inf", "NaN")) {
   x <- as.numeric(xn)
   r <- v(conv.delta(c(0.3, x, 0.6), c(0.1, 0.2, 0.3), transf=tf[[tn]]))
   cd[[paste(tn, xn)]] <- list(yi=num(r$value$yi), vi=num(r$value$vi), warnings=r$warnings)
}
# ---- 3. regtest(...)$fit$ni ----
fn <- function(r) if (is.null(r$fit$ni)) NULL else num(r$fit$ni)
BD <- dat.bangertdrowns2004; RD <- dat.raudenbush1985
BD2 <- BD; BD2$yi[3] <- NA
res <- rma(yi, vi, data=BD); res2 <- rma(yi, vi, mods=~grade, data=BD)
res3 <- rma(yi, vi, data=BD, subset=1:30); res4 <- rma(yi, vi, data=RD); res6 <- rma(yi, vi, ni=ni, data=BD2)
nina <- BD$ni; nina[5] <- NA
q <- function(expr) suppressWarnings(expr)
rt <- list(
   rma_sei = q(regtest(res)), rma_ni = q(regtest(res, predictor="ni")),
   rma_rev_ni = q(regtest(res, ni=rev(BD$ni), predictor="ni")),
   rma_ni_na = q(regtest(res, ni=nina, predictor="ni")),
   rma_mods = q(regtest(res2, predictor="sqrtninv")), rma_subset = q(regtest(res3)),
   rd_ni = q(regtest(res4, predictor="ni")), rma_na = q(regtest(res6, predictor="ninv")),
   def = q(regtest(yi, vi, data=BD)), def_subset = q(regtest(yi, vi, data=BD, subset=1:30)),
   def_explicit = q(regtest(yi, vi, ni=rev(ni), data=BD, predictor="ni")),
   def_ni_na = q(regtest(BD$yi, BD$vi, ni=nina, predictor="ni")),
   def_rd = q(regtest(yi, vi, data=RD)))
rg <- lapply(rt, function(r) list(fit_ni=fn(r), zval=num(r$zval), pval=num(r$pval)))
write_json(list(ties=ties, cd=cd, rg=rg), "pyfix16.json", digits=NA, auto_unbox=TRUE, null="null", na="null")
