# SPDX-License-Identifier: GPL-2.0-or-later
# R oracle for the translation of R's sample(prob=), sample(n, size), dbinom() and rnorm() used by gosh(),
# qqnorm() and plot(<selmodel>, ci=TRUE).  Values are written as hexadecimal doubles (bit-exact).
# Run from this folder:  Rscript make_r_sample.R     (writes r_sample.json; R 4.6.0, default RNG kinds)
library(jsonlite)
out <- list()
for (cs in list(c(1,5),c(1,9),c(1,14),c(1,20),c(2,20),c(1,25),c(3,31),c(1,40),c(2,60),c(1,100),c(1,205),c(4,260))) {
  p <- cs[1]; k <- cs[2]
  d <- dbinom(p:k, k, 0.5)
  set.seed(42 + k)
  j <- sample(p:k, 300, replace=TRUE, prob=d)
  inc <- sapply(j[1:20], function(m) paste(sort(sample(k, m)), collapse=","))
  u <- runif(1)
  out[[length(out)+1]] <- list(p=p, k=k, d=sprintf("%a", d), j=j, inc=inc, u=sprintf("%a",u))
}
set.seed(7); z <- rnorm(50)
writeLines(toJSON(list(cases=out, rnorm=sprintf("%a", z), R=R.version.string), auto_unbox=TRUE), "r_sample.json")
