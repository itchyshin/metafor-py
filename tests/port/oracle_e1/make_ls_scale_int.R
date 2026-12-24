# New oracle for the case "ls-scale-int" of tests/port/test_rma_uni.py, captured from LIVE R 4.6.0 / metafor 5.3-4 on macOS arm64 (17 Dec 2026).
# MEASURED CAUSE of the old failure (checked; replaces the first guess "another BLAS"): the stored oracle (oracle-w2-rma.json) holds the data
# (meta.data) and the R values at 15 significant digits (jsonlite digits=NA), and the old test feeds the port those rounded data.  This fit is flat in
# alpha (se.alpha 0.54), so data rounded at 1e-15 move ci.ub.alpha by 1.2e-8 relative (the test's rtol is 1e-8).  Here the data and the R values are
# written with 17 significant digits; the port is then bit-exact to live R on this machine (path, alpha, H, va).
# The old test and the old oracle are untouched and still fail (1.2e-8 vs 1e-8).
# Run from this folder: ORACLE_LIB=<Rlib-5.3-4> R_LIBS_SITE= R_LIBS=<Rlib-5.3-4> Rscript make_ls_scale_int.R
source("w2-common.R")
CTL <- list(threshold=1e-12, maxiter=1000)
sp <- list(id="ls-scale-int", data="bcg", args=list(yi="@yi", vi="@vi", scale="~1", method="REML", control=CTL))
out <- runcase(sp)$out
write_json(list(meta=list(R=R.version.string, metafor=as.character(packageVersion("metafor")), slice="E1-ls-scale-int-live", platform=R.version$platform,
  data=dump_data(), control=CTL), cases=list(out)), "../oracle_uni/oracle-e1-ls-scale-int-live.json", auto_unbox=TRUE, digits=I(17), na="string", pretty=TRUE, null="null")
