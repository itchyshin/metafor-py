# Oracle for tests/test_r21_frames_escalc.py (reporter messages): R's verbose messages of reporter(), rendering stubbed as in the
# comparison harness (py-w2-options-emm-reporter run_r.R), the lines "Rendering ", "Generated " and "Opening " dropped.
# R_LIBS_SITE= R_LIBS=/Users/z3437171/metafor-work/Rlib-5.3-4 Rscript make_oracle_reporter.R
suppressMessages(library(metafor))
assignInNamespace("render", function(input, ...) invisible(sub("\\.rmd$", ".stub", input)), ns = "rmarkdown")
d <- file.path(tempdir(), "rep"); dir.create(d)
res <- rma(yi, vi, data = dat.bcg <- escalc(measure = "RR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg))
msgs <- character(0)
withCallingHandlers(reporter(res, dir = d, filename = "rep", open = FALSE, verbose = TRUE),
                    message = function(m) { msgs <<- c(msgs, conditionMessage(m)); invokeRestart("muffleMessage") })
m <- strsplit(paste(msgs, collapse = ""), "\n", fixed = TRUE)[[1]]
m <- gsub(d, "<DIR>", m, fixed = TRUE)
m <- m[!grepl("^(Rendering |Generated |Opening )", m)]
jsonlite::write_json(list(messages = m), "oracle_reporter.json", auto_unbox = TRUE)
