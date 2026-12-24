# Publication bias: funnel-based tests, trim-and-fill, fail-safe N, excess significance, selection models (Julia)
using Metafor
include("common.jl")

d = load_dataset("dat.hackshaw1998")
res = rma(d.yi, d.vi)

out = Dict{String,Any}("language" => "Julia", "fit" => grab(res))

# regression tests (Egger type): meta-regression on the standard error or on the sampling variance, and weighted regression
for nm in ("sei", "vi")
    rt = regtest(res; predictor = nm)
    out["regtest_$nm"] = Dict("stat" => rt.zval, "pval" => rt.pval, "est" => rt.est, "ci_lb" => rt.ci_lb, "ci_ub" => rt.ci_ub)
end
rt = regtest(res; model = "lm")
out["regtest_lm"] = Dict("stat" => rt.zval, "pval" => rt.pval, "df" => rt.ddf, "est" => rt.est, "ci_lb" => rt.ci_lb, "ci_ub" => rt.ci_ub)

# rank correlation test
rk = ranktest(res)
out["ranktest"] = Dict("tau" => rk.tau, "pval" => rk.pval)

# trim and fill, two estimators of the number of missing studies
for est in ("L0", "R0")
    tf = trimfill(res; estimator = est)
    fill = collect(Bool, tf.fill)
    out["trimfill_$est"] = merge(grab(tf), Dict("k0" => tf.k0, "se_k0" => tf.se_k0,
                                 "filled_yi" => tf.yi[fill], "filled_vi" => tf.vi[fill]))
end

# fail-safe N
for ty in ("Rosenthal", "Orwin", "Rosenberg", "General")
    fs = fsn(d.yi; vi = d.vi, type = ty)
    out["fsn_$ty"] = Dict("fsnum" => fs.fsnum, "pval" => fs.pval)
end

# test of excess significance
te = tes(res)
out["tes"] = Dict("O" => te.O, "E" => te.E, "OEratio" => te.OEratio, "stat" => te.X2, "pval" => te.pval, "theta_lim" => te.theta_lim)

# selection models
sel(sm) = Dict("b" => sm.beta, "se" => sm.se, "tau2" => sm.tau2, "delta" => sm.delta, "se_delta" => sm.se_delta,
               "LRT" => sm.LRT, "LRTp" => sm.LRTp, "ll" => sm.ll)
for ty in ("negexp", "halfnorm", "logistic")
    out["sel_$ty"] = sel(selmodel(res; type = ty))
end
out["sel_stepfun"] = sel(selmodel(res; type = "stepfun", steps = [0.025]))
save_json(out, "results-pubbias-jl.json")
