# R oracle for tests/test_r21_glmm_other.py: x$outdat.f and x$outdat of rma.glmm fits (metafor 5.3-4).
# Run: R_LIBS_SITE= R_LIBS=/Users/z3437171/metafor-work/Rlib-5.3-4 Rscript make_oracle.R
suppressPackageStartupMessages(library(metafor))
library(jsonlite)
enc <- function(v) {
  if (is.null(v)) return(list(t = "NULL"))
  list(t = typeof(v), len = length(v), na = is.na(v), v = ifelse(is.na(v), 0, v))
}
bcg <- dat.bcg
bcgNA <- dat.bcg; bcgNA$tpos[3] <- NA; bcgNA$ablat[5] <- NA
bcg00 <- dat.bcg[1:6, ]; bcg00$tpos[2] <- 0; bcg00$cpos[2] <- 0
hart <- dat.hart1999
cases <- list(
  OR_UMFS   = quote(rma.glmm(ai = tpos, bi = tneg, ci = cpos, di = cneg, data = bcg, measure = "OR", model = "UM.FS")),
  OR_CMAL   = quote(rma.glmm(ai = tpos, bi = tneg, ci = cpos, di = cneg, data = bcg, measure = "OR", model = "CM.AL")),
  OR_n      = quote(rma.glmm(ai = tpos, n1i = tpos + tneg, ci = cpos, n2i = cpos + cneg, data = bcg, measure = "OR", model = "CM.AL")),
  OR_NA     = quote(rma.glmm(ai = tpos, bi = tneg, ci = cpos, di = cneg, mods = ~ ablat, data = bcgNA, measure = "OR", model = "CM.AL")),
  OR_subset = quote(rma.glmm(ai = tpos, bi = tneg, ci = cpos, di = cneg, data = bcg, measure = "OR", model = "CM.AL", subset = 2:9)),
  OR_drop00 = quote(rma.glmm(ai = tpos, bi = tneg, ci = cpos, di = cneg, data = bcg00, measure = "OR", model = "CM.AL")),
  IRR_UMFS  = quote(rma.glmm(x1i = x1i, x2i = x2i, t1i = t1i, t2i = t2i, data = hart, measure = "IRR", model = "UM.FS")),
  PLO       = quote(rma.glmm(xi = tpos, mi = tneg, data = bcg, measure = "PLO")),
  IRLN      = quote(rma.glmm(xi = x1i, ti = t1i, data = hart, measure = "IRLN"))
)
out <- list()
for (nm in names(cases)) {
  res <- suppressWarnings(eval(cases[[nm]]))
  out[[nm]] <- list(outdat.f = lapply(res$outdat.f, enc), outdat = lapply(res$outdat, enc),
                    names.f = names(res$outdat.f), names = names(res$outdat))
}
data <- list(bcg = as.list(bcg[, c("tpos", "tneg", "cpos", "cneg", "ablat")]),
             bcgNA = as.list(bcgNA[, c("tpos", "tneg", "cpos", "cneg", "ablat")]),
             bcg00 = as.list(bcg00[, c("tpos", "tneg", "cpos", "cneg", "ablat")]),
             hart = as.list(hart[, c("x1i", "x2i", "t1i", "t2i")]))
writeLines(toJSON(list(meta = list(R = R.version.string, metafor = as.character(packageVersion("metafor"))),
                       data = data, cases = out), auto_unbox = TRUE, digits = NA, na = "null"),
           "outdat_oracle.json")
cat("done\n")
