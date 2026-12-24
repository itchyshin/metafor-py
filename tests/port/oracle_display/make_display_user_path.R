# Oracle for tests/port/test_display_user_path.py: what print(), summary() and the R-named generics
# write for each result class, on simulated data only.  Run with metafor 5.3-4:
#   Rscript tests/port/oracle_display/make_display_user_path.R
.libPaths(c("/Users/z3437171/metafor-work/Rlib-5.3-4", .libPaths()))
suppressMessages(library(metafor))
stopifnot(as.character(packageVersion("metafor")) == "5.3.4")
library(jsonlite)

out <- list(datasets = list(), cases = list())
cap <- function(id, expr) {
  msgs <- character(0)
  txt <- withCallingHandlers(capture.output(expr),
                             message = function(m) { msgs <<- c(msgs, conditionMessage(m)); invokeRestart("muffleMessage") },
                             warning = function(w) invokeRestart("muffleWarning"))
  out$cases[[length(out$cases) + 1]] <<- list(id = id, text = paste(txt, collapse = "\n"),
                                               message = paste(msgs, collapse = ""))
}

# d1: k = 20 estimates in 10 clusters of 2, with heterogeneity and one moderator
set.seed(20261128)
k <- 20
vi <- round(runif(k, 0.02, 0.2), 4)
cl <- rep(1:10, each = 2)
es <- 1:k
x <- round(rnorm(k), 3)
u <- rnorm(10, 0, 0.25)[cl]
yi <- round(0.3 + 0.2 * x + u + rnorm(k, 0, sqrt(vi + 0.05)), 4)
d1 <- data.frame(yi, vi, x, cl, es)
out$datasets$d1 <- d1

# d2: asymmetric funnel for trim-and-fill (small studies with large effects)
set.seed(7)
k2 <- 18
vi2 <- round(runif(k2, 0.01, 0.25), 4)
yi2 <- round(0.2 + 1.2 * sqrt(vi2) + rnorm(k2, 0, sqrt(vi2) * 0.6), 4)
d2 <- data.frame(yi = yi2, vi = vi2)
out$datasets$d2 <- d2

# d3: 2x2 tables
set.seed(11)
k3 <- 12
n1 <- sample(30:80, k3, TRUE); n2 <- sample(30:80, k3, TRUE)
ai <- rbinom(k3, n1, 0.3); ci <- rbinom(k3, n2, 0.2)
d3 <- data.frame(ai, n1i = n1, ci, n2i = n2)
out$datasets$d3 <- d3

# d4: very homogeneous estimates (tau^2 CI is the empty set)
d4 <- data.frame(yi = c(0.30, 0.31, 0.29, 0.30, 0.305, 0.295), vi = c(0.04, 0.05, 0.03, 0.06, 0.05, 0.04))
out$datasets$d4 <- d4

res  <- rma(yi, vi, data = d1)
resx <- rma(yi, vi, mods = ~ x, data = d1)
mv   <- rma.mv(yi, vi, random = ~ 1 | cl/es, data = d1)
mvx  <- rma.mv(yi, vi, mods = ~ x, random = ~ 1 | cl/es, data = d1)

cap("mv_print", print(mv))
cap("mvx_print", print(mvx))
cap("mv_summary", print(summary(mv)))
cap("robust_mv", print(robust(mv, cluster = cl)))
cap("robust_mvx", print(robust(mvx, cluster = cl)))
cap("robust_uni", print(robust(res, cluster = d1$cl)))
cap("robust_unix", print(robust(resx, cluster = d1$cl)))
cap("robust_unix_cr0", print(robust(resx, cluster = d1$cl, adjust = FALSE)))

r2 <- rma(yi, vi, data = d2)
cap("trimfill_L0", print(trimfill(r2)))
cap("trimfill_R0", print(trimfill(r2, estimator = "R0")))

sel_step <- selmodel(res, type = "stepfun", steps = c(0.025, 1))
cap("selmodel_step", print(sel_step))
sel_hn <- selmodel(res, type = "halfnorm")
cap("selmodel_halfnorm", print(sel_hn))
cap("selmodel_summary", print(summary(sel_step)))

g <- rma.glmm(measure = "OR", ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = d3)
cap("glmm_print", print(g))

cap("influence", print(influence(res)))
cap("regtest", print(regtest(res)))
cap("ranktest", print(ranktest(res)))
cap("fsn_rosenthal", print(fsn(yi, vi, data = d1)))
cap("fsn_orwin", print(fsn(yi, vi, data = d1, type = "Orwin")))
cap("fitstats", print(fitstats(res)))

r4 <- rma(yi, vi, data = d4)
cap("confint_null", print(confint(r4)))
cap("confint_plain", print(confint(res)))

Rm <- matrix(c(1, .3, .2, .3, 1, .4, .2, .4, 1), 3, dimnames = list(c("y", "x1", "x2"), c("y", "x1", "x2")))
out$datasets$Rm <- unname(Rm)
mr <- matreg(y = 1, x = 2:3, R = Rm, cov = FALSE, n = 100)
cap("matreg", print(mr))
cap("matreg_summary", print(summary(mr)))

setmfopt(digits = 2)
cap("mfopt_digits_uni", print(res))
cap("mfopt_digits_mv", print(mv))
setmfopt(digits = NULL)

writeLines(toJSON(out, digits = NA, auto_unbox = TRUE, pretty = FALSE),
           file.path(dirname(sub("--file=", "", grep("--file=", commandArgs(FALSE), value = TRUE))), "display_user_path.json"))
