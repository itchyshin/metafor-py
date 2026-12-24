# Oracle for tests/test_r21_infl_bias.py: R 4.6.0, metafor 5.3.4.  Run: R_LIBS_SITE= R_LIBS=<Rlib-5.3-4> Rscript tests/r21_infl_bias_make_oracle.R   (from the repository root)
.libPaths(c("/Users/z3437171/metafor-work/Rlib-5.3-4", .libPaths()))
suppressMessages(library(metafor)); suppressMessages(library(jsonlite))
stopifnot(as.character(packageVersion("metafor")) == "5.3.4")
num <- function(x) if (is.null(x)) NULL else unname(as.numeric(x))
out <- list(meta = list(R = R.version.string, metafor = as.character(packageVersion("metafor"))))

# ---- regtest(model = "lm"): the weighted lm of R (LINPACK dqrdc2 / dqrsl, chol2inv) -------------------------------------------------------------------------------
vi10 <- c(0.05, 0.012, 0.09, 0.008, 0.03, 0.15, 0.02, 0.065, 0.015, 0.11)
ni10 <- c(40, 160, 24, 250, 66, 14, 100, 30, 130, 18)
yi10 <- c(0.42, 0.11, 0.68, -0.05, 0.31, 0.93, 0.18, 0.55, -0.12, 0.74)
bcg <- escalc(measure = "RR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg)
egg <- escalc(measure = "OR", ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = dat.egger2001)
D <- list(
  eq10   = list(yi = rep(0.3, 10), vi = vi10, ni = ni10),               # all yi equal: the statistic is a ratio of rounding errors
  eq10b  = list(yi = rep(-1.7, 10), vi = vi10, ni = ni10),
  eq6    = list(yi = rep(0.1, 6), vi = c(0.03, 0.021, 0.05, 0.012, 0.07, 0.04), ni = c(60, 90, 35, 140, 25, 48)),
  yi10   = list(yi = yi10, vi = vi10, ni = ni10),
  bcg    = list(yi = as.numeric(bcg$yi), vi = as.numeric(bcg$vi), ni = as.numeric(dat.bcg$tpos + dat.bcg$tneg + dat.bcg$cpos + dat.bcg$cneg)),
  egger  = list(yi = as.numeric(egg$yi), vi = as.numeric(egg$vi), ni = as.numeric(dat.egger2001$n1i + dat.egger2001$n2i)),
  k3     = list(yi = c(0.2, 0.5, -0.1), vi = c(0.04, 0.09, 0.05), ni = c(30, 20, 40)),
  k2     = list(yi = c(0.2, 0.5), vi = c(0.04, 0.09), ni = c(30, 20)),
  vi0    = list(yi = yi10, vi = replace(vi10, 4, 0), ni = ni10)
)
cases <- list(
  list(d = "eq10",  predictor = "sei"), list(d = "eq10",  predictor = "vi"), list(d = "eq10",  predictor = "ninv"), list(d = "eq10",  predictor = "sqrtninv"),
  list(d = "eq10b", predictor = "sei"), list(d = "eq10b", predictor = "ninv"),
  list(d = "eq6",   predictor = "sei"), list(d = "eq6",   predictor = "vi"),
  list(d = "yi10",  predictor = "sei"), list(d = "yi10",  predictor = "ninv"),
  list(d = "bcg",   predictor = "sei"), list(d = "bcg",   predictor = "vi"), list(d = "bcg", predictor = "sqrtninv"),
  list(d = "egger", predictor = "sei"), list(d = "egger", predictor = "ninv"),
  list(d = "k3",    predictor = "sei"), list(d = "k2",    predictor = "sei"),
  list(d = "vi0",   predictor = "sei"), list(d = "vi0",   predictor = "ninv")
)
res <- list()
for (cs in cases) {
  d <- D[[cs$d]]
  r <- tryCatch(suppressWarnings(regtest(d$yi, vi = d$vi, ni = d$ni, model = "lm", predictor = cs$predictor, ret.fit = TRUE)), error = function(e) e)
  id <- paste0(cs$d, "/", cs$predictor)
  if (inherits(r, "error")) { res[[id]] <- list(id = id, d = cs$d, predictor = cs$predictor, error = conditionMessage(r)); next }
  tab <- suppressWarnings(coef(summary(r$fit)))
  res[[id]] <- list(id = id, d = cs$d, predictor = cs$predictor, zval = num(r$zval), pval = num(r$pval), dfs = num(r$dfs), est = num(r$est), ci.lb = num(r$ci.lb), ci.ub = num(r$ci.ub),
                    coef = num(tab[, 1]), se = num(tab[, 2]), t = num(tab[, 3]), p = num(tab[, 4]), residuals = num(r$fit$residuals))
}
out$data <- D; out$cases <- unname(res)
writeLines(toJSON(out, auto_unbox = TRUE, digits = I(17), null = "null", na = "null"), "tests/oracle_r21_infl_bias/regtest_lm.json")
