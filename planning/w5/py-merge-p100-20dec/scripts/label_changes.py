"""py-merge-p100-20dec: for each name whose label changed against the published E2b build, the groups behind it and the cases the change rests on (cases that changed to matched in the reruns of
20 December 2026, the p100 set-aside entries wired, the retired entry).  Run from the repo root: PYTHONPATH=src python label_changes.py <labels-base.json> > table.md"""
import json, os, sys
sys.path.insert(0, os.path.join(os.getcwd(), "docs-port"))
import gen, fresh_records as FR
base = json.load(open(sys.argv[1]))
meas = lambda v: v in ("measured", "mk")
now = {n: gen.name_label(n) for n in gen.ASSIGN}
flips = {}
for k in FR._R10_LANE:
    fl = json.load(open(os.path.join("docs-port", "records", "fresh", FR._F[k]))).get("rerun_20dec_flips") or {}
    flips[k] = (set(fl.get("to_matched") or []), set(fl.get("to_not_matched") or []))
added = {**gen.SETASIDE_ADDED_P100}
sup = gen.SETASIDE_SUPERSEDED_P100
ret = {k: v for k, v in gen.SETASIDE_RETIRED.items() if k[2] == "ls/bcg/optimizer=uobyqa"}
for n in sorted(now):
    if meas(now[n]) == meas(base.get(n)):
        continue
    print(f"### {n}: {base.get(n)} -> {now[n]}\n")
    for g in gen.ASSIGN[n][1]:
        st, fr = gen.STRUCT[g], gen.FRESH.get(g) or {}
        fid = fr.get("file_id")
        fi = set(fr.get("failed_ids") or [])
        a = sorted(c for (nn, gg, c) in added if nn == n and gg == g)
        s_ = sorted(c for (nn, gg, c) in sup if nn == n and gg == g)
        r_ = sorted(c for (nn, gg, c) in ret if nn == n and gg == g)
        w = [x["case"] for x in ((gen.SETASIDE_WIRE.get(n) or {}).get("cases", {}).get(g) or [])]
        line = f"- `{g}` ({fid}): {st['passes']} of {st['cases']} matched"
        if fi:
            line += f"; not matched: {', '.join(sorted(fi))[:400]}" + (f" (set aside: {len([c for c in fi if c in w])} of {len(fi)})" if w else "")
        if a: line += f"; NEW p100 set-aside entries: {', '.join(a)}"
        if s_: line += f"; R1 entries with figures measured again (supersede): {', '.join(s_)}"
        if r_: line += f"; retired (now matches): {', '.join(r_)}"
        print(line)
    print()
print("Cases that changed to matched in the reruns of 20 December 2026, by comparison:\n")
for k in sorted(flips):
    if flips[k][0] or flips[k][1]:
        print(f"- {k} ({FR._F[k]}): to matched {sorted(flips[k][0])}; to not matched {sorted(flips[k][1])}")
