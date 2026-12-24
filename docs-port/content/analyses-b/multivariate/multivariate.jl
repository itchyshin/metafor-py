# Multivariate model with a given sampling variance-covariance matrix (Berkey et al. 1998 data)
using Metafor
include(joinpath(@__DIR__, "..", "jsonlite_min.jl"))

dat = load_dataset("dat.berkey1998")
trials = unique(dat.trial)
blocks = [Matrix{Float64}(hcat(dat.v1i[dat.trial .== t], dat.v2i[dat.trial .== t])) for t in trials]
V = bldiag(blocks...)
yi = dat.yi
# separate year slope for each outcome, written with explicit columns
dat.yearc_AL = (dat.year .- 1983) .* (dat.outcome .== "AL")
dat.yearc_PD = (dat.year .- 1983) .* (dat.outcome .== "PD")

fl(x) = Float64.(collect(x))
g(m) = Dict{String,Any}("beta" => fl(m.beta), "se" => fl(m.se), "ci_lb" => fl(m.ci_lb), "ci_ub" => fl(m.ci_ub),
    "QE" => Float64(m.QE), "k" => Int(m.k), "ll" => Float64(logLik(m)), "AIC" => Float64(AIC(m)), "BIC" => Float64(BIC(m)),
    "tau2" => fl(m.tau2), "rho" => fl(m.rho), "G" => Matrix{Float64}(m.G), "vcov_beta" => Matrix{Float64}(m.vb))

fit(mods, st, method) = rma_mv(yi, V; mods = mods, random = "~ outcome | trial", struct_ = st, data = dat, method = method)

res = Dict{String,Any}("item" => "multivariate", "language" => "Julia", "models" => Dict{String,Any}())
Vm = Matrix{Float64}(V)
res["V_diag_sum"] = sum(Vm[i, i] for i in 1:size(Vm, 1)); res["V_dim"] = collect(size(Vm))
un_ml = fit("~ 0 + outcome", "UN", "ML")
cs_ml = fit("~ 0 + outcome", "CS", "ML")
res["models"]["un_ml"] = g(un_ml)
res["models"]["un_reml"] = g(fit("~ 0 + outcome", "UN", "REML"))
res["models"]["cs_ml"] = g(cs_ml)
res["models"]["un_ml_year"] = g(fit("~ 0 + outcome + yearc_AL + yearc_PD", "UN", "ML"))
# the same kind of model with V built by vcalc from the variances and an assumed correlation of 0.5
V2 = vcalc(dat.vi; cluster = dat.trial, obs = dat.outcome, rho = 0.5)
m2 = rma_mv(yi, V2; mods = "~ 0 + outcome", random = "~ outcome | trial", struct_ = "UN", data = dat, method = "ML")
res["models"]["un_ml_vcalc"] = g(m2); res["models"]["un_ml_vcalc"]["V_sum"] = sum(Matrix{Float64}(V2))
a = anova(un_ml, cs_ml)
res["lrt_cs_vs_un"] = Dict{String,Any}("LRT" => Float64(a.LRT), "pval" => Float64(a.pval))
write_json(joinpath(@__DIR__, "results_Julia.json"), res)
println("ok")
