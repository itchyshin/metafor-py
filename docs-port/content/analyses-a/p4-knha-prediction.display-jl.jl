using Metafor

d = load_dataset("dat.bcg")
dat = escalc("RR"; ai = d.tpos, bi = d.tneg, ci = d.cpos, di = d.cneg, data = d)
ablat = reshape(Float64.(d.ablat), :, 1)
newlat = reshape([20.0, 35.0, 50.0], :, 1)

for tst in ["z", "knha", "adhoc"]
    res = rma(dat.yi, dat.vi; method = "REML", test = tst)                # random effects
    rg = rma(dat.yi, dat.vi; mods = ablat, method = "REML", test = tst)   # latitude
    p1 = predict(res)
    p2 = predict(rg; newmods = newlat)
    println("re ", tst, " ci.lb ", res.ci_lb)
    println("re ", tst, " ci.ub ", res.ci_ub)
    println("re ", tst, " pi.lb ", p1.pi_lb)
    println("re ", tst, " pi.ub ", p1.pi_ub)
    println("lat ", tst, " ci.lb ", rg.ci_lb)
    println("lat ", tst, " ci.ub ", rg.ci_ub)
    println("lat ", tst, " pred.pi.lb ", p2.pi_lb)
    println("lat ", tst, " pred.pi.ub ", p2.pi_ub)
end
