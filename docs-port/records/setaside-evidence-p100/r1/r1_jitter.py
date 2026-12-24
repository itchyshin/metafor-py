"""R1 evidence, R side (P3, 20 Dec 2026): the named cases run by the fits comparison's OWN R runner (run_r.R, unchanged) on inputs.json as it is (seed 0) and with every non-integer number of the case's data
multiplied by (1 + 1e-12 u), u uniform on (-1, 1), seeds 1 to 20.  Writes <out>/runs.json = {seed: {case id: the runner's "q"}}.
Usage: python r1_jitter.py <fits lane folder> main|club <out folder> case id [case id ...]"""
import copy, json, os, random, shutil, subprocess, sys, tempfile
LANE, MODE, OUT, IDS = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
spec = json.load(open(os.path.join(LANE, "spec.json")))
inp = json.load(open(os.path.join(LANE, "inputs.json")))
cases = [c for c in spec["cases"] if c["id"] in IDS]
assert sorted(c["id"] for c in cases) == sorted(IDS)
assert all((c["group"] == "club") == (MODE == "club") for c in cases)
used = sorted({c["data"] for c in cases})
env = dict(os.environ, R_LIBS_SITE="", R_LIBS="/Users/z3437171/metafor-work/Rlib-5.3-4", OPENBLAS_NUM_THREADS="1")
cmd = ["Rscript", "run_r.R", "main"]
if MODE == "club":
    env["R_LIBS_USER"] = "/Users/z3437171/Library/R/arm64/4.5/library"
    cmd = ["./r45-launcher.sh", "--no-echo", "--vanilla", "--file=run_r.R", "--args", "club"]

def jitter(x, rng):
    if isinstance(x, list):
        return [jitter(v, rng) for v in x]
    if isinstance(x, dict):
        return {k: jitter(v, rng) for k, v in x.items()}
    if isinstance(x, float) and x != round(x):
        return x * (1 + 1e-12 * rng.uniform(-1, 1))
    return x

runs, meta = {}, None
for seed in range(21):
    d = tempfile.mkdtemp(prefix="r1-")
    data = copy.deepcopy(inp)
    if seed:
        rng = random.Random(seed)
        data["data"] = {k: (jitter(v, rng) if k in used else v) for k, v in data["data"].items()}
    json.dump(data, open(os.path.join(d, "inputs.json"), "w"))
    json.dump({"tolerance": spec["tolerance"], "cases": cases}, open(os.path.join(d, "spec.json"), "w"))
    for f in ("run_r.R", "r45-launcher.sh"):
        shutil.copy(os.path.join(LANE, f), os.path.join(d, f))
    r = subprocess.run(cmd, env=env, capture_output=True, text=True, cwd=d)
    out = json.load(open(os.path.join(d, "out-r-club.json" if MODE == "club" else "out-r.json")))
    assert r.returncode == 0 and len(out["results"]) == len(cases), r.stdout + r.stderr
    meta = out["meta"]
    runs[str(seed)] = {x["id"]: {"error": x["error"], "q": x.get("q")} for x in out["results"]}
    for f in os.listdir(d):
        os.remove(os.path.join(d, f))
    os.rmdir(d)
os.makedirs(OUT, exist_ok=True)
json.dump({"meta": meta, "runs": runs}, open(os.path.join(OUT, "runs.json"), "w"), separators=(",", ":"))
print("done", len(runs), "seeds", len(cases), "cases", meta)
