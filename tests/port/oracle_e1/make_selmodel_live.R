# New oracle (17 Dec 2026, E1) for the selmodel cases that failed the old oracles with the rma_uni R-order default, captured from LIVE R 4.6.0 /
# metafor 5.3-4 (vecLib) on macOS arm64, with the data and the values at 17 significant digits (the old oracles hold 15 digits, and these fits are
# very sensitive to the data in the last digits: R's own selmodel(negexp, "less") moves ci.lb by 0.046 under a 1e-12 relative jitter of yi and vi).
# Old tests and old oracles are untouched: tests/port/test_selmodel_methods.py [hack/negexp/less, hack/negexp1/less, hack/halfnorm2/two.sided],
# tests/port/test_s7_oracle.py::test_selmodel_fits_match_oracle.
# Run from this folder: R_LIBS_SITE= R_LIBS=<Rlib-5.3-4> Rscript make_selmodel_live.R   (writes ../oracle_uni/oracle-e1-selmodel-live.json)
suppressMessages(library(metafor)); suppressMessages(library(jsonlite))
stopifnot(as.character(packageVersion("metafor")) == "5.3.4")
CTL <- list(threshold=1e-12, maxiter=1000)
bcg <- escalc(measure="RR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg)
hack <- dat.hackshaw1998
num <- function(x) if (is.null(x)) NULL else as.numeric(x)
runsel <- function(d, type, alt) {
  r <- suppressWarnings(rma(yi, vi, data=d, method="ML", control=CTL))
  s <- suppressWarnings(selmodel(r, type=type, alternative=alt))
  list(beta=num(s$beta), se=num(s$se), tau2=num(s$tau2), delta=num(s$delta), se.delta=num(s$se.delta), ci.lb=num(s$ci.lb), ci.ub=num(s$ci.ub),
       ci.lb.delta=num(s$ci.lb.delta), ci.ub.delta=num(s$ci.ub.delta), ll=num(s$ll), LRT=num(s$LRT), LRTp=num(s$LRTp)) }
cases <- list(
  list(id="hack/negexp/less", data="hack", type="negexp", alt="less"),
  list(id="hack/negexp1/less", data="hack", type="negexp1", alt="less"),
  list(id="hack/halfnorm2/two.sided", data="hack", type="halfnorm2", alt="two.sided"))
for (ty in c("beta", "halfnorm", "negexp", "logistic", "power")) cases[[length(cases)+1]] <- list(id=paste0("bcg/", ty), data="bcg", type=ty, alt="greater")
out <- lapply(cases, function(cs) { d <- if (cs$data == "hack") hack else bcg; c(cs, list(data_yi=as.numeric(d$yi), data_vi=as.numeric(d$vi), result=runsel(d, cs$type, cs$alt))) })
write_json(list(meta=list(R=R.version.string, metafor=as.character(packageVersion("metafor")), slice="E1-selmodel-live", platform=R.version$platform, control=CTL),
  cases=out), "../oracle_uni/oracle-e1-selmodel-live.json", auto_unbox=TRUE, digits=I(17), na="string", pretty=TRUE, null="null")
