# Record R metafor's errors and warnings for common misuse cases.
#
# Oracle for tests/crosslang/test_errors_py.py and (Julia) test/crosslang/runtests_errors.jl.
# Simulated data only (fixed toy vectors below, identical in all three languages).
#
# Run:  Rscript tests/crosslang/errors_cases.R tests/crosslang/errors_r_oracle.json
# Uses metafor 5.3-4 from /Users/z3437171/metafor-work/Rlib-5.3-4 when present, else the default library.

lib534 <- "/Users/z3437171/metafor-work/Rlib-5.3-4"
if (dir.exists(lib534)) .libPaths(c(lib534, .libPaths()))
suppressPackageStartupMessages(library(metafor))
out <- commandArgs(TRUE)[1]
if (is.na(out)) out <- "errors_r_oracle.json"
pdf(NULL)

ai <- c(5, 8, 3, 12, 7, 9); bi <- c(45, 42, 47, 38, 43, 41)
ci <- c(10, 12, 6, 15, 11, 14); di <- c(40, 38, 44, 35, 39, 36)
m1 <- c(10.2, 11.5, 9.8, 12.1, 10.9, 11.0); m2 <- c(9.1, 10.2, 9.5, 10.8, 10.1, 9.9)
sd1 <- c(2.1, 2.5, 1.9, 2.8, 2.2, 2.4); sd2 <- c(2.0, 2.3, 2.1, 2.6, 2.0, 2.2)
n1 <- c(20, 25, 18, 30, 22, 24); n2 <- c(21, 24, 19, 28, 23, 25)
ri <- c(0.2, 0.35, 0.1, 0.45, 0.3, 0.25); ni <- c(30, 45, 25, 60, 40, 35)
xi <- c(3, 5, 2, 8, 4, 6)
x1 <- c(3, 5, 2, 8, 4, 6); t1 <- c(100, 120, 90, 150, 110, 130)
x2 <- c(5, 7, 4, 9, 6, 8); t2 <- c(100, 110, 95, 140, 105, 125)
yi <- c(0.12, 0.35, -0.05, 0.41, 0.22, 0.18); vi <- c(0.02, 0.03, 0.025, 0.04, 0.015, 0.035)
x <- c(1, 2, 3, 4, 5, 6); study <- c(1, 1, 2, 2, 3, 3); esid <- 1:6
cl3 <- c(1, 1, 1, 2, 2, 2)
D <- data.frame(yi = yi, vi = vi, x = x, study = study, esid = esid)
Dna <- D; Dna$study[1] <- NA

fit0 <- rma(yi, vi)
fit1 <- rma(yi, vi, mods = ~ x)
fitEE <- rma(yi, vi, method = "EE")
fitls <- rma(yi, vi, scale = ~ x, data = D)
mv0 <- rma.mv(yi, vi, random = ~ 1 | study, data = D)
mv1 <- rma.mv(yi, vi, mods = ~ x, random = ~ 1 | study, data = D)
mvfix <- rma.mv(yi, vi, random = ~ 1 | study, data = D, sigma2 = 0.01)
mvEE <- rma.mv(yi, vi, data = D)
Vbad <- diag(vi); Vbad[1, 2] <- Vbad[2, 1] <- 1
Vasym <- diag(vi); Vasym[1, 2] <- 0.01

cases <- alist(
  # ---- escalc ----
  E01 = escalc("XYZ", ai = ai, bi = bi, ci = ci, di = di),
  E02 = escalc(ai = ai, bi = bi, ci = ci, di = di),
  E03 = escalc("OR", ai = ai, bi = bi, ci = ci),
  E04 = escalc("OR", ai = ai, bi = bi[-1], ci = ci, di = di),
  E05 = escalc("OR", ai = c(-1, ai[-1]), bi = bi, ci = ci, di = di),
  E06 = escalc("SMD", m1i = m1, m2i = m2, sd1i = c(-1, sd1[-1]), sd2i = sd2, n1i = n1, n2i = n2),
  E07 = escalc("SMD", m1i = m1, m2i = m2, sd1i = sd1, sd2i = sd2, n1i = c(-5, n1[-1]), n2i = n2),
  E08 = escalc("COR", ri = c(1.2, ri[-1]), ni = ni),
  E09 = escalc("COR", ri = ri, ni = c(-3, ni[-1])),
  E10 = escalc("PR", xi = c(40, xi[-1]), ni = ni),
  E11 = escalc("PR", xi = xi),
  E12 = escalc("IRR", x1i = x1, x2i = x2, t1i = c(-100, t1[-1]), t2i = t2),
  E13 = escalc("OR", ai = ai, bi = bi, ci = ci, di = di, to = "foo"),
  E14 = escalc("SMD", m1i = m1, m2i = m2, sd1i = sd1, sd2i = sd2, n1i = n1, n2i = n2, vtype = "XYZ"),
  E17 = escalc("UCOR", ri = ri, ni = c(4, ni[-1])),
  E18 = escalc("OR", ai = ai, bi = bi, ci = ci, di = di, n1i = rep(10, 6)),
  E19 = escalc("PR", xi = xi, mi = ni - xi, ni = ni + 1),
  E20 = escalc("MN", mi = m1, sdi = sd1, ni = c(0, ni[-1])),
  E21 = escalc("MN", mi = m1, sdi = c(-1, sd1[-1]), ni = ni),
  E22 = escalc(1, ai = ai, bi = bi, ci = ci, di = di),
  E23 = escalc("OR", ai = ai, bi = bi, ci = ci, di = di, drop00 = "x"),
  E24 = escalc("OR", ai = ai, bi = bi, ci = ci, di = di, var.names = "a"),
  E25 = escalc("ROM", m1i = c(-10.2, m1[-1]), m2i = m2, sd1i = sd1, sd2i = sd2, n1i = n1, n2i = n2),
  E26 = escalc("ZCOR", ri = c(-1.5, ri[-1]), ni = ni),
  E27 = escalc("SMD", m1i = m1, m2i = m2, sd1i = sd1, sd2i = sd2, n1i = n1, n2i = n2, correct = "yes"),
  E28 = escalc("PR", xi = c(-1, xi[-1]), ni = ni),
  E29 = escalc("RR", ai = ai, bi = bi, ci = ci, di = di, vtype = "UB"),
  E30 = escalc("MD", m1i = m1, m2i = m2, sd1i = sd1, sd2i = sd2, n1i = n1),
  E31 = escalc(yi = yi),
  E32 = escalc("COR", ri = ri, ni = ni, vtype = "XYZ"),
  # ---- rma.uni ----
  R01 = rma(yi),
  R02 = rma(yi, vi[-1]),
  R03 = rma(yi, c(-0.01, vi[-1])),
  R04 = rma(yi, vi, method = "XYZ"),
  R05 = rma(yi, vi, test = "xyz"),
  R07 = rma(c(NA, yi[-1]), vi),
  R08 = rma(c(NA, yi[-1]), vi, na.action = "na.fail"),
  R09 = rma(yi, vi, mods = cbind(x, 2 * x)),
  R10 = rma(yi[1:3], vi[1:3], mods = cbind(x[1:3], c(3, 1, 7), c(2, 9, 4))),
  R12 = rma(yi, vi, weights = c(-1, 1, 1, 1, 1, 1)),
  R13 = rma(yi, vi, weights = c(1, 1, 1, 1, 1)),
  R14 = rma(yi, vi, mods = ~ x, btt = 5),
  R15 = rma(yi, vi, foo = 1),
  R16 = rma(yi, vi, measure = "XYZ"),
  R17 = rma(yi, vi, subset = c(TRUE, FALSE)),
  R18 = rma(rep(NA_real_, 6), vi),
  R19 = rma(yi, vi, scale = ~ x, data = D, method = "DL"),
  R20 = rma(yi, vi, slab = c("a", "b")),
  R21 = rma(yi, vi, slab = c(NA, "b", "c", "d", "e", "f")),
  R22 = rma(c("a", "b", "c", "d", "e", "f"), vi),
  R23 = rma(yi, vi, mods = c(NA, x[-1])),
  R24 = rma(yi, c(0, vi[-1]), method = "DL"),
  R25 = rma(yi, vi, tau2 = c(0.1, 0.2)),
  R26 = rma(yi, vi, att = 2),
  R27 = rma(yi, vi, intercept = FALSE),
  R28 = rma(yi, c(1e-9, vi[-1] * 100)),
  R29 = rma(c(yi[1:5], Inf), vi),
  R30 = rma(yi, vi, method = "GENQ"),
  R31 = rma(yi[1:2], vi[1:2], method = "REML", test = "t", mods = cbind(c(1, 2))),
  R33 = rma(yi[1], vi[1], test = "t"),
  # ---- rma.mv ----
  M01 = rma.mv(yi),
  M02 = rma.mv(yi, Vbad),
  M03 = rma.mv(yi, diag(vi)[1:5, 1:5]),
  M04 = rma.mv(yi, vi, random = ~ factor(esid) | study, struct = "XYZ", data = D),
  M05 = rma.mv(yi, vi, method = "DL"),
  M06 = rma.mv(yi, vi, random = ~ 1 | study, test = "xyz", data = D),
  M08 = rma.mv(c(NA, yi[-1]), vi, random = ~ 1 | study, data = D),
  M09 = rma.mv(yi, Vasym),
  M10 = rma.mv(yi, matrix(1:12, 6, 2)),
  M11 = rma.mv(yi, vi, mods = cbind(x, 2 * x), random = ~ 1 | study, data = D),
  M12 = rma.mv(yi, vi, random = ~ 1 | study, data = D, foo = 1),
  M13 = rma.mv(yi, vi, random = ~ 1 | study, data = D, sigma2 = -1),
  M14 = rma.mv(yi, vi, random = ~ 1 | study, data = D, sigma2 = c(0.1, 0.2)),
  M15 = rma.mv(yi, vi, random = ~ 1 | study, data = D, method = "EE"),
  M16 = rma.mv(yi, c(-0.01, vi[-1]), random = ~ 1 | study, data = D),
  M17 = rma.mv(yi, vi, random = ~ 1 | study, data = Dna),
  M18 = rma.mv(yi, vi, random = ~ 1 | study, data = D, test = "knha"),
  M19 = rma.mv(yi, vi, random = ~ 1 | study, data = D, struct = "UN"),
  M20 = rma.mv(yi, vi, random = ~ 1 | study, data = D, intercept = FALSE),
  # ---- predict ----
  P01 = predict(fit0, newmods = 1),
  P03 = predict(fit1, newmods = "a"),
  P04 = predict(fit0, adjust = "yes"),
  P05 = predict(fit0, prob = 0.5, adjust = TRUE),
  P06 = predict(mv0, newmods = 1),
  P08 = predict(fit0, transf = exp, targs = list(a = 1)),
  P09 = predict(fit0, hetvar = "a"),
  # ---- confint ----
  C01 = confint(fitEE),
  C02 = confint(fit0, type = "xyz"),
  C03 = confint(fit0, fixed = FALSE, random = FALSE),
  C04 = confint(rma(yi, c(0, vi[-1]))),
  C05 = confint(mv0, sigma2 = 2),
  C06 = confint(mv0, tau2 = 1),
  C07 = confint(mv0, sigma2 = 1, tau2 = 1),
  C08 = confint(mvfix, sigma2 = 1),
  C09 = confint(mvEE),
  C10 = confint(fit0, level = 150),
  # ---- influence ----
  I01 = influence(rma(yi[1], vi[1])),
  I02 = influence(fitls),
  I03 = influence(mv0),
  # ---- forest ----
  F01 = forest(fit0, xlim = 1),
  F02 = forest(fit0, alim = 1),
  F03 = forest(fit0, ilab = 1:3),
  F04 = forest(fit0, slab = letters[1:3]),
  F05 = forest(fit0, colout = c("red", "blue")),
  F06 = forest(fit0, shade = "xyz"),
  F07 = forest(fit0, transf = exp, atransf = exp),
  F08 = forest(fit0, annosym = c("[", ",")),
  F09 = forest(fit0, showweights = "yes"),
  F10 = forest(fit1, addpred = TRUE, predstyle = "dist"),
  F11 = forest(fit0, at = c(NA, 1)),
  F12 = forest(fit0, textpos = 1),
  F13 = forest(fit0, olim = 1),
  F14 = forest(fit0, order = "xyz"),
  F15 = forest(fit0, header = 1),
  # ---- vcalc ----
  V01 = vcalc(vi),
  V02 = vcalc(cluster = study),
  V03 = vcalc(vi, study, obs = esid),
  V04 = vcalc(vi, study, obs = esid, rho = 1.5),
  V05 = vcalc(vi, study[-1], obs = esid, rho = 0.5),
  V06 = vcalc(vi, c(NA, study[-1]), obs = esid, rho = 0.5),
  V07 = vcalc(vi, study, time1 = x),
  V08 = vcalc(vi, study, time1 = x, phi = 1.5),
  V09 = vcalc(vi, study, time2 = x, phi = 0.5),
  V10 = vcalc(vi, study, type = c(1, 2, 1, 2, 1, 2)),
  V11 = vcalc(vi, cl3, obs = esid, rho = -0.9),
  V12 = vcalc(vi, study, grp2 = c(1, 2, 1, 2, 1, 2)),
  V13 = vcalc(vi, study, w2 = n1),
  V14 = vcalc(vi, study, obs = c(NA, esid[-1]), rho = 0.5),
  V15 = vcalc(vi, study, time1 = c("a", "b", "c", "d", "e", "f"), phi = 0.5)
)

# Meaning keys: every regex (case-insensitive) must match the condition text (messages joined by " | ").
# The same keys judge the Python and Julia ports. "" means any message of the right kind.
keys <- list(
  E01 = c("unknown", "measure"), E02 = c("specify", "measure"), E03 = c("cannot compute"),
  E04 = c("length"), E05 = c("count.*negative"), E06 = c("standard deviation.*negative"),
  E07 = c("group size"), E08 = c("correlation"), E09 = c("sample size"),
  E10 = c("event count|larger than"), E11 = c("cannot compute"), E12 = c("person.?time"),
  E13 = c("unknown|must be", "'to'|\\bto\\b"), E14 = c("vtype"), E17 = c("bias.corrected|ni <= 4"),
  E18 = c("n1i", "ai \\+ bi|not equal"), E19 = c("ni", "xi \\+ mi|not equal"), E20 = c("sample size"),
  E21 = c("standard deviation.*negative"), E22 = c("measure", "character|string"), E23 = c("drop00"),
  E24 = c("var.names", "length"), E25 = c("nan|invalid value"), E26 = c("correlation"), E27 = c("correct"),
  E28 = c("count.*negative"), E29 = c("vtype"), E30 = c("cannot compute"), E31 = c("vi|sei"),
  E32 = c("vtype"),
  R01 = c("vi|sei", "specify"), R02 = c("length", "yi", "vi"), R03 = c("non-positive sampling variance"),
  R04 = c("unknown", "method"), R05 = c("test"), R07 = c("omitted"), R08 = c("na.action", "disregarded|ignored|unknown|unexpected"),
  R09 = c("redundant"), R10 = c("number of parameters|larger than the number of obs"),
  R12 = c("negative weight"), R13 = c("length", "weights"), R14 = c("btt"),
  R15 = c("foo", "disregarded|ignored|unknown|unexpected"), R16 = c("unknown", "measure"),
  R17 = c("subset"), R18 = c("k = 0|k=0|terminated"), R19 = c("location-scale|ML or REML", "ML"),
  R20 = c("slab"), R21 = c("NA", "label|slab"), R22 = c("yi", "numeric"), R23 = c("omitted"),
  R24 = c("DL", "non-positive"), R25 = c("tau2", "scalar|length|single"), R26 = c("att", "ignored|relevant"),
  R27 = c("intercept"), R28 = c("ratio|largest"), R29 = c(""), R30 = c("weights", "GENQ"),
  R31 = c("number of parameters|larger than the number of obs"), R33 = c("test", "k ?= ?1"),
  M01 = c("'V'|\\bV\\b", "specify"), M02 = c("positive definite"), M03 = c("length|dimension", "V"),
  M04 = c("unknown", "struct"), M05 = c("unknown", "method"), M06 = c("test"), M08 = c("omitted"),
  M09 = c("symmetric"), M10 = c("square"), M11 = c("redundant"),
  M12 = c("foo", "disregarded|ignored|unknown|unexpected"), M13 = c("sigma2", "negative"),
  M14 = c("sigma2", "length|number"), M15 = c("random", "disregarded|disregaded|ignored"),
  M16 = c("non-positive sampling variance"), M17 = c("NA|missing", "random"), M18 = c("knapp|knha"),
  M19 = c("struct"), M20 = c("intercept"),
  P01 = c("moderator"), P03 = c("newmods", "numeric"), P04 = c("adjust", "logical|bool"),
  P05 = c("prob", "adjust"), P06 = c("moderator"), P08 = c("argument"), P09 = c("hetvar", "numeric"),
  C01 = c("random.effects|heterogeneity"), C02 = c("unknown", "type"), C03 = c("fixed", "random"),
  C04 = c("non-positive sampling variance"), C05 = c("no such|non-existent", "sigma2"), C06 = c("tau2"),
  C07 = c("only one"), C08 = c("sigma2"), C09 = c("no components|CI"), C10 = c("level"),
  I01 = c("k ?= ?1|k <= 1|terminated"),
  I02 = c("not available|no applicable|not (yet )?implemented|not ported|is ported for|location-scale|rma\\.ls"),
  I03 = c("not available|no applicable|not (yet )?implemented|not ported|is ported for|no method|rma\\.mv"),
  F01 = c("xlim", "length"), F02 = c("alim", "length"), F03 = c("ilab"), F04 = c("slab"), F05 = c("colout"),
  F06 = c("shade"), F07 = c("transf", "atransf"), F08 = c("annosym", "length"),
  F09 = c("showweights|diagonal|rowsum|logical"), F10 = c("predstyle", "meta-regression"),
  F11 = c("at", "NA"), F12 = c("textpos", "length"), F13 = c("olim", "length"),
  F14 = c("order|should be one of"), F15 = c("header"),
  V01 = c("cluster"), V02 = c("vi"), V03 = c("rho", "obs"), V04 = c("rho", "-1"), V05 = c("cluster", "length"),
  V06 = c("missing|NA", "cluster"), V07 = c("phi"), V08 = c("phi"), V09 = c("time1", "time2"),
  V10 = c("rho", "type"), V11 = c("positive definite"), V12 = c("grp1", "grp2"), V13 = c("w1", "w2"),
  V14 = c("missing|NA", "obs"), V15 = c("time1", "numeric")
)
stopifnot(setequal(names(keys), names(cases)))

matches <- function(txt, ks) all(vapply(ks, function(k) grepl(k, txt, ignore.case = TRUE, perl = TRUE), TRUE))

res <- list()
for (id in names(cases)) {
  warns <- character(0)
  err <- NULL
  val <- tryCatch(withCallingHandlers(eval(cases[[id]]),
                                      warning = function(w) {
                                        warns <<- c(warns, conditionMessage(w))
                                        invokeRestart("muffleWarning")
                                      }),
                  error = function(e) { err <<- conditionMessage(e); NULL })
  res[[id]] <- list(id = id, call = paste(deparse(cases[[id]], width.cutoff = 500), collapse = " "),
                    error = if (is.null(err)) NA else err, warnings = I(warns),
                    kind = if (!is.null(err)) "error" else if (length(warns)) "warning" else "none",
                    keys = I(keys[[id]]))
  txt <- paste(c(err, warns), collapse = " | ")
  if (res[[id]]$kind == "none" || !matches(txt, keys[[id]])) stop("R self-check failed for ", id, ": ", txt)
}
meta <- list(metafor = as.character(packageVersion("metafor")), libpath = .libPaths()[1], R = R.version.string)
jsonlite::write_json(list(meta = meta, cases = unname(res)), out, auto_unbox = TRUE, pretty = TRUE, na = "null")
cat("wrote", out, "\n")
