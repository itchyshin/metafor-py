# R metafor 5.3-4 values for tests/port/test_round2_transf_22dec.py: every transf.* function at infinite, missing and
# extreme input. Run in this folder: Rscript transf.R > transf_r.out
# One line per call: name, tab, values with 17 significant digits (or "ERROR: " and the message), tab, W if R warned.
suppressPackageStartupMessages(library(metafor))
xs <- list(pinf=Inf, ninf=-Inf, nan=NaN, na=NA_real_, zero=0, one=1, mone=-1, half=0.5, mhalf=-0.5, two=2, mtwo=-2, big=1e308, mbig=-1e308, tiny=1e-320, e3=1000, me3=-1000, e2=40, me2=-40,
           vec=c(-Inf, -1, 0, 0.3, 1, Inf, NA), vec2=c(0.2, NaN, 0.9))
fns <- sort(ls("package:metafor", pattern="^transf\\."))
for (fn in fns) { f <- get(fn); a <- names(formals(f))
  for (xn in names(xs)) { x <- xs[[xn]]
    extra <- list()
    if ("targs" %in% a) { if (fn == "transf.ipft.hm") extra <- list(targs=list(ni=c(10, 20, 35))) else if (fn == "transf.dtomd") extra <- list(targs=list(sd=2)) else extra <- list(list(targs=list(tau2=0.5)), list(targs=list(tau2=0)), list(targs=list(tau2=4)), list(targs=list(tau2=0.5, lower=-2, upper=3))) }
    if ("ni" %in% a) extra <- list(ni=20); if ("ti" %in% a) extra <- list(ti=20); if ("n1i" %in% a) extra <- list(n1i=12, n2i=20); if ("pc" %in% a) extra <- list(pc=0.3); if ("pi" %in% a) extra <- list(pi=0.3)
    variants <- if (length(extra) && is.null(names(extra))) extra else list(extra)
    for (vi in seq_along(variants)) { w <- character()
      r <- tryCatch(withCallingHandlers(do.call(f, c(list(x), variants[[vi]])), warning=function(c) { w <<- c(w, conditionMessage(c)); invokeRestart("muffleWarning") }), error=function(e) paste("ERROR:", substr(conditionMessage(e),1,80)))
      cat(fn, ".", xn, ".", vi, "\t", if (is.character(r)) r else paste(sprintf("%.17g", as.numeric(r)), collapse=" "), "\t", if (length(w)) "W" else "", "\n", sep="") } } }
