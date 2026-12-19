# Live R reference values for dt(), dnorm(): hex doubles.  args: out, mode (small|large)
a <- commandArgs(TRUE); out <- a[1]; mode <- a[2]
set.seed(20261219)
if (mode == "small") {
  ns <- c(0.01, 0.3, 0.5, 0.75, 1, 1.5, 2, 2.5, 3, 4, 5, 5.5, 7, 9.3, 10, 10.6, 11, 12.9, 13.7, 15, 17.3, 24, 29.5, 30, 31, 46.5, 60, 99, 173.9, 411.5, 1e3, 12361, 1e5, 3.2e7, 1e10, 1e15, 1e300, Inf)
  xs <- c(0, 1e-300, 1e-20, 1e-8, 1e-3, 0.1, 0.25, 0.44, 0.5, 0.9, 1, 1.3, 2, 2.5706, 3, 4.6, 7, 12, 37.5, 100, 1e4, 1e8, 1e9, 1e20, 1e150, 1e160, 1e300, -0.7, -2.2, -1e9, Inf, -Inf)
  g <- expand.grid(x = xs, n = ns)
  g <- rbind(g, data.frame(x = rt(400, 3) * 2, n = round(exp(runif(400, log(0.2), log(400))), 3)))
} else {
  nn <- c(seq(0.5, 60, by = 0.5), 1:200 + round(runif(200), 2), exp(runif(600, log(1e-3), log(1e9))), c(1e12, 1e16, 1e100, 1e305))
  g <- do.call(rbind, lapply(nn, function(n) {
    x <- c(seq(-8, 8, length.out = 161), rt(120, max(n, 0.5)), sqrt(n) * exp(runif(60, -6, 6)), qt(c(1e-4, .025, .05, .5, .95, .975, .9999), n), 10^runif(40, -12, 12))
    data.frame(x = x, n = n) }))
}
g$dt <- dt(g$x, g$n); g$ldt <- dt(g$x, g$n, log = TRUE)
g$dn <- dnorm(g$x); g$dn2 <- dnorm(g$x, mean = -0.98, sd = 0.49)
h <- function(v) sprintf("%a", v)
con <- if (grepl("gz$", out)) gzfile(out, "w") else file(out, "w")
writeLines(paste("x", "n", "dt", "ldt", "dnorm01", "dnorm_m-0.98_s0.49", sep = "\t"), con)
writeLines(paste(h(g$x), h(g$n), h(g$dt), h(g$ldt), h(g$dn), h(g$dn2), sep = "\t"), con)
close(con)
cat(nrow(g), "rows;", R.version.string, "\n")
