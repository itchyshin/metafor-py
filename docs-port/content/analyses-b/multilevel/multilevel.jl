# Three-level model: schools nested in districts (Konstantopoulos 2011 data)
using Metafor
include(joinpath(@__DIR__, "..", "jsonlite_min.jl"))

dat = load_dataset("dat.konstantopoulos2011")
yi, vi = dat.yi, dat.vi

fl(x) = Float64.(collect(x))
function g(m, mv = true)
    o = Dict{String,Any}("beta" => fl(m.beta), "se" => fl(m.se), "ci_lb" => fl(m.ci_lb), "ci_ub" => fl(m.ci_ub),
        "QE" => Float64(m.QE), "k" => Int(m.k), "ll" => Float64(logLik(m)), "AIC" => Float64(AIC(m)), "BIC" => Float64(BIC(m)))
    if mv
        o["sigma2"] = fl(m.sigma2); o["s_nlevels"] = Int.(collect(m.s_nlevels))
    else
        o["tau2"] = Float64(m.tau2)
    end
    o
end

res = Dict{String,Any}("item" => "multilevel", "language" => "Julia", "models" => Dict{String,Any}())
res["models"]["uni_reml"] = g(rma_uni(yi, vi; data = dat), false)
res["models"]["mv_reml"] = g(rma_mv(yi, vi; random = "~ 1 | district/school", data = dat))
res["models"]["mv_ml"] = g(rma_mv(yi, vi; random = "~ 1 | district/school", data = dat, method = "ML"))
dat.yearc = dat.year .- 1976
res["models"]["mv_reml_year"] = g(rma_mv(yi, vi; mods = "~ yearc", random = "~ 1 | district/school", data = dat))
write_json(joinpath(@__DIR__, "results_Julia.json"), res)
println("ok")
