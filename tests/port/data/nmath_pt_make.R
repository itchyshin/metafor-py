# Live R reference values for pt(), qt(), pbeta() (min(a, b) <= 1), lbeta(): hex doubles.  args: out, mode (small|large)
a <- commandArgs(TRUE); out <- a[1]; mode <- a[2]
set.seed(20261219)
h <- function(v) sprintf("%a", v)
if (mode == "small") { NN <- 60; NX <- 14; NB <- 500; NP <- 12 } else { NN <- 1500; NX <- 60; NB <- 60000; NP <- 40 }
ns <- c(0.01, 0.2, 0.5, 0.99, 1, 1 + 1e-13, 1.01, 1.5, 2, 2 + 1e-13, 2.05, 2.5, 3, 4, 5, 6.3, 10, 17.5, 29, 30, 31, 32.5, 60, 120, 1e3, 1e5, 4e5 + 1, 1e8, 1e15, 1e21, Inf,
        exp(runif(NN, log(0.05), log(5000))), sample(1:200, NN, TRUE))
L <- list()
# pt
for (n in ns) {
  x <- c(0, 1e-300, 1e-10, 0.3, 1, 2.5, 10, 1e3, 1e8, 1e60, 1e160, -0.7, -40, Inf, rt(NX, max(min(n, 50), 0.6)), sqrt(n) * exp(runif(NX %/% 2, -5, 5)) * sample(c(-1, 1), NX %/% 2, TRUE))
  L[[length(L) + 1]] <- data.frame(kind = "pt", a = x, b = n, c = 0, v1 = pt(x, n), v2 = pt(x, n, lower.tail = FALSE), v3 = pt(x, n, log.p = TRUE), v4 = pt(x, n, lower.tail = FALSE, log.p = TRUE))
}
# qt
for (n in ns) {
  p <- c(1e-300, 1e-20, 1e-4, 0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 0.75, 0.9, 0.95, 0.975, 0.99, 0.995, 0.9999, 1 - 1e-12, 0, 1, runif(NP))
  lp <- log(p)
  L[[length(L) + 1]] <- data.frame(kind = "qt", a = p, b = n, c = 0, v1 = suppressWarnings(qt(p, n)), v2 = suppressWarnings(qt(p, n, lower.tail = FALSE)), v3 = suppressWarnings(qt(lp, n, log.p = TRUE)), v4 = suppressWarnings(qt(lp, n, lower.tail = FALSE, log.p = TRUE)))
}
# pbeta with min(a, b) <= 1
A <- exp(runif(NB, log(1e-18), log(1))); B <- exp(runif(NB, log(1e-18), log(1e6)))
sw <- runif(NB) < 0.5; aa <- ifelse(sw, A, B); bb <- ifelse(sw, B, A)
half <- runif(NB) < 0.3; aa[half & sw] <- 0.5; bb[half & !sw] <- 0.5
xx <- ifelse(runif(NB) < 0.5, runif(NB), ifelse(runif(NB) < 0.5, exp(runif(NB, -40, 0)), 1 - exp(runif(NB, -30, 0))))
L[[length(L) + 1]] <- data.frame(kind = "pbeta", a = xx, b = aa, c = bb, v1 = suppressWarnings(pbeta(xx, aa, bb)), v2 = suppressWarnings(pbeta(xx, aa, bb, lower.tail = FALSE)), v3 = suppressWarnings(pbeta(xx, aa, bb, log.p = TRUE)), v4 = suppressWarnings(pbeta(xx, aa, bb, lower.tail = FALSE, log.p = TRUE)))
# lbeta
la <- exp(runif(NB %/% 10, log(1e-310), log(1e6))); lb <- exp(runif(NB %/% 10, log(1e-3), log(1e6)))
L[[length(L) + 1]] <- data.frame(kind = "lbeta", a = la, b = lb, c = 0, v1 = lbeta(la, lb), v2 = 0, v3 = 0, v4 = 0)
g <- do.call(rbind, L)
con <- if (grepl("gz$", out)) gzfile(out, "w") else file(out, "w")
writeLines(paste("kind", "arg1", "arg2", "arg3", "lower", "upper", "lower_log", "upper_log", sep = "\t"), con)
writeLines(paste(g$kind, h(g$a), h(g$b), h(g$c), h(g$v1), h(g$v2), h(g$v3), h(g$v4), sep = "\t"), con)
close(con)
cat(nrow(g), "rows;", R.version.string, "\n"); print(table(g$kind))
