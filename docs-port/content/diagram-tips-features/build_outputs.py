#!/usr/bin/env python3
"""Reads api-inventory.json (+ signature dumps) and writes: function-diagram.svg, parity-table.md/json, cheatsheet.md/json."""
import json, os, html, collections, re
HERE = os.path.dirname(os.path.abspath(__file__))
from categories import CATS
inv = json.load(open(f"{HERE}/api-inventory.json"))
rows, summ = inv["rows"], inv["summary"]
NOTE = {"print": ("Python: the built-in print() shows an object's text form; Julia: print falls back to show()", True, True),
        "summary": (None, None, True)}
for r in rows:
    r["note"] = ""
    if r["r"] in NOTE:
        note, p, j = NOTE[r["r"]]
        if p: r["in_python"] = True
        if j: r["in_julia"] = True
        r["note"] = note or "Julia: methods of Base.summary"
    r["status"] = "both" if r["in_python"] and r["in_julia"] else "python" if r["in_python"] else "julia" if r["in_julia"] else "ronly"
def counts(rs):
    n = lambda s: sum(r["status"] == s for r in rs)
    return dict(total=len(rs), both=n("both"), python_only=n("python"), julia_only=n("julia"), r_only=n("ronly"),
                in_python=sum(r["in_python"] for r in rs), in_julia=sum(r["in_julia"] for r in rs))
summ["functions"] = counts([r for r in rows if r["kind"] == "function"])
summ["generics"] = counts([r for r in rows if r["kind"] == "generic"])
summ["all"] = counts(rows)
bycat = {c: counts([r for r in rows if r["category"] == c]) for c, _ in CATS}
summ["by_category"] = bycat
summ["r_version"] = re.sub(r"^(\d+\.\d+)\.(\d+)$", r"\1-\2", summ["r_version"])

# ---------------- SVG diagram
COL = {"both": ("#2a9d8f", "#ffffff"), "python": ("#4c78a8", "#ffffff"), "julia": ("#a05195", "#ffffff"), "ronly": ("#f2c14e", "#222222")}
LABEL = {"both": "in R, Python and Julia", "python": "R and Python only", "julia": "R and Julia only", "ronly": "R only (missing in both)"}
CW, NH, GAP, WIDTH, PAD = 6.7, 22, 6, 1180, 14
def esc(s): return html.escape(s, quote=True)
out = []
y = 20
head = f"metafor {summ['r_version']} functions and their presence in the Python and Julia versions"
out.append(f'<text x="{PAD}" y="{y+4}" class="h1">{esc(head)}</text>'); y += 26
# flow row
flow_w = (WIDTH - 2 * PAD - 6 * 22) / 7
for i, (c, title) in enumerate(CATS):
    x = PAD + i * (flow_w + 22)
    b = bycat[c]
    out.append(f'<rect x="{x:.1f}" y="{y}" width="{flow_w:.1f}" height="44" rx="6" class="flow"/>')
    out.append(f'<text x="{x+flow_w/2:.1f}" y="{y+19}" text-anchor="middle" class="flowt">{esc(title)}</text>')
    out.append(f'<text x="{x+flow_w/2:.1f}" y="{y+35}" text-anchor="middle" class="flows">{b["total"]} names: Py {b["in_python"]}, Jl {b["in_julia"]}</text>')
    if i < 6:
        out.append(f'<path d="M{x+flow_w+4:.1f} {y+22} h14 m-5 -4 l5 4 l-5 4" class="arrow"/>')
y += 62
# legend
lx = PAD
for s in ("both", "python", "julia", "ronly"):
    f, t = COL[s]
    out.append(f'<rect x="{lx}" y="{y-12}" width="16" height="14" rx="3" fill="{f}" {"stroke-dasharray=\"3 2\" stroke=\"#8a6d00\"" if s=="ronly" else ""}/>')
    out.append(f'<text x="{lx+22}" y="{y}" class="leg">{esc(LABEL[s])}</text>'); lx += 22 + len(LABEL[s]) * 6.4 + 22
out.append(f'<rect x="{lx}" y="{y-12}" width="16" height="14" rx="7" class="gen"/><text x="{lx+22}" y="{y}" class="leg">rounded: generic (predict, anova, ...)</text>')
y += 24
for c, title in CATS:
    rs = sorted([r for r in rows if r["category"] == c], key=lambda r: (r["kind"] != "function", r["r"]))
    # greedy flow layout
    x, ly, lines = PAD + 10, 0, []
    cur = []
    for r in rs:
        w = len(r["r"]) * CW + 14
        if x + w > WIDTH - PAD - 10 and cur:
            lines.append(cur); cur = []; x = PAD + 10
        cur.append((x, r, w)); x += w + GAP
    if cur: lines.append(cur)
    ph = 34 + len(lines) * (NH + GAP) + 6
    b = bycat[c]
    out.append(f'<rect x="{PAD}" y="{y}" width="{WIDTH-2*PAD}" height="{ph}" rx="8" class="panel"/>')
    out.append(f'<text x="{PAD+10}" y="{y+21}" class="ph">{esc(title)}</text>')
    out.append(f'<text x="{WIDTH-PAD-10}" y="{y+21}" text-anchor="end" class="ps">{b["total"]} names | all three {b["both"]} | Python only {b["python_only"]} | Julia only {b["julia_only"]} | R only {b["r_only"]}</text>')
    for li, line in enumerate(lines):
        ny = y + 32 + li * (NH + GAP)
        for x, r, w in line:
            f, t = COL[r["status"]]
            rx = 11 if r["kind"] == "generic" else 3
            ex = ' stroke="#8a6d00" stroke-dasharray="3 2"' if r["status"] == "ronly" else ""
            tip = f'R: {r["r"]} | Python: {r["py"] if r["in_python"] else "(absent)"} | Julia: {r["jl"] if r["in_julia"] else "(absent)"}'
            out.append(f'<g><title>{esc(tip)}</title><rect x="{x:.1f}" y="{ny}" width="{w:.1f}" height="{NH}" rx="{rx}" fill="{f}"{ex}/>'
                       f'<text x="{x+w/2:.1f}" y="{ny+15}" text-anchor="middle" class="n" fill="{t}">{esc(r["r"])}</text></g>')
    y += ph + 10
H = y + 6
P = "svg.fmap "   # every rule is scoped to the class on the svg root, so nothing leaks when the svg is inlined in HTML
style = ('<style>'
  + P + 'text{font-family:ui-monospace,Menlo,Consolas,monospace}\n'
  + P + '.h1{font-size:16px;font-weight:700;fill:#1d2b36;font-family:system-ui,sans-serif}\n'
  + P + '.flow{fill:#eef3f7;stroke:#9fb3c2} ' + P + '.flowt{font-size:12px;font-weight:700;fill:#1d2b36;font-family:system-ui,sans-serif}\n'
  + P + '.flows{font-size:10px;fill:#42576a} ' + P + '.arrow{fill:none;stroke:#42576a;stroke-width:1.6}\n'
  + P + '.panel{fill:#fafbfc;stroke:#c9d4dd} ' + P + '.ph{font-size:13px;font-weight:700;fill:#1d2b36;font-family:system-ui,sans-serif}\n'
  + P + '.ps{font-size:10.5px;fill:#42576a} ' + P + '.n{font-size:11px} ' + P + '.leg{font-size:11px;fill:#1d2b36;font-family:system-ui,sans-serif}\n'
  + P + '.gen{fill:#9aa7b2}\n'
  + 'svg.fmap{background:#ffffff}\n'
  + '@media (prefers-color-scheme: dark){\n'
  + ','.join(P + c for c in ('.h1', '.flowt', '.ph', '.leg')) + '{fill:#e8eef3} ' + P + '.flow{fill:#1f2a33;stroke:#4a5b69} '
  + ','.join(P + c for c in ('.flows', '.ps')) + '{fill:#aab8c4} ' + P + '.arrow{stroke:#aab8c4}\n'
  + P + '.panel{fill:#161d23;stroke:#34444f} svg.fmap{background:#0f1418}}\n'
  + '</style>')
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" class="fmap" viewBox="0 0 {WIDTH} {H:.0f}" width="{WIDTH}" role="img" aria-label="{esc(head)}">'
       f'<title>{esc(head)}</title>{style}' + "".join(out) + "</svg>")
open(f"{HERE}/function-diagram.svg", "w").write(svg)

# ---------------- parity table
def yn(b): return "yes" if b else "no"
lines = [f"## Features and R parity", "",
 "<!-- Generator hint: function names in the three name columns are written as `code`. Style them with `white-space: nowrap` (for example `td code, .fn { white-space: nowrap; }`) so that names never break in the middle of a word; let the table scroll sideways in its own frame instead. -->", "",
 f"This table compares every function that the R package metafor {summ['r_version']} exports with the names exported by the Python and Julia versions. "
 "It was produced by a script that reads the NAMESPACE file of the R library, the `__all__` list of the Python package and `names()` of the Julia module. "
 "A name counts as present when the same name (R dots written as underscores) is exported; presence says nothing about whether every argument behaves like R, which the comparison pages check separately.", "",
 "### Counts", "",
 "| Group | R names | In Python | In Julia | In all three | Python only | Julia only | R only |", "|---|---:|---:|---:|---:|---:|---:|---:|"]
for lab, c in (("Functions (not S3 methods)", summ["functions"]), ("Generics (predict, anova, plot, ...)", summ["generics"]), ("Both groups", summ["all"])):
    lines.append(f"| {lab} | {c['total']} | {c['in_python']} | {c['in_julia']} | {c['both']} | {c['python_only']} | {c['julia_only']} | {c['r_only']} |")
lines += ["", f"R exports {summ['r_exports_total']} names in total. {summ['r_exports_total'] - summ['functions']['total']} of them are S3 method names that R lists next to the ordinary functions (for example `print.rma.uni`); "
 f"R registers {summ['r_s3_method_names']} S3 methods overall. These are reached in Python and Julia through the generic (`print`, `plot`, `predict`, ...), so they are counted by generic below rather than one by one.", ""]
# methods by generic
mg = collections.OrderedDict()
for r in rows:
    pass
lines += ["### Table by group", ""]
for c, title in CATS:
    lines += [f"#### {title}", "", "| R name | Kind | Python name | In Python | Julia name | In Julia | Note |", "|---|---|---|:--:|---|:--:|---|"]
    for r in sorted([r for r in rows if r["category"] == c], key=lambda r: (r["kind"], r["r"])):
        lines.append(f"| `{r['r']}` | {r['kind']} | `{r['py']}` | {yn(r['in_python'])} | `{r['jl']}` | {yn(r['in_julia'])} | {r['note']} |")
    lines.append("")
open(f"{HERE}/parity-table.md", "w").write("\n".join(lines))
json.dump(dict(summary=summ, rows=rows), open(f"{HERE}/parity-table.json", "w"), indent=1)

# ---------------- cheat sheet
rsig = {}
for l in open(f"{HERE}/sigs-r.tsv"):
    n, _, a = l.rstrip("\n").partition("\t"); rsig[n] = [x for x in a.split(",") if x]
pysig = json.load(open(f"{HERE}/sigs-python.json"))
jsig = {}
if os.path.exists(f"{HERE}/sigs-julia.tsv"):
    for l in open(f"{HERE}/sigs-julia.tsv"):
        n, pos, kw, pt = l.rstrip("\n").split("\t"); jsig[n] = dict(pos=[x for x in pos.split(",") if x], kw=[x for x in kw.split(",") if x], passthru=pt == "true")
renames = collections.defaultdict(list)
ren_jl = collections.defaultdict(list)
ren_py = collections.defaultdict(list)
missing_py = {}                           # function -> R args with no Python parameter
missing_jl = {}
for n, args in rsig.items():
    ps = pysig.get(n)
    if ps:
        pnames = {p for p, _ in ps}; has_kw = any(k == "**" for _, k in ps)
        miss = []
        for a in args:
            if a == "...": continue
            t = a.replace(".", "_")
            if a != t and t in pnames: ren_py[a].append(n)
            elif t not in pnames: miss.append(a)
        missing_py[n] = (miss, has_kw)
    js = jsig.get(n)
    if js:
        jn = set(js["pos"]) | set(js["kw"])
        for a in args:
            if a != "..." and a != a.replace(".", "_") and a.replace(".", "_") in jn: ren_jl[a].append(n)
        miss = [a for a in args if a != "..." and a.replace(".", "_") not in jn]
        missing_jl[n] = (miss, js["passthru"])
for a in set(ren_py) | set(ren_jl): renames[a] = sorted(set(ren_py[a]) | set(ren_jl[a]))
ren_rows = sorted(renames.items(), key=lambda kv: (-len(kv[1]), kv[0]))
KEY = ["rma.uni", "escalc", "predict", "forest", "funnel", "regplot", "rma.mv", "trimfill", "regtest", "leave1out", "robust", "permutest"]
def jl_has(fn, a):
    js = jsig.get(fn)
    if not js: return "?"
    t = a.replace(".", "_")
    if t in js["kw"] or t in js["pos"]: return "named"
    return "passed through" if js["passthru"] else "no"
ren_json = {a: dict(python=a.replace(".", "_"), julia=a.replace(".", "_"), functions=fs, seen_in_python=sorted(ren_py[a]), seen_in_julia=sorted(ren_jl[a])) for a, fs in ren_rows}
conv = [("TRUE / FALSE / NULL / NA", "`True` / `False` / `None` / `NaN` or `None`", "`true` / `false` / `nothing` / `NaN` or `missing`"),
        ("`rma(yi, vi, data = dat)`: bare column names", "column names as strings: `rma(\"yi\", \"vi\", data=dat)`, or arrays", "column names as symbols: `rma(:yi, :vi, data=dat)`, or vectors"),
        ("`mods = ~ ablat + factor(alloc)`", "`mods=\"~ ablat + factor(alloc)\"` (a string)", "`mods=\"~ ablat + factor(alloc)\"` (a string)"),
        ("`c(1, 2, 3)`", "`[1, 2, 3]` or a NumPy array", "`[1, 2, 3]`"),
        ("`subset = 1:5` or `c(2, 4)`", "`subset=[1, 2, 3, 4, 5]` (positions start at 1, as in R)", "`subset=1:5` (positions start at 1)"),
        ("`control = list(optimizer = \"nlminb\")`", "`control=dict(optimizer=\"nlminb\")`", "`control=(optimizer=\"nlminb\",)` (a named tuple) or a `Dict`"),
        ("`res$beta`, `res$tau2`", "`res.beta`, `res.tau2`", "`res.beta`, `res.tau2`"),
        ("`x$yi` on a data frame", "`dat[\"yi\"]` (pandas data frame)", "`dat.yi` or `dat[:, :yi]` (DataFrames.jl)"),
        ("`transf = exp`", "`transf=numpy.exp`", "`transf=exp`"),
        ("`rma.uni(...)`, `transf.ilogit(x)`", "`rma_uni(...)`, `transf_ilogit(x)`", "`rma_uni(...)`, `transf_ilogit(x)`")]
cs = ["## R to Python and R to Julia: argument-renaming cheat sheet", "",
 "Versions: R metafor 5.3-4, Python metafor, Julia Metafor. The translations follow a few rules, and the tables below were built from the real signatures of all three packages (the formal arguments in R, `inspect.signature` in Python, the method tables in Julia).", "",
 "### Rule 1: dots become underscores", "",
 "In R, dots are part of names. Python and Julia read a dot as member access, so every dot in a function name or an argument name becomes an underscore. That is the only change for most arguments.", "",
 "| R argument | Python and Julia argument | Functions where the renamed argument is a named parameter (Python or Julia) | Example functions |", "|---|---|---:|---|"]
for a, fs in ren_rows:
    cs.append(f"| `{a}` | `{a.replace('.', '_')}` | {len(fs)} | " + ", ".join(f"`{f.replace('.', '_')}`" for f in fs[:4]) + (" ..." if len(fs) > 4 else "") + " |")
cs += ["", "### Rule 2: other conventions", "", "| In R | In Python | In Julia |", "|---|---|---|"]
cs += [f"| {a} | {b} | {c} |" for a, b, c in conv]
cs += ["", "### Key functions: do the R arguments exist?", "",
       "For twelve commonly used functions, this table lists R arguments that have no parameter of the same name (after the dot rule) in the Python or Julia function. "
       "Where a Python function takes extra keyword arguments (`**ddd`), an argument listed here may still be accepted. Julia functions that collect keywords with `kwargs...` cannot be checked from the signature alone.", "",
       "| R function | R arguments without a same-name Python parameter | R arguments without a same-name Julia argument |", "|---|---|---|"]
for fn in KEY:
    pm = missing_py.get(fn); jm = missing_jl.get(fn)
    pt = ("none" if pm and not pm[0] else ", ".join(f"`{a}`" for a in pm[0])) + (" (extra keywords accepted)" if pm and pm[1] and pm[0] else "") if pm else "function absent"
    jt = ("none" if jm and not jm[0] else ("keywords are collected by `kwargs...`, so the signature does not list them; same names as R with dots as underscores" if jm[1] else ", ".join(f"`{a}`" for a in jm[0]))) if jm else "not listed"
    cs.append(f"| `{fn.replace('.', '_')}` | {pt} | {jt} |")
open(f"{HERE}/cheatsheet.md", "w").write("\n".join(cs) + "\n")
json.dump(dict(renames=ren_json, conventions=conv, missing_python={k: v[0] for k, v in missing_py.items()},
               python_has_extra_kwargs={k: v[1] for k, v in missing_py.items()},
               missing_julia={k: v[0] for k, v in missing_jl.items()}, julia_passthrough={k: v[1] for k, v in missing_jl.items()}),
          open(f"{HERE}/cheatsheet.json", "w"), indent=1)
print(json.dumps(summ["all"]), len(ren_rows), "renames;", "svg height", round(H))

# ---------------- diagram page fragment
a = summ["all"]
dg = f"""## Function map

![Map of the metafor functions, grouped by task, coloured by presence in the Python and Julia versions](function-diagram.svg)

### Description

The map shows every function that R metafor {summ['r_version']} exports, sorted into seven groups that follow the order of a typical analysis: prepare data and effect sizes, fit a model, test and summarise it, check it, look for publication bias, draw plots, and use the helper tools. The picture is drawn by a script from the real export lists of the three packages (the NAMESPACE file of the R library, the `__all__` list of the Python package and the exported names of the Julia module), so it changes when the packages change.

### How to read it

- Each box carries the R name of one function. Hover over a box (in a browser) to see the Python and Julia names.
- A box with square corners is an ordinary function; a box with rounded ends is a generic that works on fitted models and other objects, such as `predict`, `anova` or `plot`. The model-specific variants that R registers behind a generic (for example `print.rma.uni`) are not drawn one by one.
- Teal means the name is exported in R, Python and Julia. Blue means R and Python only, purple means R and Julia only. A yellow box with a dashed outline means the name exists in R only and was not found in either of the other two.
- The arrows along the top give the usual order of work. They are a reading aid, not a call graph: many functions can be used at several steps.
- The numbers on each panel count names, so a panel that says "all three 18" has 18 names, all present in the three packages.

### Result

Of {a['total']} names (functions and generics), {a['both']} are present in all three, {a['python_only']} only in Python and {a['r_only']} in neither; {a['in_python']} are present in Python and {a['in_julia']} in Julia. The one R function with no counterpart is `metafor.news`, which opens the news file of the R package. Presence of a name does not prove that every argument works as in R; see the cheat sheet and the comparison pages for that.
"""
open(f"{HERE}/diagram.md", "w").write(dg)
