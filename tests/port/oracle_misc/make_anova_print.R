# R 5.3-4 oracle: printed text of anova() results (Wald.btt, Wald.att, Wald.Xb, Wald.Za, LRT) for rma.ls and rma.uni fits.
# Simulated data only.  Run: Rscript make_anova_print.R  (writes anova_print.json)
.libPaths(c("~/metafor-work/Rlib-5.3-4", .libPaths()))
suppressMessages({library(metafor, lib.loc="~/metafor-work/Rlib-5.3-4"); library(jsonlite)})
stopifnot(as.character(packageVersion("metafor")) == "5.3.4")
set.seed(5)
k <- 30
d <- data.frame(yi = rnorm(k, .2, .4), vi = runif(k, .02, .1), x = rnorm(k), z = rnorm(k))
options(show.signif.stars = TRUE)
txt <- function(a, ...) paste(capture.output(print(a, ...)), collapse = "\n")
fz <- rma(yi, vi, mods = ~ x, scale = ~ z, data = d, method = "REML")
ft <- rma(yi, vi, mods = ~ x, scale = ~ z, data = d, method = "REML", test = "t")
fu <- rma(yi, vi, mods = ~ x, data = d, method = "REML")
fk <- rma(yi, vi, mods = ~ x, data = d, method = "REML", test = "knha")
out <- list(data = as.list(d))
out$cases <- list(
  ls_btt_z   = txt(anova(fz, btt = 2)),
  ls_btt_t   = txt(anova(ft, btt = 2)),
  ls_att_z   = txt(anova(fz, att = 2)),
  ls_att_t   = txt(anova(ft, att = 2)),
  ls_Xb_z    = txt(anova(fz, X = c(1, 0.5))),
  ls_Xb2_t   = txt(anova(ft, X = rbind(c(1, 0), c(1, 1)))),
  ls_Za_z    = txt(anova(fz, Z = c(1, 0.5))),
  ls_Za2_z   = txt(anova(fz, Z = rbind(c(1, 0), c(1, 1)))),
  ls_Za_t    = txt(anova(ft, Z = c(1, 0.5))),
  ls_Za2_t   = txt(anova(ft, Z = rbind(c(1, 0), c(1, 1)))),
  ls_Za_rhs  = txt(anova(fz, Z = rbind(c(1, 0), c(0, 1)), rhs = c(-2, 0))),
  uni_btt_z  = txt(anova(fu, btt = 2)),
  uni_btt_k  = txt(anova(fk, btt = 2)),
  uni_Xb_k   = txt(anova(fk, X = rbind(c(1, 0), c(1, 1)))))
write(toJSON(out, auto_unbox = TRUE, digits = NA, na = "null"), "anova_print.json")
cat("ok\n")
