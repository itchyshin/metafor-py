# Oracle for tests/test_r21_fivenum_nmath.py: R 4.6.0 values of qgamma, pgamma, dgamma, lgamma, gamma, pnorm,
# qnorm and dnorm on random grids, written as C99 hex floats (sprintf %a) so that the comparison is bit for bit.
set.seed(20261213)
hx <- function(v) sprintf("%a", v)
N <- 4000
shape <- exp(runif(N, log(1e-3), log(100)))
rate  <- exp(runif(N, log(1e-3), log(100)))
pp <- c(runif(N - 600), rep(c(1/40, 1/55, 1/30, 0.25, 0.5, 0.75, 1 - 1/40, 1 - 1/55, 1 - 1/30, 1/3, 2/3, 1e-6), 50))
qg <- qgamma(pp, shape, rate)
x  <- exp(runif(N, log(1e-4), log(500)))
sh2 <- exp(runif(N, log(1e-3), log(200)))
pg  <- pgamma(x, sh2); pgu <- pgamma(x, sh2, lower.tail = FALSE)
pgl <- pgamma(x, sh2, log.p = TRUE); pgul <- pgamma(x, sh2, lower.tail = FALSE, log.p = TRUE)
dg  <- dgamma(x, sh2); dgl <- dgamma(x, sh2, log = TRUE)
lx <- c(exp(runif(N, log(1e-5), log(1e3))), seq(0.5, 30, by = 0.5))
lg <- lgamma(lx); gm <- gamma(lx[lx < 170])
z <- c(rnorm(N, sd = 4), runif(200, -40, 40))
pn <- pnorm(z); pnl <- pnorm(z, log.p = TRUE); pnu <- pnorm(z, lower.tail = FALSE); pnul <- pnorm(z, lower.tail = FALSE, log.p = TRUE)
dn <- dnorm(z); dnl <- dnorm(z, log = TRUE)
qp <- c(runif(N), 10^runif(500, -300, -1))
qn <- qnorm(qp)
out <- list(
  qgamma = list(p = hx(pp), shape = hx(shape), rate = hx(rate), q = hx(qg)),
  pgamma = list(x = hx(x), shape = hx(sh2), lower = hx(pg), upper = hx(pgu), lower_log = hx(pgl), upper_log = hx(pgul),
                d = hx(dg), d_log = hx(dgl)),
  lgamma = list(x = hx(lx), lgamma = hx(lg), gamma = hx(gm)),
  norm = list(z = hx(z), p = hx(pn), p_log = hx(pnl), p_upper = hx(pnu), p_upper_log = hx(pnul), d = hx(dn), d_log = hx(dnl),
              qp = hx(qp), q = hx(qn)),
  meta = list(R = R.version.string, BLAS = extSoftVersion()[["BLAS"]], seed = 20261213))
writeLines(jsonlite::toJSON(out, auto_unbox = TRUE, digits = NA), "nmath_oracle.json")
