"""py-merge-p100-20dec: write docs-port/p100_pins_20dec.json = SHA-256 of the p100 wiring files, the p100 records, the lane records of records/p100/ and every file of records/setaside-evidence-p100/.
Run last, from docs-port.  The pin file does not pin itself."""
import hashlib, json, sys
from pathlib import Path
sys.path.insert(0, ".")
import fresh_records as FR
H = Path(".")
files = ["setaside_cmel_p100.json", "setaside_add_p100_r1.json", "setaside_supersede_p100_r1.json", "setaside_supersede_p100.json", "setaside_retired_p100_20dec.json", "p100wire.py", "p100int.py",
         "check_p100.py", "p100_maconly_20dec.json", "p100_notes_20dec.json", "p100_srcdiff_pins_20dec.json"]
files += [f"records/fresh/record-p100-{k}.json" for k in FR._R10_LANE]
for d in ("setaside-evidence-p100", "p100"):
    files += sorted(str(p) for p in (H / "records" / d).rglob("*") if p.is_file())
pins = {f: hashlib.sha256((H / f).read_bytes()).hexdigest() for f in files}
json.dump(pins, open("p100_pins_20dec.json", "w"), indent=0, sort_keys=True)
print(len(pins))
