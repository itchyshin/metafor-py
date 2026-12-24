# Oracle for tests/test_permutest_ls_lsa6_live.py: the four LSA6 cases of tests/port/oracle_methods/oracle-w4-permutest.json (exact permutation test
# of an rma.ls fit of 6 studies: mods = ablat, scale = one + year, ML) from live R (metafor 5.3-4, R 4.6.0, macOS arm64 vecLib), hex floats.
# Many of the 360 / 720 permuted refits stop in R (NA rows), and which ones stop depends on the last bits: the block "jitter" holds the NA counts
# and p-values of 20 runs with yi and vi multiplied by 1 + 1e-12 * runif(-1, 1) (set.seed(1..20)).
# Run from this directory:  R_LIBS_SITE= R_LIBS=<library with metafor 5.3-4> Rscript make_oracle.R   (writes oracle.json)
suppressMessages(library(metafor)); library(jsonlite)
o <- fromJSON("../port/oracle_methods/oracle-w4-permutest.json", simplifyVector = FALSE)
g <- function(nm) as.numeric(unlist(o$inputs$bcg[[nm]]))
bcg <- data.frame(yi = g("yi"), vi = g("vi"), ablat = g("ablat"), year = g("year"), one = g("one"))
CTL <- list(threshold = 1e-12, maxiter = 1000)
h <- function(x) as.list(sprintf("%a", as.numeric(unlist(x))))
na <- function(x) sum(is.na(unlist(x)))
run <- function(d, args, full = TRUE) {
  f <- suppressWarnings(rma(yi = d$yi, vi = d$vi, method = "ML", control = CTL, test = "z", level = 95, mods = as.matrix(d[, "ablat", drop = FALSE]), scale = as.matrix(d[, c("one", "year"), drop = FALSE])))
  r <- suppressWarnings(do.call(permutest, c(list(f), args)))
  out <- list(pval = h(r$pval), QMp = h(r$QMp), pval_alpha = h(r$pval.alpha), QSp = h(r$QSp), na_QM_perm = na(r$QM.perm), na_QS_perm = na(r$QS.perm))
  if (full) out <- c(out, list(QM_perm = h(r$QM.perm), QS_perm = h(r$QS.perm), zval_perm = h(as.matrix(r$zval.perm)), beta_perm = h(as.matrix(r$beta.perm)),
                               zval_alpha_perm = h(as.matrix(r$zval.alpha.perm)), alpha_perm = h(as.matrix(r$alpha.perm)), alpha = h(f$alpha), beta = h(f$beta),
                               exact_iter = r$exact.iter, Z_exact_iter = r$Z.exact.iter, m_alpha = r$m.alpha))
  out
}
cases <- list("LSA6/exact" = list(exact = TRUE), "LSA6/skip.alpha" = list(exact = TRUE, skip.alpha = TRUE), "LSA6/att=2" = list(exact = TRUE, att = 2, skip.beta = TRUE),
              "LSA6/btt=2" = list(exact = TRUE, btt = 2, skip.alpha = TRUE))
out <- list(meta = list(R = R.version.string, metafor = as.character(packageVersion("metafor")), platform = R.version$platform), cases = list(), jitter = list())
for (nm in names(cases)) out$cases[[nm]] <- run(bcg[1:6, ], cases[[nm]])
for (s in 1:20) { set.seed(s); d <- bcg[1:6, ]; d$yi <- d$yi * (1 + 1e-12 * runif(6, -1, 1)); d$vi <- d$vi * (1 + 1e-12 * runif(6, -1, 1))
  out$jitter[[s]] <- tryCatch(run(d, cases[[1]], full = FALSE), error = function(e) list(error = conditionMessage(e))) }
writeLines(toJSON(out, auto_unbox = TRUE), "oracle.json")
for (nm in names(out$cases)) cat(nm, "QM.perm NA", out$cases[[nm]]$na_QM_perm, "; QS.perm NA", out$cases[[nm]]$na_QS_perm, "\n")
cat("jitter NA counts QM:", sapply(out$jitter, function(z) if (is.null(z$error)) z$na_QM_perm else -1), "\n")
cat("jitter NA counts QS:", sapply(out$jitter, function(z) if (is.null(z$error)) z$na_QS_perm else -1), "\n")
