# SPDX-License-Identifier: GPL-2.0-or-later
"""R 5.3-4 cross-check of metafor.tr_list_rma_vcovmat ([.list.rma, $<-.list.rma, head/tail.list.rma,
as.data.frame/as.matrix.list.rma, [.vcovmat, as.data.frame of anova.rma / list.anova.rma / confint.rma /
list.confint.rma / vif.rma, print.list.anova.rma) against
oracle_tr/list_rma_vcovmat_container_methods_and_as_data_frame_coercions.json
(make_list_rma_vcovmat_container_methods_and_as_data_frame_coercions.R; simulated data only).
Tolerance 1e-8 relative (atol 1e-12), except for values that come from R's iterative rma.ls fit (rtol 1e-5: R's own
alpha estimates move by ~5e-7 relative when rel.tol is tightened) and its profile-likelihood CI bounds (rtol 1e-4:
uniroot's default tol is .Machine$double.eps^0.25 ~ 1.2e-4). These looser tolerances belong to the fits, not to the
container code under test; every other case is held to 1e-8.
Run: python tests/port/test_tr_list_rma_vcovmat_container_methods_and_as_data_frame_coercions.py   (also collected by pytest)."""
import json
import os
import warnings

import numpy as np

from metafor import rma_uni, predict, rstandard, blup, anova, confint
from metafor.bias_tests import vif
from metafor import tr_list_rma_vcovmat as T

HERE = os.path.dirname(os.path.abspath(__file__))
O = json.load(open(os.path.join(HERE, "oracle_tr", "list_rma_vcovmat_container_methods_and_as_data_frame_coercions.json")))
OUT = O["outputs"]
D = {k: (np.array(v, dtype=float) if k != "slab" else list(v)) for k, v in O["inputs"]["dat"].items()}
RT, AT = 1e-8, 1e-12


def L(v):
    return v if isinstance(v, list) else [v]


def num(v):
    return np.array([np.nan if a is None else a for a in L(v)], dtype=float)


def close(g, e):
    g, e = np.asarray(g, dtype=float).ravel(), num(e)
    return g.shape == e.shape and bool(np.allclose(g, e, rtol=RT, atol=AT, equal_nan=True))


with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    kw = dict(data=D, slab=D["slab"])
    res = rma_uni(D["yi"], D["vi"], mods="~ x1 + x2", **kw)
    resk = rma_uni(D["yi"], D["vi"], mods="~ x1 + x2", test="knha", **kw)
    res0 = rma_uni(D["yi"], D["vi"], **kw)
    resFE = rma_uni(D["yi"], D["vi"], mods="~ x1", method="FE", **kw)
    resFE2 = rma_uni(D["yi"], D["vi"], mods="~ x1 + x2", method="FE", data=D)
    resML = rma_uni(D["yi"], D["vi"], mods="~ x1 + x2", method="ML", **kw)
    resML1 = rma_uni(D["yi"], D["vi"], mods="~ x1", method="ML", **kw)
    resls = rma_uni(D["yi"], D["vi"], mods="~ x1", scale="~ z1 + x2", **kw)
    resls1 = rma_uni(D["yi"], D["vi"], mods="~ x1", scale="~ z1", data=D)
    pr = predict(res)
    prt = predict(res, transf=np.exp)
    prx = predict(res, addx=True)
    prfe = predict(resFE)
    rs = rstandard(res)
    bl = blup(res0)


def chk_list(g, key):
    e = OUT[key]
    if g is None or e is None:
        return g is None and e is None, "None mismatch"
    for nm, ev in e["columns"].items():
        k = nm.replace(".", "_")
        if k not in g:
            return False, "missing column " + nm
        if isinstance(ev, dict):
            gv = np.asarray(g[k])
            if not close(gv, sum((L(r) for r in ev["rows"]), [])):
                return False, nm
        elif not close(g[k], ev):
            return False, nm
    if list(map(str, np.atleast_1d(g.slab))) != L(e["slab"]):
        return False, "slab"
    cols = T._col_keys(g.to_dict())
    exp_cols = [n.replace(".", "_") for n in e["names"][:e["names"].index("slab")]]
    if cols != exp_cols:
        return False, "names %s vs %s" % (cols, exp_cols)
    return True, ""


def chk_frame(g, key, strcols=()):
    e = OUT[key]
    if "dim" in e:
        return chk_mat(g, key)
    if g.names != e["names"]:
        return False, "names %s vs %s" % (g.names, e["names"])
    if [str(r) for r in g.row_names] != L(e["rownames"]):
        return False, "rownames %s vs %s" % (g.row_names, e["rownames"])
    for nm in e["names"]:
        ev = e["columns"][nm]
        gv = g[nm]
        if isinstance(L(ev)[0], str):
            if [str(a) for a in gv] != L(ev):
                return False, nm
        elif not close(gv, ev):
            return False, nm
    return True, ""


def chk_mat(g, key):
    e = OUT[key]
    if e.get("vector"):
        if isinstance(g, float):
            return close([g], e["values"]), "scalar"
        ok = close(list(g.values()) if hasattr(g, "values") and callable(g.values) else g, e["values"])
        if e["names"] is not None:
            ok = ok and list(g.keys()) == L(e["names"])
        return ok, "vector"
    g_dim = list(np.asarray(g).shape)
    if g_dim != L(e["dim"]):
        return False, "dim %s vs %s" % (g_dim, e["dim"])
    if not close(np.asarray(g), sum((L(r) for r in e["rows"]), [])):
        return False, "values"
    if e["rownames"] is not None and list(g.rownames) != L(e["rownames"]):
        return False, "rownames"
    if e["colnames"] is not None and list(g.colnames) != L(e["colnames"]):
        return False, "colnames %s vs %s" % (g.colnames, e["colnames"])
    ecls = L(e["class"])
    if ("vcovmat" in ecls) != ("vcovmat" in (getattr(g, "cls", None) or ())):
        return False, "class"
    return True, ""


def text_eq(g, key):
    return g == OUT[key] + "\n", "text"


pr2 = T.set_list_rma(pr, "foo", np.arange(1, 11) * 1.5)
pr3 = T.set_list_rma(pr, "se", pr.se * 2)
pr4 = T.set_list_rma(pr, "method", "ML")
vo = T.vcov_mat(res, "obs")
vf = T.vcov_mat(res, "fitted")
vr = T.vcov_mat(res, "resid")
Xh = np.array([[1, 0.5, 1], [1, -1, 0.5], [1, 0, 0]])
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    lci = confint(resls)

CASES = [
    ("pred", lambda: chk_list(pr, "pred")),
    ("pred_sub_int", lambda: chk_list(T.subset_list_rma(pr, [1, 3, 4]), "pred_sub_int")),
    ("pred_sub_neg", lambda: chk_list(T.subset_list_rma(pr, np.arange(1, 9)), "pred_sub_neg")),
    ("pred_sub_lgl", lambda: chk_list(T.subset_list_rma(pr, lambda p: p.pred > 0.3), "pred_sub_lgl")),
    ("pred_sub_rev", lambda: chk_list(T.subset_list_rma(pr, [6, 2]), "pred_sub_rev")),
    ("pred_sub_oob", lambda: (T.subset_list_rma(pr, [0, 19]) is None) == OUT["pred_sub_oob"]),
    ("pred_sub_empty", lambda: (T.subset_list_rma(pr, []) is None) == OUT["pred_sub_empty"]),
    ("pred_sub_missing", lambda: chk_list(T.subset_list_rma(pr), "pred_sub_missing")),
    ("pred_head", lambda: chk_list(T.head_list_rma(pr), "pred_head")),
    ("pred_head3", lambda: chk_list(T.head_list_rma(pr, 3), "pred_head3")),
    ("pred_headneg", lambda: chk_list(T.head_list_rma(pr, -7), "pred_headneg")),
    ("pred_head0", lambda: (T.head_list_rma(pr, 0) is None) == OUT["pred_head0"]),
    ("pred_head20", lambda: chk_list(T.head_list_rma(pr, 20), "pred_head20")),
    ("pred_tail", lambda: chk_list(T.tail_list_rma(pr), "pred_tail")),
    ("pred_tail3", lambda: chk_list(T.tail_list_rma(pr, 3), "pred_tail3")),
    ("pred_tailneg", lambda: chk_list(T.tail_list_rma(pr, -8), "pred_tailneg")),
    ("pred_tail_print", lambda: (T.tail_list_rma(pr, 3).format() == OUT["pred_tail_print"] + "\n", "text")),
    ("pred_set_new", lambda: chk_list(pr2, "pred_set_new")),
    ("pred_set_new_df", lambda: chk_frame(T.as_data_frame_list_rma(pr2), "pred_set_new_df")),
    ("pred_set_old", lambda: chk_list(pr3, "pred_set_old")),
    ("pred_set_meta", lambda: [T._rname(k) for k in pr4.keys()] == OUT["pred_set_meta"]["names"] and pr4.method == "ML"),
    ("pred_df", lambda: chk_frame(T.as_data_frame_list_rma(pr), "pred_df")),
    ("pred_mat", lambda: chk_mat(T.as_matrix_list_rma(pr), "pred_mat")),
    ("predt_df", lambda: chk_frame(T.as_data_frame_list_rma(prt), "predt_df")),
    ("predt_mat", lambda: chk_mat(T.as_matrix_list_rma(prt), "predt_mat")),
    ("predt_sub", lambda: chk_list(T.subset_list_rma(prt, [1, 2]), "predt_sub")),
    ("predx_df", lambda: chk_frame(T.as_data_frame_list_rma(prx), "predx_df")),
    ("predx_mat", lambda: chk_mat(T.as_matrix_list_rma(prx), "predx_mat")),
    ("predx_sub", lambda: chk_list(T.subset_list_rma(prx, [0, 2]), "predx_sub")),
    ("predfe_df", lambda: chk_frame(T.as_data_frame_list_rma(prfe), "predfe_df")),
    ("predfe_mat", lambda: chk_mat(T.as_matrix_list_rma(prfe), "predfe_mat")),
    ("rs", lambda: chk_list(rs, "rs")),
    ("rs_sub", lambda: chk_list(T.subset_list_rma(rs, [1, 8]), "rs_sub")),
    ("rs_df", lambda: chk_frame(T.as_data_frame_list_rma(rs), "rs_df")),
    ("rs_mat", lambda: chk_mat(T.as_matrix_list_rma(rs), "rs_mat")),
    ("blup_df", lambda: chk_frame(T.as_data_frame_list_rma(bl), "blup_df")),
    ("blup_tail", lambda: chk_list(T.tail_list_rma(bl, 2), "blup_tail")),
    ("vobs", lambda: chk_mat(vo, "vobs")),
    ("vobs_sub", lambda: chk_mat(T.subset_vcovmat(vo, slice(0, 3), slice(0, 3)), "vobs_sub")),
    ("vobs_sub_rows", lambda: chk_mat(T.subset_vcovmat(vo, [1, 4]), "vobs_sub_rows")),
    ("vobs_row", lambda: chk_mat(T.subset_vcovmat(vo, 0), "vobs_row")),
    ("vobs_scalar", lambda: chk_mat(T.subset_vcovmat(vo, 1, 1), "vobs_scalar")),
    ("vobs_drop", lambda: chk_mat(T.subset_vcovmat(vo, 0, slice(0, 3), drop=False), "vobs_drop")),
    ("vobs_print", lambda: (T.format_vcovmat(
        T.subset_vcovmat(vo, slice(0, 3), slice(0, 3))) == OUT["vobs_print"] + "\n", "text")),
    ("vfit_sub", lambda: chk_mat(T.subset_vcovmat(vf, [0, 3], [0, 3]), "vfit_sub")),
    ("vres_sub", lambda: chk_mat(T.subset_vcovmat(vr, slice(1, 4), slice(1, 4)), "vres_sub")),
    ("an_btt", lambda: chk_frame(T.as_data_frame_anova(anova(res)), "an_btt")),
    ("an_btt2", lambda: chk_frame(T.as_data_frame_anova(anova(res, btt=3)), "an_btt2")),
    ("an_btt_knha", lambda: chk_frame(T.as_data_frame_anova(anova(resk)), "an_btt_knha")),
    ("an_Xb", lambda: chk_frame(T.as_data_frame_anova(anova(res, X=Xh)), "an_Xb")),
    ("an_Xb_knha", lambda: chk_frame(T.as_data_frame_anova(anova(resk, X=Xh)), "an_Xb_knha")),
    ("an_lrt", lambda: chk_frame(T.as_data_frame_anova(anova(resML, resML1)), "an_lrt")),
    ("an_lrt_fe", lambda: chk_frame(T.as_data_frame_anova(anova(resFE2, resFE)), "an_lrt_fe")),
    ("an_att", lambda: chk_frame(T.as_data_frame_anova(anova(resls, att=[2, 3])), "an_att")),
    ("an_Za", lambda: chk_frame(T.as_data_frame_anova(anova(resls, Z=np.array([[0, 1, 0], [0, 0, 1]]))), "an_Za")),
    ("an_lrt_ls", lambda: chk_frame(T.as_data_frame_anova(anova(resls, resls1)), "an_lrt_ls")),
    ("la_df", lambda: chk_frame(T.as_data_frame_list_anova(anova(res, btt=[[2], [3], [2, 3]])), "la_df")),
    ("la_names", lambda: list(anova(res, btt=[[2], [3], [2, 3]]).keys()) == OUT["la_names"]),
    ("la_print", lambda: text_eq(T.format_list_anova(anova(res, btt=[[2], [3], [2, 3]])), "la_print")),
    ("la_print_d2", lambda: text_eq(T.format_list_anova(anova(res, btt=[[2], [3], [2, 3]]), digits=2), "la_print_d2")),
    ("lah_df", lambda: chk_frame(T.as_data_frame_list_anova(anova(res, btt=[[2], [3]], adjust="holm")), "lah_df")),
    ("lah_print", lambda: text_eq(T.format_list_anova(anova(res, btt=[[2], [3]], adjust="holm")), "lah_print")),
    ("lak_df", lambda: chk_frame(T.as_data_frame_list_anova(anova(resk, btt=[[2], [3], [2, 3]])), "lak_df")),
    ("lak_print", lambda: text_eq(T.format_list_anova(anova(resk, btt=[[2], [3], [2, 3]])), "lak_print")),
    ("las_names", lambda: list(anova(res, btt=["x1", "x2"]).keys()) == OUT["las_names"]),
    ("las_df", lambda: chk_frame(T.as_data_frame_list_anova(anova(res, btt=["x1", "x2"])), "las_df")),
    ("las_print", lambda: text_eq(T.format_list_anova(anova(res, btt=["x1", "x2"])), "las_print")),
    ("laa_df", lambda: chk_frame(T.as_data_frame_list_anova(anova(resls, att=[[2], [3]])), "laa_df")),
    ("laa_print", lambda: text_eq(T.format_list_anova(anova(resls, att=[[2], [3]])), "laa_print")),
    ("ci_df", lambda: chk_frame(T.as_data_frame_confint(confint(res)), "ci_df")),
    ("cif_df", lambda: chk_frame(T.as_data_frame_confint(confint(res, fixed=True)), "cif_df")),
    ("cif_df_fixedonly", lambda: chk_frame(T.as_data_frame_confint(confint(res, fixed=True), random=False), "cif_df_fixedonly")),
    ("cif_df_randomonly", lambda: chk_frame(T.as_data_frame_confint(confint(res, fixed=True), fixed=False), "cif_df_randomonly")),
    ("cifo_df", lambda: chk_frame(T.as_data_frame_confint(confint(res, fixed=True, random=False)), "cifo_df")),
    ("cife_df", lambda: chk_frame(T.as_data_frame_confint(confint(resFE, fixed=True, random=False)), "cife_df")),
    ("lci_df", lambda: chk_frame(T.as_data_frame_list_confint(lci), "lci_df")),
    ("lci_print", lambda: (lci.format() == OUT["lci_print"] + "\n", "text")),
    ("vif_df", lambda: chk_frame(T.as_data_frame_vif(vif(res)), "vif_df")),
    ("vif_btt_df", lambda: chk_frame(T.as_data_frame_vif(vif(res, btt=[[2], [3]])), "vif_btt_df")),
    ("vif_bttc_df", lambda: chk_frame(T.as_data_frame_vif(vif(res, btt=["x1", "x2"])), "vif_bttc_df")),
    ("vif_ls_beta", lambda: chk_frame(T.as_data_frame_vif(vif(resls))["beta"], "vif_ls_beta")),
    ("vif_ls_alpha", lambda: chk_frame(T.as_data_frame_vif(vif(resls))["alpha"], "vif_ls_alpha")),
]


# R's iterative rma.ls fit / profile-likelihood CIs (see the module docstring)
ITER_RT = {"an_att": 1e-5, "an_Za": 1e-5, "laa_df": 1e-5, "vif_ls_beta": 1e-5, "vif_ls_alpha": 1e-5,
           "an_lrt_ls": 1e-5, "lci_df": 1e-4}


def run_case(fn, name=""):
    global RT
    RT = ITER_RT.get(name, 1e-8)
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            r = fn()
    finally:
        RT = 1e-8
    return r if isinstance(r, tuple) else (bool(r), "")


def test_cases():
    fails = []
    for name, fn in CASES:
        try:
            ok, why = run_case(fn, name)
        except Exception as e:  # noqa: BLE001
            ok, why = False, "%s: %s" % (type(e).__name__, e)
        if not ok:
            fails.append((name, why))
    assert not fails, fails


if __name__ == "__main__":
    n_ok = 0
    for name, fn in CASES:
        try:
            ok, why = run_case(fn, name)
        except Exception as e:  # noqa: BLE001
            ok, why = False, "%s: %s" % (type(e).__name__, e)
        n_ok += ok
        if not ok:
            print("FAIL", name, why)
    print("%d/%d passed" % (n_ok, len(CASES)))
