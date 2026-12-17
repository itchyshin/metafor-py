# R1 test (existing rule): kon data, rma.mv(yi, vi, random=~1|district/school, optimizer=OPT); seed 0 = stored values, seeds 1..20: every non-integer
# input (yi, vi) multiplied by (1 + 1e-12 * runif(-1,1)).  Records beta, se, pval, ci.lb, sigma2 per seed, or the error.
args <- commandArgs(TRUE); opt <- args[1]
suppressMessages(library(metafor)); suppressMessages(library(jsonlite))
inp <- fromJSON("inputs.json", simplifyVector = FALSE)
d <- as.data.frame(lapply(inp$data$kon, function(v) vapply(v, function(z) if (is.null(z)) NA_real_ else if (is.character(z) && is.na(suppressWarnings(as.numeric(z)))) NA_real_ else as.numeric(z), 0)))
d0 <- inp$data$kon
d <- as.data.frame(lapply(d0, function(v) if (all(vapply(v, is.numeric, NA))) as.numeric(unlist(v)) else unlist(v)), stringsAsFactors = FALSE)
out <- list()
for (s in 0:20) {
  dd <- d
  if (s > 0) { set.seed(s); for (nm in c("yi", "vi")) dd[[nm]] <- dd[[nm]] * (1 + 1e-12 * runif(nrow(dd), -1, 1)) }
  r <- tryCatch(suppressWarnings(rma.mv(yi, vi, random = ~ 1 | district/school, data = dd, control = list(optimizer = opt))), error = function(e) conditionMessage(e))
  out[[as.character(s)]] <- if (is.character(r)) list(error = r) else list(beta = as.numeric(r$beta), se = as.numeric(r$se), pval = r$pval, ci.lb = r$ci.lb, sigma2 = r$sigma2)
}
writeLines(toJSON(out, auto_unbox = TRUE, digits = NA, na = "string"), sprintf("jitter-%s.json", opt))
