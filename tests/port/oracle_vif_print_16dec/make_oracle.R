# R oracle: print(vif(<rma.ls fit>, table = TRUE / FALSE), digits = ...) and the rma.uni table print, metafor 5.3-4.
# Run: R_LIBS_SITE= R_LIBS=/Users/z3437171/metafor-work/Rlib-5.3-4 Rscript make_oracle.R oracle.json
suppressMessages({library(metafor); library(jsonlite)})
d <- escalc(measure = "RR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg); d$ac <- d$ablat - mean(d$ablat)   # centred: the port's rma.ls end point is then the same to 4 decimals
fls <- rma(yi, vi, mods = ~ ac, scale = ~ ac, data = d)
fun <- rma(yi, vi, mods = ~ ac, data = d)
dg <- list(default = NULL, named_pval4 = c(pval = 4), named_est2_pval3 = c(est = 2, pval = 3), unnamed3 = 3, unnamed2 = 2)
cases <- list()
for (nm in names(dg)) for (tb in c(TRUE, FALSE)) for (md in c("ls", "uni")) {
  v <- vif(if (md == "ls") fls else fun, table = tb)
  txt <- capture.output(if (is.null(dg[[nm]])) print(v) else print(v, digits = dg[[nm]]))
  cases[[length(cases) + 1]] <- list(id = paste(md, nm, tb, sep = "/"), model = md, digits = nm, table = tb, printed = txt)
}
write_json(list(meta = list(metafor = as.character(packageVersion("metafor")), R = R.version.string),
                data = list(yi = d$yi, vi = d$vi, ac = d$ac), digits = lapply(dg, function(z) if (is.null(z)) NULL else as.list(z)), cases = cases),
           "oracle.json", auto_unbox = TRUE, digits = I(17), pretty = TRUE, null = "null")
