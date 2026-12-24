"""Generate seeded, simulated input sets for the Python/Julia cross-language sweep.

Writes one JSON file per function family to tests/crosslang/inputs/<family>.json.
Each file is a list of 20 cases: {"id": ..., "family": ..., plus family-specific data}.
Seed is fixed (20261128), so the inputs are reproducible.

Run:  python tests/crosslang/gen_inputs.py
"""
import json
import os

import numpy as np

SEED = 20261128
N = 20
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "inputs")

rng = np.random.default_rng(SEED)


def ints(lo, hi, k):
    return [int(v) for v in rng.integers(lo, hi + 1, size=k)]


def unif(lo, hi, k, nd=6):
    return [round(float(v), nd) for v in rng.uniform(lo, hi, size=k)]


def rcorr(p):
    """Random positive-definite correlation matrix (p x p)."""
    A = rng.normal(size=(p, p + 3))
    S = A @ A.T
    d = np.sqrt(np.diag(S))
    R = S / np.outer(d, d)
    return [[round(float(v), 4) for v in row] for row in R]


fam = {}

# ---- escalc: 2x2 tables -------------------------------------------------------------------
cases = []
for i in range(N):
    k = int(rng.integers(4, 9))
    ai, bi, ci, di = ints(0, 30, k), ints(1, 40, k), ints(0, 30, k), ints(1, 40, k)
    if i % 4 == 0:
        ai[0] = 0  # exercise the add/to = "only0" correction
    cases.append(dict(ai=ai, bi=bi, ci=ci, di=di,
                      measures=["OR", "RR", "RD", "AS", "PETO", "PHI", "YUQ", "YUY", "RTET", "OR2DN", "OR2DL"]))
fam["escalc_2x2"] = cases

# ---- escalc: means and SDs ----------------------------------------------------------------
cases = []
for i in range(N):
    k = int(rng.integers(4, 9))
    cases.append(dict(m1i=unif(5, 15, k), m2i=unif(5, 15, k), sd1i=unif(1, 5, k), sd2i=unif(1, 5, k),
                      n1i=ints(5, 60, k), n2i=ints(5, 60, k),
                      measures=["MD", "SMD", "SMDH", "SMD1", "ROM", "CVR", "VR"]))
fam["escalc_means"] = cases

# ---- escalc: correlations -----------------------------------------------------------------
cases = []
for i in range(N):
    k = int(rng.integers(4, 9))
    cases.append(dict(ri=unif(-0.8, 0.8, k, 4), ni=ints(10, 200, k), measures=["COR", "UCOR", "ZCOR"]))
fam["escalc_cor"] = cases

# ---- escalc: proportions and incidence rates ----------------------------------------------
cases = []
for i in range(N):
    k = int(rng.integers(4, 9))
    ni = ints(20, 150, k)
    xi = [int(rng.integers(1, n)) for n in ni]
    x1i, x2i = ints(1, 40, k), ints(1, 40, k)
    t1i, t2i = unif(50, 500, k, 2), unif(50, 500, k, 2)
    cases.append(dict(xi=xi, ni=ni, x1i=x1i, x2i=x2i, t1i=t1i, t2i=t2i,
                      measures_prop=["PR", "PLN", "PLO", "PAS", "PFT"],
                      measures_ir=["IR", "IRLN", "IRS", "IRFT"],
                      measures_irr=["IRR", "IRD", "IRSD"]))
fam["escalc_counts"] = cases

# ---- rma.uni (+ methods) with an optional moderator ---------------------------------------
cases = []
for i in range(N):
    k = int(rng.integers(8, 21))
    vi = unif(0.01, 0.2, k)
    x1 = unif(-1, 1, k, 4)
    tau = float(rng.uniform(0, 0.4))
    yi = [round(float(0.3 + 0.2 * x + rng.normal(0, np.sqrt(v + tau ** 2))), 6) for x, v in zip(x1, vi)]
    cases.append(dict(yi=yi, vi=vi, x1=x1, use_mods=bool(i % 2 == 1),
                      methods=["EE", "DL", "HE", "HS", "SJ", "ML", "REML", "EB", "PM"]))
fam["rma_uni"] = cases

# ---- rma.mh / rma.peto / rma.glmm on 2x2 tables -------------------------------------------
cases = []
for i in range(N):
    k = int(rng.integers(5, 13))
    n1, n2 = ints(20, 120, k), ints(20, 120, k)
    p1 = rng.uniform(0.05, 0.4)
    lor = rng.normal(0.4, 0.3)
    p2 = 1 / (1 + np.exp(-(np.log(p1 / (1 - p1)) + lor)))
    ai = [int(rng.binomial(n, p2)) for n in n1]
    ci = [int(rng.binomial(n, p1)) for n in n2]
    cases.append(dict(ai=ai, bi=[n - a for n, a in zip(n1, ai)], ci=ci, di=[n - c for n, c in zip(n2, ci)],
                      measures_mh=["OR", "RR", "RD"]))
fam["rma_2x2"] = cases

# ---- rma.mv with clusters (and vcalc) -----------------------------------------------------
cases = []
for i in range(N):
    nstudy = int(rng.integers(5, 11))
    study, es, yi, vi, x1 = [], [], [], [], []
    for s in range(nstudy):
        u = rng.normal(0, 0.3)
        m = int(rng.integers(1, 5))
        for j in range(m):
            v = float(rng.uniform(0.01, 0.1))
            xx = float(rng.uniform(-1, 1))
            study.append(s + 1)
            es.append(len(es) + 1)
            vi.append(round(v, 6))
            x1.append(round(xx, 4))
            yi.append(round(float(0.2 + 0.1 * xx + u + rng.normal(0, 0.15) + rng.normal(0, np.sqrt(v))), 6))
    cases.append(dict(study=study, es=es, yi=yi, vi=vi, x1=x1, rho=round(float(rng.uniform(0.2, 0.8)), 3),
                      use_mods=bool(i % 2 == 1)))
fam["rma_mv"] = cases

# ---- rcalc and matreg: correlation matrices ------------------------------------------------
cases = []
for i in range(N):
    p = int(rng.integers(3, 6))
    cases.append(dict(R=rcorr(p), n=int(rng.integers(30, 500))))
fam["corr_matrix"] = cases

# ---- conv.* --------------------------------------------------------------------------------
cases = []
for i in range(N):
    k = int(rng.integers(3, 7))
    lor = unif(-1, 1.5, k, 4)
    se = unif(0.1, 0.5, k, 4)
    out = [round(float(np.exp(m)), 6) for m in lor]
    lb = [round(float(np.exp(m - 1.959964 * s)), 6) for m, s in zip(lor, se)]
    ub = [round(float(np.exp(m + 1.959964 * s)), 6) for m, s in zip(lor, se)]
    med = unif(10, 20, k, 3)
    q1 = [round(m - float(rng.uniform(1, 3)), 3) for m in med]
    q3 = [round(m + float(rng.uniform(1, 3)), 3) for m in med]
    mn = [round(a - float(rng.uniform(1, 4)), 3) for a in q1]
    mx = [round(b + float(rng.uniform(1, 4)), 3) for b in q3]
    nn = ints(20, 200, k)
    ni = ints(100, 400, k)
    n1i = [int(n * rng.uniform(0.3, 0.7)) for n in ni]
    n2i = [int(n * rng.uniform(0.3, 0.7)) for n in ni]
    cases.append(dict(out=out, ci_lb=lb, ci_ub=ub, n=nn,
                      dyi=unif(0.1, 0.9, k, 4), dvi=unif(0.001, 0.02, k, 5),
                      min=mn, q1=q1, median=med, q3=q3, max=mx,
                      ori=unif(1.2, 4, k, 3), ri=unif(0.05, 0.4, k, 3), ni=ni, n1i=n1i, n2i=n2i))
fam["conv"] = cases

# ---- transf.* ------------------------------------------------------------------------------
# name -> (lo, hi, kind). kind: plain | targs_tau2 | ni | ti | targs_ni | targs_sd | n12 | pi | pc
TR = {
    "rtoz": (-0.9, 0.9, "plain"), "ztor": (-2, 2, "plain"), "ztor_int": (-2, 2, "tau2"),
    "ztor_mode": (-2, 2, "tau2"), "r2toz": (0.01, 0.9, "plain"), "ztor2": (-2, 2, "plain"),
    "exp_int": (-2, 2, "tau2"), "exp_mode": (-2, 2, "tau2"),
    "logit": (0.01, 0.99, "plain"), "ilogit": (-3, 3, "plain"), "ilogit_int": (-3, 3, "tau2"),
    "ilogit_mode": (-3, 3, "tau2"), "arcsin": (0.01, 0.99, "plain"), "iarcsin": (0.05, 1.5, "plain"),
    "iarcsin_int": (0.05, 1.5, "tau2"), "iarcsin_mode": (0.05, 1.5, "tau2"),
    "probit": (0.01, 0.99, "plain"), "iprobit": (-3, 3, "plain"), "iprobit_int": (-3, 3, "tau2"),
    "iprobit_mode": (-3, 3, "tau2"), "pft": (0.01, 0.99, "ni"), "ipft": (0.2, 1.4, "ni"),
    "ipft_hm": (0.2, 1.4, "targs_ni"), "isqrt": (0.05, 3, "plain"), "irft": (0.1, 2, "ti"),
    "iirft": (0.1, 2, "ti"), "ahw": (0.05, 0.95, "plain"), "iahw": (0.05, 0.7, "plain"),
    "iahw_int": (0.05, 0.7, "tau2"), "iahw_mode": (0.05, 0.7, "tau2"), "abt": (0.05, 0.95, "plain"),
    "iabt": (0.1, 3, "plain"), "iabt_int": (0.1, 3, "tau2"), "iabt_mode": (0.1, 3, "tau2"),
    "dtou1": (-2, 2, "plain"), "dtou2": (-2, 2, "plain"), "dtou3": (-2, 2, "plain"),
    "dtoovl": (-2, 2, "plain"), "dtocles": (-2, 2, "plain"), "clestod": (0.05, 0.95, "plain"),
    "dtocles_int": (-2, 2, "tau2"), "dtocliffd": (-2, 2, "plain"), "dtobesd": (-2, 2, "plain"),
    "dtomd": (-2, 2, "targs_sd"), "dtorpb": (-2, 2, "n12"), "dtorbis": (-2, 2, "n12"),
    "rpbtorbis": (-0.7, 0.7, "pi"), "rtorpb": (-0.7, 0.7, "pi"), "rtod": (-0.7, 0.7, "n12"),
    "rpbtod": (-0.7, 0.7, "n12"), "lnortord": (-2, 2, "pc"), "lnortorr": (-2, 2, "pc"),
    "lnortod_norm": (-2, 2, "plain"), "lnortod_logis": (-2, 2, "plain"), "dtolnor_norm": (-2, 2, "plain"),
    "dtolnor_logis": (-2, 2, "plain"), "lnortortet_pearson": (-3, 3, "plain"),
    "lnortortet_digby": (-3, 3, "plain"),
}
cases = []
for i in range(N):
    calls = []
    for name, (lo, hi, kind) in TR.items():
        k = 5
        c = dict(fn=name, kind=kind, xi=unif(lo, hi, k))
        if kind == "tau2":
            c["tau2"] = round(float(rng.uniform(0.01, 0.5)), 4)
        elif kind in ("ni", "targs_ni"):
            c["ni"] = ints(10, 200, k)
        elif kind == "ti":
            c["ti"] = unif(10, 200, k, 2)
        elif kind == "targs_sd":
            c["sd"] = round(float(rng.uniform(1, 20)), 3)
        elif kind == "n12":
            if i % 2 == 1:  # half the cases with explicit group sizes
                c["n1i"], c["n2i"] = ints(10, 100, k), ints(10, 100, k)
        elif kind == "pi":
            c["pi"] = round(float(rng.uniform(0.1, 0.9)), 3)
        elif kind == "pc":
            c["pc"] = round(float(rng.uniform(0.05, 0.6)), 3)
        calls.append(c)
    cases.append(dict(calls=calls))
fam["transf"] = cases

# ---- bldiag and aggregate.escalc and to.long / to.table ------------------------------------
cases = []
for i in range(N):
    blocks = []
    for b in range(int(rng.integers(2, 4))):
        r, c = int(rng.integers(1, 4)), int(rng.integers(1, 4))
        blocks.append([[round(float(v), 3) for v in row] for row in rng.normal(size=(r, c))])
    k = int(rng.integers(6, 13))
    cluster = sorted(ints(1, max(2, k // 2), k))
    cases.append(dict(blocks=blocks, yi=unif(-1, 1, k), vi=unif(0.01, 0.2, k), cluster=cluster,
                      rho=round(float(rng.uniform(0.1, 0.9)), 3),
                      ai=ints(0, 30, 4), bi=ints(1, 40, 4), ci=ints(0, 30, 4), di=ints(1, 40, 4)))
fam["containers"] = cases

os.makedirs(OUT, exist_ok=True)
for f, cs in fam.items():
    for j, c in enumerate(cs):
        c["id"] = f"{f}-{j + 1:02d}"
        c["family"] = f
    with open(os.path.join(OUT, f + ".json"), "w") as fh:
        json.dump(cs, fh, indent=1)
print("wrote", {f: len(c) for f, c in fam.items()}, "to", OUT)
