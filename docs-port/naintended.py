"""py-na-20dec (20 December 2026): the one case set aside as an INTENDED difference from R (owner ruling of 20 December 2026, "Set it aside"): NA/na/print:as_character, where R prints NA_real_ as NA and this
package prints NaN, the behaviour of the owner's ruling of 13 December 2026 (commit b466f04c).  It is not rule R1 (R unstable) and not rule R2 (R fault).  setaside_intended_20dec.json must equal entries(),
and the guard is recomputed from the record read now, the evidence files and the package."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
FILE = HERE / "setaside_intended_20dec.json"
EV = HERE / "records" / "setaside-evidence-na"
RECORD = HERE / "records" / "fresh" / "record-p100-rc.json"
NAME, GROUP, CASE, RULE = "NA", "rcont_na_fresh", "NA/na/print:as_character", "intended"
REASON = ["line 1: R 'NA' vs port 'NaN'"]
EVIDENCE = [EV / f for f in ("run_na.R", "run_na.py", "out-r.txt", "out-py.txt")]
LABEL = "intended difference from R"
OLD_CLASS = "(NA/na/print:as_character): port bug: "
NEW_CLASS = "(NA/na/print:as_character): intended difference from R (owner ruling of 20 December 2026): "
WHY = ("this package differs from R here on purpose (owner ruling of 13 December 2026: a float NaN prints as NaN and None prints as NA); R is not at fault and R's result is stable. "
       "The owner set this one case aside on 20 December 2026")
NOTE = ("R prints NA_real_ as NA. This package prints NaN. The reason: the package's NA is the float NaN, and by the owner's ruling of 13 December 2026 a float NaN prints as NaN while None prints as NA "
        "(local commit b466f04c). This is an intended difference from R.")
EVIDENCE_TEXT = "records/setaside-evidence-na: R 4.6.0 with metafor 5.3-4 prints NA; this package prints NaN for NA and NA for None; record-p100-rc.json"
RULE_SENTENCE = (" One further case is set aside as an intended difference from R, by the owner's ruling of 20 December 2026: the print of NA (NA/na/print:as_character), where R prints NA and this package "
                 "prints NaN. It is neither a fault of R nor an unstable R result.")


def entries() -> dict:
    return {NAME: {"cases": {GROUP: [{"case": CASE, "rule": RULE, "evidence": EVIDENCE_TEXT, "note": NOTE}]}}}


def port_print() -> list:
    import metafor as mf
    return ["\n".join(mf.format_real([mf.NA])), "\n".join(mf.format_real([None]))]


def problems(data=None, record=None, port=None) -> list:
    """[] when the guard holds; data, record, port: hooks for the negative controls"""
    ps = []
    try:
        data = data if data is not None else json.loads(FILE.read_text(encoding="utf-8"))
        record = record if record is not None else json.loads(RECORD.read_text(encoding="utf-8"))
        r = (EV / "out-r.txt").read_text(encoding="utf-8").split("\n")
        py = (EV / "out-py.txt").read_text(encoding="utf-8").split("\n")
        port = port if port is not None else port_print()
    except (OSError, ValueError, ImportError) as ex:
        return [f"unreadable: {type(ex).__name__}: {ex}"]
    if data != entries():
        ps.append("setaside_intended_20dec.json is not the one entry naintended.py makes")
    fails = [x for x in record.get("failures", []) if x.get("name") == NAME]
    by = (record.get("by_name") or {}).get(NAME) or {}
    if [(x.get("id"), x.get("reason")) for x in fails] != [(CASE, REASON)] or by.get("failing_ids") != [CASE]:
        ps.append("the record does not show exactly this failing case of NA with R 'NA' against 'NaN'")
    if r[1:2] != ["NA"] or py[0:2] != ["NaN", "NA"]:
        ps.append("the evidence does not show R printing NA and this package printing NaN (and NA for None)")
    if port != ["NaN", "NA"]:
        ps.append(f"the package does not print NaN for NA and NA for None now: {port}")
    return ps
