# New oracle for tests/port/test_nlminb.py::test_ls_norm_alpha_within_1e6_of_R (case ls-norm of oracle-w2-rma.json), captured from LIVE R 4.6.0 /
# metafor 5.3-4 (vecLib) on macOS arm64 (17 Dec 2026) with the data and the values at 17 significant digits.  The old oracle holds 15 digits.
# The likelihood is flat in the scale intercept (R stops at alpha[2] = -24.16).  The old test and oracle are untouched.
# Run from this folder: ORACLE_LIB=<Rlib-5.3-4> R_LIBS_SITE= R_LIBS=<Rlib-5.3-4> Rscript make_ls_scale_int.R
source("w2-common.R")
CTL <- list(threshold=1e-12, maxiter=1000)
sp <- list(id="ls-norm", data="norm", args=list(yi="@yi", vi="@vi", mods="~grp", scale="~grp", method="REML", control=CTL))
out <- runcase(sp)$out
write_json(list(meta=list(R=R.version.string, metafor=as.character(packageVersion("metafor")), slice="E1-ls-norm-live", platform=R.version$platform,
  data=dump_data(), control=CTL), cases=list(out)), "../oracle_uni/oracle-e1-ls-norm-live.json", auto_unbox=TRUE, digits=I(17), na="string", pretty=TRUE, null="null")
