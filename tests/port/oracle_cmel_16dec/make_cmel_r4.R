# CM.EL oracle of 16 December 2026 (owner ruling, option B of planning/w5/cmel-sheet-16dec/SHEET.md): the 13 cases of tests/port/data/oracle-w6-glmm.json.gz
# (rma.glmm, model = "CM.EL", default Hessian) whose R value is the noisy default (numDeriv, r = 16), refitted by R with the SAME call and the
# numDeriv Hessian taken with r = 4 instead (R's own non-default setting; numDeriv::hessian is wrapped so that method.args$r = 16 becomes 4).
# Output: oracle-cmel-r4.json, {id: {field: numeric vector}} (matrices column-major).  Run: R_LIBS_SITE= R_LIBS=<Rlib-5.3-4> Rscript make_cmel_r4.R
suppressMessages({library(metafor); library(jsonlite)})
ids <- c("OR.bcg.CM.EL.ML", "OR.bcg.tdist-TRUE.CM.EL", "OR.bcg.tdist-FALSE-over-test-t.CM.EL", "OR.bcg.level-0.99.CM.EL", "OR.bcg.btt-2.CM.EL",
         "OR.bcg.digits-2.CM.EL", "OR.bcg00.drop00-TRUE.CM.EL", "OR.bcg.k2.CM.EL.ML", "ctrl.optimizer.nlminb.CM.EL.ML", "ctrl.optimizer.nloptr.CM.EL.ML",
         "ctrl.tau2tol-1e-2.CM.EL.ML", "ctrl.tau2tol-0.CM.EL.ML", "ctrl.hesspack.numDeriv.CM.EL.ML")
calls <- c(
 "rma.glmm(measure = \"OR\", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = bcg, model = \"CM.EL\", method = \"ML\")",
 NA)
args <- commandArgs(TRUE)
oracle <- fromJSON(args[1], simplifyVector = FALSE)    # tests/port/data/oracle-w6-glmm.json (uncompressed copy made by the caller)
bcg <- dat.bcg
bcg00 <- bcg; bcg00$tpos[2] <- 0; bcg00$cpos[2] <- 0; bcg00$tpos[3] <- 0
orig <- numDeriv::hessian
wrap <- function(func, x, method = "Richardson", method.args = list(), ...) {
  if (!is.null(method.args$r) && method.args$r == 16) method.args$r <- 4
  orig(func, x, method = method, method.args = method.args, ...) }
assignInNamespace("hessian", wrap, "numDeriv")
fields <- c("beta", "se", "zval", "pval", "ci.lb", "ci.ub", "vb", "tau2", "se.tau2", "ci.lb.tau2", "ci.ub.tau2", "I2", "H2", "vt", "QE.Wld", "QEp.Wld",
            "QE.LRT", "QEp.LRT", "QE.df", "QM", "QMdf", "QMp")
out <- list()
for (cs in oracle$cases) if (cs$id %in% ids) {
  f <- tryCatch(suppressWarnings(eval(parse(text = cs$call))), error = function(e) e)
  if (inherits(f, "error")) { out[[cs$id]] <- list(error = conditionMessage(f)); next }
  out[[cs$id]] <- c(list(call = cs$call), setNames(lapply(fields, function(z) { v <- f[[z]]; if (is.null(v)) NULL else as.numeric(v) }), fields))
  cat(cs$id, "se", format(f$se, digits = 10), "se.tau2", format(f$se.tau2, digits = 10), "QE.Wld", format(f$QE.Wld, digits = 10), "\n")
}
stopifnot(all(ids %in% names(out)))
writeLines(toJSON(out, auto_unbox = FALSE, digits = I(17), na = "null", null = "null"), "oracle-cmel-r4.json")
