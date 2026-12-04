# Binary-data methods on a 2x2 data set (BCG vaccine trials, 13 studies)
# Run from the folder analyses-b: julia --project=<package folder> binary/binary.jl
using Metafor
include(joinpath(@__DIR__, "..", "jsonlite_min.jl"))

dat = load_dataset("dat.bcg")
args = (ai = dat.tpos, bi = dat.tneg, ci = dat.cpos, di = dat.cneg)

one(x) = x isa AbstractVector ? Float64(x[1]) : Float64(x)
function grab(m)
    out = Dict{String,Any}("beta" => Float64.(collect(m.beta)), "se" => one(m.se), "zval" => one(m.zval),
        "pval" => one(m.pval), "ci_lb" => one(m.ci_lb), "ci_ub" => one(m.ci_ub),
        "QE" => Float64(m.QE), "QEp" => Float64(m.QEp), "k" => Int(m.k))
    for a in (:MH, :MHp, :TA, :TAp)
        hasproperty(m, a) || continue
        v = getproperty(m, a)
        !ismissing(v) && v !== nothing && isfinite(v) && (out[String(a)] = Float64(v))
    end
    out
end

res = Dict{String,Any}("item" => "binary", "language" => "Julia", "models" => Dict{String,Any}())
d_or = escalc("OR"; data = dat, args...)
d_rr = escalc("RR"; data = dat, args...)
res["models"]["iv_or"] = grab(rma_uni(d_or.yi, d_or.vi; method = "FE"))
res["models"]["mh_or"] = grab(rma_mh(; measure = "OR", args...))
res["models"]["peto"]  = grab(rma_peto(; args...))
res["models"]["iv_rr"] = grab(rma_uni(d_rr.yi, d_rr.vi; method = "FE"))
res["models"]["mh_rr"] = grab(rma_mh(; measure = "RR", args...))
write_json(joinpath(@__DIR__, "results_Julia.json"), res)
println("ok")
