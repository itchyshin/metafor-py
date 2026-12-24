import sys, json, os
sys.path.insert(0, os.path.join(os.getcwd(), "docs-port"))
import gen
out = {n: gen.name_display(n) for n in gen.ASSIGN}
json.dump(out, open(sys.argv[1], "w"), indent=1)
base = json.load(open(sys.argv[2]))
from collections import Counter
print(len(out), len(base), set(out) == set(base))
def meas(l): return l.startswith("Measured")
print("Measured (incl. K):", sum(meas(v) for v in out.values()), "base:", sum(meas(v) for v in base.values()))
print(Counter(("Measured" if meas(v) else v) for v in out.values()))
rows = [(n, base[n], out[n]) for n in out if out[n] != base[n]]
open(sys.argv[3], "w").write("name\tpublished (252 build, py-merge-b-16dec)\tmerge c\n" + "".join("\t".join(r) + "\n" for r in rows))
for r in rows: print(r)
