using Metafor

d = load_dataset("dat.bcg")
dat = escalc("RR"; ai = d.tpos, bi = d.tneg, ci = d.cpos, di = d.cneg, data = d)
yi, vi = dat.yi, dat.vi

res0 = rma(yi, vi; method = "REML")                                          # no moderators
res1 = rma(yi, vi; mods = reshape(Float64.(d.ablat), :, 1), method = "REML") # latitude
res2 = rma(yi, vi; mods = hcat(Float64.(d.ablat), Float64.(d.year)), method = "REML")

pr = predict(res1; newmods = reshape([20.0, 35.0, 50.0], :, 1))

println("re estimate ", res0.beta)
println("re tau2 ", res0.tau2)
println("re I2 ", res0.I2)
println("lat estimate ", res1.beta)
println("lat se ", res1.se)
println("lat QM ", res1.QM)
println("latyear estimate ", res2.beta)
println("pred estimate ", pr.pred)
println("pred pi.lb ", pr.pi_lb)
println("pred pi.ub ", pr.pi_ub)
