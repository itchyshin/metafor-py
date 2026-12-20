import sys, os, json
sys.path.insert(0, os.path.join(os.getcwd(), "docs-port"))
import gen
lab = {n: gen.name_label(n) for n in gen.ASSIGN}
out = sys.argv[1] if len(sys.argv) > 1 else None
if out: json.dump(lab, open(out, "w"), indent=0, sort_keys=True)
print("COUNT measured", sum(v in ("measured", "mk") for v in lab.values()), "of", len(lab))
for n, v in sorted(lab.items()):
    if v not in ("measured", "mk"):
        print("  not measured:", n, v)
        for g in gen.ASSIGN[n][1]:
            st = gen.STRUCT[g]; fr = gen.FRESH.get(g) or {}
            f = fr.get("failed_ids") or []
            w = [x["case"] for x in ((gen.SETASIDE_WIRE.get(n) or {}).get("cases", {}).get(g) or [])]
            unw = [c for c in f if c not in w and c not in set(fr.get("set_aside") or [])]
            status = gen.REC_STATUS[g][0]
            if unw or (st["cases"] != st["passes"] and not f) or status not in ("measured", "mk"):
                print("     %-28s %s/%s %s unwired=%s | gap: %s" % (g, st["passes"], st["cases"], status, unw[:6], str(gen.REC[g].get("gap"))[:200]))
