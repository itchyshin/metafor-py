# SPDX-License-Identifier: GPL-2.0-only
# R values for test_round4_kp_saturated_22dec.py: rma.mv() with as many coefficients as studies (R 4.6.0, metafor 5.3-4)
suppressMessages(library(metafor))
d <- data.frame(yi = c(-0.390625, -0.4375, 0.25, 0.8125), vi = c(0.5, 0.375, 0.25, 0.125), x1 = c(-0.125, 1.75, 0.5, -1),
                study = c("s2", "s1", "s1", "s2"), arm = c("a", "b", "a", "b"), id = 1:4)
h <- function(v) paste(sprintf("%a", v), collapse = " ")
rnd <- list(one = ~ 1 | study, two = list(~ 1 | study, ~ 1 | id), CS = ~ arm | study, HCS = ~ arm | study, UN = ~ arm | study)
for (nm in names(rnd)) for (m in c("ML", "REML")) {
  if (nm == "UN" && m == "REML") next   # R stops here: nlminb does not converge on the constant likelihood
  f <- suppressWarnings(rma.mv(yi, vi, mods = ~ x1 * arm, random = rnd[[nm]], struct = if (nm %in% c("CS", "HCS", "UN")) nm else "CS", method = m, data = d))
  cat(nm, m, h(f$beta), h(f$se), h(f$sigma2), h(f$tau2), h(f$rho), h(logLik(f)), sep = "|"); cat("\n")
}
