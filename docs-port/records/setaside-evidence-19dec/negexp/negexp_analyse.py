"""negexp (17 Dec 2026): rule R1 on the four pd cases, recomputed from the evidence files: negexp-R1.tsv (live R, seeds 0-20), negexp-package.tsv (this package at py-e2-16dec),
negexp-stored-and-old-noise.json (the pd lane's stored R oracle and its 20 earlier additive-noise R runs of E1).  Writes negexp-R1-summary.tsv.  Python only, no numpy needed.
Rule R1 per failing element (kind B: |port - R| > 1e-8 + 1e-6 |R|): R is NA in at least one seed, or its largest move from the stored value over the seeds is at least the gap (ratio move/gap >= 1)."""
import csv, json, math, collections
ATOL, RTOL = 1e-8, 1e-6
CASES = {"sel/negexp/wald": "ys.ub", "sel/negexp/boot-seed": "ys.lb", "sel/negexp1/wald": "ys.ub", "sel/negexp1/boot-seed": "ys.lb"}
S = json.load(open("negexp-stored-and-old-noise.json"))
R = collections.defaultdict(dict)       # (case) -> seed -> list
with open("negexp-R1.tsv") as fh:
    for r in csv.DictReader(fh, delimiter="\t"):
        assert r["key"] != "ERROR", r
        R[r["case"]].setdefault(int(r["seed"]), []).append(float("nan") if r["value"] == "NA" else float(r["value"]))
P = collections.defaultdict(lambda: collections.defaultdict(list))
with open("negexp-package.tsv") as fh:
    for r in csv.DictReader(fh, delimiter="\t"):
        P[r["variant"]][r["case"]].append(float(r["value"]))
nan = float("nan")
def nn(x): return nan if x is None else x
def evaluate(case, stored, runs, port):
    n = len(stored); gap = [abs(port[i] - stored[i]) for i in range(n)]
    bad = [i for i in range(n) if not (gap[i] <= ATOL + RTOL * abs(stored[i]))]
    ratios, na_elems = [], 0
    for i in bad:
        vals = [r[i] for r in runs]
        nas = sum(math.isnan(v) for v in vals)
        mv = max([abs(v - stored[i]) for v in vals if not math.isnan(v)] or [0.0])
        ratios.append((mv / gap[i] if gap[i] > 0 else float("inf"), nas, mv, gap[i], i + 1))
    return bad, ratios
rows = []
def run(label, getruns, getstored, variant, tol_seed0=None):
    for case, key in CASES.items():
        stored = [nn(v) for v in getstored(case)]
        runs = getruns(case)
        bad, ratios = evaluate(case, stored, runs, P[variant][case])
        if not bad:
            rows.append((label, variant, case, key, len(runs), 0, "", "", "", "", "no failing element")); continue
        # element-wise rule: ratio >= 1 or NA in some seed
        ok = all(r[0] >= 1 or r[1] > 0 for r in ratios)
        worst = min(ratios, key=lambda r: (r[1] > 0, r[0]))
        rows.append((label, variant, case, key, len(runs), len(bad), "%.4g" % min(r[0] for r in ratios), sum(r[1] > 0 for r in ratios),
                     "%.4g" % worst[3], "%.4g" % worst[2], "MEETS R1" if ok else "FAILS R1"))
# seed 0 reproduces the stored oracle
s0 = {}
for case in CASES:
    st = [nn(v) for v in S["stored_lane_oracle"][case][CASES[case]]]; r0 = R[case][0]
    s0[case] = max(abs(a - b) / max(abs(b), 1e-300) for a, b in zip(r0, st))
    assert len(r0) == len(st) == 50
for case in CASES: assert all(len(R[case][s]) == 50 for s in range(21)), case
hdr = ("evidence", "port", "case", "key", "n_runs", "failing_elements", "min_ratio_move_over_gap", "elements_with_NA_seed", "gap_at_min", "move_at_min", "verdict")
def stored_of(case): return S["stored_lane_oracle"][case][CASES[case]]
# (1) NEW: seeds 1-20 random relative 1e-12, all yi and vi (negexp_R1.R)
for var in ("lane", "r17"):
    run("new-20-seeds-rel1e-12", lambda c: [R[c][s] for s in range(1, 21)], stored_of, var)
# (2) E1's 20 earlier runs: additive noise on yi[1] (+-1e-12 .. +-9e-12, +-1e-11)
for var in ("lane", "r17"):
    run("e1-20-additive-yi1", lambda c: [[nn(v) for v in S["old_noise_runs"][n][c][CASES[c]]] for n in S["old_noise_runs"]], stored_of, var)
for var in ("lane",):
    run("e1-19-additive-yi1 (without +1e-12)", lambda c: [[nn(v) for v in S["old_noise_runs"][n][c][CASES[c]]] for n in S["old_noise_runs"] if n != "1e-12"], stored_of, var)
with open("negexp-R1-summary.tsv", "w") as fh:
    fh.write("\t".join(hdr) + "\n")
    for r in rows: fh.write("\t".join(str(x) for x in r) + "\n")
    for c, v in s0.items(): fh.write(f"seed0-vs-stored\t-\t{c}\t{CASES[c]}\t1\t-\t-\t-\t-\t{v:.3g}\tmax relative difference of live R seed 0 and the stored oracle\n")
for r in rows: print("\t".join(str(x) for x in r))
for c, v in s0.items(): print("seed0", c, "%.3g" % v)
