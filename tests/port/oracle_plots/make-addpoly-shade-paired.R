source("tests/port/fap_trace_lib.R")
# Run from the repository root with ORACLE_LIB set to the pinned metafor 5.3-4 library.
# The original BCG data are read directly from the old compressed plot oracle.
args <- commandArgs(TRUE)
input <- gzfile(args[[1]], "rt")
d <- jsonlite::fromJSON(paste(readLines(input), collapse="\n"))$data
close(input)
x <- rma(d$yi,d$vi,method="DL",slab=d$slab,measure="RR")
E <- mk_env()
pdf(NULL)
invisible(E$forest.rma(x, slab=d$slab, addfit=FALSE, ylim=c(-2,16), rows=3:15))
invisible(E$addpoly.predict.rma(predict(x), rows=1, addpred=TRUE, predstyle="shade",mlab="RE"))
dev.off()
tr <- Filter(function(z) identical(z$fn,"rect") && length(z$args$col) == 10000L,E$.trace)
stopifnot(length(tr)==1)
jsonlite::write_json(tr[[1]]$args[c("col", "border")],args[[2]],auto_unbox=TRUE,na="string")
cat("metafor",as.character(packageVersion("metafor")),"shade endpoints",head(tr[[1]]$args$col,1),tail(tr[[1]]$args$col,1),"\n")
