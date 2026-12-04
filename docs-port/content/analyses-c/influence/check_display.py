# Run each display snippet standalone and compare its printed numbers with the results JSON.
# Usage: python3 check_display.py   (runs one process at a time; writes CHECKED.md)
import json, os, re, subprocess, sys, datetime
HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.expanduser(os.environ.get("METAFOR_WORK", "~/metafor-work"))   # folder that holds the sibling checkouts and the R library
PAGES = ["influence"]
LANG = {"r": ("display-r.R", ["Rscript"], {"R_LIBS": WORK + "/Rlib-5.3-4"}),
        "py": ("display-py.py", [os.path.expanduser(os.environ.get("METAFOR_PY", "~/miniconda3/bin/python3")), "-B"],
               {"PYTHONPATH": WORK + "/metafor-py-m2/src"}),
        "jl": ("display-jl.jl", [os.path.expanduser("~/.juliaup/bin/julia"), "--project=" + WORK + "/Metafor.jl-m2"], {"JULIA_LOAD_PATH": "@:@stdlib:" + os.environ["FIGENV"]})}
KEY = {"estimate": "b", "pi.lb": "pi_lb", "pi.ub": "pi_ub", "ci.lb": "ci_lb", "ci.ub": "ci_ub",
       "pred.pi.lb": "pred.pi_lb", "pred.pi.ub": "pred.pi_ub", "tau2 CI": "ci_tau2"}
NUM = re.compile(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?")

def path(page, words):
    m_ = {"full": "full", "without3": "without3"}
    if words[0] in m_:
        return words[0] + "." + {"estimate": "b", "se": "se", "tau2": "tau2", "I2": "I2"}[words[1]]
    if words[0] == "rstudent": return "rstudent.z"
    if words[0] == "resid": return "resid.raw"
    if words[0] == "rstandard": return "rstandard.z"
    if words[0] == "weights": return "hat.weight"
    if words[0] == "hat": return "hat.hat"
    if words[0] == "loo": return "loo." + words[1]
    if words[0] == "cooks": return "cooks.cook_d"
    if words[0] == "dfbetas": return "dfbetas.intrcpt"
    if words[0] == "infl": return "infl." + ("is_infl" if words[1] == "flagged" else words[1])

def get(d, p):
    for k in p.split("."): d = d[k]
    return d if isinstance(d, list) else [d]

import tempfile
TMP = tempfile.mkdtemp()
out, allok = [], True
for page in PAGES:
    ref = json.load(open(f"{HERE}/results-{page}-r.json"))
    for lg, (suffix, cmd, env) in LANG.items():
        f = f"{HERE}/{page}.{suffix}"
        e = dict(os.environ, OPENBLAS_NUM_THREADS="1", JULIA_NUM_THREADS="2", **env)
        r = subprocess.run(cmd + [f], capture_output=True, text=True, env=e, cwd=TMP)
        n, worst, bad = 0, 0.0, []
        res = json.load(open(f"{HERE}/results-{page}-{lg}.json"))
        for line in r.stdout.splitlines():
            toks = line.split()
            i = next((j for j, t in enumerate(toks) if (t.startswith("[") or NUM.fullmatch(t)) and j > 0), None)
            if i is None: continue
            words = toks[:i]
            vals = [float(x) for x in NUM.findall(" ".join(toks[i:]))]
            try: exp = get(res, path(page, words))
            except Exception: bad.append(" ".join(words) + " (no key)"); continue
            exp = [float("nan") if x is None else x for x in exp]
            if len(exp) != len(vals): bad.append(" ".join(words) + " (length)"); continue
            for a, b in zip(vals, exp):
                dd = abs(a - b) / max(1.0, abs(b)); worst = max(worst, dd)
                if dd > 1e-6: bad.append(" ".join(words) + f" ({a} vs {b})")
            n += len(vals)
        ok = r.returncode == 0 and n > 0 and not bad
        allok &= ok
        out.append(f"| {page} | {lg} | {n} | {worst:.1e} | {'ok' if ok else 'FAIL: ' + '; '.join(bad[:3]) + r.stderr[-200:]} |")
        print(out[-1], flush=True)
open(f"{HERE}/CHECKED.md", "w").write(
    "# Display snippets checked\n\nEach display snippet (`<page>.display-r.R`, `.display-py.py`, `.display-jl.jl`) was run on its own, with no helper files, "
    f"and its printed numbers were compared with the same language's results JSON (relative difference, tolerance 1e-6). Run on {datetime.date.today()} by `check_display.py`.\n\n"
    "| Page | Language | Numbers compared | Largest relative difference | Result |\n|---|---|---:|---:|---|\n" + "\n".join(out) + "\n")
sys.exit(0 if allok else 1)
