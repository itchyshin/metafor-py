# Outliers and influential studies (Julia)
using Metafor, CairoMakie
include("common.jl")

d = load_dataset("dat.normand1999")
dat = escalc("SMD"; m1i = d.m1i, sd1i = d.sd1i, n1i = d.n1i,
             m2i = d.m2i, sd2i = d.sd2i, n2i = d.n2i, data = d)
yi, vi = dat.yi, dat.vi

res = rma(yi, vi; method = "REML")

resid = residuals(res)        # raw residuals
rst = rstandard(res)          # standardised residuals
rsd = rstudent(res)           # externally standardised (studentised) residuals
hat = hatvalues(res)
wts = weights(res)

loo = leave1out(res)          # refit with each study left out in turn
inf = influence(res)          # all case-deletion diagnostics at once
cd = cooks_distance(res)
dfb = dfbetas(res)

keep = 1:length(yi) .!= 3     # without study 3
res_wo = rma(yi[keep], vi[keep]; method = "REML")

pl = plot_infl(inf)           # influence plot, drawn with CairoMakie
Metafor.render_trace(pl.trace; file = "influence-plot-jl.png", size = (933, 667))   # 9.33 x 6.67 in, as the R figure (1400 x 1000 px at 150 dpi)

I = inf.inf
out = Dict("language" => "Julia", "full" => grab(res), "without3" => grab(res_wo),
           "resid" => Dict("raw" => resid),
           "rstandard" => Dict("resid" => rst.resid, "se" => rst.se, "z" => rst.z),
           "rstudent" => Dict("resid" => rsd.resid, "se" => rsd.se, "z" => rsd.z),
           "hat" => Dict("hat" => hat, "weight" => wts),
           "loo" => Dict("estimate" => loo.estimate, "se" => loo.se, "ci_lb" => loo.ci_lb,
                         "ci_ub" => loo.ci_ub, "tau2" => loo.tau2, "I2" => loo.I2, "Q" => loo.Q),
           "infl" => Dict("rstudent" => I.rstudent, "dffits" => I.dffits, "cook_d" => I.cook_d,
                          "cov_r" => I.cov_r, "tau2_del" => I.tau2_del, "QE_del" => I.QE_del,
                          "hat" => I.hat, "weight" => I.weight, "is_infl" => inf.is_infl),
           "cooks" => Dict("cook_d" => collect(cd)),
           "dfbetas" => Dict("intrcpt" => dfb.intrcpt))
save_json(out, "results-influence-jl.json")
