# Live-R oracle (metafor 5.3-4) for predict.rma() on rma.mv fits: partial level names, levels that are not (both)
# specified, 'hetvar', and 'prob' without a prediction interval; and for selmodel() on robust fits.  Run from this folder:
#   R_LIBS_SITE= R_LIBS=/Users/z3437171/metafor-work/Rlib-5.3-4 Rscript make_oracle.R
suppressMessages({library(metafor); library(jsonlite)})
num <- function(x) { x <- as.numeric(x); as.list(ifelse(is.na(x), "NA", sprintf("%.17g", x))) }
run <- function(expr) {
  w <- character(); e <- NULL
  v <- withCallingHandlers(tryCatch(expr, error = function(er) { e <<- conditionMessage(er); NULL }),
                           warning = function(wr) { w <<- c(w, conditionMessage(wr)); invokeRestart("muffleWarning") })
  list(value = v, warnings = as.list(w), error = e)
}
set.seed(2312)
g <- expand.grid(arm = c("alpha", "beta", "bravo"), tm = c(1, 2, 10), st = 1:5)
g$es <- seq_len(nrow(g)); g$yi <- round(rnorm(45, 0.3, 0.5), 4); g$vi <- round(runif(45, 0.02, 0.1), 4)
g$x <- round(rnorm(45), 3)
T3 <- c(0.05, 0.02, 0.1); G3 <- c(0.01, 0.03, 0.06)
fits <- suppressWarnings(list(
  hcs = rma.mv(yi, vi, random = ~ arm | st, struct = "HCS", tau2 = T3, rho = 0.4, data = g),
  hcsx = rma.mv(yi, vi, mods = ~ x, random = ~ arm | st, struct = "HCS", tau2 = T3, rho = 0.4, data = g),
  fe = rma.mv(yi, vi, random = ~ arm | st, struct = "HCS", tau2 = T3, rho = 0.4, method = "FE", data = g),
  gh = rma.mv(yi, vi, random = list(~ arm | st, ~ tm | es), struct = c("HCS", "HCS"), tau2 = T3, rho = 0.4,
              gamma2 = G3, phi = 0.2, data = g),
  ghx = rma.mv(yi, vi, mods = ~ x, random = list(~ arm | st, ~ tm | es), struct = c("HCS", "HCS"), tau2 = T3, rho = 0.4,
               gamma2 = G3, phi = 0.2, data = g),
  genx = rma.mv(yi, vi, mods = ~ x, random = ~ x | st, struct = "GEN", tau2 = c(0.05, 0.02), rho = 0.1, data = g)))
case <- function(model, ...) list(model = model, args = list(...))
nm <- c(0, 1)
cs <- list(
  case("hcs", tau2.levels = "a"), case("hcs", tau2.levels = c("be", "br", "alpha")), case("hcs", tau2.levels = "b"),
  case("hcs", tau2.levels = c("a", "zz")), case("hcs", tau2.levels = ""), case("hcs", tau2.levels = c("a", "a"), hetvar = 0.1),
  case("hcsx", newmods = nm, tau2.levels = c("br", "a")), case("hcsx", newmods = nm, tau2.levels = "be", predtype = "simple"),
  case("hcsx", newmods = nm), case("hcsx", newmods = nm, hetvar = 0.1), case("hcsx", newmods = nm, prob = "<0"),
  case("hcsx", newmods = nm, prob = ">0.1", predtype = "simple"), case("hcsx", newmods = nm, tau2.levels = 3, prob = "<0"),
  case("fe", predtype = "simple", prob = "<0"),
  case("gh", tau2.levels = c("a", "be"), gamma2.levels = c("2", "10")), case("gh", tau2.levels = "br", gamma2.levels = "1"),
  case("ghx", newmods = nm, tau2.levels = "a", gamma2.levels = 3), case("ghx", newmods = nm, tau2.levels = 1),
  case("ghx", newmods = nm, gamma2.levels = c(2, 3)), case("ghx", newmods = nm), case("ghx", newmods = nm, hetvar = 0.1),
  case("ghx", newmods = nm, tau2.levels = 1, prob = "<0"), case("genx", newmods = nm, prob = "<0"), case("genx", prob = "<0"))
keys <- c("pred", "se", "ci.lb", "ci.ub", "pi.lb", "pi.ub", "pi.se", "prob", "tau2.level", "gamma2.level")
out <- lapply(cs, function(s) {
  r <- run(do.call(predict, c(list(fits[[s$model]]), s$args)))
  o <- list(warnings = r$warnings, error = r$error)
  for (k in keys) { v <- r$value[[k]]; if (!is.null(v)) o[[k]] <- if (is.character(v)) as.list(v) else num(v) }
  c(s, list(result = o))
})
res <- rma(yi, vi, data = g)
sel <- lapply(list(robust(res, cluster = st), robust(res, cluster = st, clubSandwich = TRUE)),
              function(r) run(selmodel(r, type = "beta"))$error)
dump <- lapply(as.list(g), function(z) if (is.numeric(z)) num(z) else as.list(as.character(z)))
writeLines(toJSON(list(data = dump, predict = out, selmodel = sel), auto_unbox = TRUE, null = "null", digits = NA), "oracle.json")
