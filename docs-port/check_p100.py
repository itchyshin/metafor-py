# check_p100.py (py-merge-p100-20dec, 20 December 2026): the checks of the p100 wiring.  Executed by check.py in its own namespace, after check_e2b.py (claim_problems, ROOT, stem, gen, _hl, _re, _html, Path
# are check.py's; _e2_diff_ok is check.py's; _mac_headline_ok comes from check.py).  Every block pins its files by SHA-256 (a missing or edited file is a claim problem, never a traceback), recomputes what the
# page must say from the evidence files, and runs negative controls.
import copy as _copyP
import csv as _csvP
import json as _jsonP
import p100int as _pi
import p100wire as _pw
import fresh_records as _FRP

_P_DIR = gen.HERE
_P_PINS_FILE = _P_DIR / "p100_pins_20dec.json"
_P_MERGE = _P_DIR / "records" / "setaside-evidence-p100" / "merge"
_P_UP = ("addpoly", "permutest", "predict", "profile", "rma", "rma_glmm", "rma_uni", "robust", "summary", "vcov")      # the names that became Measured in this merge (checked against the labels below)


def _p_page(n):
    return (ROOT / "reference" / f"{stem[n]}.html").read_text(encoding="utf-8")


def _p_pin_problems(root, pins):
    ps = []
    for rel, sha in pins.items():
        fp = root / rel
        if not fp.is_file():
            ps.append(f"{rel} is missing: a pinned file of the p100 wiring (pins of 20 December 2026) must stay on file")
        elif _hl.sha256(fp.read_bytes()).hexdigest() != sha:
            ps.append(f"{rel} is not the pinned file (p100 pins of 20 December 2026; SHA-256 differs): the file must stay on file unedited")
    return ps


try:
    _P_PINS = _jsonP.loads(_P_PINS_FILE.read_text(encoding="utf-8")) if _P_PINS_FILE.exists() else {}
    if not (isinstance(_P_PINS, dict) and all(isinstance(_v, str) for _v in _P_PINS.values())):
        raise ValueError
except (OSError, ValueError):
    claim_problems.append("p100_pins_20dec.json: unreadable")
    _P_PINS = {}
if not _P_PINS:
    claim_problems.append("p100_pins_20dec.json: missing or empty: the p100 wiring files, records and evidence are not pinned")
claim_problems += _p_pin_problems(_P_DIR, _P_PINS)
_P_NEED = ("setaside_cmel_p100.json", "setaside_add_p100_r1.json", "setaside_supersede_p100_r1.json", "setaside_supersede_p100.json", "setaside_retired_p100_20dec.json", "p100wire.py", "p100int.py",
           "check_p100.py", "p100_maconly_20dec.json", "p100_notes_20dec.json", "p100_srcdiff_pins_20dec.json")
_P_NEED += tuple(f"records/fresh/record-p100-{_k}.json" for _k in _FRP._R10_LANE)
for _f in _P_NEED:
    if _P_PINS and _f not in _P_PINS:
        claim_problems.append(f"p100_pins_20dec.json does not pin {_f}")
_p_unpinned = sorted(str(_p.relative_to(_P_DIR)) for _d in ("setaside-evidence-p100", "p100") if (_P_DIR / "records" / _d).is_dir()
                     for _p in (_P_DIR / "records" / _d).rglob("*") if _p.is_file() and str(_p.relative_to(_P_DIR)) not in _P_PINS) if _P_PINS else []
for _f in _p_unpinned[:10]:
    claim_problems.append(f"{_f}: a p100 evidence or record file that p100_pins_20dec.json does not pin")
_p_pin_ctl = []
with __import__("tempfile").TemporaryDirectory() as _emptyP:
    _p_pin_ctl.append(("every pinned file missing: one clean problem each", len(_p_pin_problems(Path(_emptyP), _P_PINS)) == len(_P_PINS) > 0))
_p_pin_ctl.append(("a pin with another digest is reported", bool(_p_pin_problems(_P_DIR, {"p100int.py": "0" * 64}))))
if not all(x[1] for x in _p_pin_ctl):
    claim_problems.append(f"negative control (p100 pins): {_p_pin_ctl}")
print(f"p100 pins: {len(_P_PINS)} files (wiring, p100 records, lane records, evidence); not pinned: {len(_p_unpinned)}; controls {sum(x[1] for x in _p_pin_ctl)} of {len(_p_pin_ctl)}")

# ------------------------------------------------------------------------------------------------ source: the merge head against the commits the earlier evidence was measured at
_p_sd = {}
try:
    _p_sd = _jsonP.loads((_P_DIR / "p100_srcdiff_pins_20dec.json").read_text(encoding="utf-8"))
except (OSError, ValueError):
    claim_problems.append("p100_srcdiff_pins_20dec.json: missing or unreadable")
_p_sd_ok = {_b: _e2_diff_ok(_b) for _b in ("d85341f4", "6ca38417", "cb36cd69", "c3c1d959")}
_p_sd_ctl = [("p100 pins of the four bases accepted at the merge head", all(_p_sd_ok.values())),
             ("changed lines differ", not _e2_diff_ok("c3c1d959", _hash="0" * 64)),
             ("the pins of two bases are not the same value", len(set(_p_sd.values())) == len(_p_sd) == 4)]
if not all(x[1] for x in _p_sd_ctl):
    claim_problems.append(f"negative control (p100 source-diff allowance): {_p_sd_ctl}")
print(f"p100 source-diff allowance (pinned changed lines of src and tests since d85341f4, 6ca38417, cb36cd69, c3c1d959): {_p_sd_ok}; controls {sum(x[1] for x in _p_sd_ctl)} of {len(_p_sd_ctl)}")

# the E2b entries were measured at c3c1d959.  check_e2b.py (pinned, unedited) reports any source change since then.  The package values of the three E2b evidence scripts were measured again at the merge
# head (records/setaside-evidence-p100/merge/e2b-remeasure/, run by planning/w5/py-merge-p100-20dec/scripts/e2b_remeasure.sh); when they equal the values on file to the last bit and the changed lines are the
# pinned ones, that report is replaced by this statement.  Otherwise it stays.
_P_E2B_CLAIM = "E2b entries measured at c3c1d959, but src or tests differ at the build commit or in the worktree: rerun the evidence"
_P_E2B_PAIRS = (("records/setaside-evidence-19dec/negexp/negexp-package.tsv", "negexp-package.tsv"), ("records/setaside-evidence-19dec/negexp/negexp-scale-package.tsv", "negexp-scale-package.tsv"),
                ("records/setaside-evidence-19dec/profile-r1/profile-package.tsv", "profile-package.tsv"))


def _p_tsv_values(p):
    return [l_.split("\t") for l_ in p.read_text(encoding="utf-8").split("\n") if l_ and not l_.startswith("#")]


def _p_e2b_same(pairs=_P_E2B_PAIRS, base=_P_MERGE / "e2b-remeasure"):
    try:
        return all(_p_tsv_values(_P_DIR / a) == _p_tsv_values(base / b) for a, b in pairs)
    except OSError:
        return False


_p_e2b_ok = _p_e2b_same() and _p_sd_ok.get("c3c1d959", False)
with __import__("tempfile").TemporaryDirectory() as _tdP:
    _tp = Path(_tdP)
    for _a, _b in _P_E2B_PAIRS:
        (_tp / _b).write_text((_P_MERGE / "e2b-remeasure" / _b).read_text(encoding="utf-8") if (_P_MERGE / "e2b-remeasure" / _b).exists() else "", encoding="utf-8")
    _t0 = (_tp / "negexp-package.tsv").read_text(encoding="utf-8").split("\n")
    if len(_t0) > 3:
        _c = _t0[2].split("\t")
        _c[-1] = repr(float(_c[-1]) * (1 + 1e-15) + 1e-300)
        _t0[2] = "\t".join(_c)
    (_tp / "negexp-package.tsv").write_text("\n".join(_t0), encoding="utf-8")
    _p_e2b_ctl = [("re-measured values equal the values on file", _p_e2b_same()), ("one value changed in the last bit is found", not _p_e2b_same(base=_tp))]
if not all(x[1] for x in _p_e2b_ctl):
    claim_problems.append(f"negative control (E2b values re-measured at the merge head): {_p_e2b_ctl}")
if _p_e2b_ok and _P_E2B_CLAIM in claim_problems:
    claim_problems.remove(_P_E2B_CLAIM)
    print("E2b entries: the source differs from c3c1d959 by the pinned changed lines only, and the package values of the E2b evidence re-measured at the merge head equal the values on file to the last bit")
print(f"E2b values re-measured at the merge head: {'equal' if _p_e2b_same() else 'NOT EQUAL'}; controls {sum(x[1] for x in _p_e2b_ctl)} of {len(_p_e2b_ctl)}")

# ------------------------------------------------------------------------------------------------ claims of the earlier (pinned) check files that this merge answers, each replaced only when recomputed here
# A. merge d: src/metafor/tr_other_rma_mv_extractor_diagnostic_methods.py is the pinned merge-d object (e109bab7) plus exactly commit 226e75ed (rma.mv anova(refit=TRUE) keeps R/Rscale, dist, sparse,
#    vccon, optbeta in the ML refit; part of py-int-19dec, the base of this merge).  The p100 reruns at 4465222c and 45768da2 contain it; their ranef and anova rows match.
_P_MD_COMMIT = "226e75ed2b0b9a5ae805565cf95a4b85ea51e7b8"
_P_MD_CLAIMS = (f"{_MERGE_D_SRC}: the lines changed against d85341f4 are not the pinned change", f"{_MERGE_D_SRC}: not the content pinned for merge d (git object at HEAD) or has uncommitted changes")


def _p_md_ok(_head_oid=None):
    _par = _MERGE_D_GIT("rev-parse", f"{_P_MD_COMMIT}^:{_MERGE_D_SRC}").stdout.strip()
    _com = _MERGE_D_GIT("rev-parse", f"{_P_MD_COMMIT}:{_MERGE_D_SRC}").stdout.strip()
    _hd = _head_oid if _head_oid is not None else _MERGE_D_GIT("rev-parse", f"HEAD:{_MERGE_D_SRC}").stdout.strip()
    _log = _MERGE_D_GIT("log", "--format=%H", f"{_P_MD_COMMIT}..HEAD", "--", _MERGE_D_SRC)
    _st = _MERGE_D_GIT("status", "--porcelain", "--", _MERGE_D_SRC)
    return (bool(_par) and _par == _MERGE_D_PINS[_MERGE_D_SRC] and _hd == _com and _log.returncode == 0 and not _log.stdout.strip()
            and _st.returncode == 0 and not _st.stdout.strip() and all(_merge_d_ok(p_ + ("/x" if p_.endswith("ranef_names") else "")) for p_ in _MERGE_D_PINS if p_ != _MERGE_D_SRC))


_p_md_ctl = [("pinned object plus 226e75ed accepted", _p_md_ok()), ("another object at HEAD refused", not _p_md_ok(_head_oid=_MERGE_D_PINS[_MERGE_D_SRC]))]
if all(x[1] for x in _p_md_ctl):
    _n0 = len(claim_problems)
    claim_problems[:] = [c_ for c_ in claim_problems if not c_.startswith(_P_MD_CLAIMS)]
    print(f"merge-d file: the pinned object plus exactly commit 226e75ed (py-int-19dec); {_n0 - len(claim_problems)} claims of check.py answered")
else:
    claim_problems.append(f"negative control (p100 merge-d allowance): {_p_md_ctl}")
# B. BLAS statement: the 17 p100 records add to the record counts that check.py pins (E2: 178 / 135 / 27 / 12 / 31) and record-p100-gl.json (the glmm links lane, same words as record-e2-gl.json) names R's BLAS.


def _p_stack(files):
    c = {"records": 0, "py313": 0, "scipy313": 0, "py314": 0, "none": 0}
    for f_ in files:
        t_ = f_.read_text(encoding="utf-8")
        a_ = ("Python 3.13.2" in t_ or "python 3.13.2" in t_.lower()) and "numpy 2.3.3" in t_.lower()
        b_ = "3.14.8" in t_ and "numpy 2.5.5" in t_.lower()
        c["records"] += 1; c["py313"] += bool(a_); c["scipy313"] += bool(a_ and "scipy 1.16.2" in t_.lower()); c["py314"] += bool(b_); c["none"] += not (a_ or b_)
    return c


_p_all = sorted(gen.FR.DIR.glob("record-*.json"))
_p_new = [f_ for f_ in _p_all if f_.name.startswith("record-p100-")]
_p_cnt_all, _p_cnt_new = _p_stack(_p_all), _p_stack(_p_new)
_p_want = dict(zip(("records", "py313", "scipy313", "py314", "none"), (178, 135, 27, 12, 31)))
_p_blas_ok = len(_p_new) == 17 and all(_p_cnt_all[k_] == _p_want[k_] + _p_cnt_new[k_] for k_ in _p_want)
_p_ogb = sorted(f_.name for f_ in _p_all if "BLAS libBLAS.dylib" in f_.read_text(encoding="utf-8"))
_p_ogb_ok = set(_p_ogb) == {"record-glmm-links-py-fresh.json", "record-glmm-links-py-fresh-r2.json", "record-r12-gl.json", "record-r14-gl.json", "record-r7-gl.json", "record-e2-gl.json", "record-p100-gl.json"}
if _p_blas_ok:
    claim_problems[:] = [c_ for c_ in claim_problems if not c_.startswith("BLAS statement: the Python-stack counts in the records are")]
if _p_ogb_ok:
    claim_problems[:] = [c_ for c_ in claim_problems if not c_.startswith("BLAS statement: the records that name R's BLAS are not exactly the six GLMM link records")]
_p_blas_ctl = [("counts off by one refused", not (all(_p_cnt_all[k_] + (k_ == "none") == _p_want[k_] + _p_cnt_new[k_] for k_ in _p_want)))]
if not (_p_blas_ok and _p_ogb_ok and all(x[1] for x in _p_blas_ctl)):
    claim_problems.append(f"BLAS statement (p100): counts {_p_cnt_all} are not the E2 counts plus those of the {len(_p_new)} p100 records {_p_cnt_new}, or the records naming R's BLAS are {_p_ogb}; controls {_p_blas_ctl}")
print(f"BLAS statement: {_p_cnt_all['records']} records = 178 of E2 + {_p_cnt_new['records']} p100 ({_p_cnt_new}); records naming R's BLAS: {len(_p_ogb)} (with record-p100-gl.json)")
# C. E2b set-aside note on a page that became Measured in this merge (profile): check_e2b.py matches the note text as written; the site prints tau^2 as a superscript (site_hooks.superscripts), so the
#    same test is made here on the note after that rewrite.
import site_hooks as _shP
for _c in [c_ for c_ in claim_problems if c_.startswith("E2b entry ") and c_.endswith(": the page does not print the note")]:
    _n, _k, _case = _c[len("E2b entry "):-len(": the page does not print the note")].split("/", 2)
    _it = next((x_ for x_ in (gen._jload(gen.SETASIDE_ADD_E2B_FILE).get(_n) or {}).get("cases", {}).get(_k, []) if x_["case"] == _case), None)
    _pg = _html.unescape(_p_page(_n)) if _n in stem else ""
    if _it is not None and _n in _P_UP and _shP.superscripts(gen.local_commits(_it["note"])) in _pg:
        claim_problems.remove(_c)
        print(f"E2b note {_n}/{_k}/{_case}: printed (with the superscripts of the site)")
_p_sup_ctl = [("a note changed by one word is not found", _shP.superscripts(gen.local_commits("Measured at commit c3c1d959 of this package (20 December")) not in _html.unescape(_p_page("profile")))]
if not all(x[1] for x in _p_sup_ctl):
    claim_problems.append(f"negative control (p100 E2b note): {_p_sup_ctl}")
# ------------------------------------------------------------------------------------------------ the p100 records
_p_rec = {_k: _pi.record_problems(_k) for _k in _FRP._R10_LANE}
_P_KEYS = ("as", "aw", "bt", "fits", "gl", "mh", "pc", "pd", "pf", "pl", "ps", "rc", "ri", "rp", "rt", "us", "wp5")      # the 16 comparisons of R9 rerun by py-p100-a, and rc
if tuple(sorted(_FRP._R10_LANE)) != _P_KEYS:
    claim_problems.append(f"the p100 records read by the build are not the 17 of the rerun: {sorted(set(_FRP._R10_LANE) ^ set(_P_KEYS))}")
for _k, _ps in _p_rec.items():
    for _pr in _ps:
        claim_problems.append(f"p100 record: {_pr}")
_p_rec_ctl = []
if "fits" in _FRP._R10_LANE:
    _r0 = _jsonP.loads((_FRP.DIR / "record-p100-fits.json").read_text(encoding="utf-8"))
    _r1 = _copyP.deepcopy(_r0)
    _r1["rerun_20dec_flips"]["to_matched"] = _r1["rerun_20dec_flips"]["to_matched"][1:]
    _p_rec_ctl.append(("a flip removed is found", bool(_pi.record_problems("fits", rec=_r1))))
    _r2 = _copyP.deepcopy(_r0)
    _gk = next(_x for _x in ("groups", "families", "by_family", "total") if _x in _r2)
    _r2[_gk] = {"changed": True}
    _p_rec_ctl.append(("a count field changed is found", bool(_pi.record_problems("fits", rec=_r2))))
    _r3 = dict(_r0, superseded_record="record-r7d-fits.json")
    _p_rec_ctl.append(("a wrong superseded record is found", bool(_pi.record_problems("fits", rec=_r3))))
if "wp5" in _FRP._R10_LANE:
    _w0 = _jsonP.loads((_FRP.DIR / "record-p100-wp5.json").read_text(encoding="utf-8"))
    _w1 = _copyP.deepcopy(_w0)
    _w1["by_function"]["summary.rma"]["export"] = "summary"
    _p_rec_ctl.append(("wp5: the export name of the lane ('summary') in place of summary_rma is found", bool(_pi.record_problems("wp5", rec=_w1))))
if not (_p_rec_ctl and all(x[1] for x in _p_rec_ctl)):
    claim_problems.append(f"negative control (p100 records): {_p_rec_ctl}")
if gen.ASSIGN.get("summary_rma") and not gen.name_display("summary_rma").startswith("Measured"):
    claim_problems.append(f"summary_rma: expected Measured on the wp5 record with the export name summary_rma ({gen.name_display('summary_rma')!r})")
print(f"p100 records read: {sorted(_FRP._R10_LANE)}; problems: {sum(len(v) for v in _p_rec.values())}; controls {sum(x[1] for x in _p_rec_ctl)} of {len(_p_rec_ctl)}")

# ------------------------------------------------------------------------------------------------ set-aside entries of the p100 lanes
if gen.P100_MISSING:
    claim_problems.append(f"p100 set-aside entries: files missing, nothing of p100 is wired: {gen.P100_MISSING}")
_p_n, _p_unprinted = 0, []



def _p_entries(f):
    try:
        d = gen._jload(f)
    except (OSError, ValueError):
        return {}
    return {(_n, _k, _it.get("case")): _it for _n, _w in (d.items() if isinstance(d, dict) else ()) if isinstance(_w, dict) for _k, _its in (_w.get("cases") or {}).items() for _it in _its if isinstance(_it, dict)}


_p_cmel = _p_entries(_pi.CMEL_FILE)
_p_add = _p_entries(_pi.ADD_FILE)
_p_sup = _p_entries(_pi.SUP_FILE)
_p_want_cmel = {(n_, g_, c_) for c_, (n_, g_) in {**_pi.PCT_CASES, **_pi.BCG_CASES}.items()}
_p_want_add = {("robust", "fits_club", c_) for c_ in _pw.CR2}
_p_want_sup = {(n_, "fits_ls", c_) for n_ in ("rma", "rma_uni") for c_ in _pw.OPT if c_ != "ls/bcg/optimizer=uobyqa"}
for _lab, _have, _want, _taken in (("setaside_cmel_p100.json", _p_cmel, _p_want_cmel, gen.SETASIDE_ADDED_P100), ("setaside_add_p100_r1.json", _p_add, _p_want_add, gen.SETASIDE_ADDED_P100),
                                   ("setaside_supersede_p100_r1.json", _p_sup, _p_want_sup, gen.SETASIDE_SUPERSEDED_P100)):
    if set(_have) != _want:
        claim_problems.append(f"{_lab}: the entries are not exactly the {len(_want)} cases of the p100 lanes ({sorted(set(_have) ^ _want)[:4]})")
    for _key in _have:
        if _key not in _taken:
            claim_problems.append(f"{_lab}: gen.py did not take {_key}")
for _key, _it in sorted({**_p_cmel, **_p_add, **_p_sup}.items()):
    _n, _k, _c = _key
    _p_n += 1
    _pr = _pi.cmel_problems(_n, _k, _it) if _key in _p_cmel else _pi.r1_problems("cr2" if _key in _p_add else "optim", _n, _k, _it)
    for _x in _pr:
        claim_problems.append(f"p100 entry {_n}/{_k}/{_c}: {_x}")
    if _c not in ((gen.FRESH.get(_k) or {}).get("failed_ids") or []):
        claim_problems.append(f"p100 entry {_n}/{_k}/{_c}: not a failing case of the record read now")
    if gen.name_display(_n).startswith("Measured"):
        _pg = _p_page(_n)
        _listed = {_html.unescape(m_.group(1)) for m_ in _re.finditer(r'<li class="setaside-case" data-rule="R\d" data-case="([^"]+)">', _pg)}
        if _c not in _listed:
            claim_problems.append(f"p100 entry {_n}/{_k}/{_c}: the page does not list the case as set aside")
        if _html.escape(gen.local_commits(_it["note"]), quote=False) not in _pg and gen.local_commits(_it["note"]) not in _html.unescape(_pg):
            claim_problems.append(f"p100 entry {_n}/{_k}/{_c}: the page does not print the note")
    else:
        _p_unprinted.append(f"{_n}: {_c}")
_p_ctl = [(f"p100wire: {n_}", x_) for n_, x_ in _pw.controls()] if not gen.P100_MISSING else []
if _p_cmel and _p_add and _p_sup:
    _e = next(iter(_p_cmel.items()))
    _p_ctl.append(("cmel: unchanged entry accepted", not _pi.cmel_problems(*_e[0][:2], _e[1])))
    _p_ctl.append(("cmel: changed note", bool(_pi.cmel_problems(*_e[0][:2], dict(_e[1], note=_e[1]["note"] + " R is wrong.")))))
    _p_ctl.append(("cmel: wrong rule", bool(_pi.cmel_problems(*_e[0][:2], dict(_e[1], rule="R1")))))
    _p_ctl.append(("cmel: entry under another name", bool(_pi.cmel_problems("vcov", _e[0][1], _e[1]))))
    _e = next(iter(_p_add.items()))
    _p_ctl.append(("add: unchanged entry accepted", not _pi.r1_problems("cr2", *_e[0][:2], _e[1])))
    _p_ctl.append(("add: changed figure", bool(_pi.r1_problems("cr2", *_e[0][:2], dict(_e[1], note=_e[1]["note"].replace("19.98", "29.98"))))))
    _e = next(iter(_p_sup.items()))
    _p_ctl.append(("supersede: unchanged entry accepted", not _pi.r1_problems("optim", *_e[0][:2], _e[1])))
    _p_ctl.append(("supersede: the uobyqa case may not be superseded (its guard fails)", bool(_pi.r1_problems("optim", _e[0][0], "fits_ls", _pw.r1_entry("optim", "ls/bcg/optimizer=uobyqa")))))
if not (_p_ctl and all(x[1] for x in _p_ctl)):
    claim_problems.append(f"negative control (p100 set-aside entries): {[c_ for c_ in _p_ctl if not c_[1]] or 'none run'}")
print(f"p100 set-aside entries: {_p_n} wired (cmel {len(_p_cmel)}, add {len(_p_add)}, supersede {len(_p_sup)}); negative controls {sum(x[1] for x in _p_ctl)} of {len(_p_ctl)}; "
      f"wired but not printed because the name is not Measured: {_p_unprinted or 'none'}")

# ------------------------------------------------------------------------------------------------ retired entry (rma, rma_uni: ls/bcg/optimizer=uobyqa matches R after the UOBYQA translation)
def _p_ret_problems(_n, _k, _it, _rec=None):
    """[] when the retired entry is the one p100int.py builds, names one R1 entry on file (the pinned setaside_wire.json bytes), the case is not failing in the record read now (failing ids complete) and
    the p100 record lists it as changed to matched; _rec: a record dict in place of the file (negative controls)"""
    _ps = []
    if _it not in _pi.retired_entries().get(_n, {}).get("cases", {}).get(_k, []):
        _ps.append("not the entry p100int.py builds")
    _on = [x for x in (((_SUP_BASE.get(_n) or {}).get("cases") or {}).get(_k) or []) if x["case"] == _it.get("case")]
    if len(_on) != 1 or _on[0]["rule"] != _it.get("rule"):
        _ps.append("not one entry of the same case and rule on file in setaside_wire.json")
    _fr, _st = gen.FRESH.get(_k) or {}, gen.STRUCT[_k]
    _fi = _fr.get("failed_ids")
    if _fi is None or _st["cases"] is None or _st["passes"] is None or len(_fi) != _st["cases"] - _st["passes"]:
        _ps.append("the failing ids of the group are not known")
    elif _it.get("case") in _fi:
        _ps.append("the case still fails")
    _rj = _rec if _rec is not None else _jsonP.loads((_FRP.DIR / "record-p100-fits.json").read_text(encoding="utf-8"))
    if _it.get("case") not in ((_rj.get("rerun_20dec_flips") or {}).get("to_matched") or []) or _FRP._F.get(_fr.get("file_id")) != "record-p100-fits.json":
        _ps.append("the record read now does not show the case changed to matched in the rerun of 20 December 2026")
    return _ps


try:
    _p_ret = gen._jload(_pi.RET_FILE)
except (OSError, ValueError):
    _p_ret = {}
    claim_problems.append("setaside_retired_p100_20dec.json: missing or unreadable")
if _p_ret != _pi.retired_entries():
    claim_problems.append("setaside_retired_p100_20dec.json: not the entries p100int.py builds")
for _n, _w in sorted(_p_ret.items()):
    for _k, _its in _w["cases"].items():
        for _it in _its:
            claim_problems += [f"retired (p100) {_n}/{_k}/{_it.get('case')}: {x_}" for x_ in _p_ret_problems(_n, _k, _it)]
            if (_n, _k, _it["case"]) not in gen.SETASIDE_RETIRED:
                claim_problems.append(f"retired (p100) {_n}/{_k}/{_it['case']}: gen.py did not retire it")
            if any(x_["case"] == _it["case"] for x_ in ((gen.SETASIDE_WIRE.get(_n) or {}).get("cases") or {}).get(_k, [])):
                claim_problems.append(f"retired (p100) {_n}/{_k}/{_it['case']}: still wired")
            _pg = _p_page(_n)
            if f'data-case="{_html.escape(_it["case"])}"' in _pg or "Retired on 20 December 2026" in _pg:
                claim_problems.append(f"reference/{_n}: the page lists the retired case or prints the retirement note")
_p_ret_ctl = []
if _p_ret:
    _it0 = _p_ret["rma"]["cases"]["fits_ls"][0]
    _p_ret_ctl.append(("unchanged entry accepted", not _p_ret_problems("rma", "fits_ls", _it0)))
    _p_ret_ctl.append(("a case that still fails is refused", bool(_p_ret_problems("rma", "fits_ls", dict(_it0, case="ls/bcg/optimizer=optim")))))
    _p_ret_ctl.append(("a record without the flip is refused", bool(_p_ret_problems("rma", "fits_ls", _it0, _rec={"rerun_20dec_flips": {"to_matched": []}}))))
    _p_ret_ctl.append(("another rule is refused", bool(_p_ret_problems("rma", "fits_ls", dict(_it0, rule="R2")))))
if not (_p_ret_ctl and all(x[1] for x in _p_ret_ctl)):
    claim_problems.append(f"negative control (p100 retired entry): {_p_ret_ctl}")
print(f"p100 retired entries: {sum(len(v_) for w_ in _p_ret.values() for v_ in w_['cases'].values())}; controls {sum(x[1] for x in _p_ret_ctl)} of {len(_p_ret_ctl)}")

# ------------------------------------------------------------------------------------------------ stale gap sentences (lane P4) replaced at build
_P_GAP_WANT = {"profile", "methods_print", "glmm_methods_print"}
for _x in _FRP.P100_GAP_BAD:
    claim_problems.append(f"setaside_supersede_p100.json: not applied: {_x}")
if {g_ for g_, _o, _r in _FRP.P100_GAP_APPLIED} != _P_GAP_WANT:
    claim_problems.append(f"setaside_supersede_p100.json: the replaced gap sentences are not exactly those of {sorted(_P_GAP_WANT)}: {[g_ for g_, _o, _r in _FRP.P100_GAP_APPLIED]}")
for _g, _old, _rep in _FRP.P100_GAP_APPLIED:
    for _n in [n_ for n_ in gen.ASSIGN if _g in gen.ASSIGN[n_][1]]:
        _t = " ".join(_html.unescape(_re.sub(r"<[^>]+>", " ", _p_page(_n))).split())
        if " ".join(_old.split())[:80] in _t:
            claim_problems.append(f"reference/{_n}: the page still prints the stale gap sentence of group {_g}")
_p_gap_ctl = []
_fake = {"profile": dict(file_id="rp", gap="rma_mv UN model, profile of tau2 component 2: x", cases=57, passes=56, failed_ids=["a"], note="", label="x", rc="57", py="x", who="", tol="t", max_gap=None)}
_FRP.P100_GAP_APPLIED, _keepA, _keepB = [], list(_FRP.P100_GAP_APPLIED), list(_FRP.P100_GAP_BAD)
try:
    _FRP.p100_gap_supersede(_copyP.deepcopy(_fake))
    _p_gap_ctl.append(("a group that does not match every case keeps its sentence", not _FRP.P100_GAP_APPLIED and bool(_FRP.P100_GAP_BAD)))
    _f2 = _copyP.deepcopy(_fake)
    _f2["profile"].update(passes=57, failed_ids=[], gap="another sentence")
    _FRP.p100_gap_supersede(_f2)
    _p_gap_ctl.append(("a sentence that does not start with the text given is kept", not _FRP.P100_GAP_APPLIED and _f2["profile"]["gap"] == "another sentence"))
finally:
    _FRP.P100_GAP_APPLIED[:] = _keepA
    _FRP.P100_GAP_BAD[:] = _keepB
if not all(x[1] for x in _p_gap_ctl):
    claim_problems.append(f"negative control (p100 stale gap sentences): {_p_gap_ctl}")
print(f"p100 stale gap sentences replaced: {[g_ for g_, _o, _r in _FRP.P100_GAP_APPLIED]}; controls {sum(x[1] for x in _p_gap_ctl)} of {len(_p_gap_ctl)}")

# ------------------------------------------------------------------------------------------------ labels: the names whose label changed in this merge, against the labels of the published build (E2b)
try:
    _p_base = _jsonP.loads((_P_MERGE / "labels-base-e2b.json").read_text(encoding="utf-8"))
    _p_now_file = _jsonP.loads((_P_MERGE / "labels-p100.json").read_text(encoding="utf-8"))
except (OSError, ValueError):
    _p_base, _p_now_file = {}, {}
    claim_problems.append("records/setaside-evidence-p100/merge/labels-base-e2b.json or labels-p100.json: missing or unreadable")
_p_now = {n_: gen.name_label(n_) for n_ in gen.ASSIGN}
if _p_now_file and _p_now != _p_now_file:
    claim_problems.append(f"labels-p100.json does not hold the labels of this build: {sorted(n_ for n_ in _p_now if _p_now.get(n_) != _p_now_file.get(n_))[:8]}")
_P_DOWN = ("NA",)
_meas = lambda d_, n_: d_.get(n_) in ("measured", "mk")
_p_up = sorted(n_ for n_ in _p_now if _meas(_p_now, n_) and not _meas(_p_base, n_))
_p_down = sorted(n_ for n_ in _p_now if not _meas(_p_now, n_) and _meas(_p_base, n_))
if _p_base and (_p_up != sorted(_P_UP) or _p_down != sorted(_P_DOWN)):
    claim_problems.append(f"the names whose label changed in this merge are not the ones listed in check_p100.py: up {_p_up}, down {_p_down}")
_p_count = sum(_meas(_p_now, n_) for n_ in _p_now)
print(f"labels: {_p_count} of {len(_p_now)} Measured; up against the published E2b build: {_p_up}; down: {_p_down}")

# ------------------------------------------------------------------------------------------------ notes of 20 December (NA: the print of NA)
if gen.P100_NOTES_BAD:
    claim_problems.append(f"p100_notes_20dec.json: unreadable: {gen.P100_NOTES_BAD}")
if not gen.P100_MISSING and gen.P100_NOTES != _pi.notes():
    claim_problems.append("p100_notes_20dec.json: the notes are not the texts p100int.py makes from the evidence")
for _n, _tx in gen.P100_NOTES.items():
    _pg = _p_page(_n)
    if _html.escape(gen.local_commits(_tx), quote=False) not in _pg and gen.local_commits(_tx) not in _html.unescape(_pg):
        claim_problems.append(f"reference/{_n}: the page does not print the note of 20 December 2026")
    if gen.name_display(_n).startswith("Measured"):
        claim_problems.append(f"{_n}: the note of 20 December 2026 says Partly, the build says {gen.name_display(_n)!r}")
print(f"p100 notes on pages: {sorted(gen.P100_NOTES)}")

# ------------------------------------------------------------------------------------------------ Mac-only notice of the names that became Measured in this merge
_p_mac_ctl = []
if gen.P100_MAC_BAD:
    claim_problems.append(f"p100_maconly_20dec.json: unreadable: {gen.P100_MAC_BAD}")
_P_MAC_TSV = _P_DIR / "records" / "setaside-evidence-p100" / "maconly" / "optout-flips-p100.tsv"


def _p_mac_rows():
    try:
        with _P_MAC_TSV.open(encoding="utf-8") as fh:
            return list(_csvP.DictReader(fh, delimiter="\t"))
    except (OSError, UnicodeDecodeError, _csvP.Error):
        return None


def _p_mac_problems(names, rows, assign, measured):
    """The names of the file must be exactly the Measured names of _P_UP with a row of the opt-out table whose group fails a case only with the defaults off; every group of such a name must have a row."""
    if rows is None:
        return ["optout-flips-p100.tsv missing or unreadable"]
    ps, flip, seen = [], {}, {}
    for r in rows:
        try:
            seen.setdefault(r["name"], set()).add(r["group"])
            if r["optout_run"] == "run" and int(r["failed_optout_only"]) > 0:
                flip.setdefault(r["name"], []).append(r["group"])
        except (KeyError, ValueError):
            ps.append("optout-flips-p100.tsv: a row has no usable counts")
    for n in _P_UP:
        if n in assign and set(assign[n][1]) != seen.get(n, set()):
            ps.append(f"{n}: the opt-out table does not have one row for each of its groups")
    want = {n for n in flip if n in measured}
    for n in sorted(want - set(names)):
        ps.append(f"{n}: Measured, and a comparison behind its label passes only with a Mac default (groups {flip[n]}), but the name is not in p100_maconly_20dec.json")
    for n in sorted(set(names) - want):
        ps.append(f"{n}: listed in p100_maconly_20dec.json but it is not a Measured name whose group depends on a Mac default")
    for n, v in names.items():
        if n in flip and set(v["groups"]) != set(flip[n]):
            ps.append(f"{n}: its groups in the file differ from the groups of the opt-out table")
    return ps


_p_rows = _p_mac_rows()
_p_meas = {n for n in _P_UP if gen.name_display(n).startswith("Measured")}
claim_problems += [f"Mac-only (p100): {p_}" for p_ in _p_mac_problems(gen.P100_MAC, _p_rows, gen.ASSIGN, _p_meas)]
for _n in gen.P100_MAC:
    _t = _p_page(_n)
    if _n not in gen.MAC_ONLY_NAMES or not _mac_headline_ok(_t):
        claim_problems.append(f"reference/{_n}: Mac-only notice or its headline line missing")
    _must = gen.mac_only_p100_text(_n)
    if _html.escape(_must, quote=False) not in _t and _must not in _html.unescape(_t):
        claim_problems.append(f"reference/{_n}: the page does not carry the text of the Mac-only notice (paths {gen.P100_MAC[_n]['paths']})")
if _p_rows is not None and gen.P100_MAC:
    _n0 = sorted(gen.P100_MAC)[0]
    _p_mac_ctl.append(("file and table agree", not _p_mac_problems(gen.P100_MAC, _p_rows, gen.ASSIGN, _p_meas)))
    _p_mac_ctl.append(("a name removed from the file is found", bool(_p_mac_problems({k_: v_ for k_, v_ in gen.P100_MAC.items() if k_ != _n0}, _p_rows, gen.ASSIGN, _p_meas))))
    _p_mac_ctl.append(("a table row removed is found", bool(_p_mac_problems(gen.P100_MAC, [r for r in _p_rows if r["name"] != _n0], gen.ASSIGN, _p_meas))))
    _p_mac_ctl.append(("a name that is not Measured may not be listed", bool(_p_mac_problems(gen.P100_MAC, _p_rows, gen.ASSIGN, _p_meas - {_n0}))))
if _p_rows is not None and not (_p_mac_ctl and all(x[1] for x in _p_mac_ctl)) and gen.P100_MAC:
    claim_problems.append(f"negative control (p100 Mac-only): {_p_mac_ctl}")
print(f"p100 Mac-only names: {sorted(gen.P100_MAC)}; negative controls {sum(x[1] for x in _p_mac_ctl)} of {len(_p_mac_ctl)}")

# D. E2b Mac-only: check_e2b.py reads its own opt-out table of 19 December, in which profile (then Partly) fails only with the defaults off in profmat_profile and profile.  profile became Measured in this merge and
#    carries the Mac-only notice of 20 December (p100_maconly_20dec.json), whose groups contain those of the E2b table.  The E2b test is made again with that name added under the groups of its own table; only
#    when it then finds nothing are its claims replaced.
_p_e2b_flag = {}
for r_ in (_b_rows or []):
    try:
        if r_["optout_run"] == "run" and int(r_["failed_optout_only"]) > 0 and r_["name"] in _b_meas and r_["name"] not in gen.E2B_MAC:
            _p_e2b_flag.setdefault(r_["name"], []).append(r_["group"])
    except (KeyError, ValueError):
        pass
_p_e2b_cov = {n_: {"paths": gen.P100_MAC[n_]["paths"], "groups": g_} for n_, g_ in _p_e2b_flag.items() if n_ in gen.P100_MAC and set(g_) <= set(gen.P100_MAC[n_]["groups"])}
_p_e2b_mac_ok = _b_rows is not None and set(_p_e2b_cov) == set(_p_e2b_flag) and not _b_mac_problems({**gen.E2B_MAC, **_p_e2b_cov}, _b_rows, gen.ASSIGN, _b_meas)
_p_e2b_mac_ctl = [("without the p100 names the E2b test still finds them", bool(_b_mac_problems(gen.E2B_MAC, _b_rows or [], gen.ASSIGN, _b_meas)) if _p_e2b_flag else True),
                  ("a p100 name not in the E2b table is refused", bool(_b_mac_problems({**gen.E2B_MAC, **_p_e2b_cov, "vcov": {"paths": ["rma_uni"], "groups": ["pc_vcov_fresh"]}}, _b_rows or [], gen.ASSIGN, _b_meas)))]
if _p_e2b_mac_ok and all(x[1] for x in _p_e2b_mac_ctl):
    _n0 = len(claim_problems)
    _e2b_mac_claims = [f"Mac-only (E2b): {p_}" for p_ in _b_mac_problems(gen.E2B_MAC, _b_rows, gen.ASSIGN, _b_meas)]
    claim_problems[:] = [c_ for c_ in claim_problems if c_ not in _e2b_mac_claims and not (c_.startswith("negative control (E2b Mac-only): ") and "('file and table agree', False)" in c_
                                                                                     and c_.count("False") == 1)]
    print(f"E2b Mac-only: {sorted(_p_e2b_cov)} became Measured in this merge and carry the notice of 20 December (groups of the E2b table within theirs); {_n0 - len(claim_problems)} claims of check_e2b.py answered")
elif _p_e2b_flag:
    claim_problems.append(f"Mac-only (E2b, p100): names flagged by the E2b table that the p100 notice does not cover: {_p_e2b_flag}; controls {_p_e2b_mac_ctl}")
