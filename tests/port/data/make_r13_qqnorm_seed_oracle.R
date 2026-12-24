# Oracle (13 December round, 9 Dec 2026): qqnorm(label='out') draws an UNSEEDED simulated envelope in R, so the oracle case qq.label.out of
# oracle-cov-plots2 differs from the port by Monte Carlo noise.  Here the same call with seed=, in R 5.3.4.  Run from tests/port:
#   ORACLE_LIB=/path/to/Rlib-5.3-4 Rscript data/make_r13_qqnorm_seed_oracle.R   (writes oracle_plots/oracle-r13-qqnorm-seed.json.gz)
source("fap_trace_lib.R"); E <- mk_env()
b <- dat.bcg; b$slab <- paste0("T", b$trial)
dat <- escalc(measure="RR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=b)
CT <- list(threshold=1e-12, maxiter=1000)
resD  <- rma(yi, vi, data=dat, method="DL", slab=slab)
resF  <- rma(yi, vi, data=dat, method="FE", slab=slab)
resMD <- rma(yi, vi, mods=~ablat, data=dat, method="DL", slab=slab)
resRR <- rma(ai=tpos, bi=tneg, ci=cpos, di=cneg, data=b, measure="RR", method="DL", slab=slab)
resOR <- rma(ai=tpos, bi=tneg, ci=cpos, di=cneg, data=b, measure="OR", method="DL", slab=slab)
mhOR <- rma.mh(ai=tpos, bi=tneg, ci=cpos, di=cneg, data=b, measure="OR", slab=slab)
peto <- rma.peto(ai=tpos, bi=tneg, ci=cpos, di=cneg, data=b, slab=slab)
cu <- cumul(resD); cuM <- cumul(mhOR)
infD <- influence(resD); infM <- influence(resMD)
cases <- list()
add <- function(name, fname, ...) {
  cat("case", name, "\n")
  r <- tryCatch(run_traced(E, fname, ...), error=function(e) list(error=conditionMessage(e)))
  if (!is.null(r$error)) { cat("  ERROR:", r$error, "\n"); cases[[name]] <<- r; return(invisible()) }
  r$ret <- conv(if (is.data.frame(r$ret)) as.list(r$ret) else r$ret)
  cases[[name]] <<- r
}
Qa <- "qqnorm.rma.uni"
add("qq.label.out.seed1", Qa, resMD, envelope=FALSE, label="out", pos=2, seed=1)
add("qq.label.out.seed7", Qa, resMD, envelope=FALSE, label="out", pos=2, seed=7)
add("qq.env.seed3", Qa, resD, seed=3, reps=500)
inp <- list(yi=num(dat$yi), vi=num(dat$vi))
write_json(list(meta=list(R=R.version.string, metafor="5.3.4"), data=inp, cases=cases), gzfile("oracle_plots/oracle-r13-qqnorm-seed.json.gz"), auto_unbox=TRUE, digits=13, na="string", pretty=FALSE, null="null")
cat("done", length(cases), "cases\n")
