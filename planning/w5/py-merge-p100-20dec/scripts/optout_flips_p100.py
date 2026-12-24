"""py-merge-p100-20dec: names that became Measured in this merge whose label rests on a macOS arm64 default.  optout_flips_p100.py <default dump.json> <opt-out dump.json> <default rerun dirs, comma-separated> <out.tsv> <out.json> key [key ...]
A group counts when the run with the Mac defaults switched off fails a case the default run passes.  Rows whose default outcome comes from a harness copy (field 'overlay' in the lane's compare-details) were not
run with the defaults off and are left out of both sides.  Groups whose comparison is not among the keys rerun with the defaults off get optout_run = 'not run'."""
import csv, json, os, sys
d, o, rr, tsvp, jsp = sys.argv[1:6]; keys = sys.argv[6:]
D, O = json.load(open(d)), json.load(open(o))
UP = ("addpoly", "permutest", "predict", "profile", "rma", "rma_glmm", "rma_uni", "robust", "summary", "vcov")
over = set()
for k in keys:      # rr: comma-separated folders of the DEFAULT run (records/p100/rerun, records/p100/rerun-merge); the overlay field is read there
    for p in [os.path.join(x, k, "compare-details.json") for x in rr.split(",")]:
        if not os.path.exists(p):
            continue
        x = json.load(open(p)); x = x if isinstance(x, list) else (x.get("rows") or x.get("results") or [])
        over |= {r["id"] for r in x if isinstance(r, dict) and "overlay" in r}
# aw (argument sweep): fresh_records gives no failure list for a group with a row not run or with the record's own set-aside list; for the aw groups both sides are read from the rows of compare-details instead
# (a row fails when its outcome is "differs" or "rejected by the port"; the name of a row is the python_name of its R function in the record's by_function table).  AW_OPT: the opt-out aw folder.
AW_OPT = os.environ.get("AW_OPT")
def _aw_fail(cd_path, rec_path):
    cd = json.load(open(cd_path)); cd = cd if isinstance(cd, list) else (cd.get("rows") or cd.get("results"))
    bf = json.load(open(rec_path))["by_function"]
    out = {}
    for r in cd:
        fn = r["id"].split("/")[0]
        nm = (bf.get(fn) or {}).get("python_name")
        if nm is not None:
            out.setdefault(nm, [set(), set()])[0 if r.get("outcome") in ("differs", "rejected by the port") else 1].add(r["id"])
    return out
_awd = os.path.join(rr.split(",")[0], "aw")
AW_D = _aw_fail(os.path.join(_awd, "compare-details.json"), [os.path.join(_awd, f) for f in os.listdir(_awd) if f.startswith("record-")][0]) if AW_OPT else {}
AW_O = _aw_fail(os.path.join(AW_OPT, "compare-details.json"), [os.path.join(AW_OPT, f) for f in os.listdir(AW_OPT) if f.startswith("record-")][0]) if AW_OPT else {}
def _aw_name(g):
    return g[len("argsweep_"):-len("_fresh")] if g.startswith("argsweep_") and g.endswith("_fresh") else None
rows, names = [], {}
for n in UP:
    v = D["names"][n]
    for g in v["groups"]:
        run = D["groups"][g]["file_id"] in keys
        fd, fo = set(D["groups"][g]["failed"]) - over, set(O["groups"][g]["failed"]) - over
        src = "failure list of the group"
        if AW_OPT and D["groups"][g]["file_id"] == "aw":
            an = _aw_name(g)
            assert an in AW_D and an in AW_O, (g, an)
            fd, fo = AW_D[an][0] - over, AW_O[an][0] - over
            src = "rows of compare-details of the argument sweep (every row of the name's R functions, wider than the group count)"
        r = dict(name=n, group=g, optout_run="run" if run else "not run", passed_default=D["groups"][g]["passes"], passed_optout=O["groups"][g]["passes"] if run else "",
                 failed_optout_only=len(fo - fd) if run else 0, failed_default_only=len(fd - fo) if run else 0,
                 ids_optout_only=";".join(sorted(fo - fd)[:6]) + (";..." if len(fo - fd) > 6 else "") if run else "", ids_default_only=";".join(sorted(fd - fo)) if run else "", failures_read_from=src if run else "")
        rows.append(r)
        if run and fo - fd and v["label"].startswith("Measured"):
            names.setdefault(n, []).append(g)
with open(tsvp, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]), delimiter="\t"); w.writeheader(); w.writerows(rows)
json.dump(names, open(jsp, "w"), indent=1)
print(len(names), "names rest on a Mac default:", names, "| harness-copy rows left out:", len(over))
