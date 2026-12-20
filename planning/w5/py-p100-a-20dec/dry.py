import sys, os, json, glob
from pathlib import Path
B = Path('/Users/z3437171/local-scratch/lanes/py-p100-a'); D = B/'dry/docs-port'
sys.path.insert(0, str(D))
import fresh_records as FR
F = dict(FR._F)
done, skipped = [], []
for d in sorted((B/'repo/docs-port/records/p100/rerun').iterdir()):
    if not d.is_dir(): continue
    recs = [p for p in d.glob('record-*.json') if not p.name.endswith('.r12.json')]
    if d.name not in F or not recs or d.name == "ma": skipped.append(d.name); continue
    new = max(recs, key=lambda p: (B/'lanes'/d.name/p.name).stat().st_mtime)
    tgt = D/'records/fresh'/F[d.name]
    old = json.loads(tgt.read_text())
    m = {**old, **json.loads(new.read_text())}
    if d.name == "wp5": m["by_function"]["summary.rma"]["export"] = old["by_function"]["summary.rma"]["export"]   # the label of the export name is the E2 record's; counts are the new run's
    tgt.write_text(json.dumps(m))
    done.append(f"{d.name}:{new.name}->{F[d.name]}")
print("overlaid", done, "\nskipped", skipped)
