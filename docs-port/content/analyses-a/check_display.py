# Run each display snippet standalone and compare its printed numbers with the results JSON.
# Usage: python3 check_display.py   (runs one process at a time; writes CHECKED.md)
import json, os, re, subprocess, sys, datetime
HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.expanduser(os.environ.get("METAFOR_WORK", "~/metafor-work"))   # folder that holds the sibling checkouts and the R library
PAGES = ["p1-bcg-metaregression", "p2-ee-vs-re-smd", "p3-tau2-estimators", "p4-knha-prediction"]
LANG = {"r": ("display-r.R", ["Rscript"], {"R_LIBS": WORK + "/Rlib-5.3-4"}),
        "py": ("display-py.py", [os.path.expanduser(os.environ.get("METAFOR_PY", "~/miniconda3/bin/python3")), "-B"],
               {"PYTHONPATH": WORK + "/metafor-py-m2/src"}),
        "jl": ("display-jl.jl", ["julia", "--project=" + WORK + "/Metafor.jl-m2"], {})}
KEY = {"estimate": "b", "pi.lb": "pi_lb", "pi.ub": "pi_ub", "ci.lb": "ci_lb", "ci.ub": "ci_ub",
       "pred.pi.lb": "pred.pi_lb", "pred.pi.ub": "pred.pi_ub", "tau2 CI": "ci_tau2"}
NUM = re.compile(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?")

def path(page, words):
    lab = " ".join(words)
    if page.startswith("p1"):
        m_, rest = words[0], " ".join(words[1:])
        if m_ == "pred":
            return "pred_lat." + ("pred" if rest == "estimate" else KEY.get(rest, rest))
        return f"{m_}." + KEY.get(rest, rest)
    if page.startswith("p2"):
        m_, rest = words[0], " ".join(words[1:])
        if m_ == "weights": return "weights." + rest
        if m_ == "pred": return "pred." + KEY.get(rest, rest)
        return f"{m_}." + KEY.get(rest, rest)
    if page.startswith("p3"):
        return words[0] + "." + KEY.get(" ".join(words[1:]), " ".join(words[1:]))
    rest = " ".join(words[2:])
    return f"{words[0]}_{words[1]}." + ("pred." + KEY[rest] if rest in ("pi.lb", "pi.ub") and words[0] == "re" else KEY.get(rest, rest))

def get(d, p):
    for k in p.split("."): d = d[k]
    return d if isinstance(d, list) else [d]

out, allok = [], True
for page in PAGES:
    ref = json.load(open(f"{HERE}/results-{page}-r.json"))
    for lg, (suffix, cmd, env) in LANG.items():
        f = f"{HERE}/{page}.{suffix}"
        e = dict(os.environ, OPENBLAS_NUM_THREADS="1", JULIA_NUM_THREADS="2", **env)
        r = subprocess.run(cmd + [f], capture_output=True, text=True, env=e, cwd=os.path.dirname(HERE))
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
