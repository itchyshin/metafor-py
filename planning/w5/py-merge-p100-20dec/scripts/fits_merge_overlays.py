"""py-merge-p100-20dec: the fits comparison at the merge head 45768da2, put together as lane py-p100-a put together its fits record at 4465222c (records/p100/rerun/fits):
  1. the two rows mvranef/* of out-py.json are replaced by the rows of the harness copy ranef (py-l1-16dec encoder for ranef of rma_mv; records/p100/rerun/harness/ranef), run at the merge head;
  2. compare.py is run;
  3. the 15 rows that carry an 'overlay' field in the lane's compare-details (14 rma_mv optimiser rows from the dfoptim comparison, predict/vcov from the harness copy fits-predict-vcov) are replaced by the
     rows of those harness copies run at the merge head, with the overlay text naming the merge head;
  4. make_record.py is run (by the caller).
Usage: fits_merge_overlays.py <lane fits dir> <harness dir (ranef, dfo, fits-predict-vcov)> <lane compare-details of py-p100-a> step1|step3"""
import json, sys
d, hc, lane, step = sys.argv[1:5]
rows = lambda j: j if isinstance(j, list) else (j.get("rows") or j.get("results"))
if step == "step1":
    p = f"{d}/out-py.json"; o = json.load(open(p)); hr = {r["id"]: r for r in json.load(open(f"{hc}/ranef/out-py.json"))["results"]}
    n = 0
    for i, r in enumerate(o["results"]):
        if r["id"] in hr:
            o["results"][i] = hr[r["id"]]; n += 1
    assert n == len(hr) == 2, n
    json.dump(o, open(p, "w")); print("ranef rows replaced:", n)
else:
    p = f"{d}/compare-details.json"; c = json.load(open(p)); cr = rows(c)
    ov = {r["id"]: r["overlay"] for r in rows(json.load(open(lane))) if "overlay" in r}
    src = {}
    for k in ("dfo", "fits-predict-vcov"):
        src.update({r["id"]: r for r in rows(json.load(open(f"{hc}/{k}/compare-details.json")))})
    n = 0
    for i, r in enumerate(cr):
        if r["id"] in ov:
            cr[i] = dict(src[r["id"]], overlay=ov[r["id"]].replace("at 4465222c", "at 45768da2 (merge head)")); n += 1
    assert n == len(ov) == 15, n
    json.dump(c, open(p, "w"), indent=1); print("overlay rows replaced:", n, "| outcomes:", {o: sum(1 for r in cr if r.get("outcome") == o) for o in {r.get("outcome") for r in cr}})
