"""Write record-p100-profile2.json from results-final.json (and results-before-fix.json for the first counts)."""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(H, "results-final.json")))
B = json.load(open(os.path.join(H, "results-before-fix.json")))
O = json.load(open(os.path.join(H, "oracle-profile2.json")))
port_commit = sys.argv[1]
groups = {}
for cid, c in R["cases"].items():
    g = groups.setdefault(c["group"], {"cases": 0, "passed": 0, "failed": 0, "r_errors": 0, "r_errors_same_text": 0, "failing_ids": []})
    g["cases"] += 1
    if c["pass"]:
        g["passed"] += 1
    else:
        g["failed"] += 1; g["failing_ids"].append(cid)
    if c["r_error"] is not None:
        g["r_errors"] += 1
        if c["port_error"] is not None and c["pass"]:
            g["r_errors_same_text"] += 1
first = {}
for cid, c in B["cases"].items():
    f = first.setdefault(c["group"], {"cases": 0, "passed": 0, "failing_ids": []})
    f["cases"] += 1; f["passed"] += c["pass"]
    if not c["pass"]:
        f["failing_ids"].append(cid)
rec = {
    "lane": "py-p100-profile2-20dec",
    "group": "profile(): several rma.mv profiles, the parallel and ncpus arguments, and the drawing of profile(..., plot = TRUE) with its axis labels",
    "date": "2026-12-20",
    "r": "R 4.6.0 + metafor 5.3.4 (Rlib-5.3-4), live run of make-profile2.R on 20 December 2026 (byte-identical to the oracle of lane jl-p100-profile2-20dec)",
    "tolerance": {"B": {"rtol": R["tolerance"]["rel"], "atol": R["tolerance"]["abs"]},
                  "exact": "strings, logicals, lengths, NA positions, printed text, error raised, error text (white space normalised), the sequence of graphics calls"},
    "port_commit": port_commit,
    "run_stack": {"stated": "macOS arm64, Python 3.14.8, NumPy 2.5.5, SciPy 1.18.1; rma_mv R-order path on (default; METAFOR_MV_RLINALG unset); one thread"},
    "groups": groups,
    "total": {"cases": sum(g["cases"] for g in groups.values()), "passed": sum(g["passed"] for g in groups.values())},
    "quantities": R["quantities"],
    "max_rel_gap_of_matching": R["max_rel_gap_of_matching"],
    "first_run": {"note": "the same cases on the base source (py-p100-merge3-20dec, 603005c0) before the fixes of this lane, drawing compared through plot_profile(profile(x))", "groups": first},
    "plot_route": "profile_plot cases: the port's profile(x, <args>, plot=True, <plot args>, draw=False) against R's profile(..., plot = TRUE); plot_profile(profile(x)) follows R's plot(profile(x)), which for several components of a REML fit reads 'Log-Likelihood' (R itself draws 'Restricted Log-Likelihood' in profile(plot = TRUE))",
    "not_covered": "gamma2 and phi components, the cl argument, other platforms than macOS arm64",
}
json.dump(rec, open(os.path.join(H, "record-p100-profile2.json"), "w"), indent=1)
print(json.dumps(rec["groups"]), rec["total"])
