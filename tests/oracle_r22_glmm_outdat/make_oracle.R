# Oracle for tests/port/test_r22_glmm_outdat.py: rma.glmm()$outdat.f and $outdat in R (metafor 5.3-4).
# Run: R_LIBS_SITE= R_LIBS=/Users/z3437171/metafor-work/Rlib-5.3-4 Rscript make_oracle.R   (writes outdat_oracle.json next to this file)
suppressMessages({library(metafor); library(jsonlite)})
stopifnot(as.character(packageVersion("metafor")) == "5.3.4")
here <- dirname(normalizePath(sub("^--file=", "", grep("^--file=", commandArgs(FALSE), value = TRUE))))
bcg <- metadat::dat.bcg
bcgNA <- bcg; bcgNA$tpos[3] <- NA
irr <- data.frame(x1i = c(10, 8, 15, 3, 12, 7, 9, 20), t1i = c(100, 120, 150, 90, 110, 130, 95, 200),
                  x2i = c(5, 9, 6, 7, 4, 10, 8, 12), t2i = c(105, 115, 140, 100, 120, 125, 100, 190))
cases <- list(
  OR_UMFS = quote(rma.glmm(ai = tpos, bi = tneg, ci = cpos, di = cneg, data = bcg, measure = "OR", model = "UM.FS")),
  OR_UMFS_NA = quote(rma.glmm(ai = tpos, bi = tneg, ci = cpos, di = cneg, data = bcgNA, measure = "OR", model = "UM.FS")),
  OR_UMFS_subset = quote(rma.glmm(ai = tpos, bi = tneg, ci = cpos, di = cneg, data = bcg, measure = "OR", model = "UM.FS", subset = 1:7)),
  OR_UMRS = quote(rma.glmm(ai = tpos, bi = tneg, ci = cpos, di = cneg, data = bcg, measure = "OR", model = "UM.RS")),
  IRR_UMFS = quote(rma.glmm(x1i = x1i, x2i = x2i, t1i = t1i, t2i = t2i, data = irr, measure = "IRR", model = "UM.FS")),
  PLO_UMFS = quote(rma.glmm(xi = tpos, mi = tneg, data = bcg, measure = "PLO", model = "UM.FS")),
  OR_CMAL = quote(rma.glmm(ai = tpos, bi = tneg, ci = cpos, di = cneg, data = bcg, measure = "OR", model = "CM.AL"))
)
enc <- function(v) if (length(v) == 1 && is.na(v)) NULL else as.list(as.numeric(v))
out <- list()
for (nm in names(cases)) {
  fit <- suppressWarnings(eval(cases[[nm]]))
  out[[nm]] <- list(outdat.f = lapply(fit$outdat.f, enc), outdat = lapply(fit$outdat, enc),
                    names_f = names(fit$outdat.f), names = names(fit$outdat),
                    len_f = lapply(fit$outdat.f, length), len = lapply(fit$outdat, length))
}
writeLines(toJSON(out, auto_unbox = TRUE, null = "null", digits = NA, pretty = TRUE), file.path(here, "outdat_oracle.json"))
cat("wrote", file.path(here, "outdat_oracle.json"), "\n")
