# Heterogeneity in 13 BCG vaccine trials: Q, tau^2, I^2, H^2, intervals
using Metafor

d = load_dataset("dat.bcg")
dat = escalc("RR"; ai = d.tpos, bi = d.tneg, ci = d.cpos, di = d.cneg, data = d)
yi, vi = dat.yi, dat.vi

# Q test: fit the equal-effects model; Q(df = 12) is printed with its p-value
ee = rma_uni(yi, vi; method = "EE")
display(ee)

# tau^2, I^2 and H^2 from a random-effects model, here with REML
res = rma_uni(yi, vi; method = "REML")
display(res)

# other estimators of tau^2, for comparison
dl = rma_uni(yi, vi; method = "DL")
ml = rma_uni(yi, vi; method = "ML")
pm = rma_uni(yi, vi; method = "PM")

# 95% confidence intervals for tau^2, tau, I^2 and H^2: Q-profile (default) and profile likelihood
ci_qp = confint(res)
ci_pl = confint(res; type = "PL")
display(ci_qp)
display(ci_pl)

# I^2 by hand: tau^2 against the typical sampling variance
wi = 1 ./ vi
vt = (res.k - 1) * sum(wi) / (sum(wi)^2 - sum(wi .^ 2))
println(100 * res.tau2 / (res.tau2 + vt))

# 95% prediction interval for the true effect in a new trial
pred = predict(res)
display(pred)

# heterogeneity left over after latitude (a moderator), and predictions at three latitudes
rg = rma_uni(yi, vi; mods = reshape(Float64.(d.ablat), :, 1), method = "REML")
display(rg)
display(confint(rg))
pred_lat = predict(rg; newmods = reshape([20.0, 35.0, 50.0], :, 1))
display(pred_lat)
