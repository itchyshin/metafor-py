#!/usr/bin/env python3
"""Build the shared mapping files used by BOTH documentation sites (identical copy in both worktrees).

Inputs (read only):
  PINNED   the extracted source tarball of R metafor commit 0031b3ea9d76a38fde69961af957a3fe16f40c1a (version 5.3-4):
           _pkgdown.yml and man/*.Rd
  CONTRACT planning/m2/api-contract.csv (R name, Rd page, Python name, Julia name per row)
  exports  the Python __all__ (imported) and the Julia export list (shared/exports-jl.txt, written by the Julia build)
Outputs (in this directory):
  pkgdown-0031b3e.json   sections (title, desc, topics) and the Rd file -> section map, resolved through \\alias{} in man/*.Rd
  name-map.json          for every exported name of either port: R names, Rd topic, pkgdown section, R class
  exports-py.txt         snapshot of the Python export list
Run:  PYTHONPATH=src <venv python> docs-port/shared/build_shared.py
"""
import csv, glob, hashlib, json, os, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WT = HERE.parent.parent
sys.path.insert(0, str(WT / "src"))
PINNED = Path(os.environ.get("METAFOR_PINNED",
    str(Path(os.environ.get("METAFOR_WORK", "~/metafor-work")).expanduser() / "pinned-metafor-0031b3e" / "metafor-0031b3ea9d76a38fde69961af957a3fe16f40c1a")))
CONTRACT = Path(os.environ.get("METAFOR_PLAN", "~/Dropbox/Github Local/metafor-py/planning")).expanduser() / "m2" / "api-contract.csv"

# ---- 1. pkgdown sections from the pinned _pkgdown.yml -------------------------------------------------------
yml = (PINNED / "_pkgdown.yml").read_text(encoding="utf-8").splitlines()
secs, cur, inref, indesc = [], None, False, False
for ln in yml:
    if ln.startswith("reference:"):
        inref = True
        continue
    if not inref or ln.strip().startswith("#"):
        continue
    m = re.match(r'\s*- title: "(.*)"', ln)
    if m:
        cur = {"title": m.group(1), "desc": "", "topics": []}
        secs.append(cur); indesc = False
        continue
    if cur is None:
        continue
    if re.match(r"\s+desc: >", ln):
        indesc = True
        continue
    if re.match(r"\s+contents:", ln):
        indesc = False
        continue
    if indesc and ln.strip():
        cur["desc"] = (cur["desc"] + " " + ln.strip()).strip()
        continue
    m = re.match(r"\s+- ([\w.\-]+)\s*$", ln)
    if m:
        cur["topics"].append(m.group(1))
alias = {}
for f in glob.glob(str(PINNED / "man" / "*.Rd")):
    rd = os.path.basename(f)[:-3]
    t = open(f, encoding="utf-8", errors="replace").read()
    for a in re.findall(r"\\alias\{([^}]*)\}", t):
        alias.setdefault(a, set()).add(rd)
    alias.setdefault(rd, set()).add(rd)
rd2sec = {}
for s in secs:
    for tp in s["topics"]:
        rds = alias.get(tp)
        if not rds:
            raise SystemExit(f"pkgdown topic {tp!r} matches no Rd alias")
        for rd in sorted(rds):
            rd2sec.setdefault(rd, [])
            if s["title"] not in rd2sec[rd]:
                rd2sec[rd].append(s["title"])
desc = (PINNED / "DESCRIPTION").read_text(encoding="utf-8")
ver = re.search(r"^Version:\s*(\S+)", desc, re.M).group(1)
pk = {"source": "R metafor commit 0031b3ea9d76a38fde69961af957a3fe16f40c1a (directory name of the extracted source archive); DESCRIPTION Version " + ver,
      "yml_sha256": hashlib.sha256((PINNED / "_pkgdown.yml").read_bytes()).hexdigest(),
      "n_rd_files": len(glob.glob(str(PINNED / "man" / "*.Rd"))),
      "note": "Rd files with several sections (hettest: Inference Methods and Print Methods) take the first.",
      "sections": secs, "rd_first_section": {rd: v[0] for rd, v in sorted(rd2sec.items())}, "rd_all_sections": rd2sec}
(HERE / "pkgdown-0031b3e.json").write_text(json.dumps(pk, indent=1), encoding="utf-8")

# ---- 2. names ---------------------------------------------------------------------------------------------------
import metafor as mp
PY = list(mp.__all__)
(HERE / "exports-py.txt").write_text("\n".join(PY) + "\n")
JL = [l.split("\t")[0].strip() for l in (HERE / "exports-jl.txt").read_text().splitlines() if l.strip()]

rows = list(csv.DictReader(open(CONTRACT, encoding="utf-8")))
def table(col):
    by = {}
    for r in rows:
        m = re.match(r"^([A-Za-z_][A-Za-z0-9_!]*)", r[col]) if col == "julia" else None
        if col == "python":
            py = r["python"]; nm = py.split(".")[-1] if "." in py else py
            m = re.match(r"[A-Za-z_][A-Za-z0-9_]*", nm)
        if not m:
            continue
        key = m.group(1) if col == "julia" else m.group(0)
        by.setdefault(key, []).append((r["r_name"], r["rd_page"].replace(".Rd", "")))
    return by
BY_JL, BY_PY = table("julia"), table("python")

# Extra mappings for exports the contract lists only under a method signature. The first block is the Julia builder's
# own MANUAL table, moved here unchanged; the second block is added for Python-only names.
MANUAL = {
    "print_escalc": [("print.escalc", "print.escalc")], "rsubset": [("[.escalc", "methods.escalc")],
    "plot_cumul": [("plot.cumul.rma", "plot.cumul.rma")], "plot_gosh": [("plot.gosh.rma", "plot.gosh.rma")],
    "plot_infl": [("plot.infl.rma.uni", "plot.infl.rma.uni")], "plot_profile": [("plot.profile.rma", "profile.rma")],
    "plot_rma": [("plot.rma", "plot.rma")], "addpoly_default": [("addpoly.default", "addpoly.default")],
    "addpoly_rma": [("addpoly.rma", "addpoly.rma")], "addpoly_predict": [("addpoly.predict.rma", "addpoly.predict.rma")],
    "profile_rma_uni": [("profile.rma.uni", "profile.rma")], "profile_rma_mv": [("profile.rma.mv", "profile.rma")],
    "profile_rma_ls": [("profile.rma.ls", "profile.rma")], "profile_selmodel": [("profile.rma.uni.selmodel", "profile.rma")],
    "permutest_ls": [("permutest.rma.ls", "permutest")],
    "matreg_coef": [("coef.matreg", "methods.matreg")], "matreg_vcov": [("vcov.matreg", "methods.matreg")],
    "matreg_sigma": [("sigma.matreg", "methods.matreg")], "matreg_AIC": [("AIC.matreg", "methods.matreg")],
    "matreg_BIC": [("BIC.matreg", "methods.matreg")], "print_rma_glmm": [("print.rma.glmm", "print.rma")],
    "reset_mfopt": [("mfopt", "mfopt")], "set_mfopt_raw": [("mfopt", "mfopt")], "emmprep_args": [("emmprep", "emmprep")],
    # Python-only additions
    "getitem_escalc": [("[.escalc", "methods.escalc")], "dollar_assign_escalc": [("$<-.escalc", "methods.escalc")],
    "cbind_escalc": [("cbind.escalc", "methods.escalc")], "rbind_escalc": [("rbind.escalc", "methods.escalc")],
    "head_escalc": [("head.escalc", "methods.escalc")], "summary_escalc": [("summary.escalc", "print.escalc")],
    "aggregate_escalc": [("aggregate.escalc", "aggregate.escalc")], "format_escalc": [("format.escalc", "print.escalc")],
    "profile": [("profile.rma.uni", "profile.rma"), ("profile.rma.mv", "profile.rma")],
    "summary_rma": [("summary.rma", "print.rma")],      # exported 13 December 2026 (commit 4ee23ce5); the contract lists summary.rma only as the method Rma.summary
}
# R class behind an exported type (stated only where the port's own type docs or export lists say so)
TYPE_R = {"Escalc": "escalc", "Rma": "rma", "RmaUni": "rma.uni", "RmaLs": "rma.ls", "RmaMh": "rma.mh", "RmaPeto": "rma.peto",
          "RmaMv": "rma.mv", "RmaGlmm": "rma.glmm", "RmaUniSelmodel": "rma.uni.selmodel", "PermutestRmaUni": "permutest.rma.uni",
          "Matreg": "matreg", "SummaryRma": "summary.rma", "SummaryGlmm": "summary.rma (glmm)", "ListRma": "list.rma",
          "RmaList": "list.rma", "PredictRma": "predict.rma", "Confint": "confint.rma", "AnovaWald": "anova.rma", "AnovaLRT": "anova.rma"}

OVERRIDE = {"profile"}   # contract rows for these names are ambiguous (Class.method); MANUAL is used alone

def refs_for(name, by):
    refs = [] if name in OVERRIDE else list(by.get(name, []))
    for r, rd in MANUAL.get(name, []):
        if not any(x[0] == r for x in refs):
            refs.append((r, rd))
    return refs

def primary(name, refs):
    if not refs:
        return None
    for r in refs:
        if r[0].replace(".", "_") == name:
            return r
    cnt = {}
    for _, rd in refs:
        cnt[rd] = cnt.get(rd, 0) + 1
    best = max(cnt.values())
    for r in refs:
        if cnt[r[1]] == best:
            return r

FINAL = "types and helpers"
out, disagree = {}, []
for n in sorted(set(PY) | set(JL), key=str.lower):
    rj, rp = refs_for(n, BY_JL), refs_for(n, BY_PY)
    refs = rj if n in JL and rj else (rp if rp else rj)
    # for a name that exists in both ports the Julia-column result is used, so the two sites cannot disagree
    if n in JL and n in PY and rj and rp:
        pj, pp = primary(n, rj), primary(n, rp)
        if pj[1] != pp[1] or pj[0] != pp[0]:
            disagree.append((n, pj, pp))
    p = primary(n, refs)
    sec = rd = None
    if p is not None:
        rd = p[1]
        sec = rd2sec_first = pk["rd_first_section"].get(rd)
        if sec is None:
            raise SystemExit(f"Rd page {rd!r} (export {n}) is not in any pkgdown section")
    rn = []
    for r, _ in refs:
        if r not in rn:
            rn.append(r)
    out[n] = {"r_names": rn, "primary_r": p[0] if p else None, "rd": rd, "section": sec, "r_class": TYPE_R.get(n),
              "in_py": n in PY, "in_jl": n in JL}
# The Julia build extends the same map for its own exports: re-read the file right before writing and MERGE (never overwrite).
# Names this run did not compute are kept as they are; for a name both have, this run's mapping is used but an in_jl / in_py
# flag that the file already sets is kept (the other build may know an export that this run's export list does not have yet).
_prev = {}
if (HERE / "name-map.json").exists():
    _prev = json.loads((HERE / "name-map.json").read_text(encoding="utf-8")).get("names", {})
merged = dict(_prev)
for n, v in out.items():
    old = _prev.get(n, {})
    v = dict(v)
    v["in_jl"] = bool(v["in_jl"] or old.get("in_jl"))
    v["in_py"] = bool(v["in_py"] or old.get("in_py"))
    if not v["r_names"] and old.get("r_names"):          # keep a mapping the other build already found
        v.update({k: old[k] for k in ("r_names", "primary_r", "rd", "section", "r_class") if k in old})
    merged[n] = v
kept = sorted(set(_prev) - set(out))
merged = {n: merged[n] for n in sorted(merged, key=str.lower)}
json.dump({"pkgdown": "pkgdown-0031b3e.json", "final_section_pattern": "<Language>-side " + FINAL, "names": merged},
          open(HERE / "name-map.json", "w"), indent=1)
print("merged with the existing map: kept", len(kept), "names this run did not compute")
print("sections", len(secs), "| names", len(out), "| py", len(PY), "| jl", len(JL), "| both", len(set(PY) & set(JL)))
print("no R counterpart (final section):", sum(1 for v in out.values() if v["section"] is None))
print("shared names where Python-column and Julia-column primary R name or Rd differ:", disagree)
