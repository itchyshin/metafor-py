import sys, os, json
B = '/Users/z3437171/local-scratch/lanes/py-p100-a'
sys.path.insert(0, B+"/dry/docs-port")
import gen
for f in ('setaside_cmel_p100.json','setaside_add_p100_r1.json','setaside_supersede_p100_r1.json'):
    for n, w in json.load(open(B+'/repo/docs-port/'+f)).items():
        cur = gen.SETASIDE_WIRE.setdefault(n, {"cases": {}})["cases"]
        for g, items in w["cases"].items():
            ids = {x["case"] for x in items}
            cur[g] = [x for x in cur.get(g, []) if x["case"] not in ids] + items
        if isinstance(gen.WIRED_NAMES, set): gen.WIRED_NAMES.add(n)
        else: gen.WIRED_NAMES = set(gen.WIRED_NAMES) | {n}
names = ['addpoly','permutest','predict','profile','rma','rma_glmm','rma_uni','robust','summary','vcov']
def show(tag):
    for n in names:
        print(tag, "==", n, "|", gen.name_display(n)[:60])
        for g in gen.ASSIGN[n][1]:
            st = gen.STRUCT[g]; fr = gen.FRESH.get(g) or {}
            f = fr.get("failed_ids") or []
            w = [x["case"] for x in ((gen.SETASIDE_WIRE.get(n) or {}).get("cases", {}).get(g) or [])]
            unw = [c for c in f if c not in w and c not in set(fr.get("set_aside") or [])]
            status = gen.REC_STATUS[g][0]
            if unw or (st["cases"] != st["passes"] and not f) or (st["cases"] == st["passes"] and status not in ("measured","mk")):
                print("     %-28s %s/%s %s unwired=%s | gap: %s" % (g, st["passes"], st["cases"], status, unw, str(gen.REC[g].get("gap"))[:250]))
show("A")
for n in ('rma','rma_uni'):
    c = gen.SETASIDE_WIRE[n]["cases"]; c["fits_ls"] = [x for x in c["fits_ls"] if "uobyqa" not in x["case"]]
names = ['rma','rma_uni']; show("B(no uobyqa)")
