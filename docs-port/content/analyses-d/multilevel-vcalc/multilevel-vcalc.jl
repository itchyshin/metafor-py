# Runs the display snippet and writes the numbers the page compares. Run from this folder.
include(joinpath(@__DIR__, "show_multilevel-vcalc.jl"))
include(joinpath(@__DIR__, "..", "..", "analyses-b", "jsonlite_min.jl"))
using LinearAlgebra
fl(x) = Float64.(collect(x))
g(m) = Dict{String,Any}("beta" => fl(m.beta), "se" => fl(m.se), "zval" => fl(m.zval), "pval" => fl(m.pval), "ci_lb" => fl(m.ci_lb),
    "ci_ub" => fl(m.ci_ub), "sigma2" => fl(m.sigma2), "QE" => Float64(m.QE), "k" => Int(m.k), "ll" => Float64(logLik(m)),
    "deviance" => -2 * Float64(logLik(m)), "AIC" => Float64(AIC(m)), "BIC" => Float64(BIC(m)))
V = Matrix(VCV)
res = Dict{String,Any}("item" => "multilevel-vcalc", "language" => "Julia",
    "V" => Dict("diag_sum" => tr(V), "sum" => sum(V), "v11" => V[1, 1], "v12" => V[1, 2], "v13" => V[1, 3]),
    "models" => Dict{String,Any}("reml" => g(fit), "reml_remlf_false" => g(fit_f)))
write_json(joinpath(@__DIR__, "results_Julia.json"), res)
println("ok")
