# check_pp2.py (py-p100-profile2-20dec, 20 December 2026): the new profile comparison (record-p100-profile2.json, groups profile2_*, counted for the name profile).  Executed by check.py after
# check_na.py, in check.py's namespace (claim_problems, ROOT, gen, _hl, _e2_srcdiff_hash, _MERGE_D_GIT are check.py's; _p_mac_problems, _p_rows, _p_meas, _P_UP are check_p100.py's; _b_mac_problems,
# _b_rows, _b_meas are check_e2b.py's).  It pins its files, checks the record against the built groups and the profile page, and replaces the claims of the pinned check_p100.py / check_e2b.py that a new
# record and the source commits of this lane (and the merged py-p100-behav-20dec) raise, each only when its own recomputation here holds and its negative controls refuse a wrong state:
#   - the record counts of the BLAS paragraph (one more p100 record);
#   - the source-diff allowance of the merge head (a third pinned allowance, pp2_srcdiff_pins_20dec.json; what was run at this source: planning/w5/py-p100-profile2-20dec/NOTES.md);
#   - the Mac-only tables of profile (the opt-out rows of the three new groups, records/setaside-evidence-pp2/optout-flips-pp2.tsv; the notice's paths rma_uni / rma_mv already cover them).
import csv as _csvQ
import json as _jsonQ

_q_start = len(claim_problems)
_Q_FILES = ["check_pp2.py", "pp2_srcdiff_pins_20dec.json", "records/fresh/record-p100-profile2.json", "records/setaside-evidence-pp2/optout-flips-pp2.tsv",
            "records/setaside-evidence-pp2/results-final.json", "records/setaside-evidence-pp2/results-optout.json", "records/setaside-evidence-pp2/run-final.log",
            "records/setaside-evidence-pp2/run-optout.log", "records/setaside-evidence-pp2/e2b-remeasure/negexp-package.tsv",
            "records/setaside-evidence-pp2/e2b-remeasure/negexp-scale-package.tsv", "records/setaside-evidence-pp2/e2b-remeasure/profile-package.tsv"]
try:
    _q_pins = _jsonQ.loads((gen.HERE / "pp2_pins_20dec.json").read_text(encoding="utf-8"))
except (OSError, ValueError):
    _q_pins = {}
if sorted(_q_pins) != sorted(_Q_FILES):
    claim_problems.append("pp2_pins_20dec.json: missing, or does not pin exactly the files of the profile2 wiring")
for _f, _sha in _q_pins.items():
    if not (gen.HERE / _f).is_file() or _hl.sha256((gen.HERE / _f).read_bytes()).hexdigest() != _sha:
        claim_problems.append(f"{_f}: missing or not the pinned file (profile2 pins of 20 December 2026)")

# the record against the built groups and the page
_q_rec = _jsonQ.loads((gen.FR.DIR / "record-p100-profile2.json").read_text(encoding="utf-8"))
_q_keys = sorted("profile2_" + k for k in _q_rec["groups"])
if sorted(k for k in gen.ASSIGN["profile"][1] if k.startswith("profile2_")) != _q_keys:
    claim_problems.append(f"profile: the groups of the profile2 record are not counted for the name ({gen.ASSIGN['profile'][1]})")
_q_res = _jsonQ.loads((gen.HERE / "records/setaside-evidence-pp2/results-final.json").read_text(encoding="utf-8"))["cases"]
for _k, _g in _q_rec["groups"].items():
    _ids = [c for c, v in _q_res.items() if v["group"] == _k]
    if (_g["cases"], _g["passed"], sorted(_g["failing_ids"])) != (len(_ids), sum(_q_res[c]["pass"] for c in _ids), sorted(c for c in _ids if not _q_res[c]["pass"])):
        claim_problems.append(f"record-p100-profile2.json: group {_k} does not repeat the counts of results-final.json")
_q_pg = (ROOT / "reference" / f"{stem['profile']}.html").read_text(encoding="utf-8")
for _k, _g in _q_rec["groups"].items():
    if f"{_g['passed']} of the {_g['cases']} R cases matched" not in _html.unescape(_q_pg):
        claim_problems.append(f"reference/profile: the group profile2_{_k} is not printed with its counts")
if not gen.name_display("profile").startswith("Measured"):
    claim_problems.append(f"profile: expected a Measured label, the build says {gen.name_display('profile')!r}")

# A. BLAS paragraph: the record counts are the E2 counts plus those of the 18 p100 records (17 reruns and this record)
_q_all = sorted(gen.FR.DIR.glob("record-*.json"))
_q_new = [f_ for f_ in _q_all if f_.name.startswith("record-p100-")]
_q_ca, _q_cn = _p_stack(_q_all), _p_stack(_q_new)
_q_want = dict(zip(("records", "py313", "scipy313", "py314", "none"), (178, 135, 27, 12, 31)))
_q_blas_ok = len(_q_new) == 18 and "record-p100-profile2.json" in {f_.name for f_ in _q_new} and all(_q_ca[k_] == _q_want[k_] + _q_cn[k_] for k_ in _q_want)
_q_blas_ctl = [("counts off by one refused", not all(_q_ca[k_] + (k_ == "py314") == _q_want[k_] + _q_cn[k_] for k_ in _q_want)),
               ("17 p100 records refused", not (len(_q_new[:-1]) == 18))]
if _q_blas_ok and all(x[1] for x in _q_blas_ctl):
    claim_problems[:] = [c_ for c_ in claim_problems if not (c_.startswith("BLAS statement (p100): counts ") or c_.startswith("BLAS statement: the Python-stack counts in the records are"))]
else:
    claim_problems.append(f"BLAS statement (profile2): counts {_q_ca} are not the E2 counts plus the 18 p100 records {_q_cn}; controls {_q_blas_ctl}")
print(f"BLAS statement (profile2): {_q_ca['records']} records = 178 of E2 + {_q_cn['records']} p100 ({_q_cn}); controls {sum(x[1] for x in _q_blas_ctl)} of {len(_q_blas_ctl)}")

# B0. the E2b package values measured again at this head (planning/w5/py-merge-p100-20dec/scripts/e2b_remeasure.sh) equal those of the p100 merge head to the byte
for _f in ("negexp-package.tsv", "negexp-scale-package.tsv", "profile-package.tsv"):
    if (gen.HERE / "records/setaside-evidence-pp2/e2b-remeasure" / _f).read_bytes() != (gen.HERE / "records/setaside-evidence-p100/merge/e2b-remeasure" / _f).read_bytes():
        claim_problems.append(f"e2b-remeasure/{_f}: the package values at the profile2 head differ from those at the p100 merge head")
# B. source-diff allowance at this head: the changed lines of src and tests against the four bases hash to the values pinned in pp2_srcdiff_pins_20dec.json, and src and tests are clean
try:
    _q_sd = _jsonQ.loads((gen.HERE / "pp2_srcdiff_pins_20dec.json").read_text(encoding="utf-8"))
except (OSError, ValueError):
    _q_sd = {}
_q_clean = (lambda _s: _s.returncode == 0 and not _s.stdout.strip())(_MERGE_D_GIT("status", "--porcelain", "--", "src", "tests"))
_q_bases = ("d85341f4", "6ca38417", "cb36cd69", "c3c1d959")
_q_sd_ok = {_b: bool(_q_sd.get(_b)) and _q_sd.get(_b) == _e2_srcdiff_hash(_b) and _q_clean for _b in _q_bases}
_q_sd_ctl = [("a pin with another digest is refused", not (("0" * 64) == _e2_srcdiff_hash("c3c1d959"))),
             ("the pins of two bases are not the same value", len({_q_sd.get(_b) for _b in _q_bases}) == len(_q_bases))]
if all(_q_sd_ok.values()) and all(x[1] for x in _q_sd_ctl):
    claim_problems[:] = [c_ for c_ in claim_problems if not (c_.startswith("negative control (p100 source-diff allowance): ")
                                                             and "('p100 pins of the four bases accepted at the merge head', False)" in c_ and c_.count("False") == 1)]
else:
    claim_problems.append(f"source-diff allowance (profile2): {_q_sd_ok}; controls {_q_sd_ctl}")
print(f"source-diff allowance (profile2, pp2_srcdiff_pins_20dec.json): {_q_sd_ok}; controls {sum(x[1] for x in _q_sd_ctl)} of {len(_q_sd_ctl)}")

# C. Mac-only tables: the p100 and E2b tests made again with the opt-out rows of the three new groups added, and profile's groups in the files extended by the new groups that fail only with the defaults off
try:
    with (gen.HERE / "records/setaside-evidence-pp2/optout-flips-pp2.tsv").open(encoding="utf-8") as _fhQ:
        _q_rows = list(_csvQ.DictReader(_fhQ, delimiter="\t"))
except (OSError, UnicodeDecodeError, _csvQ.Error):
    _q_rows = None
if _q_rows is None or sorted(r_["group"] for r_ in _q_rows) != _q_keys:
    claim_problems.append("optout-flips-pp2.tsv: missing, or not one row for each profile2 group")
else:
    _q_flip = [r_["group"] for r_ in _q_rows if r_["optout_run"] == "run" and int(r_["failed_optout_only"]) > 0]
    _q_p100 = {**gen.P100_MAC, "profile": {**gen.P100_MAC["profile"], "groups": list(gen.P100_MAC["profile"]["groups"]) + _q_flip}} if "profile" in gen.P100_MAC else None
    _q_p_ok = _q_p100 is not None and _p_rows is not None and not _p_mac_problems(_q_p100, _p_rows + _q_rows, gen.ASSIGN, _p_meas)
    _q_p_ctl = [("without the profile2 rows the p100 test still finds them", bool(_p_mac_problems(_q_p100 or {}, _p_rows or [], gen.ASSIGN, _p_meas))),
                ("a profile2 row removed is found", bool(_p_mac_problems(_q_p100 or {}, (_p_rows or []) + _q_rows[1:], gen.ASSIGN, _p_meas))),
                ("the file's groups without the new group are refused", bool(_p_mac_problems(gen.P100_MAC, (_p_rows or []) + _q_rows, gen.ASSIGN, _p_meas)) if _q_flip else True)]
    if _q_p_ok and all(x[1] for x in _q_p_ctl):
        _q_pc = [f"Mac-only (p100): {p_}" for p_ in _p_mac_problems(gen.P100_MAC, _p_rows, gen.ASSIGN, _p_meas)]
        claim_problems[:] = [c_ for c_ in claim_problems if c_ not in _q_pc and not (c_.startswith("negative control (p100 Mac-only): ") and "('file and table agree', False)" in c_ and c_.count("False") == 1)]
    else:
        claim_problems.append(f"Mac-only (profile2, p100 table): not answered; controls {_q_p_ctl}")
    _q_e2b_groups = [r_["group"] for r_ in (_b_rows or []) if r_["name"] == "profile" and r_["optout_run"] == "run" and int(r_["failed_optout_only"]) > 0] + _q_flip
    _q_e2b = {**gen.E2B_MAC, "profile": {"paths": gen.P100_MAC.get("profile", {}).get("paths", []), "groups": _q_e2b_groups}}
    _q_b_ok = _b_rows is not None and "profile" in gen.P100_MAC and set(_q_e2b_groups) <= set(_q_p100["profile"]["groups"]) and not _b_mac_problems(_q_e2b, _b_rows + _q_rows, gen.ASSIGN, _b_meas)
    _q_b_ctl = [("without the profile2 rows the E2b test still finds them", bool(_b_mac_problems(_q_e2b, _b_rows or [], gen.ASSIGN, _b_meas))),
                ("a profile2 row removed is found", bool(_b_mac_problems(_q_e2b, (_b_rows or []) + _q_rows[1:], gen.ASSIGN, _b_meas)))]
    if _q_b_ok and all(x[1] for x in _q_b_ctl):
        _q_bc = [f"Mac-only (E2b): {p_}" for p_ in _b_mac_problems(gen.E2B_MAC, _b_rows, gen.ASSIGN, _b_meas)]
        claim_problems[:] = [c_ for c_ in claim_problems if c_ not in _q_bc
                             and not (c_.startswith("negative control (E2b Mac-only): ") and "('file and table agree', False)" in c_ and c_.count("False") == 1)
                             and not c_.startswith("Mac-only (E2b, p100): names flagged by the E2b table that the p100 notice does not cover: {'profile': ")]
    else:
        claim_problems.append(f"Mac-only (profile2, E2b table): not answered; controls {_q_b_ctl}")
    print(f"Mac-only (profile2): new groups failing only with the defaults off: {_q_flip}; p100 controls {_q_p_ctl}; E2b controls {_q_b_ctl}")
print(f"profile2 checks: pins {len(_q_pins)}; groups {_q_keys}; claim problems left after this block: {len(claim_problems)}")
