# SPDX-License-Identifier: GPL-2.0-or-later
# Run from the oracle directory using R metafor 5.3-4 on arm64 macOS.
suppressPackageStartupMessages(library(metafor))
stopifnot(packageVersion("metafor") == "5.3.4")
archive <- jsonlite::fromJSON("oracle-w4-selmodel.json", simplifyVector = FALSE)
inputs <- archive$inputs$hack[c("yi", "vi")]
spec <- archive$models$hack_ML
stopifnot(spec$data == "hack", spec$method == "ML", spec$weighted, !length(spec$mods),
          !length(spec$tau2), !length(spec$weights), spec$level == 95)
fit <- rma(unlist(inputs$yi), unlist(inputs$vi), method = spec$method,
           level = spec$level, weighted = spec$weighted,
           control = list(threshold = 1e-12, maxiter = 1000))
stopifnot(as.character(packageVersion("Rsolnp")) == "2.0.1")
ids <- c("hack/negexp/less", "hack/negexp1/less", "hack/halfnorm2/two.sided", "hack/stepcon/default")
cases <- Filter(function(case) case$id %in% ids, archive$cases)
result <- lapply(cases, function(case) {
    stopifnot(case$model == "hack_ML")
    args <- lapply(case$args, unlist)
    messages <- character()
    model <- withCallingHandlers(do.call(selmodel, c(list(fit), args)),
        warning = function(w) {
            messages <<- c(messages, conditionMessage(w))
            invokeRestart("muffleWarning")
        })
    fields <- if (length(case$result)) intersect(names(case$result), names(model)) else names(model)
    numeric <- lapply(fields, function(field) {
        value <- model[[field]]
        if (field == "fit.stats") return(as.numeric(value[, "ML"]))
        if (field == "precis") return(as.numeric(value))
        if (is.numeric(value) || is.logical(value)) return(as.numeric(value))
        NULL
    })
    names(numeric) <- fields
    numeric <- Filter(Negate(is.null), numeric)
    out <- list(id = case$id, args = case$args, model = case$model, numeric = numeric)
    if (case$id == "hack/stepcon/default") {
        out$warnings <- as.list(sort(unique(messages)))
        out$properties <- setNames(lapply(c("type", "method", "alternative", "decreasing", "stepsspec", "prec", "deltas"),
            function(field) model[[field]]), c("type", "method", "alternative", "decreasing", "stepsspec", "prec", "deltas"))
        if (!is.null(model$ptable)) out$properties$ptable <- list(labels = rownames(model$ptable), k = as.numeric(model$ptable[, "k"]))
    }
    out
})
jsonlite::write_json(list(inputs = inputs, spec = spec, cases = result),
                     "selmodel-identical.json", auto_unbox = TRUE, digits = I(17),
                     na = "string", pretty = TRUE)
