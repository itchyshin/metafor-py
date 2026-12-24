# Relative jitter on every non-integer number of the R call inputs (data columns, matrices, numeric arguments).
# JREL (default 0) = relative size, JSEED = seed.  Integer-valued numbers, strings, logicals and NULL (NA) are left alone.
# The 'tolerance' block of a spec is not an input of an R call and is left alone.
jit_spec <- function(spec) {
  rel <- as.numeric(Sys.getenv("JREL", "0")); seed <- as.integer(Sys.getenv("JSEED", "0"))
  if (rel == 0) return(spec)
  set.seed(seed)
  jw <- function(x) {
    if (is.list(x)) { for (i in seq_along(x)) { v <- x[[i]]; if (!is.null(v)) x[[i]] <- jw(v) }; return(x) }
    if (is.numeric(x) && !is.integer(x)) {
      ok <- is.finite(x) & x != round(x)
      if (any(ok)) x[ok] <- x[ok] * (1 + rel * runif(sum(ok), -1, 1))
    }
    x
  }
  keep <- spec$tolerance
  spec <- jw(spec)
  spec$tolerance <- keep
  spec
}
