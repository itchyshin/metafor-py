# Oracle for tests/test_r21_fivenum_qe.py: estmeansd::qe.fit / qe.mean.sd (estmeansd 1.0.1, R 4.6.0) on the study
# inputs of the conv.fivenum qe cases of the escalc-r14 and pf-r2 records (three studies, scenarios S1, S2, S3 and
# the skewed S3), written as C99 hex floats.  The R used is linked to Apple's vecLib BLAS (meta$BLAS).
suppressMessages(library(estmeansd))
hx <- function(v) sprintf("%a", v)
cases <- list(
 S3_1=list(min=1,q1=3,med=5,q3=8,max=14,n=40), S3_2=list(min=2,q1=4.5,med=6,q3=9.5,max=17,n=55),
 S3_3=list(min=.5,q1=2,med=4.1,q3=7.2,max=12,n=30),
 S3skew_1=list(min=1,q1=1.5,med=2,q3=6,max=40,n=40), S3skew_2=list(min=2,q1=2.5,med=3.5,q3=12.5,max=80,n=55),
 S3skew_3=list(min=.5,q1=.8,med=1.2,q3=9.2,max=30,n=30),
 S2_1=list(q1=3,med=5,q3=8,n=40), S2_2=list(q1=4.5,med=6,q3=9.5,n=55), S2_3=list(q1=2,med=4.1,q3=7.2,n=30),
 S1_1=list(min=1,med=5,max=14,n=40), S1_2=list(min=2,med=6,max=17,n=55), S1_3=list(min=.5,med=4.1,max=12,n=30))
nm2 <- c(min="min.val", q1="q1.val", med="med.val", q3="q3.val", max="max.val")
out <- list()
for (nm in names(cases)) {
  a <- cases[[nm]]
  args <- list(n = a$n)
  for (k in names(nm2)) if (!is.null(a[[k]])) args[[nm2[[k]]]] <- a[[k]]
  f <- suppressWarnings(do.call(estmeansd:::qe.fit, args))
  r <- suppressWarnings(do.call(qe.mean.sd, args))
  out[[nm]] <- list(inputs = a,
    par = list(normal = hx(f$norm.par), `log-normal` = hx(f$lnorm.par), gamma = hx(f$gamma.par),
               weibull = hx(f$weibull.par), beta = hx(f$beta.par)),
    values = as.list(setNames(hx(f$values), names(f$values))),
    mean = hx(r$est.mean), sd = hx(r$est.sd), selected = r$selected.dist)
}
out$meta <- list(R = R.version.string, estmeansd = as.character(packageVersion("estmeansd")),
                 BLAS = extSoftVersion()[["BLAS"]])
writeLines(jsonlite::toJSON(out, auto_unbox = TRUE, digits = NA, pretty = TRUE), "qe_oracle.json")
