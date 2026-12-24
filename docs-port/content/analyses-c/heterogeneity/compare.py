# Compares the three results files; prints the largest absolute difference per quantity (from R), flags anything over 1e-6.
import json
import numpy as np
R, P, J = (json.load(open(f"results_{l}.json")) for l in ("R", "Python", "Julia"))
def flat(x):
    return np.array([np.nan if v is None else v for v in np.array(x, dtype=object).ravel()], dtype=float)
worst, n = 0.0, 0
for mname, mr in R["models"].items():
    for key, val in mr.items():
        a, b, c = flat(val), flat(P["models"][mname].get(key)), flat(J["models"][mname].get(key))
        if a.shape != b.shape or a.shape != c.shape:
            print(mname, key, "SHAPE", a.shape, b.shape, c.shape); continue
        dd = max(np.nanmax(np.abs(a - b)), np.nanmax(np.abs(a - c)))
        worst = max(worst, dd); n += a.size
        print(f"{mname}.{key}: {dd:.1e}" + ("   <-- over 1e-6" if dd > 1e-6 else ""))
print("quantities", n, "largest", worst)
