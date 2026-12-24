# Page 4: Knapp-Hartung adjustment and prediction intervals on the BCG trials (Julia)
using Metafor
include("common.jl")

d = load_dataset("dat.bcg")
dat = escalc("RR"; ai = d.tpos, bi = d.tneg, ci = d.cpos, di = d.cneg, data = d)
ablat = reshape(Float64.(d.ablat), :, 1)

function prd(res; newmods = nothing)
    p = newmods === nothing ? predict(res) : predict(res; newmods = newmods)
    Dict("pred" => p.pred, "se" => p.se, "ci_lb" => p.ci_lb, "ci_ub" => p.ci_ub,
         "pi_lb" => p.pi_lb, "pi_ub" => p.pi_ub)
end

out = Dict{String,Any}("language" => "Julia")
newlat = reshape([20.0, 35.0, 50.0], :, 1)
for tst in ["z", "knha", "adhoc"]
    res = rma(dat.yi, dat.vi; method = "REML", test = tst)
    out["re_$tst"] = merge(grab(res), Dict("pred" => prd(res)))
    rg = rma(dat.yi, dat.vi; mods = ablat, method = "REML", test = tst)
    out["lat_$tst"] = merge(grab(rg), Dict("pred" => prd(rg; newmods = newlat)))
end
save_json(out, "results-p4-knha-prediction-jl.json")
