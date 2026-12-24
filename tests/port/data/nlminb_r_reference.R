# SPDX-License-Identifier: GPL-2.0-or-later
# Reference results of R's nlminb() for tests/port/test_nlminb.py.  Run with arm64 R 4.6.0 linked to the
# reference BLAS (the bitwise target of src/metafor/_nlminb.py), for example on macOS:
#   R_HOME=/Library/Frameworks/R.framework/Resources DYLD_LIBRARY_PATH=<folder with libRblas.dylib -> libRblas.0.dylib> \
#     $R_HOME/bin/exec/R --vanilla --slave -f nlminb_r_reference.R > nlminb_r_reference.json
# The objectives use only + - * / and sqrt, written in the same operation order as in test_nlminb.py, so that
# both languages evaluate them to the same bits.
rosen <- function(x) { n <- length(x); s <- 0; i <- 1
  while (i < n) { t1 <- x[i+1] - x[i]*x[i]; t2 <- 1 - x[i]; s <- s + (100*(t1*t1) + t2*t2); i <- i + 2 }
  s }
wood <- function(x) { a <- x[2] - x[1]*x[1]; b <- 1 - x[1]; c <- x[4] - x[3]*x[3]; e <- 1 - x[3]; g <- x[2] - 1; h <- x[4] - 1
  ((((100*(a*a) + b*b) + 90*(c*c)) + e*e) + 10.1*((g*g) + (h*h))) + 19.8*(g*h) }
powell <- function(x) { a <- x[1] + 10*x[2]; b <- x[3] - x[4]; c <- x[2] - 2*x[3]; e <- x[1] - x[4]
  ((a*a + 5*(b*b)) + (c*c)*(c*c)) + 10*((e*e)*(e*e)) }
beale <- function(x) { y2 <- x[2]*x[2]; a <- 1.5 - x[1] + x[1]*x[2]; b <- 2.25 - x[1] + x[1]*y2; c <- 2.625 - x[1] + x[1]*(y2*x[2])
  (a*a + b*b) + c*c }
brown <- function(x) { a <- x[1] - 1e6; b <- x[2] - 2e-6; c <- x[1]*x[2] - 2
  (a*a + b*b) + c*c }
sqrtnan <- function(x) { s <- 0
  for (i in seq_along(x)) { u <- x[i] + 0.5; if (isTRUE(u < 0)) r <- NaN else r <- sqrt(u); r <- r - i; s <- s + r*r }
  s }
flat <- function(x) 3
cases <- list(
  list(id="rosen2",            fn="rosen",   start=c(-1.2, 1),            control=list()),
  list(id="rosen2-iter.max5",  fn="rosen",   start=c(-1.2, 1),            control=list(iter.max=5)),
  list(id="rosen2-eval.max12", fn="rosen",   start=c(-1.2, 1),            control=list(eval.max=12)),
  list(id="rosen2-abs.tol",    fn="rosen",   start=c(-1.2, 1),            control=list(abs.tol=1e-3)),
  list(id="rosen2-rel.tol-6",  fn="rosen",   start=c(-1.2, 1),            control=list(rel.tol=1e-6)),
  list(id="rosen4-x.tol",      fn="rosen",   start=c(-1.2, 1, -1.2, 1),   control=list(x.tol=1e-2)),
  list(id="rosen6-rel.tol-14", fn="rosen",   start=c(-1.2, 1, -1.2, 1, -1.2, 1), control=list(rel.tol=1e-14)),
  list(id="rosen2-step",       fn="rosen",   start=c(-1.2, 1),            control=list(step.min=0.5, step.max=2)),
  list(id="rosen2-bad-rel.tol", fn="rosen",  start=c(-1.2, 1),            control=list(rel.tol=-1)),
  list(id="wood",              fn="wood",    start=c(-3, -1, -3, -1),     control=list()),
  list(id="powell",            fn="powell",  start=c(3, -1, 0, 1),        control=list()),
  list(id="beale",             fn="beale",   start=c(1, 1),               control=list()),
  list(id="brown",             fn="brown",   start=c(1, 1),               control=list()),
  list(id="sqrtnan3",          fn="sqrtnan", start=c(0.25, 2, 5),         control=list()),
  list(id="sqrtnan-nan-start", fn="sqrtnan", start=c(-1, 0.3),            control=list()),
  list(id="flat3",             fn="flat",    start=c(0.3, -2, 7),         control=list()))
hex <- function(v) sprintf("%a", v)
q <- function(s) paste0('"', s, '"')
out <- character(0)
for (cs in cases) {
  nw <- 0
  r <- withCallingHandlers(nlminb(cs$start, get(cs$fn), control=cs$control),
                           warning=function(w) { if (grepl("NA/NaN function evaluation", conditionMessage(w))) nw <<- nw + 1; invokeRestart("muffleWarning") })
  ctl <- if (length(cs$control)) paste(sprintf('"%s": "%s"', names(cs$control), sapply(cs$control, hex)), collapse=", ") else ""
  out <- c(out, sprintf('{"id": %s, "fn": %s, "start": [%s], "control": {%s}, "par": [%s], "objective": %s, "convergence": %d, "iterations": %d, "function": %d, "gradient": %d, "message": %s, "nan_warnings": %d}',
    q(cs$id), q(cs$fn), paste(q(hex(cs$start)), collapse=", "), ctl, paste(q(hex(r$par)), collapse=", "), q(hex(r$objective)),
    r$convergence, r$iterations, r$evaluations[["function"]], r$evaluations[["gradient"]], q(r$message), nw))
}
si <- sessionInfo()
cat(sprintf('{"meta": {"R": %s, "platform": %s, "BLAS": %s},\n "cases": [\n  %s\n ]}\n', q(R.version.string), q(R.version$platform), q(basename(si$BLAS)),
            paste(out, collapse=",\n  ")))
