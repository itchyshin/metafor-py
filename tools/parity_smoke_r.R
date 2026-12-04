# SPDX-License-Identifier: GPL-2.0-or-later
# R side of the generic-by-class smoke matrix (Rose guard 2, ROSE-GAPS.md section 4).
#
# For every S3method(generic, class) row of the pinned metafor 5.3-4 NAMESPACE, build a small
# simulated fixture of that class and call the R generic with default arguments only. The outcome
# (ok / error, with the message) is the oracle: the Python and Julia smoke matrices expect the
# same outcome. Rows where R itself stops (e.g. confint on rma.glmm) are expected to error.
#
# Usage: Rscript tools/parity_smoke_r.R <pinned NAMESPACE> <out.tsv>
# Uses the private metafor 5.3-4 library. Simulated data only.

.libPaths(c("/Users/z3437171/metafor-work/Rlib-5.3-4", .libPaths()))
suppressPackageStartupMessages(library(metafor))
stopifnot(as.character(packageVersion("metafor")) == "5.3.4")

args <- commandArgs(trailingOnly = TRUE)
ns_file <- args[1]
out_file <- args[2]

pdf(NULL)  # plots go nowhere

# ---- simulated fixtures (same numbers as tests/parity/smoke_lib.py) ----------------------------
yi <- c(-0.42, 0.11, -0.65, 0.30, -0.21, -0.80, 0.05, -0.33, -0.12, -0.55,
        0.22, -0.47, -0.05, -0.71, 0.14, -0.28, -0.39, 0.02, -0.60, -0.18)
vi <- c(0.040, 0.025, 0.090, 0.060, 0.030, 0.110, 0.020, 0.050, 0.035, 0.080,
        0.045, 0.070, 0.028, 0.100, 0.033, 0.055, 0.065, 0.024, 0.085, 0.042)
xm <- c(1.2, 0.4, 2.1, 0.0, 1.0, 2.6, 0.3, 1.5, 0.9, 2.2, 0.1, 1.8, 0.7, 2.4, 0.2, 1.3, 1.6, 0.5, 2.0, 1.1)
zm <- c(0, 1, 0, 1, 1, 0, 1, 0, 0, 1, 1, 0, 1, 0, 1, 0, 1, 1, 0, 0)
cl <- rep(1:10, each = 2)
id <- 1:20
ai <- c(12, 8, 15, 20, 5, 9, 14, 11, 7, 18)
bi <- c(38, 42, 35, 30, 45, 41, 36, 39, 43, 32)
ci <- c(18, 12, 20, 22, 9, 15, 16, 17, 10, 24)
di <- c(32, 38, 30, 28, 41, 35, 34, 33, 40, 26)
dat <- data.frame(yi = yi, vi = vi, xm = xm, zm = zm, cl = cl, id = id)
Rmat <- matrix(c(1, 0.3, 0.4, 0.3, 1, 0.2, 0.4, 0.2, 1), 3, 3)

FX <- new.env()
fx <- function(name) {
  if (!exists(name, envir = FX, inherits = FALSE)) assign(name, build(name), envir = FX)
  get(name, envir = FX)
}
build <- function(name) {
  set.seed(1234)
  switch(name,
    rma.uni   = rma(yi, vi, data = dat),
    rma.mods  = rma(yi, vi, mods = ~ xm + zm, data = dat),
    rma.mv    = rma.mv(yi, vi, random = ~ 1 | cl/id, data = dat),
    rma.mh    = rma.mh(ai = ai, bi = bi, ci = ci, di = di),
    rma.peto  = rma.peto(ai = ai, bi = bi, ci = ci, di = di),
    rma.glmm  = rma.glmm(measure = "OR", ai = ai, bi = bi, ci = ci, di = di, method = "EE"),
    rma.ls    = rma(yi, vi, scale = ~ xm, data = dat),
    rma.uni.selmodel = selmodel(fx("rma.uni"), type = "beta"),
    escalc    = escalc(measure = "OR", ai = ai, bi = bi, ci = ci, di = di),
    list.rma  = leave1out(fx("rma.uni")),
    vcovmat   = predict(fx("rma.mods"), vcov = TRUE)$vcov,
    anova.rma = anova(fx("rma.mods")),
    list.anova.rma = anova(fx("rma.mods"), btt = list(2, 3)),
    confint.rma = confint(fx("rma.uni")),
    list.confint.rma = confint(fx("rma.mv")),
    predict.rma = predict(fx("rma.uni")),
    summary.rma = summary(fx("rma.uni")),
    vif.rma   = vif(fx("rma.mods")),
    vif.rma.sim = vif(fx("rma.mods"), sim = 20, seed = 1),
    permutest.rma.uni = permutest(fx("rma.mods"), iter = 50),
    profile.rma = profile(fx("rma.uni"), steps = 5),
    gosh.rma  = gosh(fx("rma.uni"), subsets = 50, progbar = FALSE),
    cumul.rma = cumul(fx("rma.uni")),
    infl.rma.uni = influence(fx("rma.uni")),
    hc.rma.uni = hc(fx("rma.uni")),
    fsn       = fsn(yi, vi),
    ranktest  = ranktest(fx("rma.uni")),
    regtest   = regtest(fx("rma.uni")),
    tes       = tes(fx("rma.uni")),
    hettest   = hettest(fx("rma.uni"), boot = FALSE, progbar = FALSE),
    deltamethod = deltamethod(fx("rma.mods"), fun = function(b0, b1, b2) b0 + b1),
    matreg    = matreg(y = 1, x = 2:3, R = Rmat, n = 100),
    summary.matreg = summary(fx("matreg")),
    confint.matreg = confint(fx("matreg")),
    regplot   = regplot(fx("rma.mods"), mod = "xm"),
    stop("no fixture ", name))
}

# Which fixture represents a class, and the call for each generic (defaults only).
fixture_for <- function(cls) {
  switch(cls,
    rma = "rma.uni", default = NA_character_, cumul.rma = "cumul.rma", cls)
}
call_row <- function(gen, cls) {
  if (cls == "default") {
    return(switch(gen,
      addpoly = { forest(yi, vi); addpoly(-0.3, vi = 0.01) },
      forest  = forest(yi, vi),
      funnel  = funnel(yi, vi),
      se      = se(fx("matreg")),
      stop("no default recipe for ", gen)))
  }
  obj <- fx(fixture_for(cls))
  if (gen == "plot" && cls == "vif.rma") obj <- fx("vif.rma.sim")
  switch(gen,
    "[" = if (cls == "vcovmat") obj[1:2, 1:2] else obj[1:2, ],
    "$<-" = { obj$yi2 <- 1; obj },
    addpoly = { forest(fx("rma.uni")); addpoly(obj) },
    anova = anova(fx("rma.mods")),
    aggregate = aggregate(obj, cluster = c(1, 1, 2, 2, 3, 3, 4, 4, 5, 5), rho = 0.5),
    cbind = cbind(obj, z = 1),
    rbind = rbind(obj, obj),
    labbe = labbe(fx("rma.mh")),
    points = { regplot(fx("rma.mods"), mod = "xm"); points(obj) },
    regplot = regplot(fx("rma.mods"), mod = "xm"),
    robust = robust(obj, cluster = if (cls == "rma.mv") dat$cl else dat$cl),
    reporter = reporter(obj, dir = tempdir(), open = FALSE, verbose = FALSE),
    simulate = simulate(obj, nsim = 2),
    update = update(obj, method = "ML"),
    vif = vif(fx("rma.mods")),
    selmodel = selmodel(obj, type = "beta"),
    predict = if (cls == "matreg") predict(obj, newmods = c(0.5, 0.5)) else predict(obj),
    formula = formula(fx("rma.mods")),
    model.matrix = model.matrix(fx("rma.mods")),
    permutest = permutest(if (cls == "rma.uni") fx("rma.mods") else obj, iter = 50),
    gosh = gosh(obj, subsets = 50, progbar = FALSE),
    profile = profile(obj, steps = 5, progbar = FALSE),
    get(gen, mode = "function")(obj))
}

ns <- readLines(ns_file)
s3 <- regmatches(ns, regexec('^S3method\\( *"?([^",]+)"? *, *([^) ]+) *\\)', ns))
s3 <- do.call(rbind, lapply(Filter(length, s3), function(m) m[2:3]))

rows <- vector("list", nrow(s3))
for (i in seq_len(nrow(s3))) {
  gen <- s3[i, 1]; cls <- s3[i, 2]
  warn <- character(0)
  res <- withCallingHandlers(
    tryCatch({
      val <- call_row(gen, cls)
      out <- utils::capture.output(print(val))
      list(outcome = "ok", msg = "")
    }, error = function(e) list(outcome = "error", msg = conditionMessage(e))),
    warning = function(w) { warn <<- c(warn, conditionMessage(w)); invokeRestart("muffleWarning") },
    message = function(m) invokeRestart("muffleMessage"))
  msg <- gsub("[\t\r\n]+", " ", res$msg)
  rows[[i]] <- data.frame(generic = gen, class = cls, r_outcome = res$outcome,
                          r_message = substr(msg, 1, 200),
                          r_warnings = substr(gsub("[\t\r\n]+", " ", paste(unique(warn), collapse = " | ")), 1, 200))
}
out <- do.call(rbind, rows)
write.table(out, out_file, sep = "\t", quote = FALSE, row.names = FALSE)
cat(sprintf("%d rows; ok %d; error %d\n", nrow(out), sum(out$r_outcome == "ok"), sum(out$r_outcome == "error")))
