# E2 (17 Dec 2026): copy of py-cmel-16dec/evidence/cmel-r2-evidence.R restricted to the data set of the update() CM.EL cases (usD, ML; update cases glmm/gFS/model_CMEL/q and /print of the update lane); rerun live today; the file it was copied from is unchanged.
# CM.EL R2 evidence (16 December 2026; owner ruling of 16 December 2026, option B): R 4.6.0, metafor 5.3-4 (Rlib-5.3-4), vecLib BLAS.
# For the four data sets behind the Python CM.EL cases (bcg ML and bcg FE: fits, mh; pcT: pc; rtT: rt; usD: us), fit rma.glmm(model = "CM.EL") under R's DEFAULT numerical
# Hessian and under R's own non-default settings (hessianCtrl r = 4, r = 8; hesspack = "pracma"; hesspack = "calculus") and write every quantity that the failing cases
# are made of: se, vb, zval, pval, ci.lb, ci.ub, se.tau2, QE.Wld, QEp.Wld, QM, QMp (one row each).  No port code.  Output: e2-update-cmel-R.tsv.
suppressMessages(library(metafor))
D <- list(
  bcg = dat.bcg[, c("tpos", "tneg", "cpos", "cneg")],
  pcT = data.frame(tpos = c(10, 8, 15, 3, 12, 7, 9, 20), tneg = c(90, 92, 85, 97, 88, 93, 91, 80), cpos = c(5, 9, 6, 7, 4, 10, 8, 12), cneg = c(95, 91, 94, 93, 96, 90, 92, 88)),
  rtT = data.frame(tpos = c(12, 9, 16, 4, 13, 8, 10, 21), tneg = c(88, 91, 84, 96, 87, 92, 90, 79), cpos = c(6, 10, 7, 8, 5, 11, 9, 13), cneg = c(94, 90, 93, 92, 95, 89, 91, 87)),
  usD = data.frame(tpos = c(20, 5, 30, 8, 25, 9, 12, 6, 28, 4), tneg = c(40, 35, 40, 27, 40, 36, 38, 24, 47, 21), cpos = c(10, 9, 12, 15, 10, 13, 19, 12, 8, 10), cneg = c(50, 32, 57, 18, 52, 33, 29, 17, 66, 14)))
settings <- list(default = list(), r4 = list(hessianCtrl = list(r = 4)), r8 = list(hessianCtrl = list(r = 8)), pracma = list(hesspack = "pracma"), calculus = list(hesspack = "calculus"))
runs <- list(c("usD", "ML"))
out <- data.frame(data = character(), method = character(), setting = character(), quantity = character(), value = numeric(), stringsAsFactors = FALSE)
for (rn in runs) for (s in names(settings)) {
  d <- D[[rn[1]]]
  f <- suppressWarnings(rma.glmm(measure = "OR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = d, model = "CM.EL", method = rn[2], control = settings[[s]]))
  q <- c(beta = f$beta[1], se = f$se[1], vb = f$vb[1, 1], zval = f$zval[1], pval = f$pval[1], ci.lb = f$ci.lb[1], ci.ub = f$ci.ub[1], se.tau2 = if (is.null(f$se.tau2)) NA else f$se.tau2,
         QE.Wld = f$QE.Wld, QEp.Wld = f$QEp.Wld, QM = f$QM, QMp = f$QMp)
  out <- rbind(out, data.frame(data = rn[1], method = rn[2], setting = s, quantity = names(q), value = as.numeric(q)))
}
write.table(out, "e2-update-cmel-R.tsv", sep = "\t", quote = FALSE, row.names = FALSE)
cat(sprintf("%d rows\n", nrow(out)))
