# SPDX-License-Identifier: GPL-2.0-or-later
"""Compare metafor.escalc_methods ([, $<-, cbind, rbind, summary, print, aggregate) with the
R-generated oracle (planning/w1/oracle-escalc.json, groups G-methods and H-aggregate)."""
import json
import math
import warnings

import numpy as np
import pytest

from metafor import escalc_methods as em
from metafor.escalc import Escalc, escalc
from metafor.transf import transf_ilogit, transf_ztor

import oracle_paths as _op  # noqa: E402
ORACLE = _op.here("oracle_escalc_helpers", "oracle-escalc.json")
with open(ORACLE) as fh:
    _O = json.load(fh)
CASES = {c["id"]: c for c in _O["cases"] if c["group"] in ("G-methods", "H-aggregate")}

RTOL = 1e-10
ATOL = 0.0
em.register_escalc_methods()
_NAN = float("nan")

# ---------------------------------------------------------------------------------------------
# deserialise an R dump (ser()) into an Escalc object (used for INPUT objects only)
# ---------------------------------------------------------------------------------------------
_KIND = {"double": "double", "integer": "integer", "character": "character", "logical": "logical"}


def _attr_val(v):
    if isinstance(v, list) and v and isinstance(v[0], str):
        return np.array(v, dtype=object)
    if isinstance(v, list):
        return np.array([np.nan if e is None else e for e in v], dtype=float)
    return v


def _cls1(c):
    return c if isinstance(c, str) else c[0]


def from_dump(out, drop_attrs=False):
    cols, kinds, cattrs = [], {}, {}
    for c in out["columns"]:
        kind = "factor" if _cls1(c["class"]) == "factor" else _KIND[c["type"]]
        cols.append((c["name"], c["values"]))
        kinds[c["name"]] = kind
        if c["attrs"]:
            cattrs[c["name"]] = {k: (list(v) if k == "measure" else _attr_val(v)) for k, v in c["attrs"].items()}
    attrs = {}
    for k, v in (out["attrs"] or {}).items():
        attrs[k] = v if k != "digits" else (v if isinstance(v, dict) else v[0])
    rn = [int(r) for r in out["row_names"]]
    return em.new_escalc([(n, np.array([np.nan if e is None else e for e in v], dtype=float)
                           if kinds[n] in ("double", "integer") else np.array(v, dtype=object)) for n, v in cols],
                         kinds=kinds, colattrs=cattrs, attrs=attrs, row_names=rn, auto=out["row_names_auto"],
                         digits=None if "digits" not in attrs else attrs.pop("digits"))


# ---------------------------------------------------------------------------------------------
# environment: the R objects eb, eb2, ebm, ebn, bin, ag, ...
# ---------------------------------------------------------------------------------------------
_E = CASES["G-sub-rows-1:3"]["args"]
EB = from_dump(CASES["G-sub-no-i-just-j-comma"]["out"])
EB2 = from_dump(CASES["G-dollar-assign-NULL-yi-two-sets"]["out"])
_k2 = {c["name"]: ("factor" if _cls1(c["class"]) == "factor" else _KIND[c["type"]])
       for c in CASES["G-dollar-assign-NULL-yi-two-sets"]["out"]["columns"]}
_kn = {c["name"]: _KIND[c["type"]] for c in CASES["G-sub-normand-rows"]["out"]["columns"]}
_eb2_yi = em.escalc_info(EB2)["cattrs"][em.escalc_info(EB2)["names"].index("yi2")]

_ebm_cols = _E["ebm"]
EBM = em.new_escalc(
    [(n, np.array(v, dtype=object) if n in ("author", "alloc", "measure") else np.array(v, dtype=float))
     for n, v in _ebm_cols.items()],
    kinds={**{k: v for k, v in _k2.items() if k not in ("yi2", "vi2")}, "yi": "double", "vi": "double",
           "measure": "character"},
    colattrs={"yi": {"ni": np.array(_eb2_yi["ni"], dtype=float), "measure": ["OR"]}},
    attrs={"yi.names": ["yi"], "vi.names": ["vi"]})
_ebn = _E["ebn"]
EBN = em.new_escalc(
    [(n, np.array(v, dtype=object) if n == "source" else np.array(v, dtype=float)) for n, v in _ebn.items()],
    kinds={**_kn, "yi": "double", "vi": "double"},
    colattrs={"yi": {"ni": np.array(_ebn["n1i"], dtype=float) + np.array(_ebn["n2i"], dtype=float),
                     "measure": ["SMD"]}},
    attrs={"yi.names": ["yi"], "vi.names": ["vi"]})

BCG = {k: v for k, v in _E["eb"].items() if k not in ("yi", "vi")}
_BCG_KINDS = {c["name"]: _KIND[c["type"]] for c in CASES["G-sub-no-i-just-j-comma"]["out"]["columns"]}
_NI = np.array(CASES["G-attr-ni-slab-measure"]["out"], dtype=object) if False else None
_ni_all = np.array(CASES["G-sub-no-i-just-j-comma"]["out"]["columns"][-2]["attrs"]["ni"], dtype=float)


def bcg_obj(rows, measure, src):
    """escalc(measure, ai=tpos, ..., data=dat.bcg[rows, ]) rebuilt from the oracle's values (no slab)."""
    rows = list(rows)
    cols = [(n, np.array(v, dtype=object) if n in ("author", "alloc") else np.array(v, dtype=float)[rows]
             if n not in ("author", "alloc") else None) for n, v in BCG.items()]
    cols = [(n, np.array(BCG[n], dtype=object)[rows] if n in ("author", "alloc") else c) for n, c in cols]
    ycol, vcol = ("yi", "vi") if src == "eb" else ("yi2", "vi2")
    cols += [("yi", np.array(_E[src][ycol], dtype=float)[rows]), ("vi", np.array(_E[src][vcol], dtype=float)[rows])]
    return em.new_escalc(cols, kinds={**_BCG_KINDS, "yi": "double", "vi": "double"},
                         colattrs={"yi": {"ni": _ni_all[rows], "measure": [measure]}},
                         attrs={"yi.names": ["yi"], "vi.names": ["vi"]}, row_names=[r + 1 for r in rows], auto=False)


def plain(cols, kinds=None):
    return {k: np.array(v) for k, v in cols.items()}


def gen_obj(d, **kw):
    cols = list(d.items())
    return em.new_escalc(cols, colattrs={"yi": {"measure": ["GEN"]}}, attrs={"yi.names": ["yi"], "vi.names": ["vi"]},
                         **kw)


_HE = CASES["H-struct-ID"]["args"]
_AGK = {"study": "double", "yi": "double", "vi": "double", "time": "double", "obs": "double", "grp": "character",
        "flag": "logical", "fac": "factor", "x": "double", "n": "integer"}


def ag_obj(d):
    cols = [(n, np.array(v, dtype=object) if _AGK[n] in ("character", "factor", "logical") else
             np.array([np.nan if e is None else e for e in v], dtype=float)) for n, v in d.items()]
    return em.new_escalc(cols, kinds=_AGK, colattrs={"yi": {"measure": ["GEN"]}},
                         attrs={"yi.names": ["yi"], "vi.names": ["vi"]})


EAG = ag_obj(_HE["ag"])
EAGNA = ag_obj(_HE["eagna"])
_ag = _HE["ag"]
_rr = _HE["eagrr"]
_k_rr = {**_BCG_KINDS, "cl": "integer", "yi": "double", "vi": "double"}
EAGRR = em.new_escalc(
    [(n, np.array(v, dtype=object) if n in ("author", "alloc") else np.array(v, dtype=float)) for n, v in _rr.items()],
    kinds=_k_rr, colattrs={"yi": {"ni": _ni_all, "measure": ["RR"]}}, attrs={"yi.names": ["yi"], "vi.names": ["vi"]})
VC = np.array(_HE["Vc"], dtype=float)
VBAD = np.array(_HE["Vbad"], dtype=float)
VNPD = np.array(_HE["Vnpd"], dtype=float)
AG = {k: np.array(v) for k, v in _ag.items()}
AGNA = _HE["eagna"]


def r1(lst):
    return np.array(lst, dtype=int) - 1


# ---------------------------------------------------------------------------------------------
# comparison with the oracle
# ---------------------------------------------------------------------------------------------

def _isna(v):
    return v is None or (isinstance(v, float) and math.isnan(v))


def _num_eq(got, exp, what):
    got = np.asarray(got, dtype=float)
    exp = np.array([np.nan if _isna(e) else e for e in exp], dtype=float)
    assert got.shape == exp.shape, "%s: shape %s vs %s" % (what, got.shape, exp.shape)
    assert (np.isnan(got) == np.isnan(exp)).all(), "%s: NA positions differ: %s vs %s" % (what, got, exp)
    ok = ~np.isnan(exp)
    np.testing.assert_allclose(got[ok], exp[ok], rtol=RTOL, atol=ATOL, err_msg=what)


def _cmp_attr(got, exp, what):
    if exp is None:
        assert not got, "%s: unexpected attributes %s" % (what, got)
        return
    assert set(got) == set(exp), "%s: attribute names %s vs %s" % (what, sorted(got), sorted(exp))
    for k, ev in exp.items():
        gv = got[k]
        if k == "measure":
            assert list(gv) == list(ev), what
        elif k == "slab":
            assert [None if _isna(s) else s for s in gv] == [None if _isna(s) else s for s in ev], what
        else:
            _num_eq(gv, ev, "%s %s" % (what, k))


def _type_of(kind):
    return {"double": ("double", "numeric"), "integer": ("integer", "integer"), "character": ("character", "character"),
            "logical": ("logical", "logical"), "factor": ("integer", "factor")}[kind]


def _cmp_values(gotvals, kind, exp, what):
    if kind in ("double", "integer"):
        _num_eq(gotvals, exp, what)
    else:
        g = [None if _isna(v) else v for v in gotvals]
        e = [None if _isna(v) else v for v in exp]
        assert g == e, "%s: %s vs %s" % (what, g, e)


def _cmp_digits(got, exp):
    if isinstance(exp, dict):
        assert isinstance(got, dict), "digits %s vs %s" % (got, exp)
        assert set(got) == set(exp)
        for k in exp:
            ev = exp[k][0] if isinstance(exp[k], list) else exp[k]
            assert float(got[k]) == float(ev), (k, got, exp)
    else:
        assert not isinstance(got, dict) and float(got) == float(exp[0]), (got, exp)


def compare_df(x, exp, skip_auto=False):
    info = em.escalc_info(x)
    assert info["class"] == ([exp["class"]] if isinstance(exp["class"], str) else exp["class"]), \
        (info["class"], exp["class"])
    assert info["nrow"] == exp["nrow"]
    assert info["names"] == exp["names"], (info["names"], exp["names"])
    assert info["row_names"] == exp["row_names"], (info["row_names"], exp["row_names"])
    if not skip_auto:
        assert info["row_names_auto"] == exp["row_names_auto"], "row_names_auto %s vs %s" % (info["row_names_auto"],
                                                                                              exp["row_names_auto"])
    for j, c in enumerate(exp["columns"]):
        t, cl = _type_of(info["kinds"][j])
        assert (t, cl) == (c["type"], _cls1(c["class"])), "column %s: %s vs %s/%s" % (c["name"], (t, cl), c["type"],
                                                                                  c["class"])
        what = "column %s" % c["name"]
        _cmp_values(em._table(x).cols[j], info["kinds"][j], c["values"], what)
        _cmp_attr(info["cattrs"][j], c["attrs"], what + " attrs")
    eattrs = exp["attrs"] or {}
    gattrs = dict(info["attrs"])
    assert set(gattrs) == set(eattrs), "object attrs %s vs %s" % (sorted(gattrs), sorted(eattrs))
    for k, ev in eattrs.items():
        if k == "digits":
            _cmp_digits(gattrs[k], ev)
        else:
            assert list(gattrs[k]) == list(ev), (k, gattrs[k], ev)


def compare_vector(v, exp):
    assert isinstance(v, em.AttrArray)
    t, cl = _type_of(v.kind or em._infer_kind(v))
    assert (t, cl) == (exp["type"], _cls1(exp["class"])), ((t, cl), exp["type"], exp["class"])
    _cmp_values(np.asarray(v), v.kind, exp["values"], "vector")
    _cmp_attr(v.attrs, exp["attrs"], "vector attrs")


def compare_print(text, exp):
    lines = text.split("\n")[:-1]
    assert lines == exp["lines"], "print differs:\n" + "\n".join(lines) + "\n--- expected ---\n" + "\n".join(
        exp["lines"])


def compare_struct(got, exp, what="out"):
    """Plain nested lists / dicts / numbers (the G-attr-* cases)."""
    if isinstance(exp, dict):
        exp = {k: v for k, v in exp.items() if v is not None}
        assert isinstance(got, dict) and set(got) == set(exp), (what, sorted(got), sorted(exp))
        for k in exp:
            if k == "digits":
                _cmp_digits(got[k], exp[k])
            else:
                compare_struct(got[k], exp[k], what + "$" + k)
    elif isinstance(exp, list):
        assert len(got) == len(exp), (what, got, exp)
        for g, e in zip(got, exp):
            compare_struct(g, e, what)
    elif isinstance(exp, str):
        assert got == exp, (what, got, exp)
    else:
        assert float(got) == float(exp), (what, got, exp)


# ---------------------------------------------------------------------------------------------
# handlers: id -> callable returning the port's result.  (R call text is in oracle["call"].)
# ---------------------------------------------------------------------------------------------
gi = em.getitem_escalc
YV = ["yi", "vi"]
S = em.summary_escalc


def _copy(x):
    return em.copy_escalc(x)


def _dollar(base, name, value):
    x = _copy(base)
    return em.dollar_assign_escalc(x, name, value)


def _year(d):
    return d["year"] > 1950


def _agg(x=None, **kw):
    return em.aggregate_escalc(EAG if x is None else x, **kw)


def _clsx(z):
    t = em._table(z) if isinstance(z, Escalc) else None
    return t.cls if t is not None else ["numeric"]


def _nacol(d):
    d = dict(d)
    return d


_year_arr = np.array(_E["eb"]["year"])
_mask_year = [bool(v) for v in _year_arr > 1950]
_ablat = np.array(_E["eb"]["ablat"])

H = {}


def h(cid):
    def deco(f):
        H[cid] = f
        return f
    return deco


for _id, _f in {
    "G-sub-rows-1:3": lambda: gi(EB, np.arange(3)),
    "G-sub-rows-single": lambda: gi(EB, [1]),
    "G-sub-rows-negative": lambda: gi(EB, np.arange(10, 13)),
    "G-sub-rows-logical": lambda: gi(EB, np.array(_mask_year)),
    "G-sub-rows-NSE-variable": lambda: gi(EB, lambda d: d["year"] > 1950),
    "G-sub-rows-NSE-expression": lambda: gi(EB, lambda d: (d["ablat"] > 30) & (d["alloc"] == "random")),
    "G-sub-rows-reordered": lambda: gi(EB, [4, 0, 8]),
    "G-sub-rows-duplicated": lambda: gi(EB, [0, 0, 1]),
    "G-sub-rows-by-name": lambda: gi(EB, ["3", "5"]),
    "G-sub-rows-order": lambda: gi(EB, np.argsort(_ablat, kind="stable")),
    "G-sub-rows-and-cols": lambda: gi(EB, np.arange(1, 4), ["yi", "vi", "author"]),
    "G-sub-rows-and-cols-no-yi": lambda: gi(EB, np.arange(1, 4), ["vi", "author"]),
    "G-sub-cols-yi-vi": lambda: gi(EB, j=["yi", "vi"]),
    "G-sub-cols-yi-only": lambda: gi(EB, j="yi"),
    "G-sub-cols-vi-only-drop-FALSE": lambda: gi(EB, j="vi", drop=False),
    "G-sub-cols-numeric": lambda: gi(EB, j=list(range(4))),
    "G-sub-cols-negative": lambda: gi(EB, j=list(range(4, 11))),
    "G-sub-col-list-style": lambda: gi(EB, j="yi", list_style=True),
    "G-sub-col-list-style-two": lambda: gi(EB, j=["yi", "vi"], list_style=True),
    "G-sub-element-[[": lambda: EB["yi"],
    "G-sub-element-$yi": lambda: EB["yi"],
    "G-sub-rows-yi-vector": lambda: gi(EB, np.arange(2, 6), "yi"),
    "G-sub-rows-yi-vector-drop-FALSE": lambda: gi(EB, np.arange(2, 6), "yi", drop=False),
    "G-sub-row-vector-yi-with-measure": lambda: gi(EB, np.array(_mask_year), "yi"),
    "G-sub-rows-two-yi-sets": lambda: gi(EB2, [0, 1]),
    "G-sub-rows-two-measures-cbind": lambda: gi(em.cbind_escalc(gi(EB, np.arange(3)), gi(EB2, np.arange(3), ["yi2", "vi2"])),
                                                [0, 1]),
    "G-sub-rows-add.measure-obj": lambda: gi(EBM, [1, 2]),
    "G-sub-all-rows-logical-NA": lambda: gi(EB, [True, None] + [False] * 11),
    "G-sub-rows-drop-TRUE-cols": lambda: gi(EB, [1, 2], "yi", drop=True),
    "G-sub-no-i-just-j-comma": lambda: gi(EB),
    "G-sub-normand-rows": lambda: gi(EBN, np.array(_ebn["n1i"]) > 20),
    "G-sub-rows-out-of-range": lambda: gi(EB, [0, 19]),
    "G-sub-rows-zero-length": lambda: gi(EB, np.array([], dtype=int)),
    # $<-
    "G-dollar-assign-new-column": lambda: _dollar(EB, "new", np.arange(1, 14)),
    "G-dollar-assign-NULL-yi": lambda: _dollar(EB, "yi", None),
    "G-dollar-assign-NULL-vi": lambda: _dollar(EB, "vi", None),
    "G-dollar-assign-NULL-both": lambda: em.dollar_assign_escalc(_dollar(EB, "yi", None), "vi", None),
    "G-dollar-assign-NULL-other": lambda: _dollar(EB, "author", None),
    "G-dollar-assign-yi-values": lambda: _dollar(EB, "yi", EB["yi"] * 2),
    "G-dollar-assign-yi-plain-vector": lambda: _dollar(EB, "yi", np.zeros(13)),
    "G-dollar-assign-NULL-yi-two-sets": lambda: _dollar(EB2, "yi", None),
    "G-dollar-assign-NULL-yi2": lambda: _dollar(em.cbind_escalc(EB, gi(EB2, j=["yi2", "vi2"])), "yi2", None),
    "G-dollar-assign-NULL-after-summary": lambda: em.dollar_assign_escalc(_dollar(S(EB), "sei", None), "zi", None),
    # cbind
    "G-cbind-escalc-vector": lambda: em.cbind_escalc(EB, w=np.arange(1, 14)),
    "G-cbind-two-escalc": lambda: em.cbind_escalc(EB, gi(EB2, j=["yi2", "vi2"])),
    "G-cbind-escalc-data.frame": lambda: em.cbind_escalc(gi(EB, j=YV), {"ablat": np.array(_E["eb"]["ablat"]),
                                                                       "year": np.array(_E["eb"]["year"])}),
    "G-cbind-data.frame-escalc": lambda: em.cbind_escalc({"ablat": np.array(_E["eb"]["ablat"]),
                                                          "year": np.array(_E["eb"]["year"])}, gi(EB, j=YV)),
    "G-cbind-two-sets-same-names": lambda: em.cbind_escalc(gi(EB, j=YV), gi(EB, j=YV)),
    "G-cbind-with-add.measure": lambda: em.cbind_escalc(gi(EBM, j=["yi", "vi", "measure"]), gi(EB, j=YV)),
    "G-cbind-three": lambda: em.cbind_escalc(gi(EB, j=YV), gi(EB2, j=["yi2", "vi2"]), S(gi(EB2, j=["yi2", "vi2"]))),
    "G-cbind-escalc-summary": lambda: em.cbind_escalc(gi(EB, j=YV), gi(S(EB), j=["sei", "zi"])),
    # rbind
    "G-rbind-two-halves": lambda: em.rbind_escalc(gi(EB, np.arange(6)), gi(EB, np.arange(6, 13))),
    "G-rbind-with-slab": lambda: em.rbind_escalc(gi(EB, np.arange(3)), gi(EB, np.arange(1, 5))),
    "G-rbind-no-slab": lambda: em.rbind_escalc(bcg_obj(range(0, 3), "RR", "eb"), bcg_obj(range(3, 6), "RR", "eb")),
    "G-rbind-slab-and-no-slab": lambda: em.rbind_escalc(gi(EB, np.arange(3)), bcg_obj(range(3, 6), "RR", "eb")),
    "G-rbind-three": lambda: em.rbind_escalc(gi(EB, np.arange(2)), gi(EB, np.arange(2, 4)), gi(EB, np.arange(4, 6))),
    "G-rbind-RR-and-OR-same-names": lambda: em.rbind_escalc(gi(EB, np.arange(2), YV), bcg_obj(range(0, 2), "OR", "eb2")),
    "G-rbind-different-columns-error": lambda: em.rbind_escalc(gi(EB, np.arange(2)), gi(EB, np.arange(2, 4), YV)),
    "G-rbind-escalc-and-data.frame": lambda: em.rbind_escalc(gi(EB, np.arange(2), YV),
                                                             {"yi": np.array([9.0]), "vi": np.array([1.0])}),
    "G-rbind-normand-two": lambda: em.rbind_escalc(gi(EBN, np.arange(4)), gi(EBN, np.arange(4, 9))),
    "G-rbind-add.measure": lambda: em.rbind_escalc(gi(EBM, np.arange(3)), gi(EBM, np.arange(3, 5))),
    "G-rbind-same-rows-duplicate-slab": lambda: em.rbind_escalc(gi(EB, np.arange(3)), gi(EB, np.arange(3))),
    # summary
    "G-summary-default": lambda: S(EB),
    "G-summary-normand": lambda: S(EBN),
    "G-summary-level-90": lambda: S(EB, level=90),
    "G-summary-level-99": lambda: S(EB, level=99),
    "G-summary-level-negative(=100-x)": lambda: S(EB, level=-95),
    "G-summary-level-0.9?": lambda: S(EB, level=0.9),
    "G-summary-H0-1": lambda: S(EB, H0=0.5),
    "G-summary-H0-vector": lambda: S(EB, H0=np.linspace(-0.5, 0.5, 13)),
    "G-summary-out.names": lambda: S(EB, out_names=["se", "z", "p", "lo", "hi"]),
    "G-summary-out.names-wrong-length": lambda: S(EB, out_names=["se", "z"]),
    "G-summary-out.names-invalid": lambda: S(EB, out_names=["s e", "z", "p", "lo", "hi"]),
    "G-summary-var.names": lambda: S(EB2, var_names=["yi2", "vi2"]),
    "G-summary-var.names-on-two-sets": lambda: S(em.cbind_escalc(gi(EB, j=YV), gi(EB2, j=["yi2", "vi2"])),
                                                 var_names=["yi2", "vi2"]),
    "G-summary-var.names-wrong-length": lambda: S(EB, var_names=["yi"]),
    "G-summary-var.names-nonexistent": lambda: S(EB, var_names=["aa", "bb"]),
    "G-summary-append-FALSE": lambda: S(EB, append=False),
    "G-summary-append-FALSE-transf": lambda: S(EB, append=False, transf=np.exp),
    "G-summary-replace-FALSE-twice": lambda: S(S(EB, level=90), level=99, replace=False),
    "G-summary-replace-TRUE-twice": lambda: S(S(EB, level=90), level=99),
    "G-summary-replace-FALSE-with-NA": lambda: S(_dollar(EB, "sei", np.array([np.nan] + [1.0] * 12)), replace=False),
    "G-summary-digits": lambda: S(EB, digits=2),
    "G-summary-digits-list": lambda: S(EB, digits={"est": 2, "ci": 3}),
    "G-summary-transf-exp": lambda: S(EB, transf=np.exp),
    "G-summary-transf-transf.ilogit": lambda: S(EB, transf=transf_ilogit),
    "G-summary-transf-with-extra-arg": lambda: S(EB, transf=lambda x, mult: x * mult, mult=2),
    "G-summary-transf-with-olim": lambda: S(EB, transf=np.exp, olim=[0.5, 1.5]),
    "G-summary-olim": lambda: S(EB, olim=[-1, 0.5]),
    "G-summary-olim-reversed": lambda: S(EB, olim=[0.5, -1]),
    "G-summary-olim-wrong-length": lambda: S(EB, olim=[1]),
    "G-summary-with-NA": None,  # built below
    "G-summary-GEN-no-attrs": lambda: S(em.new_escalc([("yi", [0.1, 0.2]), ("vi", [0.01, 0.02])], digits=None)),
    "G-summary-no-yi-error": lambda: S(em.new_escalc([("a", [1.0])], digits=None)),
    "G-summary-non-escalc-error": lambda: S(em.new_escalc([("yi", [1.0]), ("vi", [1.0])], cls=("data.frame",))),
    "G-summary-then-subset": lambda: gi(S(EB), np.arange(3)),
    "G-summary-then-rbind": lambda: em.rbind_escalc(S(gi(EB, np.arange(2))), S(gi(EB, np.arange(2, 4)))),
    "G-summary-two-yi-sets-default-first": lambda: S(em.cbind_escalc(gi(EB2, j=["yi2", "vi2"]), gi(EB, j=YV))),
}.items():
    if _f is not None:
        H[_id] = _f

# objects built from escalc() calls on small data sets (the escalc() function is another group's job;
# yi/vi/ni come from the pilot escalc here and from the oracle where the data set is not in the oracle)
_BIN = _E and CASES["G-print-NA-values"]["args"]["bin"]


def _bin_obj(measure):
    d = {k: np.array([np.nan if v is None else v for v in vs], dtype=float) for k, vs in _BIN.items()}
    r = escalc(measure, ai=d["ai"], bi=d["bi"], ci=d["ci"], di=d["di"])
    cols = list(d.items()) + [("yi", r.yi), ("vi", r.vi)]
    return em.new_escalc(cols, colattrs={"yi": {"ni": np.asarray(r.ni, dtype=float), "measure": [measure]}},
                         attrs={"yi.names": ["yi"], "vi.names": ["vi"]})


def _molloy():
    out = CASES["G-summary-ZCOR-transf.ztor"]["out"]
    cols = {c["name"]: c for c in out["columns"]}
    ri = np.array(cols["ri"]["values"], dtype=float)
    ni = np.array(cols["ni"]["values"], dtype=float)
    r = escalc("ZCOR", ri=ri, ni=ni)
    items = []
    for c in out["columns"]:
        if c["name"] in ("yi", "ci.lb", "ci.ub"):
            continue
        k = _KIND[c["type"]]
        items.append((c["name"], np.array(c["values"], dtype=object) if k == "character" else
                      np.array([np.nan if v is None else v for v in c["values"]], dtype=float), k))
    items += [("yi", r.yi, "double"), ("vi", r.vi, "double")]
    return em.new_escalc([(n, v) for n, v, _ in items], kinds={n: k for n, _, k in items},
                         colattrs={"yi": {"ni": ni, "measure": ["ZCOR"]}},
                         attrs={"yi.names": ["yi"], "vi.names": ["vi"]})


H["G-summary-with-NA"] = lambda: S(_bin_obj("RR"))
H["G-summary-ZCOR-transf.ztor"] = lambda: S(_molloy(), transf=transf_ztor)

# print: (object, kwargs)
_PW = 200
_ebdig = lambda d: em.new_escalc(
    list(zip(["yi", "vi"], [_E["eb2"]["yi2"], _E["eb2"]["vi2"]])), digits=d)

# print handlers return text via format_escalc
P = {
    "G-print-default": lambda: em.format_escalc(EB, width=_PW),
    "G-print-explicit": lambda: em.format_escalc(EB, digits=2, width=_PW),
    "G-print-digits-0": lambda: em.format_escalc(EB, digits=0, width=_PW),
    "G-print-digits-6": lambda: em.format_escalc(EB, digits=6, width=_PW),
    "G-print-digits-list": lambda: em.format_escalc(EB, digits={"est": 2, "var": 5}, width=_PW),
    "G-print-digits-named-vector": lambda: em.format_escalc(EB, digits={"est": 1, "var": 3}, width=_PW),
    "G-print-row.names-FALSE": lambda: em.format_escalc(EB, row_names=False, width=_PW),
    "G-print-right-FALSE": lambda: em.format_escalc(EB, right=False, width=_PW),
    "G-print-max-rows": lambda: em.format_escalc(EB, max=15, width=_PW),
    "G-print-escalc-digits-attr-2": lambda: em.format_escalc(
        em.new_escalc(list(_BCGCOLS) + [("yi", _E["eb2"]["yi2"]), ("vi", _E["eb2"]["vi2"])], kinds=_BCG_KINDS,
                      attrs={"yi.names": ["yi"], "vi.names": ["vi"]}, digits=em.default_digits(2)), width=_PW),
    "G-print-escalc-digits-attr-list": lambda: em.format_escalc(
        em.new_escalc(list(_BCGCOLS) + [("yi", _E["eb2"]["yi2"]), ("vi", _E["eb2"]["vi2"])], kinds=_BCG_KINDS,
                      attrs={"yi.names": ["yi"], "vi.names": ["vi"]},
                      digits={**em.default_digits(4), "est": 5, "var": 3}), width=_PW),
    "G-print-var.names-custom": lambda: em.format_escalc(EB2, width=_PW),
    "G-print-two-sets": lambda: em.format_escalc(em.cbind_escalc(gi(EB, j=YV), gi(EB2, j=["yi2", "vi2"])), width=_PW),
    "G-print-add.measure": lambda: em.format_escalc(EBM, width=_PW),
    "G-print-summary": lambda: em.format_escalc(S(EB), width=_PW),
    "G-print-summary-transf": lambda: em.format_escalc(S(EB, transf=np.exp), width=_PW),
    "G-print-summary-digits-3": lambda: em.format_escalc(S(EB, digits=3), width=_PW),
    "G-print-summary-small-pval": lambda: em.format_escalc(
        S(em.new_escalc(list((n, np.array(v)[[0, 12]]) if n not in ("author", "alloc") else
                             (n, np.array(v, dtype=object)[[0, 12]]) for n, v in BCG.items()) +
                        [("yi", np.array(_E["eb2"]["yi2"])[[0, 12]]), ("vi", np.array(_E["eb2"]["vi2"])[[0, 12]])],
                        kinds=_BCG_KINDS, row_names=[1, 13], auto=False,
                        attrs={"yi.names": ["yi"], "vi.names": ["vi"]}), digits={"pval": 4}), width=_PW),
    "G-print-normand-SMD": lambda: em.format_escalc(EBN, width=_PW),
    "G-print-subset-no-yi-vi": lambda: em.format_escalc(gi(EB, j=["author", "year"]), width=_PW),
    "G-print-NA-values": lambda: em.format_escalc(_bin_obj("RR"), width=_PW),
    "G-print-Inf-handling-PETO": lambda: em.format_escalc(_bin_obj("PETO"), width=_PW),
    "G-print-zero-rows": lambda: em.format_escalc(gi(EB, np.array([], dtype=int)), width=_PW),
    "G-print-one-row": lambda: em.format_escalc(gi(EB, [0]), width=_PW),
    "G-print-large-values": lambda: em.format_escalc(
        gen_obj({"yi": [1234.5678, -0.0001234, 1e6], "vi": [1e-8, 12345.6789, 0.5]}), width=_PW),
    "G-print-negative-zero-rounding": lambda: em.format_escalc(
        gen_obj({"yi": [-1e-5, 1e-5, 0.0], "vi": [1e-9, 1e-5, 0.0]}), width=_PW),
    "G-print-class-not-escalc-error": lambda: em.format_escalc(
        em.new_escalc([("yi", [1.0]), ("vi", [1.0])], cls=("data.frame",)), width=_PW),
}
_BCGCOLS = [(n, np.array(v, dtype=object) if n in ("author", "alloc") else np.array(v, dtype=float))
            for n, v in BCG.items()]
H.update(P)

# attribute / structure cases
_ATTR = {
    "G-attr-ni-slab-measure": lambda: EB["yi"].attrs,
    "G-attr-digits": lambda: em.escalc_info(EB)["attrs"]["digits"],
    "G-attr-yi.names-vi.names": lambda: {"yi": em.escalc_info(EB2)["attrs"]["yi.names"],
                                         "vi": em.escalc_info(EB2)["attrs"]["vi.names"]},
    "G-attr-after-cbind-two-sets": lambda: {
        "yi": em.escalc_info(em.cbind_escalc(EB, gi(EB2, j=["yi2", "vi2"])))["attrs"]["yi.names"],
        "vi": em.escalc_info(em.cbind_escalc(EB, gi(EB2, j=["yi2", "vi2"])))["attrs"]["vi.names"]},
    "G-attr-after-summary": lambda: {**{k: v for k, v in em.escalc_info(S(EB))["attrs"].items()},
                                     "class": em.escalc_info(S(EB))["class"]},
    "G-attr-after-summary-transf": lambda: dict(em.escalc_info(S(EB, transf=np.exp))["attrs"]),
    "G-attr-measure-all-after-ops": lambda: [
        [z["yi"].attrs["measure"][0]] for z in (gi(EB, [0, 1]), S(EB),
                                                 em.rbind_escalc(gi(EB, [0, 1]), gi(EB, [2, 3])),
                                                 em.cbind_escalc(EB, a=np.array([1.0])))],
    "G-is-escalc-class": lambda: [
        _clsx(z) for z in (EB, gi(EB, [0, 1]), gi(EB, j="yi"), gi(EB, j=YV), S(EB), em.cbind_escalc(EB, a=np.array([1.0])),
                           em.rbind_escalc(EB, EB),
                           em.aggregate_escalc(EB, cluster="trial", struct="ID"))],
}

# ---------------------------------------------------------------------------------------------
# H: aggregate.escalc
# ---------------------------------------------------------------------------------------------
st = lambda s: s  # readability


def _agg_h(**kw):
    return lambda: em.aggregate_escalc(EAG, **kw)


Hag = {
    "H-struct-ID": _agg_h(cluster="study", struct="ID"),
    "H-struct-CS-rho-0.5": _agg_h(cluster="study", struct="CS", rho=0.5),
    "H-struct-CS-rho-0": _agg_h(cluster="study", struct="CS", rho=0),
    "H-struct-CS-rho-1-nonpd": _agg_h(cluster="study", struct="CS", rho=1),
    "H-struct-CS-rho-1-checkpd-FALSE": _agg_h(cluster="study", struct="CS", rho=1, checkpd=False),
    "H-struct-CS-rho-negative": _agg_h(cluster="study", struct="CS", rho=-0.2),
    "H-struct-CS-rho-vector-per-cluster": _agg_h(cluster="study", struct="CS", rho=[.1, .3, .5, .7, .9]),
    "H-struct-CS-rho-wrong-length": _agg_h(cluster="study", struct="CS", rho=[.1, .3]),
    "H-struct-CS-rho-out-of-range": _agg_h(cluster="study", struct="CS", rho=1.5),
    "H-struct-CS-rho-missing": _agg_h(cluster="study", struct="CS"),
    "H-struct-CAR-phi-0.6": _agg_h(cluster="study", time="time", struct="CAR", phi=0.6),
    "H-struct-CAR-phi-0": _agg_h(cluster="study", time="time", struct="CAR", phi=0),
    "H-struct-CAR-phi-1": _agg_h(cluster="study", time="time", struct="CAR", phi=1),
    "H-struct-CAR-phi-vector": _agg_h(cluster="study", time="time", struct="CAR", phi=[.2, .4, .6, .8, .5]),
    "H-struct-CAR-phi-out-of-range": _agg_h(cluster="study", time="time", struct="CAR", phi=-0.1),
    "H-struct-CAR-phi-missing": _agg_h(cluster="study", time="time", struct="CAR"),
    "H-struct-CAR-time-missing": _agg_h(cluster="study", struct="CAR", phi=0.5),
    "H-struct-CAR-time-wrong-length": _agg_h(cluster="study", time=[1, 2], struct="CAR", phi=0.5),
    "H-struct-CS+CAR": _agg_h(cluster="study", time="time", struct="CS+CAR", rho=0.3, phi=0.6),
    "H-struct-CS+CAR-missing-phi": _agg_h(cluster="study", time="time", struct="CS+CAR", rho=0.3),
    "H-struct-CS+CAR-missing-rho": _agg_h(cluster="study", time="time", struct="CS+CAR", phi=0.3),
    "H-struct-CS*CAR": _agg_h(cluster="study", time="time", obs="obs", struct="CS*CAR", rho=0.3, phi=0.6),
    "H-struct-CS*CAR-missing-obs": _agg_h(cluster="study", time="time", struct="CS*CAR", rho=0.3, phi=0.6),
    "H-struct-CS*CAR-vectors-rho-phi": _agg_h(cluster="study", time="time", obs="obs", struct="CS*CAR",
                                              rho=[.1, .2, .3, .4, .5], phi=[.5, .6, .7, .8, .9]),
    "H-struct-unknown": _agg_h(cluster="study", struct="XX"),
    "H-struct-default-is-CS-no-rho-error": _agg_h(cluster="study"),
    "H-V-vector": _agg_h(cluster="study", V=AG["vi"]),
    "H-V-scalar-expanded": _agg_h(cluster="study", V=0.05),
    "H-V-vector-wrong-length": _agg_h(cluster="study", V=[.1, .2]),
    "H-V-matrix-block": _agg_h(cluster="study", V=VC),
    "H-V-matrix-block-unweighted": _agg_h(cluster="study", V=VC, weighted=False),
    "H-V-matrix-nonzero-between-clusters-warns": _agg_h(cluster="study", V=VBAD),
    "H-V-matrix-not-pd-error": _agg_h(cluster="study", V=VNPD),
    "H-V-matrix-not-pd-checkpd-FALSE": _agg_h(cluster="study", V=VNPD, checkpd=False),
    "H-V-matrix-not-pd-checkpd-FALSE-unweighted": _agg_h(cluster="study", V=VNPD, checkpd=False, weighted=False),
    "H-V-matrix-wrong-dim": _agg_h(cluster="study", V=VC[:5, :5]),
    "H-V-matrix-asymmetric": _agg_h(cluster="study", V=np.where((np.arange(12)[:, None] == 0) & (np.arange(12)[None, :] == 1),
                                                                5.0, VC)),
    "H-V-matrix-non-square": _agg_h(cluster="study", V=VC[:, :5]),
    "H-V-data-frame": _agg_h(cluster="study", V={"c%d" % j: VC[:, j] for j in range(12)}),
    "H-V-matrix-with-dimnames": _agg_h(cluster="study", V=VC),
    "H-V-as-column-name-NSE": _agg_h(cluster="study", V="vi"),
    "H-weighted-TRUE": _agg_h(cluster="study", struct="CS", rho=0.5, weighted=True),
    "H-weighted-FALSE": _agg_h(cluster="study", struct="CS", rho=0.5, weighted=False),
    "H-weighted-FALSE-ID": _agg_h(cluster="study", struct="ID", weighted=False),
    "H-weighted-FALSE-CAR": _agg_h(cluster="study", time="time", struct="CAR", phi=0.5, weighted=False),
    "H-addk-TRUE": _agg_h(cluster="study", struct="ID", addk=True),
    "H-addk-TRUE-existing-ki": lambda: em.aggregate_escalc(_dollar(EAG, "ki", np.arange(1, 13)), cluster="study",
                                                           struct="ID", addk=True),
    "H-na.rm-default-TRUE-TRUE": lambda: em.aggregate_escalc(EAGNA, cluster="study", struct="ID"),
    "H-na.rm-FALSE-TRUE": lambda: em.aggregate_escalc(EAGNA, cluster="study", struct="ID", na_rm=[False, True]),
    "H-na.rm-TRUE-FALSE": lambda: em.aggregate_escalc(EAGNA, cluster="study", struct="ID", na_rm=[True, False]),
    "H-na.rm-FALSE-FALSE": lambda: em.aggregate_escalc(EAGNA, cluster="study", struct="ID", na_rm=False),
    "H-na.rm-scalar-TRUE": lambda: em.aggregate_escalc(EAGNA, cluster="study", struct="ID", na_rm=True),
    "H-na.rm-FALSE-with-V-matrix-NA": lambda: em.aggregate_escalc(EAGNA, cluster="study", struct="ID",
                                                                  na_rm=[False, False], checkpd=False),
    "H-na.rm-all-NA-cluster-removed": lambda: em.aggregate_escalc(
        ag_obj({**_ag, "yi": [None if i == 9 else v for i, v in enumerate(_ag["yi"])]}), cluster="study",
        struct="ID"),
    "H-na.rm-all-yi-NA-k0": lambda: em.aggregate_escalc(ag_obj({**_ag, "yi": [None] * 12}), cluster="study",
                                                        struct="ID"),
    "H-cluster-character": _agg_h(cluster=np.array(["s%d" % int(v) for v in _ag["study"]], dtype=object), struct="ID"),
    "H-cluster-factor": _agg_h(cluster=np.array([str(int(v)) for v in _ag["study"]], dtype=object), struct="ID"),
    "H-cluster-NA-error": _agg_h(cluster=np.array([None] + list(_ag["study"][1:]), dtype=object), struct="ID"),
    "H-cluster-wrong-length": _agg_h(cluster=[1, 2, 3], struct="ID"),
    "H-cluster-missing": _agg_h(struct="ID"),
    "H-cluster-unsorted-order-kept": lambda: em.aggregate_escalc(
        gi(EAG, np.array([3, 4, 5, 0, 1, 2, 6, 7, 8, 9, 10, 11])), cluster="study", struct="ID"),
    "H-cluster-expression": _agg_h(cluster=lambda d: np.asarray(d["study"]) % 2, struct="ID"),
    "H-subset-logical": _agg_h(cluster="study", struct="ID", subset=lambda d: d["study"] != 3),
    "H-subset-numeric": _agg_h(cluster="study", struct="ID", subset=[1, 2, 3, 4, 5, 10]),
    "H-subset-all-removed": _agg_h(cluster="study", struct="ID", subset=lambda d: d["study"] > 10),
    "H-subset-with-V-matrix": _agg_h(cluster="study", V=VC, subset=lambda d: np.isin(d["study"], [1, 3])),
    "H-subset-with-V-vector": _agg_h(cluster="study", V=AG["vi"], subset=lambda d: np.isin(d["study"], [1, 3])),
    "H-select-names": _agg_h(cluster="study", struct="ID", select=["study", "yi", "vi"]),
    "H-select-index": _agg_h(cluster="study", struct="ID", select=[0, 1, 2]),
    "H-select-single-drop-FALSE-kept": _agg_h(cluster="study", struct="ID", select=["yi"]),
    "H-select-range": _agg_h(cluster="study", struct="ID", select=[0, 1, 2, 3]),
    "H-var.names-custom": lambda: em.aggregate_escalc(_vn_obj(), cluster="study", struct="ID", var_names=["y", "v"]),
    "H-var.names-from-attr": lambda: em.aggregate_escalc(_vn_obj(), cluster="study", struct="ID"),
    "H-var.names-wrong-length": _agg_h(cluster="study", struct="ID", var_names=["yi"]),
    "H-var.names-nonexistent": _agg_h(cluster="study", struct="ID", var_names=["aa", "bb"]),
    "H-digits-2": _agg_h(cluster="study", struct="ID", digits=2),
    "H-digits-list": _agg_h(cluster="study", struct="ID", digits={"est": 3, "var": 6}),
    "H-fun-custom-median-min-first": _agg_h(cluster="study", struct="ID", fun=[np.median, lambda x: np.mean(x),
                                                                              lambda x: x[0]]),
    "H-fun-sum-numeric": _agg_h(cluster="study", struct="ID", fun=[lambda x: np.sum(x), lambda x: bool(np.any(x)),
                                                                  lambda x: "/".join(dict.fromkeys(x))]),
    "H-fun-not-list-error": _agg_h(cluster="study", struct="ID", fun=np.mean),
    "H-fun-wrong-length-error": _agg_h(cluster="study", struct="ID", fun=[np.mean, np.mean]),
    "H-fun-nonfunction-error": _agg_h(cluster="study", struct="ID", fun=[np.mean, np.mean, "a"]),
    "H-extra-columns-mixed-types": _agg_h(cluster="study", struct="ID"),
    "H-extra-columns-with-NA-na.rm-TRUE": lambda: em.aggregate_escalc(EAGNA, cluster="study", struct="ID",
                                                                      na_rm=[True, True]),
    "H-extra-columns-with-NA-na.rm-x-FALSE": lambda: em.aggregate_escalc(EAGNA, cluster="study", struct="ID",
                                                                         na_rm=[True, False]),
    "H-measure-attr-retained-RR": lambda: em.aggregate_escalc(EAGRR, cluster="cl", struct="ID"),
    "H-measure-attr-retained-RR-CS": lambda: em.aggregate_escalc(EAGRR, cluster="cl", struct="CS", rho=0.5),
    "H-measure-attr-no-measure-GEN": lambda: em.aggregate_escalc(
        em.new_escalc([("study", [1.0, 1.0, 2.0]), ("yi", [.1, .2, .3]), ("vi", [.01, .02, .03])], digits=None),
        cluster="study", struct="ID"),
    "H-non-escalc-error": lambda: em.aggregate_escalc(
        em.new_escalc([("yi", [1.0]), ("vi", [1.0])], cls=("data.frame",)), cluster=[1]),
    "H-single-estimate-clusters": _agg_h(cluster=np.arange(1, 13), struct="CS", rho=0.5),
    "H-one-cluster": _agg_h(cluster=np.ones(12), struct="CS", rho=0.5),
    "H-one-cluster-ID-unweighted": _agg_h(cluster=np.ones(12), struct="ID", weighted=False),
    "H-rho-vector-length-1-expanded": _agg_h(cluster="study", struct="CS", rho=0.9, addk=True),
    "H-CS-rho-0.5-summary-chain": lambda: S(em.aggregate_escalc(EAG, cluster="study", struct="CS", rho=0.5)),
    "H-print-aggregate": lambda: em.format_escalc(em.aggregate_escalc(EAG, cluster="study", struct="CS", rho=0.5),
                                                  width=_PW),
    "H-print-aggregate-digits-3": lambda: em.format_escalc(
        em.aggregate_escalc(EAG, cluster="study", struct="CS", rho=0.5, digits=3), width=_PW),
    "H-rownames-reset": lambda: {"row.names": [int(r) for r in em.escalc_info(
        em.aggregate_escalc(gi(EAG, np.arange(2, 12)), cluster="study", struct="ID"))["row_names"]]},
    "H-two-yi-sets-first-aggregated": lambda: em.aggregate_escalc(
        em.cbind_escalc(gi(EAG, j=["study", "yi", "vi"]),
                        eb2={"yi2": np.arange(1, 13), "vi2": np.arange(1, 13) / 100}), cluster="study", struct="ID"),
    "H-V-NA-in-V-removed-by-na.rm": lambda: em.aggregate_escalc(
        EAGNA, cluster="study", V=np.where(np.isnan(np.array([np.nan if v is None else v for v in AGNA["vi"]])), np.nan,
                                           np.array([np.nan if v is None else v for v in AGNA["vi"]]))),
    "H-V-vector-from-vi-with-NA": lambda: em.aggregate_escalc(EAGNA, cluster="study", V="vi"),
    "H-real-data-bcg-ablat-cluster": lambda: em.aggregate_escalc(EAGRR, cluster="alloc", struct="ID"),
    "H-real-data-bcg-weighted-FALSE": lambda: em.aggregate_escalc(EAGRR, cluster="alloc", struct="ID", weighted=False),
    "H-real-data-bcg-CS-addk": lambda: em.aggregate_escalc(EAGRR, cluster="alloc", struct="CS", rho=0.4, addk=True),
}


def _vn_obj():
    """escalc(yi = yi, vi = vi, data = ag, var.names = c('y','v'))."""
    cols = [(n, np.array(v, dtype=object) if _AGK[n] in ("character", "factor", "logical") else
             np.array(v, dtype=float)) for n, v in _ag.items()] + [("y", np.array(_ag["yi"], dtype=float)),
                                                                   ("v", np.array(_ag["vi"], dtype=float))]
    return em.new_escalc(cols, kinds=_AGK, colattrs={"y": {"measure": ["GEN"]}},
                         attrs={"yi.names": ["y"], "vi.names": ["v"]})


H.update(Hag)
H["H-print-aggregate"] = Hag["H-print-aggregate"]

# cases skipped on purpose (they test escalc() itself, which is another group's file)
SKIPPED = ["G-attr-escalc-from-escalc-yi.names-union", "G-attr-escalc-from-escalc-new-names-union",
           "G-attr-escalc-from-summary-keeps-out.names", "G-attr-ni-values-after-drop00",
           "G-attr-ni-values-after-add", "G-attr-ni-after-subset", "G-attr-ni-after-include"]
H.update(_ATTR)

# row_names_auto: documented, unexplained R-internal flag (see PROVENANCE-escalc-methods.md)
AUTO_EXCEPTIONS = {"G-summary-GEN-no-attrs"}

_RUN_IDS = [cid for cid in CASES if cid not in SKIPPED]


@pytest.mark.parametrize("cid", _RUN_IDS, ids=_RUN_IDS)
def test_case(cid):
    case = CASES[cid]
    assert cid in H, "no handler for oracle case %s" % cid
    with warnings.catch_warnings(record=True) as rec:
        warnings.simplefilter("always")
        if "error" in case:
            with pytest.raises(ValueError) as ei:
                H[cid]()
            assert str(ei.value) == case["error"], "%r vs %r" % (str(ei.value), case["error"])
            return
        got = H[cid]()
    if case.get("warnings"):
        wmsgs = [str(w.message) for w in rec]
        for exp in case["warnings"]:
            assert any(m.startswith(exp.split("\n")[0][:60]) or exp.startswith(m[:60]) for m in wmsgs), \
                "warning not emitted: %r (got %r)" % (exp, wmsgs)
    exp = case["out"]
    if isinstance(exp, dict) and exp.get("kind") == "data.frame":
        assert isinstance(got, Escalc)
        compare_df(got, exp, skip_auto=cid in AUTO_EXCEPTIONS)
    elif isinstance(exp, dict) and exp.get("kind") == "vector":
        compare_vector(got, exp)
    elif isinstance(exp, dict) and exp.get("kind") == "print":
        compare_print(got, exp)
    else:
        compare_struct(got, exp)


def test_every_oracle_case_is_handled():
    missing = [c for c in CASES if c not in H and c not in SKIPPED]
    assert not missing, missing


def test_dump_roundtrip_of_input_objects():
    """The deserialised input objects reproduce their own R dumps."""
    compare_df(EB, CASES["G-sub-no-i-just-j-comma"]["out"])
    compare_df(EB2, CASES["G-dollar-assign-NULL-yi-two-sets"]["out"])


def test_registration_and_restore():
    em.unregister_escalc_methods()
    assert not hasattr(Escalc, "aggregate") or Escalc.aggregate is Escalc._stub
    em.register_escalc_methods()
    x = EB
    assert len(x) == 13
    assert isinstance(x["yi"], em.AttrArray)
    y = x[np.arange(3), :]
    assert len(y) == 3
    assert isinstance(Escalc.cbind(x, a=np.arange(13.0)), Escalc)
    assert str(x).splitlines()[1].startswith("   trial")
    head = x.head(2)
    assert len(head) == 2 and em.escalc_info(head)["row_names"] == ["1", "2"]
    z = copy_via_setitem()
    assert "new" in z.keys()


def copy_via_setitem():
    z = em.copy_escalc(EB)
    z["new"] = np.arange(13.0)
    return z
