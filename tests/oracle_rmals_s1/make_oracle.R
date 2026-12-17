# Oracle for tests/test_rma_ls_r_order.py: rma.ls (metafor 5.3-4, R 4.6.0, macOS arm64 vecLib) at full precision (hex floats).
# Run from this directory:  R_LIBS_SITE= R_LIBS=<library with metafor 5.3-4> Rscript make_oracle.R   (writes oracle.json)
suppressMessages(library(metafor))
h <- function(x) as.list(sprintf("%a", as.vector(x)))
bcg <- read.csv("bcg.csv", quote = "", stringsAsFactors = FALSE)
d16 <- read.csv("d16.csv", stringsAsFactors = FALSE)
cfgs <- list(
  list(id = "bcg_ablatc_REML",  d = bcg, mods = NULL,       scale = ~ablatc,        method = "REML"),
  list(id = "bcg_mods_ablatc_REML", d = bcg, mods = ~ablatc, scale = ~ablatc,       method = "REML"),
  list(id = "bcg_ablatc_alloc_ML", d = bcg, mods = NULL,    scale = ~ablatc + alloc, method = "ML"),
  list(id = "d16_x1_x2_REML",   d = d16, mods = NULL,       scale = ~x1 + x2,       method = "REML"))
out <- list()
for (cf in cfgs) {
  d <- cf$d
  trace_file <- tempfile()
  trace(".ll.rma.ls", where = asNamespace("metafor"), print = FALSE,
        tracer = quote(cat(paste(sprintf("%a", par), collapse = ","), "\n", file = trace_file, append = TRUE)))
  res <- if (is.null(cf$mods)) rma(yi, vi, scale = cf$scale, data = d, method = cf$method) else rma(yi, vi, mods = cf$mods, scale = cf$scale, data = d, method = cf$method)
  untrace(".ll.rma.ls", where = asNamespace("metafor"))
  tr <- readLines(trace_file); tr <- sub(" $", "", tr)
  Z <- res$Z
  q <- ncol(Z)
  mm <- Z[, 2:q, drop = FALSE]
  ent <- list(id = cf$id, method = cf$method,
              yi = h(d$yi), vi = h(d$vi), trace = as.list(tr), alpha = h(res$alpha), H = h(res$H), Hdim = dim(res$H),
              beta = h(res$beta), tau2 = h(res$tau2), va = h(res$va),
              meanZ = h(colMeans(mm)), sdZ = h(apply(mm, 2, sd)))
  # objective at 40 points per likelihood flavour
  X <- res$X; k <- length(d$yi)
  set.seed(42); pts <- list()
  for (reml in c(TRUE, FALSE)) for (i in 1:40) {
    a <- if (i == 1) c(-1.16079369283522, -0.000218410293388241, rep(0, q - 2))[1:q] else c(rnorm(1, -1, 1), rnorm(q - 1, 0, 0.05))
    v <- metafor:::.ll.rma.ls(par = a, yi = d$yi, vi = d$vi, X = X, Z = Z, reml = reml, alpha.arg = rep(NA_real_, q), beta.arg = rep(NA_real_, ncol(X)), omega2.arg = NA_real_, verbose = FALSE, digits = 4, REMLf = TRUE, link = "log", mZ = NULL, alpha.min = rep(-Inf, q), alpha.max = rep(Inf, q), alpha.transf = FALSE, omega2.transf = FALSE, tau2.min = 0, tau2.max = Inf, optbeta = FALSE, randhet = FALSE, mfmaxit = 1e5)
    pts[[length(pts) + 1]] <- list(reml = reml, par = h(a), val = h(v))
  }
  ent$pts <- pts
  ent$X <- h(X); ent$Z <- h(Z); ent$ncolX <- ncol(X); ent$ncolZ <- q
  # scale(): exactly what rma.uni does (apply(Z[, -1], 2, scale) for the non-dummy columns)
  ent$scaled <- h(apply(mm, 2, function(z) if (all(z %in% c(0, 1))) z else scale(z)))
  out[[length(out) + 1]] <- ent
}
tojson <- function(x, ind = "") {
  if (is.list(x) && !is.null(names(x))) {
    paste0("{", paste(sprintf("\"%s\":%s", names(x), vapply(x, tojson, "")), collapse = ","), "}")
  } else if (is.list(x)) {
    paste0("[", paste(vapply(x, tojson, ""), collapse = ","), "]")
  } else if (is.character(x)) paste0("\"", x, "\"")
  else if (is.logical(x)) tolower(as.character(x))
  else paste0("[", paste(x, collapse = ","), "]")
}
writeLines(tojson(out), "oracle.json")
cat("wrote", length(out), "configs\n")
