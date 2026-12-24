#!/usr/bin/env python3
"""Builds the API inventory, parity table, function diagram (SVG) and signature cheat sheet.
Reads real export lists: R NAMESPACE (private library), Python metafor.__all__, Julia names(Metafor)."""
import json, os, re, subprocess, sys, inspect, html
HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.expanduser(os.environ.get("METAFOR_WORK", "~/metafor-work"))   # folder that holds the sibling checkouts and the R library
W = WORK
sys.path.insert(0, HERE)
from categories import CATS, category

def run(cmd, env=None):
    e = dict(os.environ); e.update(env or {})
    p = subprocess.run(cmd, capture_output=True, text=True, env=e, check=False)
    if p.returncode: sys.stderr.write(p.stderr[-1500:]); raise SystemExit(1)
    return p.stdout

# ---- R
RSRC = f'''suppressMessages(library(metafor,lib.loc="{W}/Rlib-5.3-4"))
ns=readLines("{W}/Rlib-5.3-4/metafor/NAMESPACE")
m=Filter(length,regmatches(ns,regexec('^S3method\\\\("?([^",]+)"?, *"?([^")]+)"?',ns)))
meth=vapply(m,function(z)paste0(z[2],".",z[3]),"")
gen=unique(vapply(m,function(z)z[2],""))
ex=sort(getNamespaceExports("metafor"))
cat("VERSION",as.character(packageVersion("metafor")),"\\n")
cat("EXPORTS",paste(ex,collapse=" "),"\\n")
cat("METHODS",paste(meth,collapse=" "),"\\n")
cat("GENERICS",paste(gen,collapse=" "),"\\n")
'''
open(f"{HERE}/_inv.R","w").write(RSRC)
rout = run(["Rscript", f"{HERE}/_inv.R"])
R = {l.split(" ", 1)[0]: l.split(" ", 1)[1].strip().split(" ") for l in rout.splitlines() if l.split(" ", 1)[0] in ("VERSION", "EXPORTS", "METHODS", "GENERICS")}
r_version = R["VERSION"][0]
r_exports, r_methods, r_generics = R["EXPORTS"], set(R["METHODS"]), R["GENERICS"]
funcs = [n for n in r_exports if n not in r_methods]            # exported, not an S3 method name
generics = [g for g in r_generics if g not in funcs and re.match(r"^[A-Za-z]", g)]  # generics from base/stats/etc
def norm(n): return n.replace(".", "_")

# ---- Python
py = json.loads(run([os.path.expanduser(os.environ.get("METAFOR_PY", "~/miniconda3/bin/python3")), "-c",
   "import metafor,json;print(json.dumps({'all':sorted(metafor.__all__),'dir':[n for n in dir(metafor) if not n.startswith('_')],'version':getattr(metafor,'__version__','')}))"],
   {"PYTHONPATH": f"{W}/metafor-py-m2/src"}))
py_all, py_dir = set(py["all"]), set(py["dir"])
# ---- Julia
cands = sorted({norm(n) for n in funcs + generics})
jl_script = f'''using Metafor
ex = Set(string.(names(Metafor)))
println("JLEXPORTS ", join(sort(collect(ex)), " "))
cands = split("{' '.join(cands)}")
println("JLDEFINED ", join([c for c in cands if isdefined(Metafor, Symbol(c))], " "))
'''
jout = run(["julia", f"--project={W}/Metafor.jl-m2", "-e", jl_script], {"JULIA_NUM_THREADS": "2", "OPENBLAS_NUM_THREADS": "1"})
J = {l.split(" ", 1)[0]: l.split(" ", 1)[1].strip().split(" ") for l in jout.splitlines() if l.startswith("JL")}
jl_exports, jl_defined = set(J["JLEXPORTS"]), set(J["JLDEFINED"])

def status(n):
    k = norm(n); p = k in py_all; j = k in jl_exports
    return p, j, (k in py_dir and not p), (k in jl_defined and not j)
rows = []
for kind, names in (("function", funcs), ("generic", generics)):
    for n in names:
        p, j, p_hid, j_hid = status(n)
        rows.append(dict(r=n, py=norm(n), jl=norm(n), kind=kind, category=category(n), in_python=p, in_julia=j,
                         python_unexported=p_hid, julia_unexported=j_hid))
def st(r):
    if r["in_python"] and r["in_julia"]: return "both"
    if r["in_python"]: return "python"
    if r["in_julia"]: return "julia"
    return "ronly"
for r in rows: r["status"] = st(r)
uncat = [r["r"] for r in rows if r["category"] is None]
def counts(rs):
    return dict(total=len(rs), both=sum(r["status"] == "both" for r in rs), python_only=sum(r["status"] == "python" for r in rs),
                julia_only=sum(r["status"] == "julia" for r in rs), r_only=sum(r["status"] == "ronly" for r in rs),
                in_python=sum(r["in_python"] for r in rs), in_julia=sum(r["in_julia"] for r in rs))
summary = dict(r_version=r_version, r_exports_total=len(r_exports), r_s3_method_names=len(r_methods),
               functions=counts([r for r in rows if r["kind"] == "function"]),
               generics=counts([r for r in rows if r["kind"] == "generic"]),
               all=counts(rows), uncategorised=uncat,
               python_all_size=len(py_all), julia_exports_size=len(jl_exports),
               python_names_not_in_r=sorted(n for n in py_all if n not in {norm(x) for x in funcs + generics} and n[0].islower())[:400],
               julia_names_not_in_r=sorted(n for n in jl_exports if n not in {norm(x) for x in funcs + generics} and n[0].islower())[:400])
json.dump(dict(summary=summary, rows=rows), open(f"{HERE}/api-inventory.json", "w"), indent=1)
print(json.dumps({k: v for k, v in summary.items() if not k.endswith("not_in_r")}, indent=1))
