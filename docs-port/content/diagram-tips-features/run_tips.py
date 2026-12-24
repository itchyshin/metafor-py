#!/usr/bin/env python3
"""Generates tips.R, tips.py, tips.jl from tips_spec.py (the snippets are the same text shown on the pages), runs them and writes tips-results.json."""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
WORK = os.path.expanduser(os.environ.get("METAFOR_WORK", "~/metafor-work"))   # folder that holds the sibling checkouts and the R library
from tips_spec import TIPS, shown
W = WORK
def emit_py():
    s = ['# Generated from tips_spec.py. Runs every Python tip snippet and prints one result line per tip.', 'import math, traceback, warnings', 'warnings.simplefilter("ignore")', 'import metafor', 'print("@@ version python metafor", getattr(metafor, "__version__", "dev"))']
    for t in TIPS:
        s.append(f'\n# ---- {t["id"]}\nCODE = {shown(t["py"], "py")!r}\nns = {{}}\ntry:\n    exec(CODE, ns)\n    print("@@", {t["id"]!r}, *["%.10g" % float(v) for v in ns["out"]])\nexcept Exception as e:\n    print("@@", {t["id"]!r}, "ERROR", type(e).__name__, str(e).replace("\\n", " ")[:300])')
    open(f"{HERE}/tips.py", "w").write("\n".join(s) + "\n")
def emit_r():
    s = [f'# Generated from tips_spec.py. Uses the private R library; prints one result line per tip.', f'.libPaths(c("{W}/Rlib-5.3-4", .libPaths()))', 'suppressMessages(library(metafor))', 'cat("@@ version R metafor", as.character(packageVersion("metafor")), "\\n")']
    for t in TIPS:
        code = shown(t["r"], "r").replace("\\", "\\\\").replace('"', '\\"')
        s.append(f'\n# ---- {t["id"]}\nr <- tryCatch({{ e <- new.env(); out <- suppressWarnings(suppressMessages(eval(parse(text="{code}"), e))); paste(sprintf("%.10g", as.numeric(out)), collapse=" ") }}, error=function(err) paste("ERROR", conditionMessage(err)))\ncat("@@", "{t["id"]}", r, "\\n")')
    open(f"{HERE}/tips.R", "w").write("\n".join(s) + "\n")
def emit_jl():
    s = ['# Generated from tips_spec.py. Prints one result line per tip.', 'using Metafor, Printf, Logging', 'println("@@ version julia Metafor ", pkgversion(Metafor))']
    for t in TIPS:
        code = shown(t["jl"], "jl")
        s.append(f'\n# ---- {t["id"]}\nlet\n  code = raw"""{code}"""\n  try\n    m = Module()\n    with_logger(NullLogger()) do\n      Core.eval(m, :(using Metafor)); include_string(m, code)\n    end\n    println("@@ {t["id"]} ", join([@sprintf("%.10g", v) for v in m.out], " "))\n  catch err\n    println("@@ {t["id"]} ERROR ", first(replace(sprint(showerror, err), "\\n" => " "), 300))\n  end\nend')
    open(f"{HERE}/tips.jl", "w").write("\n".join(s) + "\n")
emit_py(); emit_r(); emit_jl()
import tempfile; TMP = tempfile.mkdtemp()
env = dict(os.environ, OPENBLAS_NUM_THREADS="1", JULIA_NUM_THREADS="2", MPLBACKEND="Agg", PYTHONPATH=f"{W}/metafor-py-m2/src")
cmds = {"r": ["Rscript", f"{HERE}/tips.R"], "python": [os.path.expanduser(os.environ.get("METAFOR_PY", "~/miniconda3/bin/python3")), f"{HERE}/tips.py"], "julia": ["julia", f"--project={W}/Metafor.jl-m2", f"{HERE}/tips.jl"]}
only = sys.argv[1:] or list(cmds)
res = json.load(open(f"{HERE}/tips-results.json")) if os.path.exists(f"{HERE}/tips-results.json") else {"tips": {}, "versions": {}}
for lang in only:
    p = subprocess.run(cmds[lang], capture_output=True, text=True, env=env, cwd=TMP)
    for l in p.stdout.splitlines():
        if not l.startswith("@@ "): continue
        parts = l[3:].split()
        if parts[0] == "version": res["versions"][lang] = " ".join(parts[1:]); continue
        tid, rest = parts[0], parts[1:]
        d = res["tips"].setdefault(tid, {})
        d[lang] = {"error": " ".join(rest[1:])} if rest and rest[0] == "ERROR" else [float(x) for x in rest]
    if p.returncode: print(lang, "exit", p.returncode, p.stderr[-500:])
res["versions"] = {"r": "R metafor 5.3-4", "python": "Python metafor", "julia": "Julia Metafor"}   # display names, no dev version strings
json.dump(res, open(f"{HERE}/tips-results.json", "w"), indent=1)
for tid, d in res["tips"].items(): print(tid, {k: (v if isinstance(v, dict) else [round(x, 4) for x in v]) for k, v in d.items()})
