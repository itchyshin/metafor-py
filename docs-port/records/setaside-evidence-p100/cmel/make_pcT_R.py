"""P2 (20 Dec 2026): the five pc-lane cases g_cmel/{vcov, summary, predict/plain, transf, level90} (dat pcT, OR, CM.EL, ML) run by the lane's OWN R runner (run_r.R, unchanged, copied into each folder) under R's default
numerical Hessian and under its four non-default settings.  Writes <setting>/spec.json (the lane spec cut to the fit g_cmel and these five cases; only `control` added to the fit), runs Rscript, keeps out-r.json.
Usage: python make_pcT_R.py <pc lane folder>"""
import json, os, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
LANE = sys.argv[1]
CASES = ["g_cmel/vcov", "g_cmel/summary", "g_cmel/predict/plain", "g_cmel/predict/transf", "g_cmel/predict/level90"]
SETTINGS = {"default": None, "r4": {"hessianCtrl": {"r": 4}}, "r8": {"hessianCtrl": {"r": 8}}, "pracma": {"hesspack": "pracma"}, "calculus": {"hesspack": "calculus"}}
S = json.load(open(os.path.join(LANE, "spec.json")))
env = dict(os.environ, R_LIBS_SITE="", R_LIBS="/Users/z3437171/metafor-work/Rlib-5.3-4", OPENBLAS_NUM_THREADS="1")
env.pop("JITTER", None)
for name, ctl in SETTINGS.items():
    d = os.path.join(HERE, "pcT", name); os.makedirs(d, exist_ok=True)
    fit = [dict(f) for f in S["fits"] if f["id"] == "g_cmel"]
    if ctl is not None:
        fit[0]["args"] = dict(fit[0]["args"], control=ctl)
    spec = dict(tolerance=S["tolerance"], data={"TG": S["data"]["TG"]}, mats={}, jitter_datasets=[], jitter_counts=[], fits=fit, cases=[c for c in S["cases"] if c["id"] in CASES])
    json.dump(spec, open(os.path.join(d, "spec.json"), "w"), indent=1)
    shutil.copy(os.path.join(LANE, "run_r.R"), os.path.join(d, "run_r.R"))
    r = subprocess.run(["Rscript", os.path.join(d, "run_r.R")], env=env, capture_output=True, text=True, cwd=d)
    open(os.path.join(d, "run_r.log"), "w").write(r.stdout + r.stderr)
    print(name, "exit", r.returncode, len(json.load(open(os.path.join(d, "out-r.json")))["results"]))
