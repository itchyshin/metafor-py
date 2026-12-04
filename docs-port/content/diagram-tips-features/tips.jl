# Generated from tips_spec.py. Prints one result line per tip.
using Metafor, Printf, Logging
println("@@ version julia Metafor ", pkgversion(Metafor))

# ---- column-names
let
  code = raw"""using Metafor
dat = escalc("RR", ai=:tpos, bi=:tneg, ci=:cpos, di=:cneg, data=load_dataset("dat.bcg"))
out = [dat.yi[1], dat.vi[1]]
println(out)"""
  try
    m = Module()
    with_logger(NullLogger()) do
      Core.eval(m, :(using Metafor)); include_string(m, code)
    end
    println("@@ column-names ", join([@sprintf("%.10g", v) for v in m.out], " "))
  catch err
    println("@@ column-names ERROR ", first(replace(sprint(showerror, err), "\n" => " "), 300))
  end
end

# ---- effect-size-measure
let
  code = raw"""using Metafor
bcg = load_dataset("dat.bcg")
out = [rma(:yi, :vi, data=escalc(m, ai=:tpos, bi=:tneg, ci=:cpos, di=:cneg, data=bcg)).beta[1]
       for m in ["RR", "OR", "RD"]]
println(out)"""
  try
    m = Module()
    with_logger(NullLogger()) do
      Core.eval(m, :(using Metafor)); include_string(m, code)
    end
    println("@@ effect-size-measure ", join([@sprintf("%.10g", v) for v in m.out], " "))
  catch err
    println("@@ effect-size-measure ERROR ", first(replace(sprint(showerror, err), "\n" => " "), 300))
  end
end

# ---- tau2-estimator
let
  code = raw"""using Metafor
dat = escalc("RR", ai=:tpos, bi=:tneg, ci=:cpos, di=:cneg, data=load_dataset("dat.bcg"))
out = [rma(:yi, :vi, data=dat, method=m).tau2 for m in ["DL", "REML", "ML", "PM", "EB", "HE"]]
println(out)"""
  try
    m = Module()
    with_logger(NullLogger()) do
      Core.eval(m, :(using Metafor)); include_string(m, code)
    end
    println("@@ tau2-estimator ", join([@sprintf("%.10g", v) for v in m.out], " "))
  catch err
    println("@@ tau2-estimator ERROR ", first(replace(sprint(showerror, err), "\n" => " "), 300))
  end
end

# ---- moderator-formula
let
  code = raw"""using Metafor
dat = escalc("RR", ai=:tpos, bi=:tneg, ci=:cpos, di=:cneg, data=load_dataset("dat.bcg"))
res = rma(:yi, :vi, mods="~ ablat", data=dat)
out = [res.beta; res.QMp]
println(out)"""
  try
    m = Module()
    with_logger(NullLogger()) do
      Core.eval(m, :(using Metafor)); include_string(m, code)
    end
    println("@@ moderator-formula ", join([@sprintf("%.10g", v) for v in m.out], " "))
  catch err
    println("@@ moderator-formula ERROR ", first(replace(sprint(showerror, err), "\n" => " "), 300))
  end
end

# ---- categorical-moderator
let
  code = raw"""using Metafor
dat = escalc("RR", ai=:tpos, bi=:tneg, ci=:cpos, di=:cneg, data=load_dataset("dat.bcg"))
out = rma(:yi, :vi, mods="~ factor(alloc) - 1", data=dat).beta
println(out)"""
  try
    m = Module()
    with_logger(NullLogger()) do
      Core.eval(m, :(using Metafor)); include_string(m, code)
    end
    println("@@ categorical-moderator ", join([@sprintf("%.10g", v) for v in m.out], " "))
  catch err
    println("@@ categorical-moderator ERROR ", first(replace(sprint(showerror, err), "\n" => " "), 300))
  end
end

# ---- subset-one-based
let
  code = raw"""using Metafor
dat = escalc("RR", ai=:tpos, bi=:tneg, ci=:cpos, di=:cneg, data=load_dataset("dat.bcg"))
res = rma(:yi, :vi, data=dat, subset=1:5)
out = [res.k, res.beta[1]]
println(out)"""
  try
    m = Module()
    with_logger(NullLogger()) do
      Core.eval(m, :(using Metafor)); include_string(m, code)
    end
    println("@@ subset-one-based ", join([@sprintf("%.10g", v) for v in m.out], " "))
  catch err
    println("@@ subset-one-based ERROR ", first(replace(sprint(showerror, err), "\n" => " "), 300))
  end
end

# ---- missing-values
let
  code = raw"""using Metafor
dat = escalc("RR", ai=:tpos, bi=:tneg, ci=:cpos, di=:cneg, data=load_dataset("dat.bcg"))
yi = copy(dat.yi); yi[2] = NaN
res = rma(yi, dat.vi)
out = [res.k, res.beta[1]]
println(out)"""
  try
    m = Module()
    with_logger(NullLogger()) do
      Core.eval(m, :(using Metafor)); include_string(m, code)
    end
    println("@@ missing-values ", join([@sprintf("%.10g", v) for v in m.out], " "))
  catch err
    println("@@ missing-values ERROR ", first(replace(sprint(showerror, err), "\n" => " "), 300))
  end
end

# ---- knapp-hartung
let
  code = raw"""using Metafor
dat = escalc("RR", ai=:tpos, bi=:tneg, ci=:cpos, di=:cneg, data=load_dataset("dat.bcg"))
res = rma(:yi, :vi, data=dat, test="knha")
out = [res.ci_lb[1], res.ci_ub[1]]
println(out)"""
  try
    m = Module()
    with_logger(NullLogger()) do
      Core.eval(m, :(using Metafor)); include_string(m, code)
    end
    println("@@ knapp-hartung ", join([@sprintf("%.10g", v) for v in m.out], " "))
  catch err
    println("@@ knapp-hartung ERROR ", first(replace(sprint(showerror, err), "\n" => " "), 300))
  end
end

# ---- predict-transf
let
  code = raw"""using Metafor
dat = escalc("RR", ai=:tpos, bi=:tneg, ci=:cpos, di=:cneg, data=load_dataset("dat.bcg"))
res = rma(:yi, :vi, data=dat)
p = predict(res, transf=exp)
out = [p.pred[1], p.ci_lb[1], p.ci_ub[1], p.pi_lb[1], p.pi_ub[1]]
println(out)"""
  try
    m = Module()
    with_logger(NullLogger()) do
      Core.eval(m, :(using Metafor)); include_string(m, code)
    end
    println("@@ predict-transf ", join([@sprintf("%.10g", v) for v in m.out], " "))
  catch err
    println("@@ predict-transf ERROR ", first(replace(sprint(showerror, err), "\n" => " "), 300))
  end
end

# ---- plotting
let
  code = raw"""using Metafor
dat = escalc("RR", ai=:tpos, bi=:tneg, ci=:cpos, di=:cneg, data=load_dataset("dat.bcg"))
res = rma(:yi, :vi, data=dat)
lay = forest(res, file="forest.png")   # run `using CairoMakie` first to draw
out = [length(lay.rows), lay.xlim[1], lay.xlim[2]]
println(out)"""
  try
    m = Module()
    with_logger(NullLogger()) do
      Core.eval(m, :(using Metafor)); include_string(m, code)
    end
    println("@@ plotting ", join([@sprintf("%.10g", v) for v in m.out], " "))
  catch err
    println("@@ plotting ERROR ", first(replace(sprint(showerror, err), "\n" => " "), 300))
  end
end

# ---- optimizers
let
  code = raw"""using Metafor
d = load_dataset("dat.konstantopoulos2011")
m(; kw...) = rma_mv(:yi, :vi, random="~ 1 | district/school", data=d; kw...).sigma2
out = [m(control=(optimizer="nlminb",)); m(control=(optimizer="optim", optmethod="BFGS"))]
println(out)"""
  try
    m = Module()
    with_logger(NullLogger()) do
      Core.eval(m, :(using Metafor)); include_string(m, code)
    end
    println("@@ optimizers ", join([@sprintf("%.10g", v) for v in m.out], " "))
  catch err
    println("@@ optimizers ERROR ", first(replace(sprint(showerror, err), "\n" => " "), 300))
  end
end

# ---- cluster-robust
let
  code = raw"""using Metafor
d = load_dataset("dat.konstantopoulos2011")
res = rma_mv(:yi, :vi, random="~ 1 | district/school", data=d)
out = robust(res, cluster=d.district).se
println(out)"""
  try
    m = Module()
    with_logger(NullLogger()) do
      Core.eval(m, :(using Metafor)); include_string(m, code)
    end
    println("@@ cluster-robust ", join([@sprintf("%.10g", v) for v in m.out], " "))
  catch err
    println("@@ cluster-robust ERROR ", first(replace(sprint(showerror, err), "\n" => " "), 300))
  end
end

# ---- moving-r-script
let
  code = raw"""using Metafor
dat = escalc("RR", ai=:tpos, bi=:tneg, ci=:cpos, di=:cneg, data=load_dataset("dat.bcg"))
res = rma_uni(:yi, :vi, data=dat, method="DL", test="knha", level=90)
out = [res.tau2, res.I2, res.ci_lb[1], res.ci_ub[1]]
println(out)"""
  try
    m = Module()
    with_logger(NullLogger()) do
      Core.eval(m, :(using Metafor)); include_string(m, code)
    end
    println("@@ moving-r-script ", join([@sprintf("%.10g", v) for v in m.out], " "))
  catch err
    println("@@ moving-r-script ERROR ", first(replace(sprint(showerror, err), "\n" => " "), 300))
  end
end

# ---- funnel-asymmetry
let
  code = raw"""using Metafor
dat = escalc("RR", ai=:tpos, bi=:tneg, ci=:cpos, di=:cneg, data=load_dataset("dat.bcg"))
res = rma(:yi, :vi, data=dat)
out = [regtest(res).pval, trimfill(res).k0]
println(out)"""
  try
    m = Module()
    with_logger(NullLogger()) do
      Core.eval(m, :(using Metafor)); include_string(m, code)
    end
    println("@@ funnel-asymmetry ", join([@sprintf("%.10g", v) for v in m.out], " "))
  catch err
    println("@@ funnel-asymmetry ERROR ", first(replace(sprint(showerror, err), "\n" => " "), 300))
  end
end

# ---- leave-one-out
let
  code = raw"""using Metafor
dat = escalc("RR", ai=:tpos, bi=:tneg, ci=:cpos, di=:cneg, data=load_dataset("dat.bcg"))
res = rma(:yi, :vi, data=dat)
est = leave1out(res).estimate
out = [minimum(est), maximum(est)]
println(out)"""
  try
    m = Module()
    with_logger(NullLogger()) do
      Core.eval(m, :(using Metafor)); include_string(m, code)
    end
    println("@@ leave-one-out ", join([@sprintf("%.10g", v) for v in m.out], " "))
  catch err
    println("@@ leave-one-out ERROR ", first(replace(sprint(showerror, err), "\n" => " "), 300))
  end
end
