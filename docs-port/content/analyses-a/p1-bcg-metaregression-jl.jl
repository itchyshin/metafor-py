# Page 1: random-effects model and meta-regression on the BCG trials (Julia)
using Metafor
include("common.jl")

d = load_dataset("dat.bcg")
dat = escalc("RR"; ai = d.tpos, bi = d.tneg, ci = d.cpos, di = d.cneg, data = d)
yi, vi = dat.yi, dat.vi

res0 = rma(yi, vi; method = "REML")                                          # no moderators
res1 = rma(yi, vi; mods = reshape(Float64.(d.ablat), :, 1), method = "REML") # latitude
res2 = rma(yi, vi; mods = hcat(Float64.(d.ablat), Float64.(d.year)), method = "REML")

newlat = [20.0, 35.0, 50.0]
pr = predict(res1; newmods = reshape(newlat, :, 1))
pred = Dict("newmods" => newlat, "pred" => pr.pred, "se" => pr.se, "ci_lb" => pr.ci_lb,
            "ci_ub" => pr.ci_ub, "pi_lb" => pr.pi_lb, "pi_ub" => pr.pi_ub)

out = Dict("language" => "Julia", "re" => grab(res0), "lat" => grab(res1),
           "latyear" => grab(res2), "pred_lat" => pred)
save_json(out, "results-p1-bcg-metaregression-jl.json")
