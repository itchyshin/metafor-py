# Oracle for tests/test_r21_escalc13.py (R 4.6.0, metafor 5.3-4, mvtnorm 1.4-1, arm64 macOS).
# Run: R_LIBS_SITE= R_LIBS=<Rlib-5.3-4> Rscript make_oracle.R   (writes oracle.json; doubles as C99 hex strings)
library(metafor); library(jsonlite); library(mvtnorm)
hx <- function(x) ifelse(is.na(x), NA, sprintf("%a", x))
set.seed(13)
n <- 600
rho <- c(runif(n/3, -1, 1), sample(c(-1,1), 2*n/3, TRUE) * runif(2*n/3, 0.9, 0.99995))
cr <- rnorm(n); cc <- rnorm(n)
P <- t(sapply(1:n, function(i) { R <- matrix(c(1, rho[i], rho[i], 1), 2)
  c(pmvnorm(lower=c(-Inf,-Inf), upper=c(cc[i],cr[i]), corr=R), pmvnorm(lower=c(cc[i],-Inf), upper=c(Inf,cr[i]), corr=R),
    pmvnorm(lower=c(-Inf,cr[i]), upper=c(cc[i],Inf), corr=R), pmvnorm(lower=c(cc[i],cr[i]), upper=c(Inf,Inf), corr=R)) }))
pmv <- list(rho = hx(rho), cut_row = hx(cr), cut_col = hx(cc), p = lapply(1:n, function(i) hx(P[i, ])))
rt <- function(ai, bi, ci, di) { x <- suppressWarnings(escalc("RTET", ai=ai, bi=bi, ci=ci, di=di)); list(ai=ai, bi=bi, ci=ci, di=di, yi=hx(as.vector(x$yi)), vi=hx(as.vector(x$vi))) }
rtet <- list(zero = rt(c(0, 3, 5, 0, 7, 4, 0, 2), c(10, 0, 20, 8, 30, 0, 5, 12), c(4, 6, 0, 0, 9, 5, 3, 0), c(12, 9, 14, 6, 0, 0, 7, 11)),
  bundled2 = rt(c(0, 1, 2, 0, 5, 1, 1, 1, 1, 1, 0, 0, 3, 6, 0, 0, 1, 4), c(116, 43, 206, 130, 146, 97, 173, 73, 96, 112, 66, 70, 185, 181, 118, 252, 344, 60),
                c(3, 3, 9, 7, 6, 4, 3, 2, 19, 2, 7, 1, 5, 11, 0, 1, 3, 1), c(114, 32, 186, 129, 151, 135, 174, 37, 84, 120, 57, 57, 170, 169, 105, 261, 359, 68)))
mi <- c(2:60, 100, 1000, 899999, 1799998, 16864167, 17428243, 17743476, 1e9 + 1, round(exp(seq(log(61), log(2e8), length.out = 400))))
cmi <- list(mi = hx(mi), exact = hx(cmicalc(mi)), approx = hx(cmicalc(mi, "approx")))
smd <- function(measure) { a <- list(measure=measure, m1i=c(100000, 3, 500.5), m2i=c(90000, 3.0001, 400), sd1i=c(10000, 0.01, 50), sd2i=c(12000, 0.01, 60), n1i=c(5000, 1000000, 3), n2i=c(6000, 900000, 4))
  x <- do.call(escalc, a); c(a[-1], list(yi=hx(as.vector(x$yi)), vi=hx(as.vector(x$vi)))) }
out <- list(versions = list(R = R.version.string, metafor = as.character(packageVersion("metafor")), mvtnorm = as.character(packageVersion("mvtnorm"))),
            pmvnorm = pmv, rtet = rtet, cmicalc = cmi, SMD1 = smd("SMD1"), SMD1H = smd("SMD1H"))
writeLines(toJSON(out, auto_unbox = TRUE, digits = NA, na = "null"), "oracle.json")
