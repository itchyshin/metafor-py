# Oracle of tests/test_r21_asdf_family.py (cov2cor part): R's cov2cor() sets the diagonal to exactly 1, also where diag(V) is NA or NaN, so the VIF of a
# single coefficient is 1 whatever the variance is (vif(<rma.ls>, table = TRUE) on a boundary fit, where vcov(type = "alpha") is NA).  Run: Rscript tests/r21_asdf_family_make_oracle2.R
suppressMessages(library(metafor)); library(jsonlite)
cc <- function(V) suppressWarnings(cov2cor(V))
cases <- list(
  nan11 = matrix(NaN, 1, 1), na11 = matrix(NA_real_, 1, 1), na22 = matrix(c(NA, 1, 1, 4), 2), ok22 = matrix(c(4, 1, 1, 9), 2), neg22 = matrix(c(-4, 1, 1, 9), 2))
out <- lapply(cases, function(V) list(V = as.vector(V), n = nrow(V), cor = as.vector(cc(V))))
dets <- list(gvif_nan11 = {rb <- cc(matrix(NaN, 1, 1)); det(rb[1, 1, drop = FALSE]) * det(rb[-1, -1, drop = FALSE]) / det(rb)})
write(toJSON(list(cases = out, dets = dets, R = R.version.string, metafor = as.character(packageVersion("metafor"))), auto_unbox = TRUE, digits = NA, na = "string"), "tests/oracle_r21_asdf_family/cov2cor.json")
