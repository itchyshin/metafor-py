# Runs each display snippet (show_heterogeneity.R / .py / .jl) on its own and checks the objects it creates against
# results_<Language>.json (relative difference, tolerance 1e-6). Run from this folder with the interpreter that has numpy:
#   python3 check_display.py <metafor-py src> <julia project> <R library>
import json, subprocess, sys, os, tempfile
import numpy as np
src, jlproj, rlib = sys.argv[1:4]
env = dict(os.environ, OPENBLAS_NUM_THREADS="1", JULIA_NUM_THREADS="2", R_LIBS=rlib, PYTHONPATH=src, PYTHONDONTWRITEBYTECODE="1")
tmp = tempfile.mkdtemp()
def run(cmd):
    r = subprocess.run(cmd, env=env, capture_output=True, text=True)
    if r.returncode:
        print(r.stderr[-1500:]); sys.exit(1)
def flat(x): return np.array([np.nan if v is None else v for v in np.array(x, dtype=object).ravel()], dtype=float)

# what to compare: (results model, key) -> how to read it from the objects the snippet created
rcode = f"""
suppressMessages(source('show_heterogeneity.R'))
library(jsonlite)
n <- function(x) as.numeric(unname(x))
d <- list(equal = list(QE = n(ee$QE), QEp = n(ee$QEp)),
  est_reml = list(tau2 = n(res$tau2), I2 = n(res$I2), H2 = n(res$H2), se_tau2 = n(res$se.tau2)),
  est_dl = list(tau2 = n(dl$tau2), I2 = n(dl$I2)), est_ml = list(tau2 = n(ml$tau2)), est_pm = list(tau2 = n(pm$tau2)),
  ci_qp_reml = list(tau2 = n(ci_qp$random[1,]), tau = n(ci_qp$random[2,]), I2 = n(ci_qp$random[3,]), H2 = n(ci_qp$random[4,])),
  ci_pl_reml = list(tau2 = n(ci_pl$random[1,]), tau = n(ci_pl$random[2,]), I2 = n(ci_pl$random[3,]), H2 = n(ci_pl$random[4,])),
  by_hand = list(vt = n(vt)),
  predict = list(pred = n(pred$pred), pi_lb = n(pred$pi.lb), pi_ub = n(pred$pi.ub)),
  latitude = list(QE = n(rg$QE), tau2 = n(rg$tau2), I2 = n(rg$I2), R2 = n(rg$R2), pi_lb = n(pred_lat$pi.lb), pi_ub = n(pred_lat$pi.ub)))
write_json(d, '{tmp}/R.json', digits = NA, auto_unbox = FALSE)
"""
run(["Rscript", "-e", rcode])
pycode = f"""
import json, numpy as np
exec(open('show_heterogeneity.py').read())
f = lambda x: [float(v) for v in np.atleast_1d(np.asarray(x, dtype=float)).ravel()]
c = lambda ci: {{k: f(np.asarray(ci.random)[i]) for i, k in enumerate(['tau2','tau','I2','H2'])}}
d = dict(equal=dict(QE=f(ee.QE), QEp=f(ee.QEp)),
  est_reml=dict(tau2=f(res.tau2), I2=f(res.I2), H2=f(res.H2), se_tau2=f(res.se_tau2)),
  est_dl=dict(tau2=f(dl.tau2), I2=f(dl.I2)), est_ml=dict(tau2=f(ml.tau2)), est_pm=dict(tau2=f(pm.tau2)),
  ci_qp_reml=c(ci_qp), ci_pl_reml=c(ci_pl), by_hand=dict(vt=f(vt)),
  predict=dict(pred=f(pred.pred), pi_lb=f(pred.pi_lb), pi_ub=f(pred.pi_ub)),
  latitude=dict(QE=f(rg.QE), tau2=f(rg.tau2), I2=f(rg.I2), R2=f(rg.R2), pi_lb=f(pred_lat.pi_lb), pi_ub=f(pred_lat.pi_ub)))
json.dump(d, open('{tmp}/P.json', 'w'))
"""
run([sys.executable, "-c", pycode])
jlcode = f"""
using Metafor
include("jsonlite_min.jl")
include("show_heterogeneity.jl")
f(x) = Float64.(collect(x isa Number ? [x] : x))
c(ci) = Dict(k => f(ci.random[i, :]) for (i, k) in enumerate(["tau2", "tau", "I2", "H2"]))
d = Dict("equal" => Dict("QE" => f(ee.QE), "QEp" => f(ee.QEp)),
  "est_reml" => Dict("tau2" => f(res.tau2), "I2" => f(res.I2), "H2" => f(res.H2), "se_tau2" => f(res.se_tau2)),
  "est_dl" => Dict("tau2" => f(dl.tau2), "I2" => f(dl.I2)), "est_ml" => Dict("tau2" => f(ml.tau2)), "est_pm" => Dict("tau2" => f(pm.tau2)),
  "ci_qp_reml" => c(ci_qp), "ci_pl_reml" => c(ci_pl), "by_hand" => Dict("vt" => f(vt)),
  "predict" => Dict("pred" => f(pred.pred), "pi_lb" => f(pred.pi_lb), "pi_ub" => f(pred.pi_ub)),
  "latitude" => Dict("QE" => f(rg.QE), "tau2" => f(rg.tau2), "I2" => f(rg.I2), "R2" => f(rg.R2), "pi_lb" => f(pred_lat.pi_lb), "pi_ub" => f(pred_lat.pi_ub)))
write_json("{tmp}/J.json", d)
"""
run(["julia", f"--project={jlproj}", "-e", jlcode])
bad = 0
for lang, tag in (("R", "R"), ("Python", "P"), ("Julia", "J")):
    got = json.load(open(f"{tmp}/{tag}.json")); ref = json.load(open(f"results_{lang}.json"))["models"]
    n, worst = 0, 0.0
    for m, ks in got.items():
        for k, v in ks.items():
            a, b = flat(v), flat(ref[m][k])
            rel = float(np.max(np.abs(a - b) / np.maximum(np.abs(b), 1e-12)))
            worst = max(worst, rel); n += a.size
            if rel > 1e-6: bad += 1; print(lang, m, k, rel)
    print(f"{lang}: {n} numbers compared, largest relative difference {worst:.1e}")
print("ALL OK" if not bad else f"{bad} PROBLEMS")
