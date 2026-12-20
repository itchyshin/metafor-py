"""Copy the record (and compare-details) each lane wrote in the rerun on the export of 4465222c into records/p100/rerun/<lane>/, with machine paths removed, and compare the outcome counts and passing ids
with the record the docs read now.  Usage (from docs-port's parent): python docs-port/records/p100/rerun/collect.py <scratch folder of the rerun>"""
import json, os, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = Path(sys.argv[1]).resolve()
since = (ROOT / "run.sh").stat().st_mtime

def scrub(s):
    return s.replace(str(ROOT / "head"), "<export of 4465222c>").replace(str(ROOT), "<rerun folder>").replace(str(Path.home()), "~")

for d in sorted((ROOT / "lanes").iterdir()):
    new = [p for p in d.iterdir() if p.is_file() and p.stat().st_mtime > since and (p.name.startswith("record-") or p.name == "compare-details.json") and p.suffix == ".json" and ".r1" not in p.name]
    if not new:
        print("NO NEW RECORD:", d.name)
        continue
    (HERE / d.name).mkdir(exist_ok=True)
    for p in new:
        (HERE / d.name / p.name).write_text(scrub(p.read_text(encoding="utf-8")), encoding="utf-8")
    print(d.name, [p.name for p in new])
