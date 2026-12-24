using Metafor

d = load_dataset("dat.bcg")
dat = escalc("RR"; ai = d.tpos, bi = d.tneg, ci = d.cpos, di = d.cneg, data = d)

for est in ["DL", "REML", "ML", "PM", "SJ", "HE", "EB"]
    res = rma(dat.yi, dat.vi; method = est)
    ci = confint(res).random              # rows: tau^2, tau, I^2, H^2; columns: estimate, lower, upper
    println(est, " estimate ", res.beta)
    println(est, " tau2 ", res.tau2)
    println(est, " I2 ", res.I2)
    println(est, " tau2 CI ", ci[1, :])
end
