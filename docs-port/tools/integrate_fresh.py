#!/usr/bin/env python3
"""Re-run the integration of the fresh R-comparison records into the Python site generator.  Run it whenever a lane re-runs its comparison.

    python docs-port/tools/integrate_fresh.py            # sync, quote file, audit, gen.py, status-diff report
    python docs-port/tools/integrate_fresh.py --no-build  # sync, quote file and audit only

Steps: (1) copy the lane records from planning/w5 into docs-port/records/fresh (a record that is not valid JSON, i.e. half-written, is skipped and the
old copy kept); (2) rewrite the quoted evidence lines (records/fresh-3dec-python.md); (3) list every record whose counts do not add up or whose tolerance
is not stated in the record (such a group cannot read Measured); (4) run gen.py; (5) write the label counts before and after to
planning/w5/INTEGRATION-python-phase2-status-diff.md.  Nothing here decides a label: gen.py hands the recorded counts to status_policy.policy().
The Sphinx build and check.py are separate (see BUILD-REPORT.md); this script does not touch _build/html.
"""
from __future__ import annotations

import collections
import datetime
import json
import os
import sys
from pathlib import Path

DOCS = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(DOCS), str(DOCS.parent / "src"), str(Path(os.environ.get("METAFOR_WORK", "~/metafor-work")).expanduser() / "metadat-py" / "src")]
BASELINE = DOCS / "records" / "fresh" / "labels-before-phase2.json"
ORDER = ["measured", "matches", "partly", "tr", "nv"]


def main() -> int:
    import fresh_records as FR
    import status_policy as SP
    log = []
    synced = FR.sync()
    for fn, st in synced:
        if st != "same":
            print(f"sync: {st:8s} {fn}")
    FR._J.update({k: json.loads((FR.DIR / v).read_text(encoding="utf-8")) for k, v in FR._F.items()})   # the copies just made
    recs = FR.build()
    FR.QUOTE_FILE.write_text(FR.quote_text(recs), encoding="utf-8")
    audit = FR.audit_rows(recs)
    print(f"audit: {len(audit)} item(s)")
    for k, f, what in audit:
        print(f"  {k}\t{f}\t{what}")
    if "--no-build" in sys.argv:
        return 0
    import gen
    # gen.main() empties and rewrites docs-port/source; two runs at once break each other, so wait for another run to end (at most 10 minutes)
    import subprocess
    import time
    for _ in range(120):
        if not subprocess.run(["pgrep", "-f", r"gen\.py$"], capture_output=True, text=True).stdout.split():      # a process whose command line ends in gen.py
            break
        time.sleep(5)
    else:
        print("another gen.py is still running after 10 minutes; not building")
        return 1
    gen.main()
    fl = gen.final_labels()
    after = json.loads((DOCS / "_build" / "evidence-by-name.json").read_text(encoding="utf-8"))
    base = json.loads(BASELINE.read_text(encoding="utf-8"))
    before = base["names"]
    ca = collections.Counter(v[0] for v in before.values())
    cb = collections.Counter(v["label_key"] for v in after.values())
    L = log.append
    L("# Python status diff, Phase 2 records (plots and fits)\n")
    L(f"Written by docs-port/tools/integrate_fresh.py on {datetime.datetime.now():%Y-%m-%d %H:%M}; re-run it when a record changes. "
      f"Before = {base['what']}. After = this run of gen.py. status_policy.py is unchanged; every label comes from the recorded counts and tolerance through policy().\n")
    L("## Record files read\n\n| File | Sync | Cases | Matched |\n|---|---|---|---|")
    st_of = dict(synced)
    for fid, fn in FR._F.items():
        rs = [r for r in recs.values() if r["file_id"] == fid]
        L(f"| {fn} | {st_of.get(fn, '')} | {sum(r['cases'] for r in rs)} | {sum(r['passes'] for r in rs)} |")
    L(f"\n## Counts per label ({len(before)} exported names before, {len(after)} after)\n\n| Label | Before | After |\n|---|---|---|")
    for k in ORDER:
        L(f"| {SP.DISPLAY[k]} | {ca.get(k, 0)} | {cb.get(k, 0)} |")
    new = sorted(set(after) - set(before))
    if new:
        L(f"\nExported names that did not exist before: {', '.join(new)} ({', '.join(SP.DISPLAY[after[n]['label_key']] for n in new)}).")
    L("\n## Names whose label changed\n\n| Name | Before | After | Groups now |\n|---|---|---|---|")
    for n in sorted(after):
        if n in before and before[n][0] != after[n]["label_key"]:
            L(f"| {n} | {SP.DISPLAY[before[n][0]]} | {SP.DISPLAY[after[n]['label_key']]} | {', '.join(gen.ASSIGN[n][1])} |")
    L("\n## Records whose counts do not add up or whose tolerance is not stated (none of these can read Measured)\n")
    bad = [(k, f, w) for k, f, w in audit if w.startswith(("counts do not add up", "tolerance token missing"))]
    if bad:
        L("| Group | Record | Problem | Label of the group |\n|---|---|---|---|")
        for k, f, w in bad:
            lab = SP.DISPLAY[gen.REC_STATUS[k][0]] if k in gen.REC_STATUS else "(whole record)"
            assert lab != SP.DISPLAY["measured"], (k, w)
            L(f"| {k} | {f} | {w} | {lab} |")
    else:
        L("None: in all seven records passed + failed equals the R cases for every group, the groups add up to the record totals, the failure lists have the stated length, "
          "and every tolerance shown is found in the record's own text.")
    other = [(k, f, w) for k, f, w in audit if (k, f, w) not in bad]
    if other:
        L("\nOther audit items (no count is affected):\n")
        for k, f, w in other:
            L(f"- {f}: {w}")
    L("\n## Fresh groups (label of the group alone, and after the weakest-member rule)\n\n| Group | Record | R cases | Matched | Tolerance | Alone | With the names it shares |\n|---|---|---|---|---|---|---|")
    for k, r in recs.items():
        L(f"| {k} | {FR._F[r['file_id']]} | {r['cases']} | {r['passes']} | {r['tol'] or 'none'} | {SP.DISPLAY[gen.REC_STATUS[k][0]]} | {SP.DISPLAY[fl['key'][k]]} |")
    L("\n## Names that read Partly only through a shared group\n\nEvery group assigned to these names matched all of its cases with a tolerance; "
      "the label is Partly because one of those groups also covers another name whose own group has an unmatched case (weakest member wins).\n")
    rows = []
    for n, (_s, keys, _r) in gen.ASSIGN.items():
        if keys and after[n]["label_key"] == "partly" and all(gen.REC_STATUS[k][0] == "measured" for k in keys):
            rows.append(f"- {n}: groups {', '.join(keys)}")
    L("\n".join(rows) if rows else "None.")
    L("\n## Old groups still in use (no fresh record covers them)\n\n" + ", ".join(k for k in gen.REC if k not in recs) + "\n")
    out = FR.W5 / "INTEGRATION-python-phase2-status-diff.md"
    text = "\n".join(log) + "\n"
    try:
        out.write_text(text, encoding="utf-8")
        print(f"wrote {out}")
    except OSError as e:
        print(f"could not write {out} ({e}); the report follows\n{text}")
    print("labels after: " + ", ".join(f"{SP.DISPLAY[k]} {cb.get(k, 0)}" for k in ORDER))
    return 0


if __name__ == "__main__":
    sys.exit(main())
