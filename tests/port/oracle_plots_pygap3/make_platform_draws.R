# Base-R oracle for the random subsets of gosh() on one machine type (no package needed besides jsonlite):
# dbinom() to the last bit and the subsets drawn by the three lines gosh.rma() uses.  R's dbinom() differs in the
# last bit between builds with and without fused multiply-add (arm64 and x86-64), and sample(prob=) orders nearly
# equal probabilities by those bits, so each machine type has its own file.
# Run on the machine:  Rscript make_platform_draws.R     (writes platform_draws_<machine>.json.gz)
library(jsonlite)
ks <- c(2:60, 75, 100, 150, 205, 260, 400, 1000)
db <- lapply(ks, function(k) list(k=k, p=0.5, d=sprintf("%a", dbinom(0:k, k, 0.5))))
db <- c(db, lapply(c(5, 12, 33, 80), function(k) list(k=k, p=0.3, d=sprintf("%a", dbinom(0:k, k, 0.3)))))
subsets <- lapply(list(c(1,9,200,8), c(1,13,300,5), c(2,12,150,5), c(1,20,250,1), c(3,31,120,2), c(1,40,100,3), c(1,6,50,11)),
  function(cs) { p <- cs[1]; k <- cs[2]; n <- cs[3]; set.seed(cs[4])
    j <- sample(p:k, n, replace=TRUE, prob=dbinom(p:k, k, 0.5))                 # gosh.rma.r
    incl <- t(sapply(j, function(m) seq_len(k) %in% sample(k, m)))
    list(p=p, k=k, n=n, seed=cs[4], j=j, incl=apply(incl, 1, function(r) paste(as.integer(r), collapse="")), u=sprintf("%a", runif(1))) })
machine <- Sys.info()[["machine"]]
out <- list(machine=machine, platform=R.version$platform, R=R.version.string, dbinom=db, subsets=subsets)
con <- gzfile(paste0("platform_draws_", machine, ".json.gz"), "w"); writeLines(toJSON(out, auto_unbox=TRUE), con); close(con)
cat(machine, R.version.string, length(db), "dbinom tables,", length(subsets), "subset cases\n")
