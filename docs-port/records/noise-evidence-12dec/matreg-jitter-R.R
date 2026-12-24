# Agreed R-noise protocol (12 December 2026) for pf case matreg/ok/R-V-nearpd/print:
#   print(matreg(y = "y", x = c("x1","x2","x3"), R = Rbad, V = Vc, nearpd = TRUE)), inputs from ../pf/inputs.json (the lane's frozen inputs).
#   Every non-integer input element (R and V; the 1s on the diagonal of R are integers and stay) is multiplied by (1 + 1e-12 * u), u ~ U(-1, 1),
#   independent per element, set.seed(1e6 + seed). Seed 0 = no jitter and must reproduce the stored R text (../pf/out-r.json).
suppressMessages({library(metafor); library(jsonlite)}); stopifnot(as.character(packageVersion("metafor")) == "5.3.4")
inp <- fromJSON("../pf/inputs.json", simplifyVector = FALSE)$mats
mk <- function(m) { M <- do.call(rbind, lapply(m$matrix, function(r) as.numeric(unlist(r)))); if (!is.null(m$names)) dimnames(M) <- list(unlist(m$names), unlist(m$names)); M }
Rbad <- mk(inp$Rbad); Vc <- mk(inp$Vc)
isint <- function(x) is.finite(x) & x == round(x)
jit <- function(M, rel) { u <- runif(length(M), -1, 1); M[] <- ifelse(isint(M) | !is.finite(M), M, M * (1 + rel * u)); M }
out <- list()
for (seed in 0:20) {
  set.seed(1e6 + seed)
  rel <- if (seed == 0) 0 else 1e-12
  Rj <- jit(Rbad, rel); Vj <- jit(Vc, rel)
  r <- suppressWarnings(suppressMessages(matreg(y = "y", x = c("x1", "x2", "x3"), R = Rj, V = Vj, nearpd = TRUE)))
  out[[as.character(seed)]] <- list(text = paste0(capture.output(print(r)), collapse = "\n"),
                                    se = sprintf("%.17g", r$tab$se), ci.lb = sprintf("%.17g", r$tab$ci.lb), ci.ub = sprintf("%.17g", r$tab$ci.ub))
}
write_json(out, "jitter-R-V-nearpd-print.json", auto_unbox = TRUE, pretty = TRUE)
