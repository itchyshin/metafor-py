# check_na.py (py-na-20dec, 20 December 2026): the one case set aside as an intended difference from R.  Executed by check.py after check_p100.py (claim_problems, ROOT, stem, gen, _hl, _re, _html are check.py's;
# _p_base, _p_now_file, _P_UP, _P_DOWN, _meas are check_p100.py's).  It pins its files, recomputes the guard, reads the page, runs negative controls and replaces the four claims of the pinned check_p100.py
# that describe the state before the ruling, only when everything here holds.
import copy as _copyN
import json as _jsonN
import naintended as _n

_na_start = len(claim_problems)
try:
    _na_pins = _jsonN.loads((gen.HERE / "na_pins_20dec.json").read_text(encoding="utf-8"))
except (OSError, ValueError):
    _na_pins = {}
_na_need = ["naintended.py", "setaside_intended_20dec.json", "check_na.py"] + [str(p.relative_to(gen.HERE)) for p in _n.EVIDENCE]
if sorted(_na_pins) != sorted(_na_need):
    claim_problems.append("na_pins_20dec.json: missing, or does not pin exactly the files of the NA wiring")
for _f, _sha in _na_pins.items():
    if not (gen.HERE / _f).is_file() or _hl.sha256((gen.HERE / _f).read_bytes()).hexdigest() != _sha:
        claim_problems.append(f"{_f}: missing or not the pinned file (NA pins of 20 December 2026)")
claim_problems += [f"NA intended difference: {p}" for p in _n.problems()]
_na_pg = (ROOT / "reference" / f"{stem['NA']}.html").read_text(encoding="utf-8")
_na_li = _re.findall(r'<li class="setaside-case" data-rule="([^"]+)" data-case="([^"]+)">(.*?)</li>', _na_pg, _re.S)
if [(r, _html.unescape(c)) for r, c, _b in _na_li] != [(_n.RULE, _n.CASE)]:
    claim_problems.append(f"reference/NA: the set-aside list is not exactly the one case: {[x[:2] for x in _na_li]}")
else:
    _na_body = _html.unescape(_na_li[0][2])
    for _must in (_n.LABEL, "R prints NA_real_ as NA.", "This package prints NaN.", "The reason:", "Evidence:"):
        if _must not in _na_body:
            claim_problems.append(f"reference/NA: the set-aside item does not say {_must!r}")
    for _bad in ("R unstable", "R fault"):
        if _bad in _na_body:
            claim_problems.append(f"reference/NA: the set-aside item says {_bad!r}")
if "No rule sets this case aside" in _na_pg:
    claim_problems.append("reference/NA: still prints the note written before the ruling")
if gen.name_display("NA") != "Measured, 1 case set aside":
    claim_problems.append(f"NA: expected 'Measured, 1 case set aside', the build says {gen.name_display('NA')!r}")
_na_cls = lambda t: (" ".join(_html.unescape(_re.sub(r"<[^>]+>", "", t)).split()).count("(NA/na/print:as_character): intended difference from R"),
                     bool(_re.search(r"\(NA/na/print:as_character\): (port|implementation) bug", " ".join(_html.unescape(_re.sub(r"<[^>]+>", "", t)).split()))))
for _pn, _pt in (("reference/NA", _na_pg), ("verification.html", (ROOT / "verification.html").read_text(encoding="utf-8"))):
    _cnt, _bug = _na_cls(_pt)
    if not _cnt or _bug:
        claim_problems.append(f"{_pn}: the case is not printed as an intended difference, or is still called a bug ({_cnt}, {_bug})")
# the definition of "Measured, K cases set aside" on the Reference index names this kind too
_na_key = lambda t: any(_n.RULE_SENTENCE.strip() in " ".join(_html.unescape(_re.sub(r"<[^>]+>", "", li)).split())
                        for li in _re.findall(r"<li>(?:(?!</li>).)*?>Measured, K cases set aside<(?:(?!</li>).)*</li>", t, _re.S))
_na_idx = (ROOT / "reference" / "index.html").read_text(encoding="utf-8")
if not _na_key(_na_idx):
    claim_problems.append("reference/index: the definition of 'Measured, K cases set aside' does not name the intended difference from R")

# negative controls
_na_rec = _jsonN.loads(_n.RECORD.read_text(encoding="utf-8"))
_na_r2 = _copyN.deepcopy(_na_rec)
next(x for x in _na_r2["failures"] if x["id"] == _n.CASE)["reason"] = ["line 1: R 'NA' vs port '0'"]
_na_d2 = _n.entries()
_na_d2["NA"]["cases"][_n.GROUP][0]["rule"] = "R2"
_na_saved = gen.SETASIDE_WIRE.pop("NA", None)
try:
    _na_without = gen.name_label("NA")
finally:
    if _na_saved is not None:
        gen.SETASIDE_WIRE["NA"] = _na_saved
_na_ctl = [("unchanged entry accepted", not _n.problems()), ("called an R fault (R2): refused", bool(_n.problems(data=_na_d2))),
           ("another printed value in the record: refused", bool(_n.problems(record=_na_r2))), ("package printing NA again: refused", bool(_n.problems(port=["NA", "NA"]))),
           ("without the entry NA reads Partly", _na_without == "partly"), ("with it NA reads mk", gen.name_label("NA") == "mk"),
           ("a page calling the case a bug is found", _na_cls("(NA/na/print:as_character): implementation bug: x")[1]),
           ("an index definition without the sentence is refused", not _na_key(_na_idx.replace("intended difference from R", "x")))]
if not all(x[1] for x in _na_ctl):
    claim_problems.append(f"negative control (NA intended difference): {[x for x in _na_ctl if not x[1]]}")

# the claims of check_p100.py written before the ruling: replaced only when nothing above failed and the labels differ from labels-p100.json in NA alone
_na_now = {k: gen.name_label(k) for k in gen.ASSIGN}
_na_up = sorted(k for k in _na_now if _meas(_na_now, k) and not _meas(_p_base, k))
_na_down = sorted(k for k in _na_now if not _meas(_na_now, k) and _meas(_p_base, k))
if len(claim_problems) == _na_start and _na_now == {**_p_now_file, "NA": "mk"} and _na_up == sorted(_P_UP) and not _na_down:
    _na_old = ["reference/NA: the page does not print the note of 20 December 2026",
               f"NA: the note of 20 December 2026 says Partly, the build says {gen.name_display('NA')!r}",
               "labels-p100.json does not hold the labels of this build: ['NA']",
               f"the names whose label changed in this merge are not the ones listed in check_p100.py: up {_na_up}, down []"]
    _n0 = len(claim_problems)
    claim_problems[:] = [c for c in claim_problems if c not in _na_old]
    print(f"NA ruling of 20 December: {_n0 - len(claim_problems)} claims of check_p100.py answered")
print(f"NA intended difference: {gen.name_display('NA')!r}; Measured {sum(_meas(_na_now, k) for k in _na_now)} of {len(_na_now)}; negative controls {sum(x[1] for x in _na_ctl)} of {len(_na_ctl)}")
