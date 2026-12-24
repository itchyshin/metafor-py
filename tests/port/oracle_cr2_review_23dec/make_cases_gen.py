import json, sys, numpy as np
seed = int(sys.argv[1]); nfit = int(sys.argv[2])
rng = np.random.default_rng(seed)
VC = ["CR0","CR1","CR1p","CR1S","CR2","CR3"]
CT = ["z","naive-t","naive-tp","Satterthwaite","saddlepoint"]
WT = ["chi-sq","Naive-F","Naive-Fp","HTA","HTB","HTZ","EDF","EDT"]
fits = []; cases = []
def pick(l): return l[int(rng.integers(len(l)))]
for fi in range(nfit):
    kind = pick(["uni","mv","mv","uni"])
    ncl = int(rng.integers(4, 14)); sizes = rng.integers(1, 6, ncl) if kind=="mv" else rng.integers(1, 4, ncl)
    if rng.random() < .25: sizes = np.full(ncl, 2)
    cl = np.repeat(np.arange(1, ncl+1), sizes); k = len(cl)
    esid = np.arange(1, k+1)
    mods = pick([None, "x1", "x1 + x2", "x1 + factor(f)", "x1 - 1", "x1 + x2 + factor(f)", "x1 + I(x2)" if False else "x2"])
    d = {"yi": rng.normal(0.2, 0.5, k) + rng.normal(0, .3, ncl)[cl-1], "vi": rng.uniform(0.02, 0.3, k),
         "x1": np.round(rng.normal(0,1,k),3), "x2": np.round(rng.uniform(0,10,k),2), "f": rng.integers(1,4,k), "cl": cl, "esid": esid, "w": np.round(rng.uniform(1,20,k),2)}
    if mods and "factor(f)" in mods:
        d["f"][:3] = [1,2,3]
    w = rng.random() < .15
    spec = {"kind": kind, "mods": ("~ " + mods) if mods else None, "w": bool(w), "tau2": float(rng.uniform(.005,.3)),
            "nested": bool(kind=="mv" and rng.random()<.4), "sigma2": [float(rng.uniform(.005,.2)), float(rng.uniform(.005,.2))]}
    rob = {}
    for nm, ch in [("vcov",VC),("coef_test",CT),("conf_test",CT),("wald_test",WT)]:
        if rng.random() < .6: rob[nm] = pick(ch)
    if rng.random() < .15: rob["adjust"] = False
    if rng.random() < .1: rob["digits"] = int(rng.integers(2,5))
    if rng.random() < .15: rob["cluster_other"] = True   # cluster by other variable
    fits.append({"id": fi, "spec": spec, "rob": rob, "data": {k_: v.tolist() for k_, v in d.items()}})
    # p
    p = None
    # calls determined in R/Python by p: compute p here
    npar = 0
    if mods is None: p = 1
    else:
        import re
        terms = [t.strip() for t in mods.replace("- 1","").split("+")]
        p = (0 if "- 1" in mods else 1) + sum(2 if t.startswith("factor") else 1 for t in terms)
    nm_ = p - (0 if (mods is None or "- 1" in (mods or "")) else 1)   # number of moderator columns for newmods
    for ci in range(int(rng.integers(3, 8))):
        fun = pick(["anova","anova","predict","predict","predict"])
        a = {}
        if fun == "anova":
            r = rng.random()
            if r < .4:
                if rng.random()<.6:
                    m = int(rng.integers(1, p+1)); a["btt"] = sorted(rng.choice(np.arange(1,p+1), m, replace=False).tolist())
                    if m==1: a["btt"] = a["btt"][0]
                    if rng.random()<.25: a["rhs"] = (np.round(rng.normal(0,.2,m),3).tolist() if m>1 else float(np.round(rng.normal(0,.2),3)))
                else:
                    pass
            elif r < .5 and p>1:
                a["btt"] = [[1],[p],list(range(1,p+1))] if p>1 else [[1]]
                if rng.random()<.5: a["adjust"] = "holm"
            else:
                m = int(rng.integers(1, 4))
                X = rng.integers(-1, 3, (m, p)).tolist()
                if rng.random()<.3: X = [[0]*i+[1]+[0]*(p-i-1) for i in range(min(m,p))]
                if rng.random()<.3 and m==1: X = X[0]
                a["X"] = X
                if rng.random()<.2: a["rhs"] = 0.1
                if rng.random()<.2: a["adjust"] = "bonferroni"
            if rng.random()<.15: a["digits"] = int(rng.integers(1,6))
        else:
            if rng.random()<.8 and nm_>0:
                n = int(rng.integers(1,5))
                nmod = nm_
                M = np.round(rng.normal(0,1.5,(n,nmod)),2).tolist()
                if "factor(f)" in (mods or ""):
                    fcols = 2
                    for row in M:
                        lv = int(rng.integers(0,3)); row[-2:] = [1.0 if lv==1 else 0.0, 1.0 if lv==2 else 0.0]
                if n==1 and rng.random()<.5: M = M[0]
                a["newmods"] = M
            if rng.random()<.25: a["intercept"] = False
            if rng.random()<.25: a["addx"] = True
            if rng.random()<.25: a["level"] = pick([80,90,99])
            if rng.random()<.15: a["transf"] = "exp"
            if rng.random()<.15: a["vcov"] = True
            if rng.random()<.15: a["adjust"] = True
            if rng.random()<.15: a["digits"] = int(rng.integers(1,6))
            if rng.random()<.15: a["predtype"] = pick(["riley","simple","t"] if True else [])
            if rng.random()<.1: a["pi.type"] = "x" if False else None
            a = {k_: v for k_, v in a.items() if v is not None}
        cases.append({"id": "f%d_c%d_%s" % (fi, ci, fun), "fit": fi, "fun": fun, "args": a})
json.dump({"fits": fits, "cases": cases}, open("spec_%d.json" % seed, "w"))
print(len(fits), len(cases))
