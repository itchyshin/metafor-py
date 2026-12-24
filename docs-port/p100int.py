"""py-merge-p100-20dec (20 December 2026): the guards gen.py and check_p100.py apply to the wiring files of the p100 lanes (P2, P3).  Every entry must equal the entry that p100wire.py builds from the
evidence files on disk, and its guard must hold.  No rule is extended and no tolerance is touched.

Files read:
  setaside_cmel_p100.json        NEW R2 entries (CM.EL pcT: summary, vcov, predict; CM.EL BCG: the eight rma_glmm cases)
  setaside_add_p100_r1.json      NEW R1 entries (robust: the two CR2 cases on the Hackshaw design)
  setaside_supersede_p100_r1.json   later R1 entries for cases setaside_wire.json already holds (rma, rma_uni: optim, Nelder-Mead, BFGS of the rma.ls fit, figures measured again at 4465222c)
  setaside_retired_p100_20dec.json   the R1 entry ls/bcg/optimizer=uobyqa of rma and rma_uni, retired: the case matches R after the UOBYQA translation (gen.py reads it with the other retire files)"""
import json
from pathlib import Path

import p100wire as W

HERE = Path(__file__).resolve().parent
CMEL_FILE = HERE / "setaside_cmel_p100.json"
ADD_FILE = HERE / "setaside_add_p100_r1.json"
SUP_FILE = HERE / "setaside_supersede_p100_r1.json"
RET_FILE = HERE / "setaside_retired_p100_20dec.json"
EVIDENCE = [W.EV / "cmel" / "port-pcT.json", W.EV / "cmel" / "port-bcg.json", W.EV / "cmel" / "exact-qewld.tsv", W.EV / "r1" / "cr2" / "runs.json", W.EV / "r1" / "optim" / "runs.json",
            W.EV / "r1" / "port-cr2.json", W.EV / "r1" / "port-optim.json", W.EV / "r1" / "stored-cr2.json", W.EV / "r1" / "stored-optim.json", W.EV / "r1" / "tolerances.json"]
EVIDENCE += [W.EV / "cmel" / "pcT" / s / "out-r.json" for s in ("default",) + W.NONDEFAULT]
EVIDENCE += [W.EV / "cmel" / d / s / "out-r.json" for d in ("bcg-fits", "bcg-mh") for s in ("default",) + W.NONDEFAULT]
PCT_CASES = {c: (n, g) for n, (g, cs) in W.PCT.items() for c in cs}
BCG_CASES = {c: ("rma_glmm", g) for grp in (W.BCG_FITS, W.BCG_MH) for g, cs in grp.items() for c in cs}

def missing_files() -> list:
    return [str(p.relative_to(HERE)) for p in EVIDENCE if not p.exists()]


def cmel_problems(name: str, group: str, it: dict) -> list:
    """[] when the entry is a CM.EL entry of p100wire.py for this name and group, its guard holds and its texts are the ones p100wire.py makes"""
    c = it.get("case") if isinstance(it, dict) else None
    try:
        if c in PCT_CASES:
            if PCT_CASES[c] != (name, group):
                return ["case does not belong to this name and group"]
            f, want = W.pct_figures(c), W.pct_entry(c)
        elif c in BCG_CASES:
            if BCG_CASES[c] != (name, group):
                return ["case does not belong to this name and group"]
            f, want = W.bcg_figures(c), W.bcg_entry(c)
        else:
            return ["not a CM.EL case of the p100 lanes"]
    except (OSError, ValueError, KeyError, TypeError, IndexError) as ex:
        return [f"evidence not readable: {type(ex).__name__}: {ex}"]
    out = []
    if not f["ok"]:
        out.append("guard fails")
    if it != want:
        out.append("entry differs from the entry p100wire.py builds from the evidence")
    return out


def r1_problems(which: str, name: str, group: str, it: dict) -> list:
    c = it.get("case") if isinstance(it, dict) else None
    cases = W.CR2 if which == "cr2" else W.OPT
    if c not in cases or group != ("fits_club" if which == "cr2" else "fits_ls") or name not in (("robust",) if which == "cr2" else ("rma", "rma_uni")):
        return ["not an R1 case of the p100 lanes for this name and group"]
    try:
        f, want = W.r1_figures(which, c), W.r1_entry(which, c)
    except (OSError, ValueError, KeyError, TypeError, IndexError) as ex:
        return [f"evidence not readable: {type(ex).__name__}: {ex}"]
    out = []
    if not f["ok"]:
        out.append("guard fails")
    if it != want:
        out.append("entry differs from the entry p100wire.py builds from the evidence")
    return out


RET_NOTE = ("Retired on 20 December 2026 (py-merge-p100-20dec): in the rerun of the fits comparison at the merge head (record record-p100-fits.json), after the translation of minqa's UOBYQA "
            "(py-p100-uobyqa-20dec, 04ea8d6b), this case matches R within the record's tolerance, so there is nothing to set aside; the entry of rule R1 stays on file in setaside_wire.json, unedited.")


def retired_entries() -> dict:
    """setaside_retired_p100_20dec.json must equal this"""
    it = {"case": "ls/bcg/optimizer=uobyqa", "rule": "R1", "record": "record-p100-fits.json", "note": RET_NOTE}
    return {n: {"cases": {"fits_ls": [dict(it)]}} for n in ("rma", "rma_uni")}


NA_NOTE = ("This name reads Partly matches R because one printed case of the R-containers comparison, NA/na/print:as_character, no longer matches in the rerun of 20 December 2026: R prints NA_real_ as 'NA', "
           "this package prints 'NaN'. The package's NA is the float NaN, and format_real prints NaN as 'NaN' since local commit b466f04c (owner ruling of 13 December 2026: NaN prints NaN, None prints NA); "
           "the comparison read before this merge was run on 12 December 2026, before that change, and matched 43 of 43. No rule sets this case aside; whether it should is a question for the owner.")


def notes() -> dict:
    """the notes of 20 December 2026 (p100_notes_20dec.json must equal this): NA (the print of NA)"""
    return {"NA": NA_NOTE}


# ------------------------------------------------------------------------------------------------ the p100 records (records/fresh/record-p100-<key>.json) against the lane records they copy
import fresh_records as _FR

WP5_EXPORT_FIELD = ("by_function", "summary.rma", "export")
RUN_COMMIT = {"fits": "45768da2"}
LANE_DIR = {"fits": "rerun-merge"}      # records/p100/rerun-merge/fits: the outputs of that run (the lane's own folder records/p100/rerun/fits stays as committed)      # fits was run again at the merge head (with the UOBYQA translation); the other lanes at 4465222c


def _rows(p):
    d = json.loads(Path(p).read_text(encoding="utf-8"))
    if isinstance(d, dict):
        for k in ("rows", "results", "cases", "details"):
            if isinstance(d.get(k), list):
                return d[k]
        if all(isinstance(v, dict) for v in d.values()):
            return [dict(v, id=k) for k, v in d.items()]
    return d


def _outcome(x):
    o = x.get("outcome") or x.get("status") or ("PASS" if x.get("pass") else "FAIL")
    return "PASS" if o in ("PASS", "matches", "R also stops") else ("SKIP" if o in ("not run", "SKIP") else ("FAIL" if o == "differs" else o))


def record_problems(k: str, rec: dict = None, lane: dict = None, cd: list = None) -> list:
    """[] when record-p100-<k>.json carries every field of the lane record unchanged (wp5: except the export name, which must be the superseded record's), names the superseded record, the commit and the
    date, and its rerun_20dec_flips counts follow from the lane's compare-details file against the superseded record's failing list.  rec, lane, cd: hooks for the negative controls."""
    rr = HERE / "records" / "p100" / LANE_DIR.get(k, "rerun") / k
    try:
        rec = rec if rec is not None else json.loads((_FR.DIR / f"record-p100-{k}.json").read_text(encoding="utf-8"))
        if lane is None:
            fs = sorted(rr.glob("record-*.json"))
            if len(fs) != 1:
                return [f"{k}: not exactly one lane record in records/p100/{LANE_DIR.get(k, 'rerun')}/{k}"]
            lane = json.loads(fs[0].read_text(encoding="utf-8"))
        sup = json.loads((_FR.DIR / _FR._F10_PREV[k]).read_text(encoding="utf-8"))
        cd = cd if cd is not None else (_rows(rr / "compare-details.json") if (rr / "compare-details.json").exists() else None)
    except (OSError, ValueError, KeyError) as ex:
        return [f"{k}: unreadable: {type(ex).__name__}: {ex}"]
    ps = []
    if rec.get("lane_fields_replaced") != {f: lane[f] for f in ("date", "port_commit") if f in lane}:
        ps.append(f"{k}: lane_fields_replaced does not hold the lane record's own date and commit")
    for f, v in lane.items():
        if f in ("date", "port_commit"):
            continue
        w = rec.get(f)
        if k == "wp5" and f == "by_function":
            v = json.loads(json.dumps(v))
            v["summary.rma"]["export"] = sup["by_function"]["summary.rma"]["export"]
        if json.dumps(w, sort_keys=True) != json.dumps(v, sort_keys=True):
            ps.append(f"{k}: field {f} differs from the lane record")
    if rec.get("superseded_record") != _FR._F10_PREV[k] or not str(rec.get("port_commit", "")).startswith(RUN_COMMIT.get(k, W.SOURCE)) or rec.get("date") != "2026-12-20":
        ps.append(f"{k}: provenance fields (superseded record, commit, date) are not those of the rerun")
    fl = rec.get("rerun_20dec_flips") or {}
    if cd is not None:
        b = {x["id"]: _outcome(x) for x in cd}
        prev = set()

        def walk(o):
            if isinstance(o, dict):
                if o.get("outcome") == "differs" and isinstance(o.get("id"), str):
                    prev.add(o["id"])
                for kk, vv in o.items():
                    if kk in ("failures", "failing_ids", "failed_ids") and isinstance(vv, list):
                        prev.update(x["id"] if isinstance(x, dict) and "id" in x else x for x in vv if isinstance(x, (str, dict)))
                    else:
                        walk(vv)
            elif isinstance(o, list):
                for vv in o:
                    walk(vv)
        walk(sup)
        a = {i: ("FAIL" if i in prev else "PASS") for i in b if b[i] not in ("SKIP", "not run")}
        want = dict(passed_new=sum(v == "PASS" for v in b.values()), passed_prev=sum(v == "PASS" for v in a.values()),
                    to_matched=sorted(i for i in b if b[i] == "PASS" and a.get(i) == "FAIL"), to_not_matched=sorted(i for i in b if b[i] not in ("PASS", "SKIP", "not run") and a.get(i) == "PASS"))
        if any(fl.get(x) != v for x, v in want.items()):
            ps.append(f"{k}: rerun_20dec_flips does not follow from the lane's compare-details file")
    return ps
