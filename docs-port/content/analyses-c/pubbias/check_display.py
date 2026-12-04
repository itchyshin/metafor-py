# Run each display snippet standalone and compare its printed numbers with the results JSON.
# Usage: python3 check_display.py   (one process at a time; writes CHECKED.md)
import json, os, re, subprocess, sys, datetime
HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.expanduser(os.environ.get("METAFOR_WORK", "~/metafor-work"))   # folder that holds the sibling checkouts and the R library
PAGE = "pubbias"
LANG = {"r": ("display-r.R", ["Rscript"], {"R_LIBS": WORK + "/Rlib-5.3-4"}),
        "py": ("display-py.py", [os.path.expanduser(os.environ.get("METAFOR_PY", "~/miniconda3/bin/python3")), "-B"], {"PYTHONPATH": WORK + "/metafor-py-m2/src"}),
        "jl": ("display-jl.jl", [os.path.expanduser("~/.juliaup/bin/julia"), "--project=" + WORK + "/Metafor.jl-m2"], {})}
NUM = re.compile(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?")
SEL = ["b", "tau2", "delta", "se_delta", "LRT", "LRTp"]
REG = ["stat", "pval", "est", "ci_lb", "ci_ub"]
KEYS = {"random-effects fit": ["fit.b", "fit.se", "fit.tau2"],
        "regtest sei": [f"regtest_sei.{k}" for k in REG], "regtest vi": [f"regtest_vi.{k}" for k in REG],
        "regtest lm": [f"regtest_lm.{k}" for k in ["stat", "pval", "df", "est", "ci_lb", "ci_ub"]],
        "ranktest": ["ranktest.tau", "ranktest.pval"],
        "tes": [f"tes.{k}" for k in ["O", "E", "OEratio", "stat", "pval", "theta_lim"]]}
for e in ("L0", "R0"):
    KEYS[f"trimfill {e}"] = [f"trimfill_{e}.{k}" for k in ["k0", "se_k0", "b", "ci_lb", "ci_ub"]]
for t in ("Rosenthal", "Orwin", "Rosenberg", "General"):
    KEYS[f"fsn {t}"] = [f"fsn_{t}.fsnum"]
for t in ("stepfun", "negexp", "halfnorm", "logistic"):
    KEYS[f"selmodel {t}"] = [f"sel_{t}.{k}" + ("[1]" if t == "stepfun" and k in ("delta", "se_delta") else "") for k in SEL]

def get(d, p):
    idx = 0
    if p.endswith("]"): p, idx = p[:-1].split("["); idx = int(idx)
    for k in p.split("."): d = d[k]
    return d[idx] if isinstance(d, list) else d

out, allok = [], True
for lg, (suffix, cmd, env) in LANG.items():
    e = dict(os.environ, OPENBLAS_NUM_THREADS="1", JULIA_NUM_THREADS="2", **env)
    r = subprocess.run(cmd + [f"{HERE}/{PAGE}.{suffix}"], capture_output=True, text=True, env=e, cwd=os.path.dirname(HERE))
    res = json.load(open(f"{HERE}/results-{PAGE}-{lg}.json"))
    n, worst, bad, seen = 0, 0.0, [], set()
    for line in r.stdout.splitlines():
        toks = line.split()
        i = next((j for j, t in enumerate(toks) if j > 0 and (t.startswith("[") or NUM.fullmatch(t))), None)
        if i is None: continue
        label = " ".join(toks[:i]); vals = [float(x) for x in NUM.findall(" ".join(toks[i:]))]
        if label not in KEYS: bad.append(label + " (unknown label)"); continue
        seen.add(label)
        exp = [get(res, k) for k in KEYS[label]]
        exp = [float("nan") if x is None else x for x in exp]
        if len(exp) != len(vals): bad.append(label + " (length)"); continue
        for a, b in zip(vals, exp):
            dd = abs(a - b) / max(1.0, abs(b)); worst = max(worst, dd)
            if dd > 1e-6: bad.append(f"{label} ({a} vs {b})")
        n += len(vals)
    bad += [k + " (not printed)" for k in KEYS if k not in seen]
    ok = r.returncode == 0 and n > 0 and not bad
    allok &= ok
    out.append(f"| {PAGE} | {lg} | {n} | {worst:.1e} | {'ok' if ok else 'FAIL: ' + '; '.join(bad[:4]) + r.stderr[-200:]} |")
    print(out[-1], flush=True)
open(f"{HERE}/CHECKED.md", "w").write(
    "# Display snippets checked\n\nEach display snippet (`pubbias.display-r.R`, `.display-py.py`, `.display-jl.jl`) was run on its own, with no helper files, "
    f"and its printed numbers were compared with the same language's results JSON (relative difference, tolerance 1e-6). Run on {datetime.date.today()} by `check_display.py`.\n\n"
    "| Page | Language | Numbers compared | Largest relative difference | Result |\n|---|---|---:|---:|---|\n" + "\n".join(out) + "\n")
sys.exit(0 if allok else 1)
