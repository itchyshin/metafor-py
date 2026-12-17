# Oracle for tests/test_dfoptim_r.py: dfoptim 2023.1.0 hjk(), nmk() and mads() run in live R 4.6.0 on test functions
# (and on the kon objective in dfoptim_make_rma_mv.R), with EVERY call of the objective, in order (x and f as C99
# hex strings "%a", so -0, NaN and Inf are exact), the returned fields, the warnings and the error text.
# Run from the tests folder:  R_LIBS_SITE= R_LIBS=<library holding dfoptim> Rscript dfoptim_make_oracle.R
suppressMessages(library(dfoptim)); library(jsonlite)
stopifnot(as.character(packageVersion("dfoptim")) == "2023.1.0")
hx <- function(v) vapply(as.numeric(v), function(z) if (is.nan(z)) "NaN" else if (is.na(z)) "NA" else if (is.infinite(z)) (if (z > 0) "Inf" else "-Inf") else sprintf("%a", z), "")
# test functions: only + - * (exact in IEEE), explicit left-to-right sums
rosen  <- function(x) 100 * (x[2] - x[1] * x[1]) * (x[2] - x[1] * x[1]) + (1 - x[1]) * (1 - x[1])
wood   <- function(x) 100 * (x[2] - x[1]*x[1]) * (x[2] - x[1]*x[1]) + (1 - x[1]) * (1 - x[1]) + 90 * (x[4] - x[3]*x[3]) * (x[4] - x[3]*x[3]) +
                      (1 - x[3]) * (1 - x[3]) + 10.1 * ((x[2] - 1) * (x[2] - 1) + (x[4] - 1) * (x[4] - 1)) + 19.8 * (x[2] - 1) * (x[4] - 1)
quad6  <- function(x) { s <- 0; for (i in 1:6) s <- s + i * (x[i] - i / 10) * (x[i] - i / 10); s + 0.5 * x[1] * x[2] }
abs6   <- function(x) { s <- 0; for (i in 1:6) s <- s + abs(x[i] - i / 4); s + 0.1 * abs(x[1] * x[2]) }
nanf   <- function(x) if (x[1] < -0.5 || x[2] > 2) NaN else rosen(x)
mrosen <- function(x) -rosen(x)
FUN <- list(rosen = rosen, wood = wood, quad6 = quad6, abs6 = abs6, nanf = nanf, mrosen = mrosen)
P <- list(rosen = c(-1.2, 1), wood = c(-3, -1, -3, -1), quad6 = rep(0, 6), abs6 = rep(0, 6), nanf = c(-1.2, 1), mrosen = c(-1.2, 1))
REC <- new.env()
run1 <- function(algo, fname, par, control = NULL, seed = NULL, extra = list()) {
  REC$x <- list(); REC$f <- list()
  fn0 <- FUN[[fname]]
  fn <- function(x) { v <- fn0(x); REC$x[[length(REC$x) + 1]] <- hx(x); REC$f[[length(REC$f) + 1]] <- hx(v); v }
  if (!is.null(seed)) set.seed(seed)
  warns <- character(0); msgs <- character(0)
  args <- c(list(par = par, fn = fn), extra)
  if (!is.null(control)) args$control <- control
  r <- withCallingHandlers(tryCatch(do.call(get(algo), args), error = function(e) paste0("ERROR:", conditionMessage(e))),
         warning = function(w) { warns <<- c(warns, conditionMessage(w)); invokeRestart("muffleWarning") },
         message = function(m) { msgs <<- c(msgs, conditionMessage(m)); invokeRestart("muffleMessage") })
  out <- list(algo = algo, fn = fname, par0 = hx(par), control = control, seed = seed, extra = lapply(extra, hx),
              x = REC$x, f = REC$f, warnings = as.list(warns), messages = as.list(msgs))
  if (is.character(r)) { out$error <- sub("^ERROR:", "", r); return(out) }
  out$result <- lapply(r[setdiff(names(r), "iterlog")], function(z) if (is.numeric(z) || is.logical(z)) hx(z) else z)
  if (!is.null(r$iterlog) && is.data.frame(r$iterlog)) out$iterlog <- lapply(r$iterlog, hx)
  out
}
C <- list()
add <- function(name, ...) C[[name]] <<- run1(...)
## hjk
add("hjk_rosen_s1", "hjk", "rosen", P$rosen, seed = 1)
add("hjk_rosen_s2", "hjk", "rosen", P$rosen, seed = 2)
add("hjk_wood", "hjk", "wood", P$wood, seed = 3)
add("hjk_quad6_tol", "hjk", "quad6", P$quad6, list(tol = 1e-8), seed = 4)
add("hjk_maximize", "hjk", "mrosen", P$mrosen, list(maximize = TRUE), seed = 5)
add("hjk_maxfeval", "hjk", "wood", P$wood, list(maxfeval = 200), seed = 6)
add("hjk_target_stop", "hjk", "rosen", P$rosen, list(target = 10), seed = 7)
add("hjk_target_run", "hjk", "rosen", P$rosen, list(target = 100), seed = 8)
add("hjk_partial_name", "hjk", "rosen", P$rosen, list(maxf = 150, tol = 1e-4), seed = 9)
add("hjk_abs6", "hjk", "abs6", P$abs6, seed = 10)
add("hjk_nan", "hjk", "nanf", P$nanf, seed = 11)
add("hjk_nan2", "hjk", "nanf", c(0.3, 0.5), seed = 12)
add("hjk_n1", "hjk", "rosen", 1, seed = 1)
add("hjk_badname", "hjk", "rosen", P$rosen, list(foo = 1), seed = 1)
add("hjk_nonnumeric", "hjk", "rosen", P$rosen, seed = 1)
C$hjk_nonnumeric <- NULL
## nmk
add("nmk_rosen", "nmk", "rosen", P$rosen)
add("nmk_wood", "nmk", "wood", P$wood)
add("nmk_quad6", "nmk", "quad6", P$quad6)
add("nmk_abs6", "nmk", "abs6", P$abs6)
add("nmk_abs6_restarts1", "nmk", "abs6", P$abs6, list(restarts.max = 1))
add("nmk_rosen_noreg", "nmk", "rosen", P$rosen, list(regsimp = FALSE))
add("nmk_wood_noreg", "nmk", "wood", P$wood, list(regsimp = FALSE, tol = 1e-9))
add("nmk_maxfeval", "nmk", "rosen", P$rosen, list(maxfeval = 60))
add("nmk_maximize", "nmk", "mrosen", P$mrosen, list(maximize = TRUE))
add("nmk_nan", "nmk", "nanf", P$nanf)
add("nmk_nan2", "nmk", "nanf", c(0.3, 0.5))
add("nmk_trace", "nmk", "wood", P$wood, list(trace = TRUE, tol = 1e-3))
add("nmk_partial_name", "nmk", "rosen", P$rosen, list(maxf = 100, res = 2))
add("nmk_n1", "nmk", "rosen", 1)
add("nmk_badname", "nmk", "rosen", P$rosen, list(foo = 1))
add("nmk_big_n", "nmk", "quad6", rep(0.3, 6), list(maxfeval = 1000))
## mads (set.seed(control$seed) inside; seed argument here only fixes the state before the call)
add("mads_rosen", "mads", "rosen", P$rosen, list(trace = FALSE, maxfeval = 2500, tol = 1e-6))
add("mads_wood", "mads", "wood", P$wood, list(trace = FALSE, maxfeval = 2500, tol = 1e-6))
add("mads_quad6", "mads", "quad6", P$quad6, list(trace = FALSE, maxfeval = 2500, tol = 1e-6))
add("mads_abs6", "mads", "abs6", P$abs6, list(trace = FALSE, maxfeval = 2500, tol = 1e-6))
add("mads_full", "mads", "wood", P$wood, list(trace = FALSE, maxfeval = 2500, tol = 1e-6, pollStyle = "full"))
add("mads_nols", "mads", "rosen", P$rosen, list(trace = FALSE, maxfeval = 2500, tol = 1e-6, lineSearch = 0))
add("mads_ls3", "mads", "quad6", P$quad6, list(trace = FALSE, maxfeval = 2500, tol = 1e-6, lineSearch = 3))
add("mads_seed7", "mads", "rosen", P$rosen, list(trace = FALSE, maxfeval = 2500, tol = 1e-6, seed = 7))
add("mads_expand2", "mads", "wood", P$wood, list(trace = FALSE, maxfeval = 2500, tol = 1e-5, expand = 2, deltaInit = 0.1))
add("mads_scale", "mads", "rosen", P$rosen, list(trace = FALSE, maxfeval = 2500, tol = 1e-6), extra = list(scale = c(0.5, 2)))
add("mads_bounded", "mads", "rosen", P$rosen, list(trace = FALSE, maxfeval = 2500, tol = 1e-6), extra = list(lower = c(-2, -2), upper = c(2, 3)))
add("mads_bounded_full", "mads", "rosen", c(0.5, 0.5), list(trace = FALSE, maxfeval = 2500, tol = 1e-5, pollStyle = "full"), extra = list(lower = c(-2, -2), upper = c(2, 3), scale = 0.5))
add("mads_maxfeval", "mads", "wood", P$wood, list(trace = FALSE, tol = 1e-6, maxfeval = 100))
add("mads_maximize", "mads", "mrosen", P$mrosen, list(trace = FALSE, maxfeval = 2500, tol = 1e-6, maximize = TRUE))
add("mads_nan", "mads", "nanf", P$nanf, list(trace = FALSE, maxfeval = 2500, tol = 1e-6))
add("mads_nan2", "mads", "nanf", c(0.3, 0.5), list(trace = FALSE, tol = 1e-6, maxfeval = 2500))
add("mads_trace", "mads", "rosen", P$rosen, list(trace = TRUE, tol = 1e-3))
add("mads_default_trace", "mads", "rosen", P$rosen, list(tol = 1e-2))
add("mads_n1", "mads", "rosen", 1)
add("mads_badname", "mads", "rosen", P$rosen, list(foo = 1))
add("mads_infeasible", "mads", "rosen", c(5, 5), extra = list(lower = c(-2, -2), upper = c(2, 3)))
add("mads_partial_bounds", "mads", "rosen", P$rosen, extra = list(lower = c(-2, -Inf), upper = c(2, 3)))
add("mads_scale_wide", "mads", "rosen", P$rosen, extra = list(lower = c(-2, -2), upper = c(2, 3), scale = 10))
add("mads_scale_small", "mads", "rosen", P$rosen, list(trace = FALSE, maxfeval = 2500, tol = 1e-3), extra = list(scale = 1e-5))
add("mads_lower_gt_upper", "mads", "rosen", P$rosen, extra = list(lower = c(2, 2), upper = c(-2, 3)))
# a few facts about R's arithmetic the port relies on
facts <- list(mean = hx(c(mean(c(0.1, 0.2, 0.7, 1/3)), mean(c(1e16, 1, -1e16, 3, 7)), mean(c(0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7)))),
              rowmeans = hx(rowMeans(matrix(c(0.1, 0.7, 1/3, 0.2, 0.9, 1/7, 0.3, 0.45, 2/3), 3))),
              colsums = hx(colSums(matrix(c(0.1, 0.7, 1/3, 0.2, 0.9, 1/7, 0.3, 0.45, 2/3), 3)^2)),
              colmeans = hx(colMeans(matrix(c(0.1, 0.7, 1/3, 0.2, 0.9, 1/7, 0.3, 0.45, 2/3), 3))),
              log2 = hx(floor(log2(1 / c(1e-6, 1e-8, 2^-10, 2^-20, 1e-3, 3e-7)))))
writeLines(toJSON(list(R = R.version.string, dfoptim = as.character(packageVersion("dfoptim")), facts = facts, cases = C),
                  digits = I(17), auto_unbox = TRUE, null = "null", na = "string"), "dfoptim_r_oracle.json")
system("gzip -nf dfoptim_r_oracle.json")
for (nm in names(C)) cat(sprintf("%-22s %4d calls  %s\n", nm, length(C[[nm]]$x), if (!is.null(C[[nm]]$error)) paste("ERROR:", C[[nm]]$error) else paste("conv", paste(C[[nm]]$result$convergence, collapse = ","), if (length(C[[nm]]$warnings)) paste("| warn:", C[[nm]]$warnings[[1]]) else "")))
