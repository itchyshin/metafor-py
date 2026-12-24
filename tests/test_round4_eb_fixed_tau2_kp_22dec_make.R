# R 5.3-4 values for tests/test_round4_eb_fixed_tau2_kp_22dec.py (hexadecimal doubles)
suppressMessages(library(metafor))
h <- function(nm, v) cat(nm, ": ", paste(sprintf("%a", as.numeric(v)), collapse=" "), "\n", sep="")
yi <- c(0x1.08p+0, -0x1.7cp+0, -0x1p-1); vi <- c(0x1.27p-2, 0x1.2cp-3, 0x1.5cp-3)
x1 <- c(0x1.f61p+9, 0x1.e42p+9, 0x1.031p+10)
f <- rma(yi, vi, mods=~poly(x1,2), method="EB", test="z", level=90, tau2=0.125, btt=3)
h("beta", f$beta); h("se", f$se); h("tau2", f$tau2); h("QM", f$QM); h("QMp", f$QMp)
h("REML", f$fit.stats$REML); h("ML", f$fit.stats$ML)
# the same model with x1 = c(1, 2.5, 4.5): R's own loop never ends for method "EB" here (the rounding noise of
# t(y) P y is negative, adj is -Inf); method "DL" with the same fixed tau2 gives the numbers the port must return
x1 <- c(1, 2.5, 4.5)
f <- rma(yi, vi, mods=~poly(x1,2), method="DL", test="z", tau2=0.125)
h("beta_dl", f$beta); h("se_dl", f$se)
