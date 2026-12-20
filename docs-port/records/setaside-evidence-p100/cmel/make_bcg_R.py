"""P2 (20 Dec 2026): the eight BCG CM.EL cases of the owner's ruling Q5 of 19 December 2026 (six of the fits comparison, two of the mh methods comparison), each run by its comparison's OWN R runner (run_r.R, unchanged,
copied into each folder) under R's default numerical Hessian and under R's own settings r = 4, r = 8, hesspack = "pracma", hesspack = "calculus".  Only `control` is added to the fit.
Usage: python make_bcg_R.py <fits lane folder> <mh lane folder>"""
import copy, json, os, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
FITS, MH = sys.argv[1], sys.argv[2]
FIDS = ["glmm/OR/CM.EL/ML", "glmm/OR/CM.EL/FE", "glmm/OR/CM.EL/control", "glmm/OR/CM.EL/drop00", "glmm/OR/CM.EL/level90", "glmmprint/CM.EL-nomod"]
MIDS = ["g-bcg-CMEL-ML|print", "g-bcg-CMEL-ML|summary"]
SETTINGS = {"default": None, "r4": {"hessianCtrl": {"r": 4}}, "r8": {"hessianCtrl": {"r": 8}}, "pracma": {"hesspack": "pracma"}, "calculus": {"hesspack": "calculus"}}
env = dict(os.environ, R_LIBS_SITE="", R_LIBS="/Users/z3437171/metafor-work/Rlib-5.3-4", OPENBLAS_NUM_THREADS="1")

def run(d, lane, extra):
    shutil.copy(os.path.join(lane, "run_r.R"), os.path.join(d, "run_r.R"))
    shutil.copy(os.path.join(lane, extra), os.path.join(d, extra))
    r = subprocess.run(["Rscript", "run_r.R"], env=env, capture_output=True, text=True, cwd=d)
    open(os.path.join(d, "run_r.log"), "w").write(r.stdout + r.stderr)
    return r.returncode

def nl(x):          # the argument coding of the fits spec: named lists are {"nlist": {...}}
    return {"nlist": {k: nl(v) for k, v in x.items()}} if isinstance(x, dict) else x

fs = json.load(open(os.path.join(FITS, "spec.json")))
ms = json.load(open(os.path.join(MH, "spec.json")))
for name, ctl in SETTINGS.items():
    d = os.path.join(HERE, "bcg-fits", name); os.makedirs(d, exist_ok=True)
    cs = [copy.deepcopy(c) for c in fs["cases"] if c["id"] in FIDS]
    for c in cs:
        a = c["steps"][0]["args"]
        if ctl is not None:
            old = a.get("control", {"nlist": {}})["nlist"]
            a["control"] = {"nlist": {**old, **nl(ctl)["nlist"]}}
    json.dump({"tolerance": fs["tolerance"], "cases": cs}, open(os.path.join(d, "spec.json"), "w"), indent=1)
    rc1 = run(d, FITS, "inputs.json")
    d2 = os.path.join(HERE, "bcg-mh", name); os.makedirs(d2, exist_ok=True)
    m = copy.deepcopy([x for x in ms["models"] if x["id"] == "g-bcg-CMEL-ML"])
    if ctl is not None:
        m[0]["args"]["control"] = ctl
    json.dump({"models": m, "cases": [c for c in ms["cases"] if c["id"] in MIDS]}, open(os.path.join(d2, "spec.json"), "w"), indent=1)
    rc2 = run(d2, MH, "datasets.json")
    print(name, "exit", rc1, rc2)
