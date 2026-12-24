using Metafor, CairoMakie

d = load_dataset("dat.normand1999")
dat = escalc("SMD"; m1i = d.m1i, sd1i = d.sd1i, n1i = d.n1i,
             m2i = d.m2i, sd2i = d.sd2i, n2i = d.n2i, data = d)
yi, vi = dat.yi, dat.vi
res = rma(yi, vi; method = "REML")

raw = residuals(res)          # raw residuals
rst = rstandard(res)          # standardised residuals
rsd = rstudent(res)           # externally standardised residuals
hat = hatvalues(res)
wts = weights(res)            # percentage weights
loo = leave1out(res)          # refit with each study left out in turn
inf = influence(res)          # all case-deletion diagnostics at once
cd = cooks_distance(res)
dfb = dfbetas(res)

pl = plot_infl(inf)           # the influence plot
Metafor.render_trace(pl.trace; file = "influence-plot.png", size = (933, 667))   # 9.33 x 6.67 in, as the R figure (1400 x 1000 px at 150 dpi)

keep = 1:length(yi) .!= 3     # without study 3
res_wo = rma(yi[keep], vi[keep]; method = "REML")

println("full estimate ", res.beta)
println("full tau2 ", res.tau2)
println("resid raw ", raw)
println("rstandard z ", rst.z)
println("rstudent z ", rsd.z)
println("hat ", hat)
println("weights ", wts)
println("loo estimate ", loo.estimate)
println("loo tau2 ", loo.tau2)
println("cooks ", collect(cd))
println("dfbetas ", dfb.intrcpt)
println("infl dffits ", inf.inf.dffits)
println("infl flagged ", inf.is_infl)
println("without3 estimate ", res_wo.beta)
println("without3 se ", res_wo.se)
println("without3 tau2 ", res_wo.tau2)
println("without3 I2 ", res_wo.I2)
