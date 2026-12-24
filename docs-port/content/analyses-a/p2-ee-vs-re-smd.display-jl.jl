using Metafor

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

println("ee estimate ", ee.beta)
println("ee se ", ee.se)
println("ee QE ", ee.QE)
println("re estimate ", re.beta)
println("re se ", re.se)
println("re tau2 ", re.tau2)
println("re I2 ", re.I2)
println("weights ee_min ", minimum(w_ee))
println("weights ee_max ", maximum(w_ee))
println("weights re_min ", minimum(w_re))
println("weights re_max ", maximum(w_re))
println("pred pi.lb ", pr.pi_lb)
println("pred pi.ub ", pr.pi_ub)
