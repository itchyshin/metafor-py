suppressPackageStartupMessages(library(metafor))
yi <- rep(0.3, 6); vi <- c(0.07, 0.04, 0.08, 0.09, 0.04, 0.02)
for (m in c("DL", "EE", "REML")) for (tst in c("z", "knha")) {
  f <- suppressWarnings(rma(yi, vi, method=m, test=tst))
  for (op in c("rstudent", "influence", "cooks.distance", "dfbetas", "dffits", "covratio", "hatvalues", "rstandard")) {
    r <- tryCatch({suppressWarnings(get(op)(f)); "OK"}, error=function(e) paste("ERR", conditionMessage(e)))
    cat(m, tst, op, "\t", r, "\n", sep=" ")
  }
}
