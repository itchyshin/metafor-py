"""E2b (19 December 2026): collect, for the case psel/bcg-logistic/tau2=1 of the profile comparison, the values of live R 5.3-4 under the 20-seed relative 1e-12 jitter of 12 and 13 December 2026
(lane folder py-profile-family-13dec/jitter/out: pf3-out-rel0-seed0.json = no jitter, pf3-out-rel1e-12-seed<1..20>.json) into one table, and the stored R result of the comparison (profmat/out-r.json).
Usage: profile_collect.py <lane folder py-profile-family-13dec> <out dir>.  Writes profile-R1.tsv (seed, key, i, value; seed 'stored' = the comparison's stored R result) and data.json (the bcg yi, vi of the lane inputs)."""
import json, sys, os
lane, out = sys.argv[1:3]
CASE = "psel/bcg-logistic/tau2=1"
KEYS = ("@p:ll", "@p:beta", "@p:ci.lb", "@p:ci.ub")
def vals(res, key):
    q = res["q"][key]
    return q["items"][0]["v"]
rows = []
st = [r for r in json.load(open(os.path.join(lane, "profmat", "out-r.json")))["results"] if r["id"] == CASE][0]
for k in KEYS:
    for i, v in enumerate(vals(st, k)):
        rows.append(("stored", k[3:], i + 1, v))
for s in range(0, 21):
    f = os.path.join(lane, "jitter", "out", "pf3-out-rel%s-seed%d.json" % ("0" if s == 0 else "1e-12", s))
    d = json.load(open(f))
    r = [r for r in d["results"] if r["id"] == CASE][0]
    assert d["meta"]["metafor"] == "5.3.4"
    for k in KEYS:
        for i, v in enumerate(vals(r, k)):
            rows.append((s, k[3:], i + 1, v))
with open(os.path.join(out, "profile-R1.tsv"), "w") as fh:
    fh.write("seed\tkey\ti\tvalue\n")
    for r in rows:
        fh.write("%s\t%s\t%d\t%s\n" % (r[0], r[1], r[2], "NA" if r[3] is None or isinstance(r[3], str) else repr(float(r[3]))))
inp = json.load(open(os.path.join(lane, "profmat", "inputs.json")))["data"]["bcg"]
json.dump({"bcg": {"yi": inp["yi"], "vi": inp["vi"]}, "source": "profmat/inputs.json of the profile comparison (the inputs both R and the package read)"}, open(os.path.join(out, "data.json"), "w"), indent=1)
print(len(rows), "rows")
