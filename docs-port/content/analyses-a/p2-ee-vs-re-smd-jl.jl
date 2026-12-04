# Page 2: equal-effects versus random-effects on standardised mean differences (Julia)
using Metafor
include("common.jl")

d = load_dataset("dat.normand1999")
dat = escalc("SMD"; m1i = d.m1i, sd1i = d.sd1i, n1i = d.n1i,
             m2i = d.m2i, sd2i = d.sd2i, n2i = d.n2i, data = d)
yi, vi = dat.yi, dat.vi

ee = rma(yi, vi; method = "EE")      # equal-effects model
re = rma(yi, vi; method = "REML")    # random-effects model

# percentage weight each study receives under the two models
wpct(v) = 100 .* (1 ./ v) ./ sum(1 ./ v)
w_ee = wpct(vi)
w_re = wpct(vi .+ re.tau2)

pr = predict(re)
out = Dict("language" => "Julia", "ee" => grab(ee), "re" => grab(re),
           "weights" => Dict("ee_min" => minimum(w_ee), "ee_max" => maximum(w_ee),
                             "re_min" => minimum(w_re), "re_max" => maximum(w_re)),
           "pred" => Dict("pred" => pr.pred, "ci_lb" => pr.ci_lb, "ci_ub" => pr.ci_ub,
                          "pi_lb" => pr.pi_lb, "pi_ub" => pr.pi_ub))
save_json(out, "results-p2-ee-vs-re-smd-jl.json")
