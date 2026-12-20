"""py-merge-p100-20dec (adapted from planning/w5/py-e2-16dec/scripts/make_e2_records.py): write records/fresh/record-p100-<key>.json = the lane record of the rerun of 20 December 2026
(lane py-p100-a, Python side only, export of commit 4465222c), as committed in docs-port/records/p100/rerun/<key>/, with provenance fields only added (rerun_20dec, port_commit, date, run_stack,
rerun_20dec_flips, superseded_record) and the keys the lane record lacks filled from the record it supersedes (the one fresh_records._F names now).  No count, class, failing id or tolerance is
touched (asserted).  One field is carried from the superseded record on purpose: for wp5, by_function["summary.rma"]["export"] (the export name summary_rma of the E2 record; the lane's make_record.py
writes "summary"); this is the owner's instruction for this merge and is stated in the record (rerun_20dec_note).
The flips are measured against the superseded record's own failing list (every compared case not listed there is taken as matched in the superseded run).
Usage (from the repo root): make_p100_records.py [--dry] key [key ...]"""
import copy, glob, json, os, re, sys
DRY = "--dry" in sys.argv
keys = [k for k in sys.argv[1:] if k != "--dry"]
root = os.getcwd()
sys.path.insert(0, os.path.join(root, "docs-port"))
import fresh_records as FR
COMMIT = "4465222c81c4b3a3d35b9b42a0503465f731a25f"
# fits: run again at the merge head (45768da2: 4465222c + the _fma fallback 6c7b9682 + the UOBYQA translation 04ea8d6b), lane copy and harness unchanged (planning/w5/py-merge-p100-20dec/NOTES.md)
COMMIT_OF = {"fits": "45768da2"}
HARNESS_NOTES = {"fits": "planning/w5/py-p100-a-20dec/NOTES.md (lane copy of py-p100-a, run again by py-merge-p100-20dec at the merge head)"}
RR = os.environ.get("P100_RR") or os.path.join(root, "docs-port", "records", "p100", "rerun")      # P100_RR: another folder of lane outputs (the opt-out rerun)
_rr = lambda k: RR if os.environ.get("P100_RR") else (os.path.join(root, "docs-port", "records", "p100", "rerun-merge") if k in COMMIT_OF else RR)      # fits: the run at the merge head
OUT = os.environ.get("P100_OUT") or os.path.join(root, "docs-port", "records", "fresh")
VENV = {"rt", "pf", "rp", "escalc"}       # run.sh of the lane: these ran in the project venv, the others in miniconda Python
STACK = {"miniconda": {"python": "3.13.2", "numpy": "2.3.3", "scipy": "1.16.2", "interpreter": "miniconda Python"},
         "venv": {"python": "3.14.8", "numpy": "2.5.5", "scipy": "1.18.1", "interpreter": "project virtual environment"}}


def rows_of(p):
    d = json.load(open(p))
    if isinstance(d, dict):
        for k in ("rows", "results", "cases", "details"):
            if isinstance(d.get(k), list):
                return d[k]
        if all(isinstance(v, dict) for v in d.values()):
            return [dict(v, id=k) for k, v in d.items()]
    return d


def outcome(x):
    o = x.get("outcome") or x.get("status") or ("PASS" if x.get("pass") else "FAIL")
    return "PASS" if o in ("PASS", "matches", "R also stops") else ("SKIP" if o in ("not run", "SKIP") else ("FAIL" if o == "differs" else o))


def lane_record(k):
    fs = [f for f in glob.glob(os.path.join(_rr(k), k, "record-*.json"))]
    assert len(fs) == 1, (k, fs)
    return fs[0]


def _ids(o, acc):
    """every id listed under a key that names failures (failures, failing_ids, failed_ids) anywhere in a record"""
    if isinstance(o, dict):
        for kk, vv in o.items():
            if kk in ("failures", "failing_ids", "failed_ids") and isinstance(vv, list):
                acc.update(x["id"] if isinstance(x, dict) and "id" in x else x for x in vv if isinstance(x, (str, dict)))
            else:
                _ids(vv, acc)
    elif isinstance(o, list):
        for vv in o:
            _ids(vv, acc)
    return acc


def _diff(o, acc):          # argsweep records: entries with an id and the outcome "differs"
    if isinstance(o, dict):
        if o.get("outcome") == "differs" and isinstance(o.get("id"), str):
            acc.add(o["id"])
        for vv in o.values():
            _diff(vv, acc)
    elif isinstance(o, list):
        for vv in o:
            _diff(vv, acc)
    return acc


for k in keys:
    lane_rec = json.load(open(lane_record(k)))
    new = copy.deepcopy(lane_rec)
    sup = getattr(FR, "_F10_PREV", {}).get(k, FR._F[k])      # once fresh_records.py has the p100 layer, _F names the p100 record itself
    old = json.load(open(os.path.join(root, "docs-port", "records", "fresh", sup)))
    for x in old:
        if x not in new and x not in ("superseded_record", "date", "run_stack", "port_commit"):
            new[x] = old[x]
    for f in ("groups", "total", "failures", "by_function", "by_name", "totals", "families", "by_family", "by_group", "by_record"):
        assert json.dumps(lane_rec.get(f)) == json.dumps(new.get(f)) or f not in lane_rec, (k, f)
    note = ""
    if k == "wp5":
        new["by_function"]["summary.rma"]["export"] = old["by_function"]["summary.rma"]["export"]
        note = ("The field by_function['summary.rma'].export is carried from the superseded record (%s): the lane's make_record.py writes 'summary', the record read before this rerun names the export "
                "summary_rma (harness copy of 16 December 2026 in which these cases call summary_rma); counts and outcomes are the rerun's." % sup)
    new["lane_fields_replaced"] = {f: lane_rec[f] for f in ("date", "port_commit") if f in lane_rec}     # the lane's frozen make_record.py writes these from its first run; kept here, replaced below
    new["superseded_record"] = sup
    commit = COMMIT_OF.get(k, COMMIT)
    new["port_commit"] = commit
    new["date"] = "2026-12-20"
    st = dict(STACK["venv" if k in VENV else "miniconda"])
    st.update({"numpy_blas_lapack": "accelerate / accelerate", "scipy_blas": "Accelerate", "platform": "macOS arm64", "rma_mv_r_order_path": True, "METAFOR_MV_RLINALG": None,
               "rma_glmm": "lme4-exact arithmetic (default)", "threads": "OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1"})
    new["run_stack"] = st
    cdp = os.path.join(_rr(k), k, "compare-details.json")
    if os.path.exists(cdp):
        b = {x["id"]: outcome(x) for x in rows_of(cdp)}
        prev_fail = {x for x in _ids(old, set()) if isinstance(x, str)} | _diff(old, set())
        a = {i: ("FAIL" if i in prev_fail else "PASS") for i in b if b[i] not in ("SKIP", "not run")}
        nc = lambda o: sum(v not in ("SKIP", "not run") for v in o.values())
        new["rerun_20dec_flips"] = dict(cases=len(b), compared_new=nc(b), compared_prev=nc(a), passed_new=sum(v == "PASS" for v in b.values()), passed_prev=sum(v == "PASS" for v in a.values()),
                                        to_matched=sorted(i for i in b if b[i] == "PASS" and a.get(i) == "FAIL"), to_not_matched=sorted(i for i in b if b[i] not in ("PASS", "SKIP", "not run") and a.get(i) == "PASS"),
                                        rule="outcome of every compared case in this run (20 December 2026, commit %s) against the failing list of the superseded record (%s)" % (commit[:8], sup))
    else:
        nf, of = {x for x in _ids(new, set()) if isinstance(x, str)}, {x for x in _ids(old, set()) if isinstance(x, str)}
        new["rerun_20dec_flips"] = dict(to_matched=sorted(of - nf), to_not_matched=sorted(nf - of), rule="failing ids of this record against those of the superseded record (%s); the lane wrote no compare-details file" % sup)
    new["rerun_20dec"] = ("Rerun, Python side only, of the comparison whose record is superseded (%s), on the committed source of git commit %s (local commit; git archive export; the R-order defaults of macOS arm64 on), "
                          "20 December 2026, macOS arm64, one job at a time, one thread. Stored R results, specification, inputs, tolerances and comparison scripts unchanged; the harness repairs used are listed in "
                          "%s." % (sup, commit[:8], HARNESS_NOTES.get(k, "planning/w5/py-p100-a-20dec/NOTES.md")))
    if note:
        new["rerun_20dec_note"] = note
    fl = new["rerun_20dec_flips"]
    print(k, sup, "passed", fl.get("passed_prev"), "->", fl.get("passed_new"), "of", fl.get("cases"), "| to matched", len(fl["to_matched"]), fl["to_matched"][:6], "| to not", len(fl["to_not_matched"]), fl["to_not_matched"][:6])
    if not DRY:
        json.dump(new, open(os.path.join(OUT, f"record-p100-{k}.json"), "w"), indent=1, ensure_ascii=False)
