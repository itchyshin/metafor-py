# R formals of every exported metafor function (R 5.3-4), one line per function: name<TAB>arg1,arg2,...
suppressMessages(library(metafor, lib.loc = path.expand(file.path(Sys.getenv("METAFOR_WORK", "~/metafor-work"), "Rlib-5.3-4"))))
inv <- readLines(path.expand(file.path(Sys.getenv("METAFOR_WORK", "~/metafor-work"), "content-shared", "diagram-tips-features/_funcs.txt")))
for (n in inv) {
  f <- tryCatch(get(n, envir = asNamespace("metafor")), error = function(e) NULL)
  if (!is.function(f)) next
  a <- names(formals(f))
  # generics that only take (x, ...): add the arguments of their registered S3 methods
  tbl <- asNamespace("metafor")[[".__S3MethodsTable__."]]
  for (m in grep(paste0("^", gsub(".", "\\.", n, fixed = TRUE), "\\."), ls(tbl, all.names = TRUE), value = TRUE)) {
    g <- get(m, envir = tbl); if (is.function(g)) a <- union(a, names(formals(g)))
  }
  cat(n, "\t", paste(a, collapse = ","), "\n", sep = "")
}
