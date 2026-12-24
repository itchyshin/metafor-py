# New oracle for the case "ls-intercept-F" of tests/port/test_rma_uni.py, captured from LIVE R 4.6.0 / metafor 5.3-4 (vecLib) on macOS arm64
# (lane P0 of PLAN-PARITY-100, 20 Dec 2026) with the data and the values at 17 significant digits, as make_ls_scale_int.R does for "ls-scale-int".
# The stored oracle (oracle-w2-rma.json) holds the data at 15 significant digits; the old test feeds the port those rounded data and fails by 1.4e-8
# in pval.alpha / QSp against rtol 1e-8.  The old test and oracle are untouched.
# Run from this folder: R_LIBS_SITE= R_LIBS=<Rlib-5.3-4> Rscript make_p100_ls_intercept_F.R
source("w2-common.R")
CTL <- list(threshold=1e-12, maxiter=1000)
sp <- list(id="ls-intercept-F", data="bcg", args=list(yi="@yi", vi="@vi", mods="~ablat", scale="~ablat-1", method="REML", control=CTL))
out <- runcase(sp)$out
write_json(list(meta=list(R=R.version.string, metafor=as.character(packageVersion("metafor")), slice="p100-ls-intercept-F-live", platform=R.version$platform,
  data=dump_data(), control=CTL), cases=list(out)), "../oracle_uni/oracle-p100-ls-intercept-F-live.json", auto_unbox=TRUE, digits=I(17), na="string", pretty=TRUE, null="null")
