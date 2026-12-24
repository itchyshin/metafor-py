"""Copy, out of the lane outputs of the rerun on the export of source commit 4465222c, exactly the cases the guards of p100wire.py read.  Usage: python extract_port.py <lanes folder of the rerun>"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
L = sys.argv[1]
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
import p100wire as W

def rows(lane, f):
    d = json.load(open(os.path.join(L, lane, f)))["results"]
    return {r["id"]: r for r in d} if isinstance(d, list) else d

def put(path, d):
    json.dump({"source": W.SOURCE, "results": d}, open(os.path.join(HERE, path), "w"), indent=1)

pc = rows("pc", "out-py.json")
put("cmel/port-pcT.json", {c: pc[c] for _g, cs in W.PCT.values() for c in cs})
fits, mh = rows("fits", "out-py.json"), rows("mh", "out-py.json")
put("cmel/port-bcg.json", {**{c: fits[c] for cs in W.BCG_FITS.values() for c in cs}, **{c: mh[c] for cs in W.BCG_MH.values() for c in cs}})
stored = rows("fits", "out-r.json"); stored.update(rows("fits", "out-r-club.json"))
spec = json.load(open(os.path.join(L, "fits", "spec.json")))
tol = {}
for which, ids in (("cr2", W.CR2), ("optim", W.OPT)):
    put("r1/port-%s.json" % which, {c: fits[c] for c in ids})
    put("r1/stored-%s.json" % which, {c: stored[c] for c in ids})
    for c in spec["cases"]:
        if c["id"] in ids:
            tol[c["id"]] = {k: spec["tolerance"][c["kind"]][k] for k in ("atol", "rtol")}
json.dump(tol, open(os.path.join(HERE, "r1/tolerances.json"), "w"), indent=1)
