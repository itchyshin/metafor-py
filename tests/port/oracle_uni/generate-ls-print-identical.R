# SPDX-License-Identifier: GPL-2.0-or-later
# Run from the oracle directory using R metafor 5.3-4 on arm64 macOS.
suppressPackageStartupMessages(library(metafor))
stopifnot(packageVersion("metafor") == "5.3.4")
methods <- jsonlite::fromJSON("oracle-w2-methods.json", simplifyVector = FALSE)
prints <- jsonlite::fromJSON("oracle-w2-print.json", simplifyVector = FALSE)$prints
data <- as.data.frame(lapply(methods$meta$data$bcg, unlist))
model_names <- c("ls_REML", "ls_scale_only", "ls_ML", "ls_knha")
fits <- setNames(lapply(model_names, function(name) {
    spec <- methods$meta$models[[name]]
    stopifnot(spec$data == "bcg")
    args <- spec$args
    for (key in c("yi", "vi")) args[[key]] <- data[[substring(args[[key]], 2)]]
    for (key in intersect(c("mods", "scale"), names(args))) args[[key]] <- as.formula(args[[key]])
    do.call(rma, c(args, list(data = data)))
}), model_names)
# Use the inputs and model specs the Python harness reads from the methods archive.
cases <- Filter(function(case)
    case$fit %in% model_names &&
        (case$what %in% c("print", "summary") || case$id == "anova-Za-Z"),
    prints)
out <- lapply(cases, function(case) {
    args <- case$args
    if (length(args$digits) == 10L && is.null(names(args$digits))) {
        # The archive lost the names of the vector used in make-w2-print.R.
        args$digits <- setNames(unlist(args$digits), c("est", "se", "test", "pval", "ci", "var", "ll", "I2", "tau", "ci"))
    }
    fit <- fits[[case$fit]]
    if (case$what == "anova") {
        args$Z <- do.call(rbind, lapply(args$Z, unlist))
        fit <- do.call(anova, c(list(fit), args))
        args <- list()
    }
    if (case$what == "summary")
        fit <- do.call(summary, c(list(fit), args[intersect(names(args), "digits")]))
    text <- capture.output(do.call(print, c(list(fit), args)))
    list(id = case$id, fit = case$fit, what = case$what, args = case$args,
         text = paste(text, collapse = "\n"))
})
inputs <- methods$meta$data$bcg[c("yi", "vi", "ablat", "year")]
jsonlite::write_json(list(inputs = inputs, models = methods$meta$models[model_names], prints = out),
                     "ls-print-identical.json", auto_unbox = TRUE, digits = NA, pretty = TRUE)
