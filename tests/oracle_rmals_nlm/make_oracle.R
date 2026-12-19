# Oracle for tests/test_rma_ls_nlm.py: rma.ls with control = list(optimizer = "nlm", ...) in R (metafor 5.3-4, R 4.6.0, macOS arm64
# vecLib), every number as a hex float: every call of .ll.rma.ls (the calls nlm made, then those of the Hessian), what nlm returned, and the fit.
# Run from this directory:  R_LIBS_SITE= R_LIBS=<library with metafor 5.3-4> Rscript make_oracle.R   (writes oracle.json)
suppressMessages(library(metafor))
h <- function(x) as.list(sprintf("%a", as.vector(x)))
bcg <- read.csv("../oracle_rmals_s1/bcg.csv", quote = "", stringsAsFactors = FALSE)
d16 <- read.csv("../oracle_rmals_s1/d16.csv", stringsAsFactors = FALSE)
REC <- new.env(); REC$on <- FALSE; REC$n <- 0L; REC$res <- NULL; REC$tr <- character(0)
trace(".ll.rma.ls", where = asNamespace("metafor"), print = FALSE,
      tracer = quote({ REC$tr <- c(REC$tr, paste(sprintf("%a", par), collapse = ",")); if (REC$on) REC$n <- REC$n + 1L }))
trace(nlm, tracer = quote(REC$on <- TRUE), exit = quote({ REC$on <- FALSE; REC$res <- returnValue() }), print = FALSE, where = asNamespace("stats"))
cfgs <- list(
  list(id = "bcg_mods_ablatc_REML", d = "bcg", args = list(mods = ~ablatc, scale = ~ablatc, method = "REML"), ctl = list()),
  list(id = "bcg_ablatc_REML",      d = "bcg", args = list(scale = ~ablatc, method = "REML"), ctl = list()),
  list(id = "bcg_ablatc_alloc_ML",  d = "bcg", args = list(scale = ~ablatc + alloc, method = "ML"), ctl = list()),
  list(id = "d16_x1_x2_REML",       d = "d16", args = list(scale = ~x1 + x2, method = "REML"), ctl = list()),
  list(id = "bcg_iterlim3",         d = "bcg", args = list(mods = ~ablatc, scale = ~ablatc, method = "REML"), ctl = list(iterlim = 3)),
  list(id = "bcg_gradtol_stepmax",  d = "bcg", args = list(mods = ~ablatc, scale = ~ablatc, method = "REML"), ctl = list(gradtol = 1e-4, stepmax = 0.5)),
  list(id = "bcg_ndigit_steptol",   d = "bcg", args = list(mods = ~ablatc, scale = ~ablatc, method = "REML"), ctl = list(ndigit = 8, steptol = 1e-8)),
  list(id = "bcg_badctl",           d = "bcg", args = list(mods = ~ablatc, scale = ~ablatc, method = "REML"), ctl = list(foo = 1)),
  list(id = "bcg_optbeta",          d = "bcg", args = list(mods = ~ablatc, scale = ~ablatc, method = "ML", optbeta = TRUE), ctl = list()),
  list(id = "bcg_alpha_fixed",      d = "bcg", args = list(scale = ~ablatc, method = "REML", alpha = c(NA, 0)), ctl = list()),
  list(id = "bcg_alpha_bounds",     d = "bcg", args = list(scale = ~ablatc, method = "REML"), ctl = list(), con = list(alpha.min = -5, alpha.max = 5)),
  list(id = "bcg_knha",             d = "bcg", args = list(mods = ~ablatc, scale = ~ablatc, method = "REML", test = "knha"), ctl = list()))
out <- list()
for (cf in cfgs) {
  d <- get(cf$d)
  REC$n <- 0L; REC$res <- NULL; REC$tr <- character(0)
  W <- character(0)
  a <- c(list(quote(yi), quote(vi), data = quote(d)), cf$args, list(control = c(list(optimizer = "nlm"), cf$ctl, cf$con)))
  res <- withCallingHandlers(tryCatch(do.call(rma, a), error = function(e) conditionMessage(e)),
                             warning = function(w) { W <<- c(W, conditionMessage(w)); invokeRestart("muffleWarning") })
  ent <- list(id = cf$id, data = cf$d, trace = as.list(REC$tr), ncalls_nlm = REC$n, warnings = as.list(W))
  if (!is.null(REC$res)) { ent$nlm_code <- REC$res$code; ent$nlm_iterations <- REC$res$iterations
                           ent$nlm_minimum <- h(REC$res$minimum); ent$nlm_estimate <- h(REC$res$estimate) }
  if (is.character(res)) { ent$error <- res } else {
    for (nm in c("alpha", "beta", "tau2", "va", "vb", "se", "se.alpha", "zval.alpha", "pval.alpha", "ci.lb.alpha", "ci.ub.alpha", "QS", "QSp", "QM", "QMp", "H"))
      ent[[gsub(".", "_", nm, fixed = TRUE)]] <- h(res[[nm]])
    ent$ll <- h(logLik(res)); ent$q <- res$q; ent$p <- res$p
  }
  out[[length(out) + 1]] <- ent
  cat(sprintf("%-22s calls in nlm %3d, all %3d; %s; code %s; warnings %d\n", cf$id, REC$n, length(REC$tr),
              if (is.character(res)) paste("ERROR:", res) else "fit", if (is.null(REC$res)) NA else REC$res$code, length(W)))
}
tojson <- function(x) {
  if (is.list(x) && !is.null(names(x))) {
    paste0("{", paste(sprintf("\"%s\":%s", names(x), vapply(x, tojson, "")), collapse = ","), "}")
  } else if (is.list(x)) {
    paste0("[", paste(vapply(x, tojson, ""), collapse = ","), "]")
  } else if (is.character(x)) paste0("\"", gsub("\n", "\\\\n", gsub("\"", "\\\\\"", x)), "\"")
  else if (is.logical(x)) tolower(as.character(x))
  else paste0("[", paste(x, collapse = ","), "]")
}
writeLines(tojson(out), "oracle.json")
cat("wrote", length(out), "configs\n")
