# Heterogeneity on the BCG vaccine trials: Q, I2, H2, tau2, confidence intervals, prediction intervals
# Run from this folder: julia --project=<package folder> heterogeneity.jl
using Metafor, Distributions
include(joinpath(@__DIR__, "jsonlite_min.jl"))

fl(x) = Float64.(collect(x isa Number ? [x] : x))
d = load_dataset("dat.bcg")
dat = escalc("RR"; ai = d.tpos, bi = d.tneg, ci = d.cpos, di = d.cneg, data = d)
yi, vi = Float64.(dat.yi), Float64.(dat.vi)
out = Dict{String,Any}("item" => "heterogeneity", "language" => "Julia", "models" => Dict{String,Any}())
M = out["models"]

ee = rma_uni(yi, vi; method = "EE")
M["equal"] = Dict("QE" => fl(ee.QE), "QEp" => fl(ee.QEp), "df" => ee.k - 1, "k" => ee.k, "beta" => fl(ee.beta), "se" => fl(ee.se))

for mth in ["DL", "REML", "ML", "PM"]
    r = rma_uni(yi, vi; method = mth)
    M["est_" * lowercase(mth)] = Dict("tau2" => fl(r.tau2), "tau" => fl(sqrt(r.tau2)), "I2" => fl(r.I2), "H2" => fl(r.H2),
        "se_tau2" => fl(r.se_tau2), "beta" => fl(r.beta), "se" => fl(r.se), "ci_lb" => fl(r.ci_lb), "ci_ub" => fl(r.ci_ub))
end
res = rma_uni(yi, vi; method = "REML")

ci(c) = Dict(k => fl(c.random[i, :]) for (i, k) in enumerate(["tau2", "tau", "I2", "H2"]))
M["ci_qp_reml"] = ci(confint(res))
M["ci_pl_reml"] = ci(confint(res; type = "PL"))
M["ci_qp_dl"] = ci(confint(rma_uni(yi, vi; method = "DL")))

wi = 1 ./ vi
vt = (res.k - 1) * sum(wi) / (sum(wi)^2 - sum(wi .^ 2))
tau2 = Float64(res.tau2)
b, se = Float64(res.beta[1]), Float64(res.se[1])
half = quantile(Normal(), 0.975) * sqrt(tau2 + se^2)
M["by_hand"] = Dict("vt" => vt, "I2" => 100 * tau2 / (tau2 + vt), "H2" => (tau2 + vt) / vt, "pi_lb" => b - half, "pi_ub" => b + half)

p = predict(res)
M["predict"] = Dict("pred" => fl(p.pred), "se" => fl(p.se), "ci_lb" => fl(p.ci_lb), "ci_ub" => fl(p.ci_ub), "pi_lb" => fl(p.pi_lb), "pi_ub" => fl(p.pi_ub))

rg = rma_uni(yi, vi; mods = reshape(Float64.(d.ablat), :, 1), method = "REML")
pl = predict(rg; newmods = reshape([20.0, 35.0, 50.0], :, 1))
M["latitude"] = Dict("QE" => fl(rg.QE), "QEp" => fl(rg.QEp), "df" => rg.k - rg.p, "QM" => fl(rg.QM), "QMp" => fl(rg.QMp),
    "tau2" => fl(rg.tau2), "tau" => fl(sqrt(rg.tau2)), "I2" => fl(rg.I2), "H2" => fl(rg.H2), "R2" => fl(rg.R2), "se_tau2" => fl(rg.se_tau2),
    "beta" => fl(rg.beta), "se" => fl(rg.se), "pi_lb" => fl(pl.pi_lb), "pi_ub" => fl(pl.pi_ub), "ci_lb_pred" => fl(pl.ci_lb), "ci_ub_pred" => fl(pl.ci_ub))
M["ci_qp_latitude"] = ci(confint(rg))
write_json(joinpath(@__DIR__, "results_Julia.json"), out)
println("ok")
