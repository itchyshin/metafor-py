# Live-R oracle (metafor 5.3-4, clubSandwich) for blup() / ranef() / confint(fixed=TRUE) on
# robust(..., clubSandwich = TRUE) rma.uni fits, for pi.se and tau2.level / gamma2.level of predict.rma() on rma.mv
# fits, and for the warnings of robust() with coef_test = "naive-tp".  Run from this folder:
#   R_LIBS_SITE= R_LIBS=/Users/z3437171/metafor-work/Rlib-5.3-4 Rscript make_oracle.R
suppressMessages({library(metafor); library(clubSandwich); library(jsonlite)})

num <- function(x) { x <- as.numeric(x); as.list(ifelse(is.na(x), "NA", sprintf("%.17g", x))) }
run <- function(expr) {
  w <- character(); e <- NULL
  v <- withCallingHandlers(tryCatch(expr, error = function(er) { e <<- conditionMessage(er); NULL }),
                           warning = function(wr) { w <<- c(w, conditionMessage(wr)); invokeRestart("muffleWarning") })
  list(value = v, warnings = as.list(w), error = e)
}
pick <- function(r, keys) {
  out <- list(warnings = r$warnings, error = r$error)
  for (k in keys) { v <- r$value[[k]]; if (is.null(v)) next
    out[[k]] <- if (is.character(v) || is.factor(v)) as.list(as.character(v)) else num(v) }
  out
}

## ---- blup / ranef / confint on clubSandwich fits
bcg <- escalc(measure = "RR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg)
bcgna <- bcg; bcgna$yi[3] <- NA
udata <- list(bcg = bcg, bcgna = bcgna)
mods <- list(abyr = ~ ablat + year, ablat = ~ ablat, int = ~ 1)
ufits <- expand.grid(data = c("bcg", "bcgna"), mods = names(mods),
                     coef_test = c("Satterthwaite", "z", "naive-t", "naive-tp", "saddlepoint"), stringsAsFactors = FALSE)
blups <- list()
for (i in seq_len(nrow(ufits))) {
  s <- ufits[i, ]
  res <- suppressWarnings(rma(yi, vi, mods = mods[[s$mods]], data = udata[[s$data]]))
  rb <- run(robust(res, cluster = trial, clubSandwich = TRUE, coef_test = s$coef_test))
  r <- rb$value
  keys <- c("pred", "se", "pi.lb", "pi.ub")
  blups[[i]] <- list(data = s$data, mods = s$mods, coef_test = s$coef_test, tau2 = num(res$tau2),
    blup = pick(run(blup(r)), keys), ranef = pick(run(ranef(r)), keys),
    ranef90 = pick(run(ranef(r, level = 90, transf = exp)), keys),
    confint = { q <- run(confint(r, fixed = TRUE, random = FALSE))
                list(warnings = q$warnings, error = q$error, fixed = num(t(q$value$fixed))) })
}

## ---- predict.rma() on rma.mv fits
kon <- dat.konstantopoulos2011
berkey <- dat.berkey1998
V <- bldiag(lapply(split(berkey[, c("v1i", "v2i")], berkey$trial), as.matrix))
set.seed(42)
gh <- expand.grid(arm = c("alpha", "beta"), time = c("early", "late", "mid"), study = 1:6, lab = 1:2)
gh$yi <- round(rnorm(nrow(gh), 0.3, 0.5), 4); gh$vi <- round(runif(nrow(gh), 0.02, 0.1), 4)
gh$s1 <- paste0("s", gh$study); gh$s2 <- paste0("l", gh$lab, "s", gh$study); gh$x <- round(rnorm(nrow(gh)), 3)
mdata <- list(kon = kon, berkey = berkey, gh = gh)

fit <- function(nm) switch(nm,
  nog = rma.mv(yi, vi, random = ~ 1 | district / school, data = kon, sigma2 = c(0.065, 0.033)),
  nogmod = rma.mv(yi, vi, mods = ~ year, random = ~ 1 | district / school, data = kon, sigma2 = c(0.065, 0.033)),
  cs = rma.mv(yi, V, random = ~ outcome | trial, data = berkey, tau2 = 0.02, rho = 0.5),
  un = rma.mv(yi, V, random = ~ outcome | trial, struct = "UN", data = berkey, tau2 = c(0.03, 0.01), rho = 0.6),
  unmod = rma.mv(yi, V, mods = ~ 0 + outcome, random = ~ outcome | trial, struct = "UN", data = berkey,
                 tau2 = c(0.03, 0.01), rho = 0.6),
  unfe = rma.mv(yi, V, random = ~ outcome | trial, struct = "UN", data = berkey, tau2 = c(0.03, 0.01), rho = 0.6,
                method = "FE"),
  gh = rma.mv(yi, vi, random = list(~ arm | s1, ~ time | s2), struct = c("HCS", "HCS"), data = gh,
              tau2 = c(0.04, 0.09), rho = 0.5, gamma2 = c(0.01, 0.02, 0.05), phi = 0.3),
  gh1 = rma.mv(yi, vi, random = list(~ arm | s1, ~ time | s2), struct = c("CS", "HCS"), data = gh,
               tau2 = 0.04, rho = 0.5, gamma2 = c(0.01, 0.02, 0.05), phi = 0.3),
  gh11 = rma.mv(yi, vi, random = list(~ arm | s1, ~ time | s2), struct = c("CS", "CS"), data = gh,
                tau2 = 0.04, rho = 0.5, gamma2 = 0.02, phi = 0.3),
  ghmod = rma.mv(yi, vi, mods = ~ x, random = list(~ arm | s1, ~ time | s2), struct = c("HCS", "HCS"), data = gh,
                 tau2 = c(0.04, 0.09), rho = 0.5, gamma2 = c(0.01, 0.02, 0.05), phi = 0.3),
  nogrob = robust(rma.mv(yi, vi, mods = ~ year, random = ~ 1 | district / school, data = kon,
                         sigma2 = c(0.065, 0.033)), cluster = district, clubSandwich = TRUE))

case <- function(model, ...) list(model = model, args = list(...))
pc <- list(
  case("nog", predtype = "simple"), case("nog"), case("nogmod", predtype = "simple"),
  case("nogmod", predtype = "simple", newmods = c(1980, 1990, 2000)),
  case("nogmod", predtype = "simple", newmods = c(1980, 1990), newvi = 0.1),
  case("nogmod", predtype = "simple", newmods = c(1980, 1990), hetvar = 0.1),
  case("nogmod", predtype = "simple", newmods = c(1980, 1990), adjust = TRUE),
  case("nogrob", predtype = "simple", newmods = c(1980, 1990, 2000)),
  case("cs", predtype = "simple"), case("un", predtype = "simple"), case("un", predtype = "simple", tau2.levels = c(1, 2)),
  case("unmod", predtype = "simple"),
  case("gh11", predtype = "simple"), case("gh1", predtype = "simple"),
  case("gh1", predtype = "simple", tau2.levels = c(1, 2), gamma2.levels = c(3, 1)),
  case("gh", predtype = "simple"),
  case("un"), case("un", tau2.levels = c(2, 1)), case("un", tau2.levels = c(2, 1, 2)), case("un", tau2.levels = 2),
  case("un", tau2.levels = 1.2), case("un", tau2.levels = c("PD", "AL")), case("un", tau2.levels = c("P", "A")),
  case("un", tau2.levels = c(2, 1), hetvar = 0.1), case("un", tau2.levels = c("P", "A"), hetvar = 0.1),
  case("un", tau2.levels = c(2.2, 0.8), hetvar = 0.1), case("unfe", tau2.levels = c(2, 1)),
  case("unmod", newmods = c(1, 0), tau2.levels = 1), case("unmod", newmods = c(1, 0), tau2.levels = 2, predtype = "simple"),
  case("unmod"), case("unmod", tau2.levels = 1),
  case("gh"), case("gh", tau2.levels = c(2, 1), gamma2.levels = c(3, 2)),
  case("gh", tau2.levels = c("beta", "alpha"), gamma2.levels = c("mid", "late")),
  case("gh", tau2.levels = c("b", "a"), gamma2.levels = c("m", "l")),
  case("gh", tau2.levels = c(2, 1), gamma2.levels = c("mid", "late")),
  case("gh", tau2.levels = 2, gamma2.levels = 3), case("gh", tau2.levels = c(2, 1), gamma2.levels = c(3, 2), hetvar = 0.1),
  case("gh1", tau2.levels = c(1, 2), gamma2.levels = c(3, 1)),
  case("ghmod", newmods = c(0, 1), tau2.levels = c(1, 2), gamma2.levels = c(2, 3)),
  case("ghmod", newmods = c(0, 1), tau2.levels = c(1, 2), gamma2.levels = c(2, 3), predtype = "simple"))
keys <- c("pred", "se", "ci.lb", "ci.ub", "pi.lb", "pi.ub", "pi.se", "tau2.level", "gamma2.level")
preds <- lapply(pc, function(s) {
  res <- suppressWarnings(fit(s$model))
  c(s, list(result = pick(run(do.call(predict, c(list(res), s$args))), keys)))
})

## ---- warnings of robust() itself with coef_test = "naive-tp"
rw <- list()
for (cl in c(2, 3, 4)) for (m in c("abyr", "ablat", "int")) {
  res <- rma(yi, vi, mods = mods[[m]], data = bcg)
  cluster <- rep(seq_len(cl), length.out = nrow(bcg))
  q <- run(robust(res, cluster = cluster, clubSandwich = TRUE, coef_test = "naive-tp"))
  rw[[length(rw) + 1]] <- list(J = cl, mods = m, tau2 = num(res$tau2), warnings = q$warnings, error = q$error)
}

dump <- function(d) lapply(as.list(d), function(col) if (is.numeric(col)) num(col) else as.list(as.character(col)))
writeLines(toJSON(list(data = c(lapply(udata, dump), lapply(mdata, dump)), blups = blups, predict = preds,
                       robust_warnings = rw), auto_unbox = TRUE, null = "null"), "oracle.json")
