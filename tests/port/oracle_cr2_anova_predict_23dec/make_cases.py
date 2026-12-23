"""Writes cases.json: the cases of the clubSandwich anova()/predict() comparison with R (23 Dec 2026).

Each case is one model, one robust(..., clubSandwich=TRUE) call and one anova() or predict() call, all in R's own
argument names (the Python test turns dots into underscores).  Run: python3 make_cases.py
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))

# model name -> data set, cluster variable
MODELS = {
    # rma.uni
    "bcg_uni_abyr": ("bcg", "trial"), "bcg_uni_ablat": ("bcg", "trial"), "bcg_uni_int": ("bcg", "trial"),
    "bcg_uni_noint": ("bcg", "trial"), "bcg_uni_w": ("bcg", "trial"), "bcg_uni_unw": ("bcg", "trial"),
    "bcg_uni_alloc": ("bcg", "alloc"), "bcg_uni_abyr_alloc": ("bcg", "alloc"),
    "kon_uni_year": ("kon", "district"), "bcg_uni_wint": ("bcg", "trial"), "bcg_uni_wnoint": ("bcg", "trial"),
    # rma.mv
    "bcg_mv_abyr": ("bcg", "trial"), "bcg_mv_ablat": ("bcg", "trial"), "bcg_mv_int": ("bcg", "trial"),
    "bcg_mv_noint": ("bcg", "trial"), "bcg_mv_w": ("bcg", "trial"), "bcg_mv_fac": ("bcg", "trial"),
    "kon_mv_year": ("kon", "district"), "kon_mv_int": ("kon", "district"), "kon_mv_w": ("kon", "district"),
    "assink_mv_year": ("assink", "study"), "assink_mv_dt": ("assink", "study"), "assink_mv_int": ("assink", "study"),
    "berkey_mv": ("berkey", "trial"), "berkey_mv_int": ("berkey", "trial"), "bcg_mv_wint": ("bcg", "trial"),
}
P = {"bcg_uni_abyr": 3, "bcg_uni_ablat": 2, "bcg_uni_int": 1, "bcg_uni_noint": 1, "bcg_uni_w": 3, "bcg_uni_unw": 3,
     "bcg_uni_alloc": 2, "bcg_uni_abyr_alloc": 3, "kon_uni_year": 2,
     "bcg_mv_abyr": 3, "bcg_mv_ablat": 2, "bcg_mv_int": 1, "bcg_mv_noint": 1, "bcg_mv_w": 3, "bcg_mv_fac": 4,
     "kon_mv_year": 2, "kon_mv_int": 1, "kon_mv_w": 2, "assink_mv_year": 2, "assink_mv_dt": 4, "assink_mv_int": 1,
     "berkey_mv": 2, "berkey_mv_int": 1, "bcg_uni_wint": 1, "bcg_uni_wnoint": 1, "bcg_mv_wint": 1}

cases = []


def add(model, rob, fun, args, tag):
    cases.append({"id": "%03d_%s_%s" % (len(cases) + 1, model, tag), "model": model, "robust": rob, "fun": fun,
                  "args": args})


def rows(p, *idx_rows):
    return [list(r) for r in idx_rows]


# ---- the example of the task: dat.bcg, RR, rma.mv(yi, vi, mods=~ablat+year, random=~1|trial)
D = {}
add("bcg_mv_abyr", D, "anova", {"btt": 2}, "btt2")
add("bcg_mv_abyr", D, "anova", {"X": [[0, 1, 0], [0, 1, 1]]}, "X2rows")
add("bcg_mv_abyr", D, "predict", {"newmods": [[10, 1970], [50, 1940]]}, "newmods2")

# ---- anova(btt) over models, all coefficient subsets
for m in ["bcg_uni_abyr", "bcg_mv_abyr", "bcg_mv_fac", "bcg_uni_w", "bcg_mv_w", "kon_mv_year", "assink_mv_dt",
          "berkey_mv", "bcg_uni_ablat", "kon_uni_year", "bcg_mv_ablat", "assink_mv_year", "bcg_uni_abyr_alloc"]:
    p = P[m]
    add(m, D, "anova", {}, "default")
    for b in range(1, p + 1):
        add(m, D, "anova", {"btt": b}, "btt%d" % b)
    if p >= 3:
        add(m, D, "anova", {"btt": [2, 3]}, "btt23")
    if p >= 2:
        add(m, D, "anova", {"btt": list(range(1, p + 1))}, "bttall")
add("bcg_mv_abyr", D, "anova", {"btt": [2, 3], "rhs": [0.1, -0.2]}, "btt_rhs")
add("bcg_uni_abyr", D, "anova", {"btt": 2, "rhs": 0.05}, "btt_rhs1")
add("bcg_mv_abyr", D, "anova", {"btt": [[2], [3], [2, 3]]}, "btt_list")
add("bcg_mv_abyr", D, "anova", {"btt": [[2], [3], [2, 3]], "adjust": "holm"}, "btt_list_holm")
add("bcg_mv_abyr", D, "anova", {"btt": 2, "adjust": "bonferroni"}, "btt_adjust")
add("bcg_uni_int", D, "anova", {}, "int_default")
add("bcg_mv_int", D, "anova", {}, "int_default")
add("kon_mv_int", D, "anova", {}, "int_default")
add("assink_mv_int", D, "anova", {}, "int_default")
add("bcg_mv_noint", D, "anova", {}, "noint_default")
add("berkey_mv_int", D, "anova", {}, "int_default")

# ---- anova(btt) over wald_test choices and vcov types
for wt in ["chi-sq", "Naive-F", "Naive-Fp", "HTA", "HTB", "HTZ", "EDF", "EDT"]:
    for m in ["bcg_mv_abyr", "bcg_uni_abyr"]:
        add(m, {"wald_test": wt}, "anova", {"btt": [2, 3]}, "wald_" + wt)
    add("kon_mv_year", {"wald_test": wt}, "anova", {"btt": 2}, "wald_" + wt)
    add("bcg_mv_abyr", {"wald_test": wt}, "anova", {"X": [[0, 1, 0], [0, 0, 1]]}, "Xwald_" + wt)
for vt in ["CR0", "CR1", "CR1p", "CR1S", "CR2", "CR3"]:
    for m in ["bcg_mv_abyr", "bcg_uni_abyr", "kon_mv_year", "bcg_mv_w"]:
        add(m, {"vcov": vt}, "anova", {"btt": 2}, "vcov_" + vt)
    add("bcg_mv_abyr", {"vcov": vt}, "anova", {"X": [[0, 1, 0], [0, 1, 1]]}, "Xvcov_" + vt)
    add("bcg_mv_abyr", {"vcov": vt}, "predict", {"newmods": [[10, 1970], [50, 1940]]}, "pvcov_" + vt)
    add("kon_mv_year", {"vcov": vt}, "predict", {"newmods": [1990, 1980, 1970]}, "pvcov_" + vt)

# ---- anova(X)
add("bcg_mv_abyr", D, "anova", {"X": [0, 1, 0]}, "X1row")
add("bcg_mv_abyr", D, "anova", {"X": [1, 35, 1970]}, "X1row_full")
add("bcg_mv_abyr", D, "anova", {"X": [[1, 0, 0], [0, 1, 0], [0, 0, 1]]}, "X_identity")
add("bcg_mv_abyr", D, "anova", {"X": [[0, 1, 0], [0, 1, 1], [0, 0, 1]]}, "X3rows")
add("bcg_mv_abyr", D, "anova", {"X": [[0, 1, 0], [0, 2, 0]]}, "X_rankdef")
add("bcg_mv_abyr", D, "anova", {"X": [[10, 1970], [50, 1940]]}, "X_nointcols")
add("bcg_mv_abyr", D, "anova", {"X": [[0, 1, 0], [0, 1, 1]], "rhs": [0.1, 0.2]}, "X_rhs")
add("bcg_mv_abyr", D, "anova", {"X": [[0, 1, 0], [0, 1, 1]], "adjust": "holm"}, "X_adjust")
add("bcg_mv_abyr", D, "anova", {"X": [[0, 1], [0, 1, 1]]}, "X_ragged_skip") if False else None
add("bcg_mv_abyr", D, "anova", {"X": [0, 1]}, "X_wrongcols")
add("bcg_mv_abyr", D, "anova", {"X": [[0, 1, 0], [0, 1, 1]], "digits": 2}, "X_digits2")
add("bcg_uni_abyr", D, "anova", {"X": [[0, 1, 0], [0, 1, 1]]}, "X2rows")
add("bcg_uni_abyr", D, "anova", {"X": [0, 0, 1]}, "X1row")
add("bcg_uni_abyr", D, "anova", {"X": [[0, 1, 0], [0, 0, 1]], "rhs": 0.1}, "X_rhs")
add("bcg_uni_ablat", D, "anova", {"X": [[1, 10], [1, 50], [1, 30]]}, "X3rows")
add("kon_mv_year", D, "anova", {"X": [[1, 1970], [1, 1980]]}, "X2rows")
add("kon_mv_year", D, "anova", {"X": [[0, 1], [1, 0]]}, "X_swap")
add("assink_mv_dt", D, "anova", {"X": [[0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]}, "X3rows")
add("assink_mv_dt", D, "anova", {"X": [[0, 1, 0, 0], [0, 0, 1, -1]]}, "Xdiff")
add("berkey_mv", D, "anova", {"X": [[1, -1]]}, "Xdiff")
add("berkey_mv", D, "anova", {"X": [[1, 0], [0, 1]]}, "Xid")
add("bcg_mv_w", D, "anova", {"X": [[0, 1, 0], [0, 1, 1]]}, "X2rows")
add("bcg_uni_w", D, "anova", {"X": [[0, 1, 0], [0, 1, 1]]}, "X2rows")
add("bcg_mv_fac", D, "anova", {"X": [[0, 0, 1, 0], [0, 0, 0, 1], [0, 0, 1, -1]]}, "X3rows")
add("bcg_mv_int", D, "anova", {"X": [1]}, "X_int")
add("bcg_uni_int", D, "anova", {"X": [1]}, "X_int")
for ct in ["z", "naive-t", "naive-tp", "Satterthwaite", "saddlepoint"]:
    for m in ["bcg_mv_abyr", "bcg_uni_abyr"]:
        add(m, {"coef_test": ct}, "anova", {"X": [[0, 1, 0], [0, 1, 1]]}, "Xcoef_" + ct)
        add(m, {"coef_test": ct}, "anova", {"btt": 2}, "bttcoef_" + ct)
    add("kon_mv_year", {"coef_test": ct}, "anova", {"X": [[0, 1], [1, 1970]]}, "Xcoef_" + ct)
add("bcg_mv_abyr", {"coef_test": "z", "conf_test": "Satterthwaite"}, "anova", {"X": [[0, 1, 0]]}, "Xconf_other")
add("bcg_mv_abyr", {"coef_test": "naive-t", "wald_test": "chi-sq"}, "anova", {"X": [[0, 1, 0], [0, 1, 1]]}, "Xmix")

# ---- predict
bcg2 = [[10, 1970], [50, 1940]]
for m in ["bcg_mv_abyr", "bcg_uni_abyr", "bcg_mv_w", "bcg_uni_w", "bcg_uni_unw"]:
    add(m, D, "predict", {}, "none")
    add(m, D, "predict", {"newmods": bcg2}, "newmods2")
    add(m, D, "predict", {"newmods": [30, 1960]}, "newmods1")
    add(m, D, "predict", {"newmods": bcg2, "addx": True}, "addx")
    add(m, D, "predict", {"newmods": bcg2, "level": 90}, "level90")
    add(m, D, "predict", {"newmods": bcg2, "intercept": False}, "nointercept")
    add(m, D, "predict", {"newmods": [[1, 10, 1970], [1, 50, 1940]]}, "newmods_full")
    add(m, D, "predict", {"newmods": bcg2, "transf": "exp"}, "transf_exp")
    add(m, D, "predict", {"newmods": bcg2, "vcov": True}, "vcov")
    add(m, D, "predict", {"newmods": bcg2, "predtype": "simple"}, "pt_simple")
    add(m, D, "predict", {"newmods": bcg2, "predtype": "riley"}, "pt_riley")
    add(m, D, "predict", {"newmods": bcg2, "predtype": "t"}, "pt_t")
    add(m, D, "predict", {"newmods": bcg2, "adjust": True}, "adjust")
    add(m, D, "predict", {"newmods": bcg2, "newvi": 0.01}, "newvi")
    add(m, D, "predict", {"newmods": bcg2, "prob": "<0"}, "prob")
for ct in ["z", "naive-t", "naive-tp", "Satterthwaite", "saddlepoint"]:
    for m in ["bcg_mv_abyr", "bcg_uni_abyr", "kon_mv_year"]:
        nm = bcg2 if m != "kon_mv_year" else [1990, 1980, 1970]
        add(m, {"coef_test": ct}, "predict", {"newmods": nm}, "coef_" + ct)
        add(m, {"coef_test": ct}, "predict", {"newmods": nm, "predtype": "riley"}, "coef_riley_" + ct)
        add(m, {"coef_test": ct}, "predict", {}, "coef_none_" + ct)
for m in ["bcg_mv_ablat", "bcg_uni_ablat"]:
    add(m, D, "predict", {"newmods": [10, 20, 30, 40, 50]}, "newmods5")
    add(m, D, "predict", {"newmods": [[10], [20]], "addx": True}, "newmods_col")
    add(m, D, "predict", {"newmods": [0]}, "newmods_zero")
    add(m, D, "predict", {"newmods": [0], "intercept": False}, "zero_nointercept")
    add(m, D, "predict", {"newmods": [0, 10], "intercept": False}, "nointercept_two")
    add(m, D, "predict", {"newmods": [10], "intercept": False, "addx": True}, "nointercept_one")
    add(m, D, "predict", {}, "none")
for m in ["bcg_uni_int", "bcg_mv_int", "kon_mv_int", "assink_mv_int", "berkey_mv_int", "bcg_mv_noint"]:
    add(m, D, "predict", {}, "int_none")
    add(m, D, "predict", {"level": 80, "transf": "exp"}, "int_level80_exp")
    add(m, {"coef_test": "naive-tp"}, "predict", {}, "int_naivetp")
    add(m, {"coef_test": "z"}, "predict", {}, "int_z")
    add(m, D, "predict", {"addx": True, "vcov": True}, "int_addx_vcov")
add("kon_mv_year", D, "predict", {}, "none")
add("kon_mv_year", D, "predict", {"newmods": [1990, 1980, 1970], "addx": True}, "newmods3")
add("kon_mv_year", D, "predict", {"newmods": [1970]}, "newmods1")
add("kon_mv_year", D, "predict", {"newmods": [1990, 1980], "intercept": False}, "nointercept")
add("kon_mv_year", D, "predict", {"newmods": [1990, 1980], "vcov": True, "transf": "exp"}, "vcov_transf")
add("kon_mv_year", D, "predict", {"newmods": [1990, 1980], "hetvar": [0.1, 0.2]}, "hetvar")
add("kon_uni_year", D, "predict", {"newmods": [1990, 1980, 1970]}, "newmods3")
add("kon_uni_year", D, "predict", {}, "none")
add("kon_mv_w", D, "predict", {"newmods": [1990, 1980, 1970]}, "newmods3")
add("assink_mv_year", D, "predict", {"newmods": [1990, 2000, 2010]}, "newmods3")
add("assink_mv_year", D, "predict", {}, "none")
add("assink_mv_dt", D, "predict", {"newmods": [[1990, 1, 0, 0], [2000, 0, 1, 0], [2000, 0, 0, 1]]}, "newmods3")
add("assink_mv_dt", D, "predict", {"newmods": [[1990, 1, 0, 0], [2000, 0, 1, 0], [2000, 0, 0, 1]], "level": 99, "addx": True}, "newmods3_l99")
add("assink_mv_dt", D, "predict", {"newmods": [[1990, 1, 0, 0]], "vcov": True}, "newmods1_vcov")
add("assink_mv_dt", D, "predict", {}, "none")
add("assink_mv_dt", {"vcov": "CR3"}, "predict", {"newmods": [[1990, 1, 0, 0], [2000, 0, 1, 0]]}, "CR3")
add("berkey_mv", D, "predict", {"newmods": [[1, 0], [0, 1]]}, "newmods_full")
add("berkey_mv", D, "predict", {"newmods": [[1, 0], [0, 1]], "tau2.levels": [1, 2]}, "tau2lev")
add("berkey_mv", D, "predict", {}, "none")
add("berkey_mv", D, "predict", {"newmods": [[1, 0], [0, 1]], "addx": True, "vcov": True}, "addx_vcov")
add("bcg_mv_fac", D, "predict", {"newmods": [[10, 1, 0], [30, 0, 1], [50, 0, 0]]}, "newmods3")
add("bcg_mv_fac", D, "predict", {"newmods": [[10, 1, 0]], "addx": True}, "newmods1")
add("bcg_uni_alloc", D, "predict", {"newmods": [[1, 0], [0, 1]]}, "alloc_clusters3")
add("bcg_uni_alloc", D, "anova", {}, "alloc_clusters3")
add("bcg_uni_alloc", D, "anova", {"X": [[0, 1], [1, 0]]}, "alloc_X")
add("bcg_uni_abyr_alloc", D, "predict", {"newmods": bcg2}, "alloc_clusters3")
add("bcg_uni_abyr_alloc", D, "anova", {"btt": 2}, "alloc_clusters3_btt2")
add("bcg_uni_abyr_alloc", D, "anova", {"X": [[0, 1, 0], [0, 0, 1]]}, "alloc_X")
add("bcg_uni_abyr_alloc", {"coef_test": "naive-tp"}, "predict", {"newmods": bcg2}, "alloc_naivetp")
add("bcg_uni_abyr_alloc", {"coef_test": "naive-t"}, "predict", {"newmods": bcg2}, "alloc_naivet")

# ---- weights with a single coefficient: R's linear_contrast() and Wald_test() on 4-d arrays
for m in ["bcg_uni_wint", "bcg_uni_wnoint", "bcg_mv_wint"]:
    add(m, D, "anova", {}, "default")
    add(m, D, "anova", {"X": [1]}, "X1")
    add(m, D, "anova", {"X": [[1], [2]]}, "X2")
    add(m, D, "predict", {}, "none")
    add(m, D, "predict", {"newmods": [10]}, "newmods1") if m == "bcg_uni_wnoint" else None
    add(m, D, "predict", {"level": 90, "addx": True}, "level90")
    for wt in ["chi-sq", "Naive-F", "Naive-Fp", "HTA", "HTB", "EDF", "EDT"]:
        add(m, {"wald_test": wt}, "anova", {}, "wald_" + wt)
    for ct in ["z", "naive-t", "naive-tp"]:
        add(m, {"coef_test": ct}, "anova", {"X": [1]}, "Xcoef_" + ct)
        add(m, {"coef_test": ct}, "predict", {}, "coef_" + ct)
add("bcg_uni_w", {"coef_test": "naive-tp"}, "predict", {"newmods": bcg2}, "naivetp")
add("bcg_uni_w", {"coef_test": "z"}, "anova", {"X": [[0, 1, 0], [0, 1, 1]]}, "Xz")
add("bcg_mv_w", {"coef_test": "naive-t"}, "predict", {"newmods": bcg2}, "naivet")
add("bcg_mv_w", {"coef_test": "naive-t", "wald_test": "chi-sq"}, "anova", {"X": [[0, 1, 0], [0, 1, 1]]}, "Xnaivet")

with open(os.path.join(HERE, "cases.json"), "w") as fh:
    json.dump({"models": {k: list(v) for k, v in MODELS.items()}, "cases": [c for c in cases if c]}, fh, indent=0)
print(len([c for c in cases if c]), "cases")
