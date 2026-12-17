suppressMessages(library(jsonlite))
for (f in c("jitter-nloptr.json","dfoptim/jitter-hjk.json","dfoptim/jitter-nmk.json","dfoptim/jitter-mads.json")) {
  j <- fromJSON(f, simplifyVector = FALSE); err <- names(j)[vapply(j, function(v) !is.null(v$error), NA)]
  cat(f, ": errors", length(err), "\n"); ok <- j[setdiff(names(j), err)]; b0 <- j[["0"]]
  for (k in c("beta","se","pval","ci.lb","sigma2")) {
    z <- as.numeric(unlist(b0[[k]])); m <- max(vapply(ok, function(v) max(abs(as.numeric(unlist(v[[k]])) - z) / pmax(abs(z), 1e-300)), 0))
    cat(sprintf("   %-7s seed0 %.10g  max rel move over 20 seeds %.3g\n", k, z[1], m))
  }
}
