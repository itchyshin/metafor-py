# Oracle for test_pyfix17_fivenum.py (metafor 5.3-4, estmeansd 1.0.1, metaBLUE 1.0.0):
# conv.fivenum(method = "qe", "bc", "mln", "blue") on one input table (S1, S2, S3 rows, ties, negatives,
# missing median, n < 5, skewed rows), with set.seed() for the Monte Carlo methods; plus the estmeansd
# functions called directly (location, scale, shape; qe selected distribution and objective values).
# Run from this folder:  ORACLE_LIB=<R library> Rscript make_pyfix17_fivenum.R   (writes pyfix17_fivenum.json)
.libPaths(c(Sys.getenv("ORACLE_LIB"), .libPaths()))
suppressMessages(library(metafor)); stopifnot(as.character(packageVersion("metafor")) == "5.3.4")
suppressMessages(library(jsonlite))
stopifnot(as.character(packageVersion("estmeansd")) == "1.0.1", as.character(packageVersion("metaBLUE")) == "1.0.0")
num <- function(x) { if (is.null(x)) return(NULL); x <- as.numeric(x); ifelse(is.na(x), NA, x) }
v <- function(expr) {
   w <- character(0)
   r <- tryCatch(withCallingHandlers(expr, warning=function(c) { w <<- c(w, conditionMessage(c)); invokeRestart("muffleWarning") },
                                     message=function(c) invokeRestart("muffleMessage")),
                 error=function(c) list(error=conditionMessage(c)))
   if (is.list(r) && !is.null(r$error)) return(r)
   list(value=r, warnings=w)
}
NAr <- NA_real_
# columns: min q1 median q3 max n
tab <- data.frame(
   min    = c(1.0,  NAr, 2.0,  0.5, 3.0,  NAr, 1.2,  10,   2,   NAr, 1.0, 5.0,  0.2, 1,   -3,   NAr),
   q1     = c(NAr,  4.0, 4.0,  1.5, NAr,  20,  2.0,  NAr,  NAr, 0.30,1.5, 7.0,  NAr, 2,   -1,   3),
   median = c(5.0,  6.0, 6.0,  2.5, 4.0,  30,  3.1,  15,   2,   0.45,2.0, 9.0,  0.9, NAr, 0.5,  4),
   q3     = c(NAr,  9.0, 8.0,  4.0, NAr,  45,  4.5,  NAr,  NAr, 0.62,4.0, 12.0, NAr, 6,   2,    5),
   max    = c(20.0, NAr, 10.0, 9.0, 7.0,  NAr, 8.8,  60,   2,   NAr, 9.0, 16.0, 3.5, 12,  4,    NAr),
   n      = c(50,   100, 40,   80,  25,   300, 60,   35,   30,  45,  4,   120,  15,  70,  55,   9))
cases <- list()
for (m in c("qe", "bc", "mln", "blue")) for (tst in c(TRUE, FALSE)) {
   dat <- tab
   if (m %in% c("bc", "mln")) dat <- dat[dat$min > 0 | is.na(dat$min), ]       # bc/mln stop on non-positive values
   if (m %in% c("bc", "mln")) dat <- dat[!(dat$q1 <= 0) | is.na(dat$q1), ]
   r <- v(conv.fivenum(min=min, q1=q1, median=median, q3=q3, max=max, n=n, data=dat, method=m, test=tst, seed=1234))
   out <- list(method=m, test=tst, rows=as.integer(rownames(dat)) - 1L)
   if (!is.null(r$error)) { out$error <- r$error } else {
      out$mean <- num(r$value$mean); out$sd <- num(r$value$sd); out$warnings <- r$warnings
      out$dist <- attr(r$value$mean, "dist"); out$sig <- attr(r$value$mean, "sig")
   }
   cases[[length(cases) + 1]] <- out
}
# per-row calls with distinct seeds (several draws of the RNG stream)
rowcases <- list()
for (m in c("bc", "mln")) for (s in c(1, 42, 2024)) for (i in c(1, 2, 3, 4, 7, 12)) {
   d <- tab[i, ]
   r <- v(conv.fivenum(min=min, q1=q1, median=median, q3=q3, max=max, n=n, data=d, method=m, seed=s))
   rowcases[[length(rowcases) + 1]] <- list(method=m, seed=s, row=i - 1L, mean=num(r$value$mean), sd=num(r$value$sd),
                                            error=r$error)
}
# errors and warnings of conv.fivenum itself
errs <- list(
   bc_nonpos   = v(conv.fivenum(min=0, median=2, max=5, n=20, method="bc"))$error,
   mln_nonpos  = v(conv.fivenum(min=-1, median=2, max=5, n=20, method="mln"))$error,
   mixed       = v(conv.fivenum(min=1, median=2, max=5, n=20, method=c("qe", "bc")))$error,
   blue_mixed  = v(conv.fivenum(min=1, median=2, max=5, n=20, method=c("blue", "luo")))$error,
   lnorm_switch= v(conv.fivenum(min=1, median=2, max=5, n=20, method="blue", dist="lnorm"))$warnings)
# direct estmeansd / metaBLUE values (diagnostics)
direct <- list()
for (i in seq_len(nrow(tab))) {
   a <- as.list(tab[i, ])
   S <- if (all(!is.na(unlist(a[1:5])))) "S3" else if (all(!is.na(c(a$q1, a$median, a$q3)))) "S2" else "S1"
   args <- switch(S, S1=list(min.val=a$min, med.val=a$median, max.val=a$max, n=a$n),
                     S2=list(q1.val=a$q1, med.val=a$median, q3.val=a$q3, n=a$n),
                     S3=list(min.val=a$min, q1.val=a$q1, med.val=a$median, q3.val=a$q3, max.val=a$max, n=a$n))
   if (any(is.na(unlist(args)))) next
   qe <- v(do.call(estmeansd::qe.mean.sd, args))
   set.seed(7); bc <- v(do.call(estmeansd::bc.mean.sd, args))
   set.seed(7); mln <- v(do.call(estmeansd::mln.mean.sd, args))
   X <- unlist(args[names(args) != "n"]); bl <- v(metaBLUE::BLUE_s(X, a$n, S))
   pk <- function(r, f) if (is.null(r$error)) num(r$value[[f]]) else NULL
   direct[[length(direct) + 1]] <- list(row=i - 1L, scenario=S,
      qe=list(mean=pk(qe, "est.mean"), sd=pk(qe, "est.sd"), dist=if (is.null(qe$error)) qe$value$selected.dist,
              values=if (is.null(qe$error)) num(qe$value$values), error=qe$error),
      bc=list(mean=pk(bc, "est.mean"), sd=pk(bc, "est.sd"), location=pk(bc, "location"), scale=pk(bc, "scale"),
              shape=pk(bc, "shape"), error=bc$error),
      mln=list(mean=pk(mln, "est.mean"), sd=pk(mln, "est.sd"), location=pk(mln, "location"), scale=pk(mln, "scale"),
               shape=pk(mln, "shape"), error=mln$error),
      blue=list(mu=pk(bl, "muhat"), sigma=pk(bl, "sigmahat")))
}
writeLines(toJSON(list(tab=lapply(tab, num), cases=cases, rowcases=rowcases, errors=errs, direct=direct),
                  auto_unbox=TRUE, digits=NA, null="null", na="null"), "pyfix17_fivenum.json")
