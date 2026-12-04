# Page 3: heterogeneity estimators compared on the BCG trials (Julia)
using Metafor
include("common.jl")

d = load_dataset("dat.bcg")
dat = escalc("RR"; ai = d.tpos, bi = d.tneg, ci = d.cpos, di = d.cneg, data = d)

out = Dict{String,Any}("language" => "Julia")
for est in ["DL", "REML", "ML", "PM", "SJ", "HE", "EB"]
    res = rma(dat.yi, dat.vi; method = est)
    ci = confint(res).random              # rows: tau^2, tau, I^2, H^2; columns: estimate, lower, upper
    out[est] = merge(grab(res), Dict("ci_tau2" => ci[1, :], "ci_tau" => ci[2, :],
                                     "ci_I2" => ci[3, :], "ci_H2" => ci[4, :]))
end
save_json(out, "results-p3-tau2-estimators-jl.json")
