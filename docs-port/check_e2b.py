# check_e2b.py (E2b, 19 December 2026): the checks of the E2b wiring.  Executed by check.py in its own namespace, after check_e2.py (claim_problems, ROOT, stem, gen, _hl, _re, _html, Path, _sp are check.py's;
# _e2_retire_problems and _mac_headline_ok come from check_e2.py and check.py).  Every block pins its files by SHA-256 (a missing or edited file is a claim problem, never a traceback), recomputes what the
# page must say from the evidence files, and runs negative controls.
import csv as _csvB
import json as _jsonB
import e2bwire as _bw
import fresh_records as _FRB

_B_DIR = gen.HERE
_B_PINS_FILE = _B_DIR / "e2b_pins_19dec.json"


def _b_pin_problems(root, pins):
    ps = []
    for rel, sha in pins.items():
        fp = root / rel
        if not fp.is_file():
            ps.append(f"{rel} is missing: a pinned file of the wiring (E2b pins of 19 December 2026) must stay on file")
        elif _hl.sha256(fp.read_bytes()).hexdigest() != sha:
            ps.append(f"{rel} is not the pinned file (E2b pins of 19 December 2026; SHA-256 differs): the file must stay on file unedited")
    return ps


try:
    _B_PINS = _jsonB.loads(_B_PINS_FILE.read_text(encoding="utf-8")) if _B_PINS_FILE.exists() else {}
    if not (isinstance(_B_PINS, dict) and all(isinstance(_v, str) for _v in _B_PINS.values())):
        raise ValueError
except (OSError, ValueError):
    claim_problems.append("e2b_pins_19dec.json: unreadable")
    _B_PINS = {}
if not _B_PINS:
    claim_problems.append("e2b_pins_19dec.json: missing or empty: the E2b wiring files and the earlier evidence files are not pinned")
claim_problems += _b_pin_problems(_B_DIR, _B_PINS)
_B_NEED = ("e2b_retire_19dec.json", "setaside_add_e2b_19dec.json", "setaside_supersede_e2b_19dec.json", "e2b_maconly_19dec.json", "e2b_notes_19dec.json", "e2bwire.py", "check_e2b.py",
           "fits_mv_override_19dec.json", "records/setaside-evidence-19dec/rma-mv-optimizers/rma-mv-optimizer-rows.json",
           "records/setaside-evidence-19dec/maconly/optout-flips-e2b.tsv", "records/setaside-evidence-17dec/maconly/no-optout-coverage.json")
_B_NEED += tuple("records/setaside-evidence-19dec/" + _f for _f in _bw.NX_FILES + _bw.SC_FILES + _bw.PR_FILES)
for _f in _B_NEED:
    if _B_PINS and _f not in _B_PINS:
        claim_problems.append(f"e2b_pins_19dec.json does not pin {_f}")
# every file of the earlier evidence folders must be pinned here (E2's own pin file names none of them, so a missing anova identity file went unreported)
_b_unpinned = sorted(str(_p.relative_to(_B_DIR)) for _d in ("setaside-evidence-12dec", "setaside-evidence-14dec", "setaside-evidence-15dec", "setaside-evidence-16dec", "setaside-evidence-17dec", "setaside-evidence-19dec")
                     if (_B_DIR / "records" / _d).is_dir() for _p in (_B_DIR / "records" / _d).rglob("*") if _p.is_file() and str(_p.relative_to(_B_DIR)) not in _B_PINS) if _B_PINS else []
for _f in _b_unpinned[:10]:
    claim_problems.append(f"{_f}: an evidence file that e2b_pins_19dec.json does not pin")
_b_pin_ctl = []
with __import__("tempfile").TemporaryDirectory() as _emptyB:
    _b_pin_ctl.append(("every pinned file missing: one clean problem each", len(_b_pin_problems(Path(_emptyB), _B_PINS)) == len(_B_PINS) > 0))
_b_an = "records/setaside-evidence-16dec/anova-port-d6415bd8/anova-identity-d6415bd8.json"
_b_pin_ctl.append(("the anova identity file of 16 December is pinned", _b_an in _B_PINS))
_b_pin_ctl.append(("a pin with another digest is reported", bool(_b_pin_problems(_B_DIR, {_b_an: "0" * 64}))))
if not all(x[1] for x in _b_pin_ctl):
    claim_problems.append(f"negative control (E2b pins): {_b_pin_ctl}")
print(f"E2b pins: {len(_B_PINS)} files (wiring, records override, evidence folders of 12 to 19 December); not pinned: {len(_b_unpinned)}; controls {sum(x[1] for x in _b_pin_ctl)} of {len(_b_pin_ctl)}")

# ------------------------------------------------------------------------------------------------ the package values of the E2b evidence were computed at PORT_COMMIT
_b_diff = __import__("subprocess").run(["git", "-C", str(gen.HERE.parent), "diff", "--stat", _bw.PORT_COMMIT, "HEAD", "--", "src", "tests"], capture_output=True, text=True)
_b_dirty = __import__("subprocess").run(["git", "-C", str(gen.HERE.parent), "status", "--porcelain", "--", "src", "tests"], capture_output=True, text=True)
if _b_diff.returncode != 0:
    print(f"src/tests unchanged since {_bw.PORT_COMMIT}: SKIPPED (this checkout has no such commit or no git history)")
else:
    if _b_diff.stdout.strip() or _b_dirty.stdout.strip():
        claim_problems.append(f"E2b entries measured at {_bw.PORT_COMMIT}, but src or tests differ at the build commit or in the worktree: rerun the evidence")
    print(f"git diff {_bw.PORT_COMMIT} HEAD -- src tests: {'empty' if not _b_diff.stdout.strip() else 'NOT EMPTY'}; worktree of src and tests: {'clean' if not _b_dirty.stdout.strip() else 'NOT CLEAN'}")

# ------------------------------------------------------------------------------------------------ retired groups p_profile, p_llplot
_b_ret_ctl = []
if gen.E2B_RETIRE_BAD:
    claim_problems.append(f"e2b_retire_19dec.json: unreadable: {gen.E2B_RETIRE_BAD}")
if gen.E2B_RETIRE:
    claim_problems += _e2_retire_problems(gen.E2B_RETIRE, gen.ASSIGN, gen.RETIRED, gen.REC)
    if {k: (v.get("names"), v.get("replaced_by")) for k, v in gen.E2B_RETIRE.items()} != {"p_profile": (["plot_profile"], ["profmat_plot_profile"]), "p_llplot": (["llplot"], ["plotdat_llplot"])}:
        claim_problems.append(f"e2b_retire_19dec.json: the retired groups are not exactly p_profile (plot_profile) and p_llplot (llplot): {sorted(gen.E2B_RETIRE)}")
    for _g, _n, _k, _c in (("p_profile", "plot_profile", "profmat_plot_profile", 260), ("p_llplot", "llplot", "plotdat_llplot", 53)):
        if gen.STRUCT.get(_k, {}).get("cases") != _c:
            claim_problems.append(f"retired group {_g}: the replacing group {_k} does not hold the {_c} cases the ruling names")
    _b_ret_ctl.append(("unchanged file accepted", not _e2_retire_problems(gen.E2B_RETIRE, gen.ASSIGN, gen.RETIRED, gen.REC)))
    _b_ret_ctl.append(("group still live", bool(_e2_retire_problems(gen.E2B_RETIRE, gen.ASSIGN, {k: v for k, v in gen.RETIRED.items() if k != "p_llplot"}, gen.REC))))
    _b_ret_ctl.append(("name still pointing at the retired group", bool(_e2_retire_problems(gen.E2B_RETIRE, {**gen.ASSIGN, "llplot": (gen.ASSIGN["llplot"][0], ["p_llplot"] + gen.ASSIGN["llplot"][1], None)}, gen.RETIRED, gen.REC))))
    _b_ret_ctl.append(("name left without a replacing group", bool(_e2_retire_problems(gen.E2B_RETIRE, {**gen.ASSIGN, "plot_profile": (gen.ASSIGN["plot_profile"][0], ["profmat_profile"], None)}, gen.RETIRED, gen.REC))))
else:
    claim_problems.append("e2b_retire_19dec.json: no group retired (the file is missing or unreadable)")
if not _b_ret_ctl or not all(x[1] for x in _b_ret_ctl):
    claim_problems.append(f"negative control (E2b retired groups): {_b_ret_ctl}")
print(f"E2b retired lane-report groups: {len(gen.E2B_RETIRE)}; negative controls {sum(x[1] for x in _b_ret_ctl)} of {len(_b_ret_ctl)}")

# ------------------------------------------------------------------------------------------------ set-aside entries under R1 (plot_selmodel 6, profile 1)
_b_n = 0
_b_unprinted = []
if gen.E2B_MISSING:
    claim_problems.append(f"E2b set-aside entries: evidence files missing: {gen.E2B_MISSING}")
_b_json = gen._jload(gen.SETASIDE_ADD_E2B_FILE) if gen.SETASIDE_ADD_E2B_FILE.exists() else {}
if not isinstance(_b_json, dict) or {_n: {_k: sorted(x.get("case") for x in _v) for _k, _v in (_w.get("cases") or {}).items()} for _n, _w in _b_json.items() if isinstance(_w, dict)} != _bw.EXPECT:
    claim_problems.append("setaside_add_e2b_19dec.json: the entries are not exactly the six negexp cases of plot_selmodel and the one case of profile")
    _b_json = {}
for _n, _w in sorted(_b_json.items()):
    _pg = (ROOT / "reference" / f"{stem[_n]}.html").read_text(encoding="utf-8")
    _listed = {_html.unescape(m_.group(1)) for m_ in _re.finditer(r'<li class="setaside-case" data-rule="R1" data-case="([^"]+)">', _pg)}
    _meas = gen.name_display(_n).startswith("Measured")
    for _k, _its in _w["cases"].items():
        for _it in _its:
            _b_n += 1
            for _pr in _bw.entry_problems(_it):
                claim_problems.append(f"E2b entry {_n}/{_k}/{_it['case']}: {_pr}")
            if _it["case"] not in ((gen.FRESH.get(_k) or {}).get("failed_ids") or []):
                claim_problems.append(f"E2b entry {_n}/{_k}/{_it['case']}: not a failing case of the record read now")
            if (_n, _k, _it["case"]) not in gen.SETASIDE_ADDED_E2B:
                claim_problems.append(f"E2b entry {_n}/{_k}/{_it['case']}: gen.py did not take the entry")
            if _meas:
                if _it["case"] not in _listed:
                    claim_problems.append(f"E2b entry {_n}/{_k}/{_it['case']}: the page does not list the case as set aside under R1")
                if _html.escape(gen.local_commits(_it["note"]), quote=False) not in _pg and gen.local_commits(_it["note"]) not in _html.unescape(_pg):
                    claim_problems.append(f"E2b entry {_n}/{_k}/{_it['case']}: the page does not print the note")
            else:
                _b_unprinted.append(f"{_n}: {_it['case']}")
# plot_selmodel must be Measured with exactly its six failing cases set aside; profile is wired but stays Partly while its argument-sweep group has rows that were not run (a label must not be stronger than its records)
if _b_json:
    if gen.name_display("plot_selmodel") != "Measured, 6 cases set aside":
        claim_problems.append(f"plot_selmodel: expected 'Measured, 6 cases set aside', the build says {gen.name_display('plot_selmodel')!r}")
    if gen.name_display("profile").startswith("Measured") and gen.REC_STATUS["argsweep_profile_fresh"][0] not in ("measured", "mk"):
        claim_problems.append("profile reads Measured although its argument-sweep group is not Measured")
_b_ctl = []
if _b_json and not gen.E2B_MISSING:
    _R, _err, _P, _S = _bw.nx_load()
    _c0 = "sel/negexp/wald"
    _it0 = _bw.entry(_c0)
    _b_ctl.append(("negexp: unchanged entry accepted", not _bw.entry_problems(_it0)))
    _b_ctl.append(("negexp: changed figure", bool(_bw.entry_problems(dict(_it0, note=_it0["note"].replace("smallest move/gap 1.", "smallest move/gap 2."))))))
    _b_ctl.append(("negexp: added sentence", bool(_bw.entry_problems(dict(_it0, note=_it0["note"] + " This is certainly R's fault.")))))
    _b_ctl.append(("negexp: wrong rule R2", bool(_bw.entry_problems(dict(_it0, rule="R2")))))
    _b_ctl.append(("case without a guard", bool(_bw.entry_problems(dict(_it0, case="sel/negexp/default")))))
    _Rb = {c_: {s_: list(v_) for s_, v_ in d_.items()} for c_, d_ in _R.items()}
    for s_ in range(1, 21):
        _Rb[_c0][s_] = list(_R[_c0][0])
    _b_ctl.append(("negexp: R does not move and is never NA", not _bw.nx_guard(_c0, (_Rb, _err, _P, _S))))
    _Rn = {c_: {s_: list(v_) for s_, v_ in d_.items()} for c_, d_ in _R.items()}
    for s_ in range(1, 21):
        _Rn[_c0][s_][21] = _R[_c0][0][21] + (s_ - 10) * 1e-10
    _b_ctl.append(("negexp: one element with a move below the gap", not _bw.nx_guard(_c0, (_Rn, _err, _P, _S))))
    _R19 = {c_: {s_: v_ for s_, v_ in d_.items() if s_ != 20} for c_, d_ in _R.items()}
    _b_ctl.append(("negexp: only 19 seeds on file", not _bw.nx_guard(_c0, (_R19, _err, _P, _S))))
    _R0 = {c_: dict(d_) for c_, d_ in _R.items()}; _R0[_c0][0] = [x_ * (1 + 1e-9) for x_ in _R[_c0][0]]
    _b_ctl.append(("negexp: seed 0 differs from the stored value", not _bw.nx_guard(_c0, (_R0, _err, _P, _S))))
    _Pn = {"lane": {c_: list(v_) for c_, v_ in _P["lane"].items()}, "r17": _P["r17"]}; _Pn["lane"][_c0] = list(_S[_c0])
    _b_ctl.append(("negexp: no gap", not _bw.nx_guard(_c0, (_R, _err, _Pn, _S))))
    _b_ctl.append(("negexp: an ERROR row on file", not _bw.nx_guard(_c0, (_R, 1, _P, _S))))
    _sR, _serr, _sP, _sS = _bw.sc_load()
    _s0 = _bw.SC_CASES[0]
    _b_ctl.append(("scale: unchanged entry accepted", not _bw.entry_problems(_bw.entry(_s0))))
    _sRb = {c_: {s_: dict(_sR[c_][0]) if s_ else dict(v_) for s_, v_ in d_.items()} for c_, d_ in _sR.items()}
    _b_ctl.append(("scale: R does not move and is never NA", not _bw.sc_guard(_s0, (_sRb, _serr, _sP, _sS))))
    _sR0 = {c_: {s_: ({e_: x_ * (1 + 1e-9) for e_, x_ in v_.items()} if s_ == 0 else v_) for s_, v_ in d_.items()} for c_, d_ in _sR.items()}
    _b_ctl.append(("scale: seed 0 differs from the stored value", not _bw.sc_guard(_s0, (_sR0, _serr, _sP, _sS))))
    _sPn = {"lane": {c_: dict(_sS[c_]) for c_ in _sS}, "r17": _sP["r17"]}
    _b_ctl.append(("scale: no gap", not _bw.sc_guard(_s0, (_sR, _serr, _sPn, _sS))))
    _b_ctl.append(("scale: changed figure", bool(_bw.entry_problems(dict(_bw.entry(_s0), note=_bw.entry(_s0)["note"].replace("at 10 of", "at 9 of"))))))
    _pR, _pP = _bw.pr_load()
    _pit = _bw.entry(_bw.PR_CASE)
    _b_ctl.append(("profile: unchanged entry accepted", not _bw.entry_problems(_pit)))
    _b_ctl.append(("profile: changed figure", bool(_bw.entry_problems(dict(_pit, note=_pit["note"].replace("at 8 of", "at 7 of"))))))
    _pRb = {s_: (dict(_pR[0]) if s_ not in ("stored", 0) else dict(v_)) for s_, v_ in _pR.items()}
    _b_ctl.append(("profile: R does not move and is never NA", not _bw.pr_guard((_pRb, _pP))))
    _pR0 = {s_: ({e_: x_ * (1 + 1e-9) for e_, x_ in v_.items()} if s_ == 0 else v_) for s_, v_ in _pR.items()}
    _b_ctl.append(("profile: seed 0 differs from the stored value", not _bw.pr_guard((_pR0, _pP))))
    _b_ctl.append(("profile: no gap", not _bw.pr_guard((_pR, dict(_pR["stored"])))))
    _b_ctl.append(("profile: a seed missing", not _bw.pr_guard(({s_: v_ for s_, v_ in _pR.items() if s_ != 7}, _pP))))
if not (_b_ctl and all(x[1] for x in _b_ctl)):
    claim_problems.append(f"negative control (E2b set-aside entries): {_b_ctl}")
print(f"E2b set-aside entries under R1 (plot_selmodel 6, profile 1): {_b_n}; negative controls {sum(x[1] for x in _b_ctl)} of {len(_b_ctl)}; wired but not printed because the name is not Measured: {_b_unprinted or 'none'}")

# ------------------------------------------------------------------------------------------------ superseded figures of the selmodel confint entries (the old gap 0.0557)
_b_sup_n = 0
_b_sup_json = gen._jload(gen.SETASIDE_SUPERSEDE_E2B_FILE) if gen.SETASIDE_SUPERSEDE_E2B_FILE.exists() else {}
_b_sup_have = {(_n, _k, _it.get("case")): _it for _n, _w in (_b_sup_json.items() if isinstance(_b_sup_json, dict) else ()) if isinstance(_w, dict) for _k, _its in (_w.get("cases") or {}).items() for _it in _its}
if set(_b_sup_have) != set(_bw.SUP) or set(gen.SETASIDE_SUPERSEDED_E2B) != set(_bw.SUP):
    claim_problems.append("setaside_supersede_e2b_19dec.json: the entries are not exactly the three selmodel confint entries that carried the old gap, or gen.py did not take them")
for _key, _it in sorted(_b_sup_have.items()):
    if _key not in _bw.SUP:
        continue
    _b_sup_n += 1
    for _pr in _bw.sup_problems(_key, _it):
        claim_problems.append(f"superseding entry {_key}: {_pr}")
    _pg = (ROOT / "reference" / f"{stem[_key[0]]}.html").read_text(encoding="utf-8")
    _pgt = _html.unescape(_pg)
    if _html.escape(gen.local_commits(_it["note"]), quote=False) not in _pg and gen.local_commits(_it["note"]) not in _pgt:
        claim_problems.append(f"superseding entry {_key}: the page does not print the note")
    if _bw.SUP_OLD in _pgt or "gap 0.0557" in _pgt:
        claim_problems.append(f"reference/{_key[0]}: the page still prints the old gap 0.0557 of the selmodel confint case")
_b_sup_ctl = []
if _b_sup_have and len(_b_sup_have) == 3:
    _k0 = next(iter(_bw.SUP))
    _e0 = _bw.sup_entry(_k0)
    _b_sup_ctl.append(("unchanged entry accepted", not _bw.sup_problems(_k0, _e0)))
    _b_sup_ctl.append(("old gap put back", bool(_bw.sup_problems(_k0, dict(_e0, note=_e0["note"].replace("a gap of 8.6e-05", "a gap of 0.0557"))))))
    _b_sup_ctl.append(("wrong rule", bool(_bw.sup_problems(_k0, dict(_e0, rule="R2")))))
    _b_sup_ctl.append(("an entry of another case", bool(_bw.sup_problems(("confint", "profmat_confint", "csel/bcg-beta/all/print"), _e0))))
    with __import__("tempfile").TemporaryDirectory() as _tdB:
        _tr = Path(_tdB) / "r1.tsv"
        _tr.write_text("\n".join(l_ if not l_.split("\t")[0].isdigit() or l_.split("\t")[0] == "0" or l_.split("\t")[1] != "random[3]" else "\t".join([l_.split("\t")[0], "random[3]", "3.76946757330024", ""])
                                 for l_ in _bw.SUP_R1.read_text(encoding="utf-8").split("\n")), encoding="utf-8")
        _b_sup_ctl.append(("R does not move and is never NA", not _bw.sup_guard(_k0, r1=_tr)))
if not (_b_sup_ctl and all(x[1] for x in _b_sup_ctl)):
    claim_problems.append(f"negative control (E2b superseding entries): {_b_sup_ctl}")
print(f"E2b superseding entries (selmodel confint, gap 8.6e-05 in place of the old 0.0557): {_b_sup_n}; negative controls {sum(x[1] for x in _b_sup_ctl)} of {len(_b_sup_ctl)}")

# ------------------------------------------------------------------------------------------------ Mac-only notice of the names that became Measured in E2b, and the limits of the opt-out rerun
_b_mac_ctl = []
if gen.E2B_MAC_BAD:
    claim_problems.append(f"e2b_maconly_19dec.json: unreadable: {gen.E2B_MAC_BAD}")
_B_MAC_TSV = _B_DIR / "records" / "setaside-evidence-19dec" / "maconly" / "optout-flips-e2b.tsv"
_B_NEW = ("llplot", "plot_profile", "plot_selmodel", "profile")


def _b_mac_rows():
    try:
        with _B_MAC_TSV.open(encoding="utf-8") as fh:
            return list(_csvB.DictReader(fh, delimiter="\t"))
    except (OSError, UnicodeDecodeError, _csvB.Error):
        return None


def _b_mac_problems(names, rows, assign, measured):
    """The names of the file must be exactly the Measured names of _B_NEW with a row of the opt-out table whose group fails a case only with the defaults off; every live group of such a name must have a row."""
    if rows is None:
        return ["optout-flips-e2b.tsv missing or unreadable"]
    ps, flip, seen = [], {}, {}
    for r in rows:
        try:
            seen.setdefault(r["name"], set()).add(r["group"])
            if r["optout_run"] == "run" and int(r["failed_optout_only"]) > 0:
                flip.setdefault(r["name"], []).append(r["group"])
        except (KeyError, ValueError):
            ps.append("optout-flips-e2b.tsv: a row has no usable counts")
    for n in _B_NEW:
        if n in assign and set(assign[n][1]) != seen.get(n, set()):
            ps.append(f"{n}: the opt-out table does not have one row for each of its groups")
    want = {n for n in flip if n in measured}
    for n in sorted(want - set(names)):
        ps.append(f"{n}: Measured, and a comparison behind its label passes only with a Mac default (groups {flip[n]}), but the name is not in e2b_maconly_19dec.json")
    for n in sorted(set(names) - want):
        ps.append(f"{n}: listed in e2b_maconly_19dec.json but it is not a Measured name whose group depends on a Mac default")
    for n, v in names.items():
        if n in flip and set(v["groups"]) != set(flip[n]):
            ps.append(f"{n}: its groups in the file differ from the groups of the opt-out table")
    return ps


_b_rows = _b_mac_rows()
_b_meas = {n for n in _B_NEW if gen.name_display(n).startswith("Measured")}
claim_problems += [f"Mac-only (E2b): {p_}" for p_ in _b_mac_problems(gen.E2B_MAC, _b_rows, gen.ASSIGN, _b_meas)]
for _n in gen.E2B_MAC:
    _t = (ROOT / "reference" / f"{stem[_n]}.html").read_text(encoding="utf-8")
    if _n not in gen.MAC_ONLY_NAMES or not _mac_headline_ok(_t):
        claim_problems.append(f"reference/{_n}: Mac-only notice or its headline line missing")
    _must = gen.mac_only_e2_text(_n)
    if _html.escape(_must, quote=False) not in _t and _must not in _html.unescape(_t):
        claim_problems.append(f"reference/{_n}: the page does not carry the text of the Mac-only notice (paths {gen.E2B_MAC[_n]['paths']})")
if _b_rows is not None and gen.E2B_MAC:
    _b_mac_ctl.append(("file and table agree", not _b_mac_problems(gen.E2B_MAC, _b_rows, gen.ASSIGN, _b_meas)))
    _b_mac_ctl.append(("a name removed from the file is found", bool(_b_mac_problems({}, _b_rows, gen.ASSIGN, _b_meas))))
    _b_mac_ctl.append(("a name added that depends on no default is found", bool(_b_mac_problems({**gen.E2B_MAC, "llplot": {"paths": ["rma_uni"], "groups": ["plotdat_llplot"]}}, _b_rows, gen.ASSIGN, _b_meas))))
    _b_mac_ctl.append(("a name that is not Measured may not be listed", bool(_b_mac_problems({**gen.E2B_MAC, "profile": {"paths": ["rma_uni", "rma_mv"], "groups": ["profmat_profile", "profile"]}}, _b_rows, gen.ASSIGN, _b_meas - {"profile"}))))
    _b_mac_ctl.append(("a table row removed is found", bool(_b_mac_problems(gen.E2B_MAC, [r for r in _b_rows if r["name"] != "plot_profile"], gen.ASSIGN, _b_meas))))
if not (_b_mac_ctl and all(x[1] for x in _b_mac_ctl)):
    claim_problems.append(f"negative control (E2b Mac-only): {_b_mac_ctl}")
# the limits of the opt-out rerun must be on the site: the three switches set together (every page with an E2 or E2b notice, and Verification), the groups and names without an opt-out run (Verification)
_b_lim = gen.optout_limits_text()
_b_ver = " ".join(_html.unescape(_re.sub(r"<[^>]+>", " ", (ROOT / "verification.html").read_text(encoding="utf-8"))).split())
if gen.NO_OPTOUT is None or not _b_lim:
    claim_problems.append("opt-out limits: records/setaside-evidence-17dec/maconly/no-optout-coverage.json is missing or unreadable")
else:
    if gen.NO_OPTOUT != (129, 157, True):
        claim_problems.append(f"opt-out limits: the file no longer gives 129 groups and 157 names with emmprep and reporter among them: {gen.NO_OPTOUT}")
    if " ".join(_b_lim.split()) not in _b_ver:
        claim_problems.append("verification.html does not state the limits of the opt-out rerun (three switches together; groups and names without an opt-out run)")
_b_tog = [n for n in gen.MAC_E2_ALL if gen.OPTOUT_TOGETHER not in " ".join(_html.unescape(_re.sub(r"<[^>]+>", " ", (ROOT / "reference" / f"{stem[n]}.html").read_text(encoding="utf-8"))).split())]
if _b_tog:
    claim_problems.append(f"Mac-only notice without the sentence that the three switches were set together: {_b_tog[:8]}")
print(f"E2b Mac-only names: {sorted(gen.E2B_MAC)}; negative controls {sum(x[1] for x in _b_mac_ctl)} of {len(_b_mac_ctl)}; opt-out limits on the Verification page: {gen.NO_OPTOUT}; notices with the 'set together' sentence: {len(gen.MAC_E2_ALL) - len(_b_tog)} of {len(gen.MAC_E2_ALL)}")

# ------------------------------------------------------------------------------------------------ notes of 19 December (llplot wide R2, plot_profile, plot_selmodel)
if gen.E2B_NOTES_BAD:
    claim_problems.append(f"e2b_notes_19dec.json: unreadable: {gen.E2B_NOTES_BAD}")
if set(gen.E2B_NOTES) != {"llplot", "plot_profile", "plot_selmodel"}:
    claim_problems.append(f"e2b_notes_19dec.json: the notes are not exactly those of llplot, plot_profile and plot_selmodel: {sorted(gen.E2B_NOTES)}")
for _n, _tx in gen.E2B_NOTES.items():
    _pg = (ROOT / "reference" / f"{stem[_n]}.html").read_text(encoding="utf-8")
    if _html.escape(_tx, quote=False) not in _pg and _tx not in _html.unescape(_pg):
        claim_problems.append(f"reference/{_n}: the page does not print the note of 19 December 2026")
# llplot: the note says 15 OR cases and 2 GEN cases, each wired R2 in the plot-data group; the label must rest on exactly these
_b_ll = {x["case"]: x["rule"] for x in ((gen.SETASIDE_WIRE.get("llplot") or {}).get("cases") or {}).get("plotdat_llplot", [])}
_b_llf = sorted((gen.FRESH.get("plotdat_llplot") or {}).get("failed_ids") or [])
if (sorted(_b_ll) != _b_llf or set(_b_ll.values()) != {"R2"} or sum(c.startswith("llplot/OR/") for c in _b_ll) != 15 or sum(c.startswith("llplot/GEN/subset-logical") for c in _b_ll) != 2
        or gen.name_display("llplot") != "Measured, 17 cases set aside" or gen.ASSIGN["llplot"][1] != ["plotdat_llplot"]):
    claim_problems.append(f"llplot: the label is not 'Measured, 17 cases set aside' on 15 odds-ratio and 2 GEN cases under R2 in the plot-data group alone ({gen.name_display('llplot')!r})")
if gen.name_display("plot_profile") != "Measured" or gen.ASSIGN["plot_profile"][1] != ["profmat_plot_profile"]:
    claim_problems.append(f"plot_profile: expected Measured on the group profmat_plot_profile alone ({gen.name_display('plot_profile')!r})")
# plot_selmodel: the note says four cases matched with the Mac defaults off (the two scale cases did not), and that the package has no failing element on the 17-digit data for all six
_b_psrow = [r for r in (_b_rows or []) if r.get("name") == "plot_selmodel" and r.get("group") == "prd_plot_selmodel_fresh"]
if (len(_b_psrow) != 1 or sorted(_b_psrow[0]["ids_default_only"].split(";")) != sorted(_bw.NX_CASES) or _b_psrow[0]["failed_optout_only"] != "0"
        or (not gen.E2B_MISSING and (any(_bw.nx_figures(c)["r17bad"] != 0 for c in _bw.NX_CASES) or any(_bw.sc_figures(c)["r17bad"] != 0 for c in _bw.SC_CASES)))):
    claim_problems.append("plot_selmodel: the note of 19 December 2026 does not follow from the opt-out table and the 17-digit rows")
print(f"E2b notes on pages: {sorted(gen.E2B_NOTES)}; llplot {gen.name_display('llplot')!r}; plot_profile {gen.name_display('plot_profile')!r}; plot_selmodel {gen.name_display('plot_selmodel')!r}; profile {gen.name_display('profile')!r}")

# ------------------------------------------------------------------------------------------------ rma_mv: the 14 optimiser rows are a new live-R run with dfoptim
_b_mv = (ROOT / "reference" / f"{stem['rma_mv']}.html").read_text(encoding="utf-8")
_b_mvt = " ".join(_html.unescape(_re.sub(r"<[^>]+>", " ", _b_mv)).split())
_b_lim_t = " ".join(_html.unescape(_re.sub(r"<[^>]+>", " ", (ROOT / "limitations.html").read_text(encoding="utf-8"))).split())
if _FRB.FITS_MV_BAD:
    claim_problems.append(f"rma_mv optimiser rows: the override of record-e2-fits.json could not be used: {_FRB.FITS_MV_BAD}")
else:
    try:
        _b_note, _b_who = _FRB.fits_mv_override_text()
    except (OSError, ValueError, KeyError, TypeError) as _bx:
        _b_note = _b_who = None
        claim_problems.append(f"rma_mv optimiser rows: override or evidence file unusable: {type(_bx).__name__}: {_bx}")
    if _b_note and (" ".join(_b_note.split()) not in _b_mvt or _b_who.strip("; ") not in _b_mvt):
        claim_problems.append("reference/rma_mv: the page does not say that the 14 optimiser cases use a new live-R run with dfoptim")
if _FRB.FITS_MV_OLD_NOTE in _b_mvt or "dfoptim, which is not installed" in _b_mvt:
    claim_problems.append("reference/rma_mv: the page still says dfoptim is not installed")
for _old in ("The dfoptim optimisers (hjk, nmk, mads) and lbfgsb3c", "Not translated: nlm, ucminf, nloptr"):
    if _old in _b_lim_t:
        claim_problems.append(f"limitations.html still carries the sentence from before the optimiser translations: {_old!r}")
if not _re.search(r"hjk, nmk and mads \(dfoptim\)[^.]*translated", _b_lim_t):
    claim_problems.append("limitations.html does not say that hjk, nmk and mads are translated")
print(f"rma_mv optimiser rows: override {'used' if not _FRB.FITS_MV_BAD else 'NOT used'}; old sentences on rma_mv and limitations pages: checked")

# ------------------------------------------------------------------------------------------------ site-wide wording: commits, ref names
_B_SHA = _re.compile(r"(?<![\w.#/=-])(?=[0-9a-f]*\d)(?=[0-9a-f]*[a-f])[0-9a-f]{7,40}(?![\w-])")
_B_SHA_PUBLIC = {"0031b3e", "0031b3ea9d76a38fde69961af957a3fe16f40c1a", "5cf9b29dbc13"}     # R metafor's own pinned public commit (short and full) and the SHA-256 prefix of its _pkgdown.yml
_B_REF = _re.compile(r"\b(?:py|jl|julia)-(?:e\d[a-z]?|cmel|dfo|nlopt|nlm|l\d|merge-[a-z]|rmals(?:-s\d)?|sel|optmv|mvopt|ranef|forest|r21|vif\d?|ucminf|optports|negexp|hettest-vif|road100|lanes)-\d\ddec\b|\bcombined-\d\ddec(?:-[a-z])?\b|\bgit (?:branch|worktree|ref)\b")


def _b_text(h):
    return " ".join(_html.unescape(_re.sub(r"<[^>]+>", " ", _re.sub(r"(?s)<(script|style)\b.*?</\1>", " ", h))).split())


def _b_wording_problems(text):
    """Problems of one page's visible text: 'local git ...' doubles, a commit id that is not introduced as a local commit, the name of a local ref."""
    ps = []
    if "local git local commit" in text or "local git commit" in text or "local local commit" in text:
        ps.append("reads 'local git (local) commit'")
    for m in _B_SHA.finditer(text):
        if m.group(0) in _B_SHA_PUBLIC or text[max(0, m.start() - 13):m.start()] == "local commit ":
            continue
        ps.append(f"commit id {m.group(0)} is not introduced as 'local commit'")
    for m in _B_REF.finditer(text):
        ps.append(f"names a local ref or branch: {m.group(0)}")
    return ps


_b_word = {}
_b_pages = sorted(ROOT.rglob("*.html"))
for _p in _b_pages:
    _ps = _b_wording_problems(_b_text(_p.read_text(encoding="utf-8")))
    if _ps:
        _b_word[str(_p.relative_to(ROOT))] = _ps
for _pg_, _ps in sorted(_b_word.items())[:12]:
    claim_problems.append(f"{_pg_}: {len(_ps)} wording problem(s), first: {_ps[0]}")
if len(_b_word) > 12:
    claim_problems.append(f"wording problems on {len(_b_word)} pages in all")
_b_s = _b_text((ROOT / "reference" / f"{stem['rma_mv']}.html").read_text(encoding="utf-8"))
_b_word_ctl = [("unedited page accepted", not _b_wording_problems(_b_s)),
               ("an unmarked commit id added to a page is found", bool(_b_wording_problems(_b_s + " The fix is in a1b2c3d4."))),
               ("a commit id marked 'commit' only is found", bool(_b_wording_problems(_b_s + " See commit 9f8e7d6c."))),
               ("a commit id introduced as a local commit is accepted", not _b_wording_problems(_b_s + " See local commit 9f8e7d6c.")),
               ("'local git local commit' is found", bool(_b_wording_problems(_b_s + " at local git local commit 72925641"))),
               ("a branch name is found", bool(_b_wording_problems(_b_s + " comparison folder py-e2-16dec/suite/fits"))),
               ("a new ref name is found", bool(_b_wording_problems(_b_s + " built from py-e2b-19dec"))),
               ("R's own pinned commit is accepted", not _b_wording_problems(_b_s + " (pinned commit 0031b3e)"))]
if not all(x[1] for x in _b_word_ctl):
    claim_problems.append(f"negative control (site wording): {_b_word_ctl}")
print(f"site wording (commit ids introduced as local commits, no 'local git local commit', no ref or branch name): {len(_b_pages)} pages, {len(_b_word)} with a problem; controls {sum(x[1] for x in _b_word_ctl)} of {len(_b_word_ctl)}")
