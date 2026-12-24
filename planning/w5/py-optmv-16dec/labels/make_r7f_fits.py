"""Labels-only record copy: record-r7-fits.json with the two rma_mv optimiser cases that now pass (mv/kon/optimizer=nlm and mv/kon/optimizer=ucminf, FAIL to PASS in
records/fits-mv-optimizers at the merged package, live R) counted as passed.  New file; record-r7-fits.json is not edited.  Usage: make_r7f_fits.py <in> <out>"""
import json, sys
IDS = ["mv/kon/optimizer=nlm", "mv/kon/optimizer=ucminf"]
r = json.load(open(sys.argv[1]))
n = len(IDS)
g = r["groups"]["mv"]; g["passed"] += n; g["failed"] -= n; g["r_errors_same_text"] += 1   # ucminf: R stops, the port now stops with R's text
r["total"]["passed"] += n; r["total"]["failed"] -= n; r["total"]["r_errors_same_text"] = r["total"].get("r_errors_same_text", 0) + 1 if "r_errors_same_text" in r["total"] else None
if r["total"]["r_errors_same_text"] is None: del r["total"]["r_errors_same_text"]
s = r["struct_proposal_for_gen_py"]["mv"]; s["passes"] += n; s["gaps"] -= n
r["failures"] = [f for f in r["failures"] if f["id"] not in IDS]
def walk(o):
    if isinstance(o, dict):
        if "failing_ids" in o and any(i in o["failing_ids"] for i in IDS):
            k = sum(i in o["failing_ids"] for i in IDS)
            o["failing_ids"] = [i for i in o["failing_ids"] if i not in IDS]
            for a, b in (("passed", k), ("failed", -k)):
                if a in o: o[a] += b
            if "r_errors_same_text" in o and IDS[1] in IDS: pass
        for v in o.values(): walk(v)
    elif isinstance(o, list):
        for v in o: walk(v)
walk(r["by_function"]); walk(r["groups"]) 
r["rerun_17dec_optmv"] = ("Labels-only derivation (py-optmv-16dec, 17 December 2026): the 14 optimiser cases of fits_mv rerun at the merge of py-ucminf-16dec and py-nlm-16dec (record copy "
                          "planning/w5/py-optmv-16dec/records/fits-mv-optimizers, live R, comparator and tolerances unchanged): mv/kon/optimizer=nlm and mv/kon/optimizer=ucminf FAIL to PASS, "
                          "no other outcome changes; the other fields of this record are those of record-r7-fits.json.")
json.dump(r, open(sys.argv[2], "w"))
