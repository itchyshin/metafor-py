# Oracle for tests/port/test_glmm_print_stars_r.py: the star column of print.rma.glmm() for eight patterns of p-values.
# Run:  Rscript tests/port/make_glmm_print_stars_oracle.R tests/port/data/glmm_print_stars_r534.json
suppressMessages(library(metafor))
out <- commandArgs(trailingOnly = TRUE)[1]
ai <- c(19,21,10,8,8,16); bi <- c(32,45,46,13,12,9); ci <- c(34,12,22,6,34,19); di <- c(44,28,33,14,46,33)
res <- rma.glmm(measure="OR", ai=ai, bi=bi, ci=ci, di=di, mods=cbind(a=c(1,4,2,8,5,7), b=c(1,0,1,1,0,0)), model="UM.FS")
pvs <- list(c(.0001,.03,.5), c(.03,.005,.5), c(.03,.07,.5), c(.07,.5,.5), c(.5,.5,.6), c(.0001,.07,.005), c(.03,.03,.03), c(.0001,.0001,.03))
L <- lapply(pvs, function(pv) {
   res$pval <- pv
   o <- capture.output(print(res)); i <- grep("Model Results", o)
   list(pval = pv, lines = o[(i+2):(i+5)])
})
writeLines(jsonlite::toJSON(list(session = paste(R.version.string, "metafor", packageVersion("metafor")), cases = L), auto_unbox = TRUE, digits = NA, pretty = TRUE), out)
