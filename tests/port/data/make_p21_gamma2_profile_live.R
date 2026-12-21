# Live check of 21 Dec 2026 (owner ruling 3): profile(<rma.mv>, gamma2 = 1, steps = 4) on dat.berkey1998, the case pf.mv.gamma2 of
# data/cov_num_prof.txt, fitted again in R with metafor 5.3-4.  Writes the values, the warnings and the R session.
# Run from tests/port:  R_LIBS_SITE= R_LIBS=<lib with metafor 5.3-4> Rscript data/make_p21_gamma2_profile_live.R
suppressMessages({library(metafor); library(jsonlite)}); stopifnot(as.character(packageVersion("metafor")) == "5.3.4")
ber <- as.data.frame(dat.berkey1998); ber$id <- seq_len(nrow(ber))
mH <- rma.mv(yi, vi, mods=~outcome-1, random=list(~outcome|trial, ~outcome|id), struct=c("DIAG","CS"), data=ber)
warns <- character(0)
p <- withCallingHandlers(profile(mH, gamma2=1, plot=FALSE, progbar=FALSE, steps=4),
  warning=function(w) { warns <<- c(warns, conditionMessage(w)); invokeRestart("muffleWarning") })
out <- list(case="pf.mv.gamma2", call='profile(mH, gamma2=1, plot=FALSE, progbar=FALSE, steps=4)', date=as.character(Sys.Date()),
  gamma2=as.list(p$gamma2), ll=as.list(p$ll), warns=as.list(warns),
  blas=extSoftVersion()[["BLAS"]], lapack=La_library(), session=capture.output(sessionInfo()))
write_json(out, "data/p21_gamma2_profile_live_R.json", auto_unbox=TRUE, digits=NA, null="null", na="string", pretty=TRUE)
