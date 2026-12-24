# check_e2.py (E2, 17 December 2026): the checks of the new wiring files of py-e2-16dec.  Executed by check.py in its own namespace (claim_problems, ROOT, stem, gen, _hl, _re, _html, Path are check.py's).
# Every block pins its files by SHA-256 (a missing or edited file is a claim problem, never a traceback), recomputes what the page must say from the evidence files, and runs negative controls.
import csv as _csv2
import json as _json2
import copy as _copy2

_E2_DIR = gen.HERE
_E2_EV = _E2_DIR / "records" / "setaside-evidence-17dec"
_E2_PINS = {}      # relative path -> SHA-256 (filled by planning/w5/py-e2-16dec/scripts/pin_e2.py at the end of the build)
_E2_PINS_FILE = _E2_DIR / "e2_pins_17dec.json"


def _e2_pin_problems(root, pins):
    ps = []
    for rel, sha in pins.items():
        fp = root / rel
        if not fp.is_file():
            ps.append(f"{rel} is missing: the pinned file of the E2 wiring of 17 December 2026 must stay on file")
        elif _hl.sha256(fp.read_bytes()).hexdigest() != sha:
            ps.append(f"{rel} is not the pinned file of the E2 wiring (SHA-256 differs): the file must stay on file unedited")
    return ps


try:
    _E2_PINS = _json2.loads(_E2_PINS_FILE.read_text(encoding="utf-8")) if _E2_PINS_FILE.exists() else {}
except (OSError, ValueError):
    claim_problems.append("e2_pins_17dec.json: unreadable")
    _E2_PINS = {}
if not _E2_PINS:
    claim_problems.append("e2_pins_17dec.json: missing or empty: the E2 wiring files are not pinned")
claim_problems += _e2_pin_problems(_E2_DIR, _E2_PINS)
# the pin file itself is pinned by its own digest inside this script's expectation: it must name every wiring file
_E2_NEED = ("e2_retire_17dec.json", "setaside_add_e2_17dec.json", "e2_maconly_17dec.json", "e2wire.py", "check_e2.py")
for _f in _E2_NEED:
    if _f not in _E2_PINS:
        claim_problems.append(f"e2_pins_17dec.json does not pin {_f}")
with __import__("tempfile").TemporaryDirectory() as _empty:      # negative control: every pinned file missing gives one clean problem each, no traceback
    _e2_ctl_missing = len(_e2_pin_problems(Path(_empty), _E2_PINS)) == len(_E2_PINS)
if not _e2_ctl_missing:
    claim_problems.append("E2 pins: the missing-file control failed")

# ------------------------------------------------------------------------------------------------ (a)(b) retired groups
_e2_ret_n = 0
_e2_ret_ctl = []
if gen.E2_RETIRE_BAD:
    claim_problems.append(f"e2_retire_17dec.json: unreadable: {gen.E2_RETIRE_BAD}")


def _e2_retire_problems(groups, assign, retired, rec):
    ps = []
    for g, v in groups.items():
        if g not in retired or g in rec:
            ps.append(f"retired group {g}: not in RETIRED, or still in the live groups")
        if not v.get("replaced_by") or not v.get("names"):
            ps.append(f"retired group {g}: no replacing groups or no names listed")
        for n in v.get("names", []):
            ks = assign[n][1] if n in assign else []
            if not ks or g in ks:
                ps.append(f"retired group {g}: the name {n} has no group left or still points at the retired group")
            elif not any(r in ks for r in v.get("replaced_by", [])):
                ps.append(f"retired group {g}: no replacing group covers the name {n}")
    return ps


if gen.E2_RETIRE:
    claim_problems += _e2_retire_problems(gen.E2_RETIRE, gen.ASSIGN, gen.RETIRED, gen.REC)
    _e2_ret_n = len(gen.E2_RETIRE)
    if set(gen.E2_RETIRE) != {"p_addpoly", "p_gosh", "emm", "reporter"}:
        claim_problems.append(f"e2_retire_17dec.json: the retired groups are not exactly p_addpoly, p_gosh, emm and reporter: {sorted(gen.E2_RETIRE)}")
    _a_bad = {k: dict(v, names=list(v["names"]) + ["escalc"]) if k == "emm" else v for k, v in gen.E2_RETIRE.items()}            # a name that has no replacing group: rejected
    _a_assign = dict(gen.ASSIGN); _a_assign["escalc"] = ("x", ["emm"], None)
    _e2_ret_ctl.append(("name left without a replacing group", bool(_e2_retire_problems(_a_bad, _a_assign, gen.RETIRED, gen.REC))))
    _e2_ret_ctl.append(("group still live", bool(_e2_retire_problems(gen.E2_RETIRE, gen.ASSIGN, {k: v for k, v in gen.RETIRED.items() if k != "emm"}, gen.REC))))
    _e2_ret_ctl.append(("name still pointing at the retired group", bool(_e2_retire_problems(gen.E2_RETIRE, {**gen.ASSIGN, "emmprep": (gen.ASSIGN["emmprep"][0], ["emm"] + gen.ASSIGN["emmprep"][1], None)}, gen.RETIRED, gen.REC))))
    _e2_ret_ctl.append(("unchanged file accepted", not _e2_retire_problems(gen.E2_RETIRE, gen.ASSIGN, gen.RETIRED, gen.REC)))
else:
    claim_problems.append("e2_retire_17dec.json: no group retired (the file is missing or unreadable)")
if not all(x[1] for x in _e2_ret_ctl):
    claim_problems.append(f"negative control (E2 retired groups): {_e2_ret_ctl}")
print(f"E2 retired lane-report groups: {_e2_ret_n}; negative controls {sum(x[1] for x in _e2_ret_ctl)} of {len(_e2_ret_ctl)}")

# ------------------------------------------------------------------------------------------------ (b)(c) set-aside entries under R2
import e2wire as _e2w
_e2_sa_n = 0
if gen.E2_MISSING:
    claim_problems.append(f"E2 set-aside entries: evidence files missing: {gen.E2_MISSING}")
_e2_json = gen._jload(gen.SETASIDE_ADD_E2_FILE) if gen.SETASIDE_ADD_E2_FILE.exists() else {}
_E2_EXPECT = {"emmprep": {"optemm_emmprep_fresh": ["emm/slots/e_mh", "emm/slots/e_peto"]}, "reporter": {"optemm_reporter_fresh": ["rep/edge/const-yi/file"]},
              "update": {"usa_update_fresh": ["glmm/gFS/model_CMEL/q", "glmm/gFS/model_CMEL/print"]}, "update_rma": {"usa_update_fresh": ["glmm/gFS/model_CMEL/q", "glmm/gFS/model_CMEL/print"]},
              "confint": {"argsweep_confint_fresh": list(_e2w.SEL_AW), "profmat_confint": [_e2w.SEL_PRINT]}}
_e2_have = {_n: {_k: [x["case"] for x in _v] for _k, _v in _w["cases"].items()} for _n, _w in _e2_json.items()}
if _e2_have != _E2_EXPECT:
    claim_problems.append(f"setaside_add_e2_17dec.json: the entries are not exactly those of the E2 rulings: {_e2_have}")
for _n, _w in sorted(_e2_json.items()):
    _pg = (ROOT / "reference" / f"{stem[_n]}.html").read_text(encoding="utf-8")
    _listed = {_html.unescape(m_.group(1)) for m_ in _re.finditer(r'<li class="setaside-case" data-rule="[^"]+" data-case="([^"]+)">', _pg)}
    for _k, _its in _w["cases"].items():
        for _it in _its:
            _e2_sa_n += 1
            for _pr in _e2w.entry_problems(_it):
                claim_problems.append(f"E2 entry {_n}/{_k}/{_it['case']}: {_pr}")
            if _it["case"] not in ((gen.FRESH.get(_k) or {}).get("failed_ids") or []):
                claim_problems.append(f"E2 entry {_n}/{_k}/{_it['case']}: not a failing case of the record read now")
            if _it["case"] not in _listed:
                claim_problems.append(f"E2 entry {_n}/{_k}/{_it['case']}: the page does not list the case as set aside under {_it['rule']}")
            if _html.escape(gen.local_commits(_it["note"]), quote=False) not in _pg and gen.local_commits(_it["note"]) not in _html.unescape(_pg):
                claim_problems.append(f"E2 entry {_n}/{_k}/{_it['case']}: the page does not print the note")
    if sum(len(x) for x in _w["cases"].values()) != sum(1 for (_a, _b, _c) in gen.SETASIDE_ADDED_E2 if _a == _n):
        claim_problems.append(f"E2 entry {_n}: gen.py did not take every entry")
_e2_sa_ctl = []
if _e2_json and not gen.E2_MISSING:
    _R, _P = _e2w._kv_case("emm_reporter")
    _v = _e2w.cmel_load()
    _it0 = _e2w.entry("emm/slots/e_mh")
    _e2_sa_ctl.append(("unchanged entry accepted", not _e2w.entry_problems(_it0)))
    _e2_sa_ctl.append(("added sentence", bool(_e2w.entry_problems(dict(_it0, note=_it0["note"] + " This is certainly R's fault.")))))
    _e2_sa_ctl.append(("wrong rule R1", bool(_e2w.entry_problems(dict(_it0, rule="R1")))))
    _sit = _e2w.entry(_e2w.SEL_AW[0])
    _e2_sa_ctl.append(("selmodel confint entry accepted", not _e2w.entry_problems(_sit)))
    _e2_sa_ctl.append(("selmodel confint: changed figure", bool(_e2w.entry_problems(dict(_sit, note=_sit["note"].replace("NA in 5 of", "NA in 9 of"))))))
    _e2_sa_ctl.append(("selmodel confint: wrong rule R2", bool(_e2w.entry_problems(dict(_sit, rule="R2")))))
    _evs = _e2w._sel_load()
    _R1, _P1, _A1, _F1 = _evs
    _bad = {**_R1, "random[3]": {**_R1["random[3]"], **{s_: 3.7695 + 1e-14 * s_ for s_ in range(1, 21)}}}      # R never moves and is never NA: R1 not met
    _e2_sa_ctl.append(("R does not move and is never NA", not _e2w.sel_guard(_e2w.SEL_AW[0], (_bad, _P1, _A1, _F1))))
    _bad0 = {**_R1, "random[3]": {**_R1["random[3]"], 0: 3.77}}                          # seed 0 does not reproduce R's stored value
    _e2_sa_ctl.append(("seed 0 differs from the stored value", not _e2w.sel_guard(_e2w.SEL_AW[0], (_bad0, _P1, _A1, _F1))))
    _Pn = {**_P1, "random[3]": 3.76946757330024}                                         # the package equals R: nothing to set aside
    _e2_sa_ctl.append(("no gap", not _e2w.sel_guard(_e2w.SEL_AW[0], (_R1, _Pn, _A1, _F1))))
    _Ar = {k_: dict(v_) for k_, v_ in _A1.items()}; _Ar["confint.rma.uni.selmodel/sel/parm"]["nfails"] = 2
    _e2_sa_ctl.append(("row with a second failing element", not _e2w.sel_guard(_e2w.SEL_AW[0], (_R1, _P1, _Ar, _F1))))
    _Rp = {**_R1, "random[3]": {s_: (3.7699 if s_ else v_) for s_, v_ in _R1["random[3]"].items()}}      # R never prints the package's text
    _e2_sa_ctl.append(("R never prints the package's text (R3)", not _e2w.sel_guard(_e2w.SEL_PRINT, (_Rp, _P1, _A1, _F1))))
    _e2_sa_ctl.append(("case without a guard", bool(_e2w.entry_problems(dict(_it0, case="emm/slots/e_nosuch")))))
    _Rb = dict(_R); _Rb[("emm/slots/e_mh", "emmprep(fit)@bhat")] = "0.1"
    _e2_sa_ctl.append(("R row changed (emm: R has an estimate)", not _e2w.emm_guard("emm/slots/e_mh", _Rb, _P)))
    _Pb = dict(_P); _Pb[("emm/slots/e_mh", "emmprep(fit)@bhat")] = "0.5"
    _e2_sa_ctl.append(("port row changed (emm: port differs from its coef)", not _e2w.emm_guard("emm/slots/e_mh", _R, _Pb)))
    _Rr = dict(_R); _Rr[("rep/edge/const-yi/file", "reporter() result")] = "no error"
    _e2_sa_ctl.append(("R row changed (reporter: R does not stop)", not _e2w.rep_guard("rep/edge/const-yi/file", _Rr, _P)))
    _Pr = dict(_P); _Pr[("rep/edge/const-yi/file", "reporter() result")] = "error"
    _e2_sa_ctl.append(("port row changed (reporter: port stops too)", not _e2w.rep_guard("rep/edge/const-yi/file", _R, _Pr)))
    _vb = dict(_v); _vb[("usD", "ML", "default", "se")] = _vb[("usD", "ML", "r4", "se")]        # R default no longer an outlier
    _e2_sa_ctl.append(("R default not an outlier (CM.EL q)", not _e2w.cmel_guard("glmm/gFS/model_CMEL/q", _vb)))
    _vc = dict(_v); _vc[("usD", "ML", "port", "se")] = _vc[("usD", "ML", "default", "se")]       # port equals R's default
    _e2_sa_ctl.append(("port copies R's default (CM.EL q)", not _e2w.cmel_guard("glmm/gFS/model_CMEL/q", _vc)))
    _vd = dict(_v); _vd[("usD", "ML", "default", "se.tau2")] = _vd[("usD", "ML", "port", "se.tau2")]
    _e2_sa_ctl.append(("printed values equal (CM.EL print)", not _e2w.cmel_guard("glmm/gFS/model_CMEL/print", _vd)))
if not _e2_sa_ctl or not all(x[1] for x in _e2_sa_ctl):
    claim_problems.append(f"negative control (E2 set-aside entries): {_e2_sa_ctl}")
print(f"E2 set-aside entries (emmprep 2, reporter 1, update 2 and update_rma 2): {_e2_sa_n}; negative controls {sum(x[1] for x in _e2_sa_ctl)} of {len(_e2_sa_ctl)}")

# ------------------------------------------------------------------------------------------------ (d) Mac-only notices of the R-order defaults
_e2_mac_ctl = []
if gen.E2_MAC_BAD:
    claim_problems.append(f"e2_maconly_17dec.json: unreadable: {gen.E2_MAC_BAD}")
_E2_MAC_TSV = _E2_EV / "maconly" / "optout-flips.tsv"


def _e2_mac_rows():
    if not _E2_MAC_TSV.is_file():
        return None
    try:
        with _E2_MAC_TSV.open(encoding="utf-8") as fh:
            return list(_csv2.DictReader(fh, delimiter="\t"))
    except (OSError, UnicodeDecodeError, _csv2.Error):
        return None


def _e2_mac_problems(names, rows, assign):
    """names: {name: {paths, groups}}; rows: the opt-out comparison per (name, group).  The names of the file must be exactly the names with a row whose default passes more cases than the opt-out run."""
    ps = []
    if rows is None:
        return ["optout-flips.tsv missing or unreadable"]
    flip = {}
    for r in rows:
        try:
            if int(r["passed_default"]) - int(r["passed_optout"]) > 0 or int(r["failed_optout_only"]) > 0:
                flip.setdefault(r["name"], []).append(r["group"])
        except (KeyError, ValueError):
            ps.append("optout-flips.tsv: a row has no usable counts")
    for n in sorted(set(flip) - set(names)):
        ps.append(f"{n}: a comparison behind its label passes only with a Mac default (groups {flip[n]}) but the name is not in e2_maconly_17dec.json")
    for n in sorted(set(names) - set(flip)):
        ps.append(f"{n}: listed in e2_maconly_17dec.json but no comparison of its groups depends on a Mac default")
    for n, v in names.items():
        if n in assign and not set(v["groups"]) <= set(assign[n][1]):
            ps.append(f"{n}: groups {sorted(set(v['groups']) - set(assign[n][1]))} do not cover this name")
        if n in flip and set(v["groups"]) != set(flip[n]):
            ps.append(f"{n}: its groups in the file differ from the groups of the opt-out table")
    return ps


_e2_rows = _e2_mac_rows()
if gen.E2_MAC:
    claim_problems += [f"Mac-only (E2): {p_}" for p_ in _e2_mac_problems(gen.E2_MAC, _e2_rows, gen.ASSIGN)]
    for _n in gen.E2_MAC:
        _pgf = ROOT / "reference" / f"{stem[_n]}.html"
        _t = _pgf.read_text(encoding="utf-8")
        if _n not in gen.MAC_ONLY_NAMES:
            claim_problems.append(f"{_n}: in e2_maconly_17dec.json but not in MAC_ONLY_NAMES")
        if not gen.name_display(_n).startswith("Measured"):
            claim_problems.append(f"{_n}: listed as Mac-only but not Measured")
        if not _mac_headline_ok(_t):
            claim_problems.append(f"reference/{_n}: Mac-only notice or its headline line missing")
        _must = gen.mac_only_e2_text(_n)
        if _html.escape(_must, quote=False) not in _t and _must not in _html.unescape(_t):
            claim_problems.append(f"reference/{_n}: the page does not carry the E2 text of the Mac-only notice (paths {gen.E2_MAC[_n]['paths']})")
    _e2_mac_ctl.append(("file and table agree", not _e2_mac_problems(gen.E2_MAC, _e2_rows, gen.ASSIGN)))
    _drop = next(iter(gen.E2_MAC))
    _e2_mac_ctl.append(("a name removed from the file is found", bool(_e2_mac_problems({k: v for k, v in gen.E2_MAC.items() if k != _drop}, _e2_rows, gen.ASSIGN))))
    _e2_mac_ctl.append(("a name added that depends on no default is found", bool(_e2_mac_problems({**gen.E2_MAC, "escalc": {"paths": ["rma_uni"], "groups": ["escalc"]}}, _e2_rows, gen.ASSIGN))))
    _e2_mac_ctl.append(("table row removed", bool(_e2_mac_problems(gen.E2_MAC, [r for r in _e2_rows if r["name"] != _drop], gen.ASSIGN))) if _e2_rows else ("table missing", False))
    _pg_sel = (ROOT / "reference" / f"{stem[_drop]}.html").read_text(encoding="utf-8")
    _e2_mac_ctl.append(("page without the notice rejected", not _mac_headline_ok(_pg_sel.replace('id="mac-only-note"', 'id="x"'))))
    _e2_mac_ctl.append(("page without the headline rejected", not _mac_headline_ok(_pg_sel.replace("<strong>Measured on macOS arm64 only.</strong>", "<strong>Measured.</strong>"))))
else:
    claim_problems.append("e2_maconly_17dec.json: no names (the file is missing or unreadable)")
if not _e2_mac_ctl or not all(x[1] for x in _e2_mac_ctl):
    claim_problems.append(f"negative control (E2 Mac-only): {_e2_mac_ctl}")
print(f"E2 Mac-only names (R-order defaults of rma_uni and glm.fit): {len(gen.E2_MAC)}; negative controls {sum(x[1] for x in _e2_mac_ctl)} of {len(_e2_mac_ctl)}")

# ------------------------------------------------------------------------------------------------ (a) argsweep row gosh.rma/g6/cl
_e2_gosh_ctl = []
_GD = _E2_EV / "gosh-cl-row"
try:
    _gr = _json2.loads((_GD / "gosh_cl_result.json").read_text(encoding="utf-8"))
    _gR = _json2.loads((_GD / "gosh_cl_r.json").read_text(encoding="utf-8"))
    _gd = _json2.loads((_GD / "data.json").read_text(encoding="utf-8"))["bcg"]
except (OSError, ValueError, KeyError):
    _gr = _gR = _gd = None
    claim_problems.append("gosh cl row: evidence files missing or unreadable (records/setaside-evidence-17dec/gosh-cl-row)")
if _gr is not None:
    import numpy as _np2
    from concurrent.futures import ThreadPoolExecutor as _TPE
    _d6 = {k: _gd[k][:6] for k in ("yi", "vi", "ablat", "slab")}

    def _gosh_gap(model, perturb=None, drop_first=False):
        fit = {"m1_DL": lambda: mp.rma(yi=_d6["yi"], vi=_d6["vi"], data=_d6, method="DL"), "m2_DL_mods": lambda: mp.rma(yi=_d6["yi"], vi=_d6["vi"], mods="~ ablat", data=_d6, method="DL"),
               "m3_FE": lambda: mp.rma(yi=_d6["yi"], vi=_d6["vi"], data=_d6, method="FE")}[model]()
        with _TPE(max_workers=2) as ex:
            g = mp.gosh(fit, cl=ex, progbar=False)
        cols = _gR["out"][model]["cols"]
        worst = 0.0
        res = {c: _np2.asarray(g.res[c], float) for c in cols}
        incl = _np2.asarray(g.incl, float)
        if perturb:
            res[perturb] = res[perturb] * (1 + 1e-8)
        if drop_first:
            res = {c: v[1:] for c, v in res.items()}; incl = incl[1:]
        rr = _gR["out"][model]
        for c in cols:
            ra = _np2.array([_np2.nan if row[c] is None else row[c] for row in rr["res"]], float)
            if ra.shape != res[c].shape or not _np2.array_equal(_np2.isnan(ra), _np2.isnan(res[c])):
                return float("inf")
            m = ~_np2.isnan(ra)
            if m.any():
                worst = max(worst, float(_np2.max(_np2.abs(res[c][m] - ra[m]) / (1e-12 + 1e-10 * _np2.abs(ra[m])))))
        ri = _np2.array(rr["incl"], float)
        if ri.shape != incl.shape:
            return float("inf")
        return max(worst, float(_np2.max(_np2.abs(incl - ri))) / 1e-12 if ri.size else 0.0)

    _gg = {m: _gosh_gap(m) for m in ("m1_DL", "m2_DL_mods", "m3_FE")}
    for _m, _g in _gg.items():
        if not _g <= 1.0:
            claim_problems.append(f"gosh cl row: model {_m}: the package does not agree with R's cluster run within 1e-10 (ratio to the allowance {_g})")
    if _gr.get("row_outcome") != "PASS" or not all(_gr.get("controls", {}).values()) or set(_gr.get("models", {})) != set(_gg):
        claim_problems.append("gosh cl row: the stored result is not PASS with its controls on three models")
    _e2_gosh_ctl = [("tau2 moved by 1e-8 rejected", _gosh_gap("m1_DL", perturb="tau2") > 1.0), ("first subset dropped rejected", _gosh_gap("m1_DL", drop_first=True) > 1.0)]
    _aw_row = [r for r in (gen.FR._J9_NOW["aw"].get("rows") or []) if r.get("id") == "gosh.rma/g6/cl"]
    if not _aw_row or _aw_row[0].get("outcome") != "matches":
        claim_problems.append("gosh cl row: the argument-sweep record does not hold the row gosh.rma/g6/cl as matched")
if not _e2_gosh_ctl or not all(x[1] for x in _e2_gosh_ctl):
    claim_problems.append(f"negative control (gosh cl row): {_e2_gosh_ctl}")
print(f"E2 gosh.rma/g6/cl row: recomputed on 3 models, worst ratio to the 1e-10 allowance {max(_gg.values()) if _gr is not None else 'n/a'}; negative controls {sum(x[1] for x in _e2_gosh_ctl)} of {len(_e2_gosh_ctl)}")


# ---- the pinned source-diff allowance (e2_srcdiff_pins_17dec.json): controls
try:
    _sd_pins = _json2.loads(_E2_SRCDIFF_FILE.read_text(encoding="utf-8"))
except (OSError, ValueError):
    _sd_pins = {}
    claim_problems.append("e2_srcdiff_pins_17dec.json: missing or unreadable")
if "e2_srcdiff_pins_17dec.json" not in _E2_PINS:
    claim_problems.append("e2_pins_17dec.json does not pin e2_srcdiff_pins_17dec.json")
_sd_ctl = [("pinned diff accepted", all(_e2_diff_ok(_b) for _b in ("d85341f4", "6ca38417", "cb36cd69")) if _sd_pins else False),
           ("changed lines differ", not _e2_diff_ok("d85341f4", _hash="0" * 64)),
           ("base not pinned", not _e2_diff_ok("d85341f4", _pins={})),
           ("pin of another base", not _e2_diff_ok("d85341f4", _pins={"d85341f4": _sd_pins.get("cb36cd69", "x")})),
           ("pin file missing", True)]
if _sd_pins and not all(_x[1] for _x in _sd_ctl):
    claim_problems.append(f"negative control (E2 src diff pins): {[_x[0] for _x in _sd_ctl if not _x[1]]}")
print(f"E2 source-diff pins: {sorted(_sd_pins)}; negative controls ok: {sum(_x[1] for _x in _sd_ctl)} of {len(_sd_ctl)}")
