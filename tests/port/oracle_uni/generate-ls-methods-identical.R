# SPDX-License-Identifier: GPL-2.0-or-later
# Run from the oracle directory using R metafor 5.3-4 on arm64 macOS.
suppressPackageStartupMessages(library(metafor))
stopifnot(packageVersion("metafor") == "5.3.4")
methods <- jsonlite::fromJSON("oracle-w2-methods.json", simplifyVector = FALSE)
inputs <- methods$meta$data$bcg[c("yi", "vi", "ablat", "year")]
data <- as.data.frame(lapply(inputs, unlist))
models <- methods$meta$models[c("ls_ML", "ls_REML")]
fits <- lapply(models, function(spec) {
    stopifnot(spec$data == "bcg")
    args <- spec$args
    for (key in c("yi", "vi")) args[[key]] <- data[[substring(args[[key]], 2)]]
    for (key in intersect(c("mods", "scale"), names(args))) args[[key]] <- as.formula(args[[key]])
    do.call(rma, c(args, list(data = data)))
})
ids <- c("predict-ns-ls_ML", "confint-ls_REML", "confint-alpha2-ls_REML")
calls <- Filter(function(call) call$id %in% ids, methods$calls)
out <- lapply(calls, function(call) {
    args <- lapply(call$args, unlist)
    result <- do.call(call$fn, c(list(fits[[call$fit]]), args))
    fields <- c("pred", "se", "ci.lb", "ci.ub")
    numeric <- switch(call$fn,
        predict = setNames(lapply(fields, function(field) as.numeric(result[[field]])), fields),
        confint = if (is.null(args$alpha)) {
            lapply(result[1:2], function(interval) as.numeric(interval$random))
        } else as.numeric(result$random))
    list(id = call$id, fit = call$fit, fn = call$fn, args = call$args, numeric = numeric)
})
jsonlite::write_json(list(inputs = inputs, models = models, calls = out),
                     "ls-methods-identical.json", auto_unbox = TRUE, digits = I(17), pretty = TRUE)
