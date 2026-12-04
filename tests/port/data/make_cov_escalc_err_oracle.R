# Oracle: error messages of escalc() for invalid inputs, one per measure family and check (metafor 5.3.4).
# Run from tests/port:  R_LIBS=/path/to/Rlib-5.3-4 Rscript data/make_cov_escalc_err_oracle.R   (writes data/cov_escalc_err_R.json)
suppressMessages({library(metafor); library(jsonlite)})
stopifnot(as.character(packageVersion("metafor")) == "5.3.4")
k5 <- function(...) c(...)
two <- list(ai=c(5,3,6), bi=c(10,12,9), ci=c(4,8,2), di=c(11,7,13))
C <- list()
add <- function(id, measure, ...) C[[length(C)+1]] <<- list(id=id, measure=measure, args=list(...))
for (m in c("OR","RR","RD","AS","PETO","PHI","ZPHI","YUQ","YUY","OR2D","OR2DN","OR2DL","ARR","RTET","ZTET")) {
  add(paste0("neg.", m), m, ai=c(5,-3,6), bi=two$bi, ci=two$ci, di=two$di)
  add(paste0("n1i.", m), m, ai=two$ai, bi=two$bi, ci=two$ci, di=two$di, n1i=c(15,15,16))
  add(paste0("n2i.", m), m, ai=two$ai, bi=two$bi, ci=two$ci, di=two$di, n2i=c(15,15,16))
  add(paste0("noarg.", m), m, ai=two$ai, bi=two$bi, ci=two$ci)
}
for (m in c("PR","PLN","PLO","PAS","PFT")) {
  add(paste0("xgtn.", m), m, xi=c(3,9,2), ni=c(10,8,12)); add(paste0("xneg.", m), m, xi=c(3,-1,2), ni=c(10,8,12))
  add(paste0("nneg.", m), m, xi=c(3,1,2), ni=c(10,0,12)); add(paste0("noni.", m), m, xi=c(3,1,2))
}
for (m in c("IR","IRLN","IRS","IRFT")) {
  add(paste0("tneg.", m), m, xi=c(3,1,2), ti=c(10,0,12)); add(paste0("xneg.", m), m, xi=c(3,-1,2), ti=c(10,8,12)); add(paste0("noti.", m), m, xi=c(3,1,2))
}
for (m in c("MD","SMD","SMDH","ROM","RPB","RBIS","D2ORN","D2ORL","CVR","VR","SMD1","SMD1H","MC","SMCC","SMCR","SMCRH","ROMC","CVRC","VRC")) {
  add(paste0("sdneg.", m), m, m1i=c(1,2,3), m2i=c(2,2,1), sd1i=c(1,-1,1), sd2i=c(1,1,1), n1i=c(10,10,10), n2i=c(10,10,10), ni=c(10,10,10), ri=c(0.5,0.5,0.5))
  add(paste0("nneg.", m), m, m1i=c(1,2,3), m2i=c(2,2,1), sd1i=c(1,1,1), sd2i=c(1,1,1), n1i=c(10,0,10), n2i=c(10,10,10), ni=c(10,0,10), ri=c(0.5,0.5,0.5))
  add(paste0("rbig.", m), m, m1i=c(1,2,3), m2i=c(2,2,1), sd1i=c(1,1,1), sd2i=c(1,1,1), n1i=c(10,10,10), n2i=c(10,10,10), ni=c(10,10,10), ri=c(0.5,1.5,0.5))
}
for (m in c("COR","UCOR","ZCOR")) {
  add(paste0("rbig.", m), m, ri=c(0.3,1.2,-0.2), ni=c(20,20,20)); add(paste0("nneg.", m), m, ri=c(0.3,0.1,-0.2), ni=c(20,0,20)); add(paste0("noni.", m), m, ri=c(0.3,0.1,-0.2))
}
for (m in c("PCOR","ZPCOR")) { add(paste0("noargs.", m), m, ti=c(2,1,3), ni=c(20,20,20)); add(paste0("nneg.", m), m, ti=c(2,1,3), mi=c(1,1,1), ni=c(20,0,20)); add(paste0("mneg.", m), m, ti=c(2,1,3), mi=c(1,0,1), ni=c(20,20,20)); add(paste0("df.", m), m, ti=c(2,1,3), mi=c(1,1,19), ni=c(20,20,20)) }
for (m in c("SPCOR","ZSPCOR")) { add(paste0("r2.", m), m, ri=c(0.3,0.2,0.1), r2i=c(0.2,1.3,0.1), mi=c(1,1,1), ni=c(20,20,20)); add(paste0("nneg.", m), m, ri=c(0.3,0.2,0.1), r2i=c(0.2,0.3,0.1), mi=c(1,1,1), ni=c(20,0,20)); add(paste0("mneg.", m), m, ri=c(0.3,0.2,0.1), r2i=c(0.2,0.3,0.1), mi=c(1,0,1), ni=c(20,20,20)); add(paste0("df.", m), m, ri=c(0.3,0.2,0.1), r2i=c(0.2,0.3,0.1), mi=c(1,1,19), ni=c(20,20,20)) }
for (m in c("MN","MNLN","CVLN","SDLN")) { add(paste0("sdneg.", m), m, mi=c(1,2,3), sdi=c(1,-1,1), ni=c(10,10,10)); add(paste0("nneg.", m), m, mi=c(1,2,3), sdi=c(1,1,1), ni=c(10,0,10)) }
for (m in c("ARAW","AHW","ABT")) { add(paste0("abig.", m), m, ai=c(0.5,1.5,0.7), mi=c(5,5,5), ni=c(10,10,10)); add(paste0("nneg.", m), m, ai=c(0.5,0.4,0.7), mi=c(5,5,5), ni=c(10,0,10)); add(paste0("mneg.", m), m, ai=c(0.5,0.4,0.7), mi=c(5,0,5), ni=c(10,10,10)) }
add("nomeasure", NULL, yi=1)
add("badmeasure", "XXX", ai=1)
add("vtype.bad", "SMD", m1i=c(1,2), m2i=c(2,1), sd1i=c(1,1), sd2i=c(1,1), n1i=c(10,10), n2i=c(10,10), vtype="ZZ")
add("vtype.len", "SMD", m1i=c(1,2), m2i=c(2,1), sd1i=c(1,1), sd2i=c(1,1), n1i=c(10,10), n2i=c(10,10), vtype=c("LS","UB","HO"))
add("add.len", "OR", ai=two$ai, bi=two$bi, ci=two$ci, di=two$di, add=c(0.5,0.5,0.5))
add("to.bad", "OR", ai=two$ai, bi=two$bi, ci=two$ci, di=two$di, to="zzz")
add("subset.len", "OR", ai=two$ai, bi=two$bi, ci=two$ci, di=two$di, subset=c(TRUE,FALSE))
add("slab.len", "OR", ai=two$ai, bi=two$bi, ci=two$ci, di=two$di, slab=c("a","b"))
add("flip.len", "OR", ai=two$ai, bi=two$bi, ci=two$ci, di=two$di, flip=c(TRUE,FALSE))
add("len.mismatch", "OR", ai=c(1,2,3), bi=c(1,2), ci=c(1,2,3), di=c(1,2,3))
add("yivi.noargs", "GEN", yi=c(1,2,3))
add("cutoff.len", "OR", ai=two$ai, bi=two$bi, ci=two$ci, di=two$di, cutoff=c(1,2))
add("cutoff.chr", "OR", ai=two$ai, bi=two$bi, ci=two$ci, di=two$di, cutoff="a")
out <- list()
for (cs in C) {
  a <- cs$args; m <- cs$measure
  r <- tryCatch({ x <- suppressWarnings(do.call(escalc, c(if (is.null(m)) list() else list(measure=m), a))); list(yi=as.numeric(x$yi), vi=as.numeric(x$vi)) },
                error=function(e) list(error=conditionMessage(e)))
  r$id <- cs$id; r$measure <- m; r$args <- a; out[[length(out)+1]] <- r
}
write_json(out, "data/cov_escalc_err_R.json", auto_unbox=TRUE, digits=NA, null="null", na="string")
cat(length(out), "cases,", sum(vapply(out, function(z) !is.null(z$error), TRUE)), "R errors\n")
