# R metafor 5.3-4 oracle for tests/test_paper_equalto_regression.py (cases after Williams et al. 2026, RSM, doi 10.1017/rsm.2026.10128).
# Run from this directory:  Rscript paper_equalto_make_oracle.R   (reads paper_equalto_fixture.json, writes paper_equalto_oracle_r534.json)
suppressMessages({library(metafor, lib.loc = "~/metafor-work/Rlib-5.3-4"); library(jsonlite)})
stopifnot(as.character(packageVersion("metafor")) == "5.3.4")
fx <- fromJSON("paper_equalto_fixture.json", simplifyVector = TRUE)
ctl <- function(REMLf = TRUE) list(optimizer = "nlminb", rel.tol = 1e-10, REMLf = REMLf)
ex <- function(f) {
  fs <- as.vector(fitstats(f)); stopifnot(length(fs) == 5)  # order: ll, dev, AIC, BIC, AICc
  list(beta = as.vector(f$beta), se = f$se, zval = f$zval, pval = f$pval, ci.lb = f$ci.lb, ci.ub = f$ci.ub,
       sigma2 = f$sigma2, tau2 = f$tau2, rho = f$rho, k = f$k, QE = f$QE, QEdf = f$k - f$p,
       ll = fs[1], dev = fs[2], AIC = fs[3], BIC = fs[4], AICc = fs[5], conv = f$conv)
}
out <- list()
# (1)(2) assink-like multilevel, vcalc rho = 0.6, REML and ML, REMLf TRUE (default) and FALSE
A <- as.data.frame(fx$assink)
VCV <- vcalc(vi, cluster = study, obs = id, data = A, rho = 0.6)
out$vcv_sum <- sum(VCV)
for (m in c("REML", "ML")) for (rf in c(TRUE, FALSE)) {
  f <- rma.mv(yi, V = VCV, random = list(~ 1 | study, ~ 1 | id), data = A, method = m, control = ctl(rf))
  out[[sprintf("assink-%s-REMLf%s", m, rf)]] <- ex(f)
}
# (3) bivariate UN, long format, V = diag(vi)
B <- as.data.frame(fx$bcg); B$group <- factor(B$group, levels = c("vacc", "ctrl"))
for (rf in c(TRUE, FALSE)) {
  f <- rma.mv(yi, vi, mods = ~ group - 1, random = ~ group | study, struct = "UN", data = B, method = "REML", control = ctl(rf))
  e <- ex(f); e$G <- f$G; out[[paste0("bcg-UN-REML-REMLf", rf)]] <- e
}
f <- rma.mv(yi, vi, mods = ~ group - 1, random = ~ group | study, struct = "UN", data = B, method = "ML", control = ctl())
e <- ex(f); e$G <- f$G; out[["bcg-UN-ML-REMLfTRUE"]] <- e
# (4) five random terms, one with a correlation matrix (phylogeny), Nfixing moderator, no intercept
P <- as.data.frame(fx$phylo[c("yi", "vi", "species", "phylo", "ACC", "experiment", "Nfixing", "id")])
Rm <- as.matrix(fx$phylo$R); rownames(Rm) <- colnames(Rm) <- fx$phylo$Rnames
P$Nfixing <- factor(P$Nfixing)
for (rf in c(TRUE, FALSE)) {
  f <- rma.mv(yi, vi, mods = ~ Nfixing - 1, random = list(~ 1 | experiment, ~ 1 | ACC, ~ 1 | species, ~ 1 | phylo, ~ 1 | id),
              R = list(phylo = Rm), data = P, method = "REML", control = ctl(rf))
  out[[paste0("phylo5-REML-REMLf", rf)]] <- ex(f)
}
# (5) does rma.uni(scale=) accept a random-effects term?  Record the R error text.
set.seed(1); d <- data.frame(yi = rnorm(10), vi = runif(10, .1, .3), g = rep(1:5, 2))
w <- NULL
r <- withCallingHandlers(try(rma(yi, vi, scale = ~ 1 | g, data = d), silent = TRUE),
                         warning = function(x) { w <<- c(w, conditionMessage(x)); invokeRestart("muffleWarning") })
out$scale_re <- list(is_error = inherits(r, "try-error"), warnings = w, model_class = class(r)[1],
                     scale_formula = if (inherits(r, "try-error")) NULL else deparse(r$formula.scale),
                     alpha_names = if (inherits(r, "try-error")) NULL else rownames(r$alpha),
                     Z_colnames = if (inherits(r, "try-error")) NULL else colnames(r$Z), s_nlevels = NULL)
write(toJSON(out, digits = NA, auto_unbox = TRUE, pretty = TRUE, null = "null"), "paper_equalto_oracle_r534.json")
