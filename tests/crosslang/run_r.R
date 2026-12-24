# Cross-language sweep, R side (the ground truth): run the cases listed in outputs/disagree_ids.txt (or all
# cases when the file is absent) through R metafor and write outputs/r.json with the same layout as
# run_py.py / run_jl.jl. Uses metafor 5.3-4 from the private library if it exists, else the system one.
#
# Run from the Python worktree root:  Rscript tests/crosslang/run_r.R
lib534 <- "/Users/z3437171/metafor-work/Rlib-5.3-4"
if (dir.exists(lib534)) .libPaths(c(lib534, .libPaths()))
suppressPackageStartupMessages({ library(metafor); library(jsonlite) })
cat("metafor", as.character(packageVersion("metafor")), "from", find.package("metafor"), "\n")

here <- "tests/crosslang"
SKIP <- c("data", "call", "control", "con", "user_control", "outdat_f", "outdat", "frame", "digits",
          "formula.yi", "formula.mods", "formula.scale", "mf.yi", "mf.mods", "verbose")

dmp <- function(o, depth = 0) {
  if (depth > 9 || is.null(o)) return(NULL)
  if (is.function(o) || is.environment(o) || inherits(o, "formula") || is.call(o) || is.name(o)) return(NULL)
  if (is.data.frame(o)) o <- as.list(o)
  if (is.factor(o)) o <- as.character(o)
  if (is.matrix(o)) {
    o <- unclass(o)
    return(lapply(seq_len(nrow(o)), function(i) lapply(seq_len(ncol(o)), function(j) dmp(o[i, j], depth + 2))))
  }
  if (is.array(o)) return(dmp(as.vector(o), depth + 1))
  if (is.list(o)) {
    o <- unclass(o)
    nm <- names(o)
    if (is.null(nm)) return(lapply(o, dmp, depth = depth + 1))
    keep <- !(nm %in% SKIP)
    out <- lapply(o[keep], dmp, depth = depth + 1)
    names(out) <- nm[keep]
    return(out)
  }
  if (is.atomic(o)) {
    o <- as.vector(unclass(o))
    if (is.numeric(o) || is.logical(o)) {
      o <- as.numeric(o)
      return(lapply(o, function(v) if (is.na(v)) NULL else if (is.infinite(v)) (if (v > 0) "Inf" else "-Inf") else v))
    }
    return(as.list(as.character(o)))
  }
  as.character(o)
}

es_cols <- function(d) list(yi = dmp(as.numeric(d$yi)), vi = dmp(as.numeric(d$vi)))
num <- function(x) as.numeric(unlist(x))

run_family <- function(c, call) {
  f <- c$family
  if (f == "escalc_2x2") {
    for (m in c$measures) call(paste0("escalc|", m), function() es_cols(escalc(m, ai = num(c$ai), bi = num(c$bi), ci = num(c$ci), di = num(c$di))))
  } else if (f == "escalc_means") {
    for (m in c$measures) call(paste0("escalc|", m), function() es_cols(escalc(m, m1i = num(c$m1i), m2i = num(c$m2i), sd1i = num(c$sd1i),
                                                                               sd2i = num(c$sd2i), n1i = num(c$n1i), n2i = num(c$n2i))))
  } else if (f == "escalc_cor") {
    for (m in c$measures) call(paste0("escalc|", m), function() es_cols(escalc(m, ri = num(c$ri), ni = num(c$ni))))
  } else if (f == "escalc_counts") {
    for (m in c$measures_prop) call(paste0("escalc|", m), function() es_cols(escalc(m, xi = num(c$xi), ni = num(c$ni))))
    for (m in c$measures_ir) call(paste0("escalc|", m), function() es_cols(escalc(m, xi = num(c$x1i), ti = num(c$t1i))))
    for (m in c$measures_irr) call(paste0("escalc|", m), function() es_cols(escalc(m, x1i = num(c$x1i), x2i = num(c$x2i),
                                                                                   t1i = num(c$t1i), t2i = num(c$t2i))))
  } else if (f == "rma_uni") {
    yi <- num(c$yi); vi <- num(c$vi); x1 <- num(c$x1)
    # rma() evaluates 'mods' non-standardly and rejects mods = NULL, so the two cases are called separately
    fitu <- function(...) if (isTRUE(c$use_mods)) rma(yi, vi, mods = cbind(x1), ...) else rma(yi, vi, ...)
    fits <- list()
    for (m in c$methods) call(paste0("rma.uni|", m), function() { fits[[m]] <<- fitu(method = m); fits[[m]] })
    call("rma.uni|REML-knha", function() fitu(method = "REML", test = "knha"))
    x <- fits[["REML"]]
    if (!is.null(x)) {
      call("predict.rma|REML", function() predict(x))
      call("confint.rma|REML", function() confint(x))
      call("fitted.rma|REML", function() fitted(x))
      call("residuals.rma|response", function() residuals(x))
      call("residuals.rma|rstandard", function() rstandard(x))
      call("residuals.rma|rstudent", function() rstudent(x))
      call("influence.rma.uni|REML", function() influence(x))
      call("coef.rma|REML", function() coef(x))
      call("vcov.rma|REML", function() vcov(x))
      call("regtest|REML", function() regtest(x))
      if (isTRUE(c$use_mods)) call("anova.rma|btt2", function() anova(x, btt = 2)) else call("ranktest|REML", function() ranktest(x))
    }
    call("fsn|Rosenthal", function() fsn(yi, vi))
    call("fsn|Orwin", function() fsn(yi, vi, type = "Orwin"))
    call("fsn|Rosenberg", function() fsn(yi, vi, type = "Rosenberg"))
    call("tes|default", function() tes(yi, vi))
  } else if (f == "rma_2x2") {
    ai <- num(c$ai); bi <- num(c$bi); ci <- num(c$ci); di <- num(c$di)
    for (m in c$measures_mh) call(paste0("rma.mh|", m), function() rma.mh(ai = ai, bi = bi, ci = ci, di = di, measure = m))
    call("rma.peto|OR", function() rma.peto(ai = ai, bi = bi, ci = ci, di = di))
    call("rma.glmm|OR-UM.FS", function() rma.glmm(ai = ai, bi = bi, ci = ci, di = di, measure = "OR", model = "UM.FS"))
    call("rma.glmm|PLO", function() rma.glmm(xi = ai, ni = ai + bi, measure = "PLO"))
  } else if (f == "rma_mv") {
    D <- data.frame(study = num(c$study), es = num(c$es), yi = num(c$yi), vi = num(c$vi), x1 = num(c$x1))
    mods <- if (isTRUE(c$use_mods)) ~ x1 else NULL
    fits <- list()
    for (m in c("REML", "ML")) call(paste0("rma.mv|", m), function() {
      fits[[m]] <<- if (is.null(mods)) rma.mv(yi, vi, random = ~ 1 | study/es, data = D, method = m) else
        rma.mv(yi, vi, mods = mods, random = ~ 1 | study/es, data = D, method = m)
      fits[[m]] })
    if (!is.null(fits[["REML"]])) call("predict.rma|mv-REML", function() predict(fits[["REML"]]))
    V <- NULL
    call("vcalc|rho", function() { V <<- vcalc(vi, cluster = study, obs = es, rho = c$rho, data = D); V })
    if (!is.null(V)) call("rma.mv|REML-vcalcV", function() rma.mv(yi, V, random = ~ 1 | study, data = D, method = "REML"))
  } else if (f == "corr_matrix") {
    R <- do.call(rbind, lapply(c$R, num)); p <- nrow(R)
    call("rcalc|matrix", function() rcalc(R, ni = c$n))
    call("matreg|y1", function() matreg(1, 2:p, R = R, n = c$n))
  } else if (f == "conv") {
    call("conv.wald|ci", function() conv.wald(out = num(c$out), ci.lb = num(c$ci_lb), ci.ub = num(c$ci_ub), n = num(c$n), transf = log))
    call("conv.delta|exp", function() conv.delta(num(c$dyi), num(c$dvi), transf = exp))
    call("conv.fivenum|default", function() conv.fivenum(min = num(c$min), q1 = num(c$q1), median = num(c$median),
                                                          q3 = num(c$q3), max = num(c$max), n = num(c$n)))
    call("conv.2x2|ori", function() conv.2x2(ori = num(c$ori), ni = num(c$ni), n1i = num(c$n1i), n2i = num(c$n2i)))
    call("conv.2x2|ri", function() conv.2x2(ri = num(c$ri), ni = num(c$ni), n1i = num(c$n1i), n2i = num(c$n2i)))
  } else if (f == "transf") {
    for (t in c$calls) {
      rname <- paste0("transf.", gsub("_", ".", t$fn))
      fn <- get(rname, envir = asNamespace("metafor"))
      xi <- num(t$xi); k <- t$kind
      g <- switch(k,
        plain = function() fn(xi),
        tau2 = function() fn(xi, targs = list(tau2 = t$tau2)),
        ni = function() fn(xi, ni = num(t$ni)),
        targs_ni = function() fn(xi, targs = list(ni = num(t$ni))),
        ti = function() fn(xi, ti = num(t$ti)),
        targs_sd = function() fn(xi, targs = list(sd = t$sd)),
        n12 = if (is.null(t$n1i)) function() fn(xi) else function() fn(xi, n1i = num(t$n1i), n2i = num(t$n2i)),
        pi = function() fn(xi, pi = t$pi),
        pc = function() fn(xi, pc = t$pc))
      call(paste0(rname, "|", k), function() as.numeric(g()))
    }
  } else if (f == "containers") {
    call("bldiag|blocks", function() do.call(bldiag, lapply(c$blocks, function(b) do.call(rbind, lapply(b, num)))))
    call("aggregate.escalc|CS", function() es_cols(aggregate(escalc(measure = "GEN", yi = num(c$yi), vi = num(c$vi)),
                                                             cluster = num(c$cluster), rho = c$rho)))
    call("to.long|OR", function() to.long("OR", ai = num(c$ai), bi = num(c$bi), ci = num(c$ci), di = num(c$di)))
    call("to.table|OR", function() to.table("OR", ai = num(c$ai), bi = num(c$bi), ci = num(c$ci), di = num(c$di)))
  } else stop("unknown family ", f)
}

idfile <- file.path(here, "outputs", "disagree_ids.txt")
want <- if (file.exists(idfile)) readLines(idfile) else NULL
res <- list()
for (fp in sort(Sys.glob(file.path(here, "inputs", "*.json")))) {
  for (c in fromJSON(fp, simplifyVector = FALSE)) {
    if (!is.null(want) && !(c$id %in% want)) next
    r <- list()
    call <- function(key, thunk) {
      r[[key]] <<- tryCatch(suppressWarnings(dmp(thunk())),
                            error = function(e) list(`__error__` = substr(conditionMessage(e), 1, 300)))
    }
    run_family(c, call)
    res[[c$id]] <- r
  }
}
writeLines(toJSON(res, auto_unbox = TRUE, null = "null", digits = NA), file.path(here, "outputs", "r.json"))
cat("wrote", length(res), "cases\n")
