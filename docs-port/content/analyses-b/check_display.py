# Runs each clean display snippet (show_<item>.R / .py / .jl) and checks that the fitted models match
# results_<Language>.json to 1e-9. Run from this folder.
# usage: python3 check_display.py <metafor-py src> <julia project> <R library>
import json, subprocess, sys, os, numpy as np
src, jlproj, rlib = sys.argv[1:4]
env = dict(os.environ, OPENBLAS_NUM_THREADS="1", JULIA_NUM_THREADS="2", R_LIBS=rlib, PYTHONPATH=src)
MODELS = {"binary": ["iv_or", "mh_or", "peto", "iv_rr", "mh_rr"],
          "multilevel": ["uni_reml", "mv_reml", "mv_ml", "mv_reml_year"],
          "multivariate": ["un_ml", "un_reml", "cs_ml", "un_ml_year", "un_ml_vcalc"]}
KEYS = ["beta", "se", "ci_lb", "ci_ub", "QE", "ll", "AIC", "BIC", "sigma2", "tau2", "rho", "zval", "pval", "MH", "TA"]
def flat(x): return np.array(x, dtype=float).ravel()
bad = 0
def run(cmd):
    r = subprocess.run(cmd, env=env, capture_output=True, text=True)
    if r.returncode:
        print(r.stderr[-1500:]); sys.exit(1)
for item, names in MODELS.items():
    out = os.path.join(os.environ.get('CHK_DIR', '.'), f'chk_{item}')
    # Python: run the snippet, then dump
    py = f"""
import json, numpy as np
exec(open('{item}/show_{item}.py').read())
import metafor as mf
def f(m, a):
    v = getattr(m, a, None)
    if v is None: return None
    return [float(x) for x in np.atleast_1d(v)]
d = {{}}
for n in {names}:
    m = globals()[n]; d[n] = {{a: f(m, a) for a in {[k for k in KEYS if k not in ('ll','AIC','BIC')]}}}
    d[n]['ll'] = [float(mf.logLik(m))] if n not in ('iv_or','mh_or','peto','iv_rr','mh_rr') else None
    if n not in ('iv_or','mh_or','peto','iv_rr','mh_rr'): d[n]['AIC']=[float(mf.AIC(m))]; d[n]['BIC']=[float(mf.BIC(m))]
json.dump(d, open('{out}_py.json','w'))
"""
    run([sys.executable, "-c", py])
    # R
    rc = f"""
suppressMessages(source('{item}/show_{item}.R'))
library(jsonlite)
d <- list()
for (n in c({','.join(repr(x).replace("'", '"') for x in names)})) {{
  m <- get(n); o <- list(beta = as.numeric(coef(m)), se = as.numeric(m$se), ci_lb = as.numeric(m$ci.lb), ci_ub = as.numeric(m$ci.ub),
    QE = m$QE, zval = as.numeric(m$zval), pval = as.numeric(m$pval), sigma2 = m$sigma2, tau2 = m$tau2, rho = m$rho, MH = m$MH, TA = m$TA)
  if (inherits(m, 'rma.mv') || (inherits(m, 'rma.uni') && !m$method %in% 'FE')) {{ o$ll <- as.numeric(logLik(m)); o$AIC <- AIC(m); o$BIC <- BIC(m) }}
  d[[n]] <- o
}}
write_json(d, '{out}_R.json', digits = NA, auto_unbox = FALSE, null = 'null')
"""
    run(["Rscript", "-e", rc])
    # Julia
    jc = f"""
using Metafor
include("jsonlite_min.jl")
include("{item}/show_{item}.jl")
fl(x) = x === nothing || ismissing(x) ? nothing : Float64.(collect(x isa Number ? [x] : x))
get2(m, a) = hasproperty(m, a) ? fl(getproperty(m, a)) : nothing
d = Dict{{String,Any}}()
for n in {json.dumps(names)}
    m = getfield(Main, Symbol(n)); o = Dict{{String,Any}}()
    for a in {json.dumps(KEYS)}
        a in ("ll","AIC","BIC") && continue
        v = get2(m, Symbol(a)); v === nothing || (o[a] = v)
    end
    if !(n in ("iv_or","mh_or","peto","iv_rr","mh_rr"))
        o["ll"] = [Float64(logLik(m))]; o["AIC"] = [Float64(AIC(m))]; o["BIC"] = [Float64(BIC(m))]
    end
    d[n] = o
end
write_json("{out}_jl.json", d)
"""
    run(["julia", f"--project={jlproj}", "-e", jc])
    for lang, tag in (("Python", "py"), ("R", "R"), ("Julia", "jl")):
        got = json.load(open(f"{out}_{tag}.json")); ref = json.load(open(f"{item}/results_{lang}.json"))["models"]
        n = 0; worst = 0.0
        for mname in names:
            for k, v in got[mname].items():
                if v is None or k not in ref[mname] or ref[mname][k] is None: continue
                a, b = flat(v), flat(ref[mname][k])
                if a.shape != b.shape: print("SHAPE", item, lang, mname, k, a.shape, b.shape); bad += 1; continue
                worst = max(worst, float(np.max(np.abs(a - b)))); n += a.size
        print(f"{item:13s} {lang:7s} {n:4d} values compared, largest difference from results_{lang}.json: {worst:.1e}")
        bad += worst > 1e-9
print("DISPLAY CHECK", "FAILED" if bad else "PASSED")
