# SPDX-License-Identifier: GPL-2.0-or-later
"""R 5.0-1 cross-check: new_escalc, copy_escalc, escalc_info, default_digits (and the escalc methods they
describe) against tests/port/oracle_r50/escalc_container_helpers.json.  Run: python test_r50_escalc_container_helpers.py
Tolerance rtol 1e-8; failures are recorded, never loosened."""
import json
import math
import os
import sys
import traceback

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "src"))
from metafor import escalc_methods as em  # noqa: E402
from metafor.escalc import escalc  # noqa: E402

em.register_escalc_methods()
with open(os.path.join(HERE, "oracle_r50", "escalc_container_helpers" + os.environ.get("METAFOR_ORACLE_SUFFIX", "") + ".json")) as fh:
    O = json.load(fh)
OUT, D = O["outputs"], O["inputs"]["data"]
RTOL = 1e-8


def close(a, b):
    a, b = np.asarray(a, float).ravel(), np.asarray(b, float).ravel()
    return a.shape == b.shape and bool(np.all(np.isclose(a, b, rtol=RTOL, atol=0, equal_nan=True)))


def norm(x):
    """Port object -> same dict layout as the R oracle's info()."""
    i = em.escalc_info(x)
    names = i["names"]
    a = i["attrs"]
    yn = a.get("yi.names", ["yi"])[0]
    vn = a.get("vi.names", ["vi"])[0]
    ca = i["cattrs"][names.index(yn)] or {}
    return {"names": names, "nrow": i["nrow"], "class": i["class"], "row_names": i["row_names"],
            "measure": (ca.get("measure") or [None])[0], "ni": list(ca.get("ni", [])),
            "slab": [str(s) for s in ca.get("slab", [])], "digits": a.get("digits") or {},
            "yi_names": yn, "vi_names": vn,
            "yi": np.asarray(x[yn], float), "vi": np.asarray(x[vn], float)}


def compare(got, exp):
    bad = []
    for k in ("names", "nrow", "class", "row_names", "measure", "slab", "yi_names", "vi_names"):
        if got[k] != exp[k]:
            bad.append("%s: %r != %r" % (k, got[k], exp[k]))
    for k in ("ni", "yi", "vi"):
        if not close(got[k], exp[k]):
            bad.append("%s: %r != %r" % (k, list(got[k]), exp[k]))
    ed = exp["digits"] if isinstance(exp["digits"], dict) else {}
    gd = dict(got["digits"])
    if gd != ed:
        bad.append("digits: %r != %r" % (gd, ed))
    return bad


def base(digits=None):
    return escalc("RR", ai="ai", bi="bi", ci="ci", di="di", data=D, slab="study",
                  **({"digits": digits} if digits else {}))


def rebuilt(es):
    """new_escalc from the columns/attributes of an escalc object."""
    i = em.escalc_info(es)
    cols = [(n, es[n]) for n in i["names"]]
    ca = {n: a for n, a in zip(i["names"], i["cattrs"]) if a}
    return em.new_escalc(cols, kinds=dict(zip(i["names"], i["kinds"])), colattrs=ca, attrs=i["attrs"])


CASES = []


def case(name):
    def deco(f):
        CASES.append((name, f))
        return f
    return deco


@case("new_escalc/RR")
def _():
    return compare(norm(base()), OUT["new_escalc"]["RR"]) + compare(norm(rebuilt(base())), OUT["new_escalc"]["RR"])


@case("new_escalc/RR_digits3")
def _():
    es = base(3)
    n = norm(es)
    # new_escalc with an explicit digits vector
    i = em.escalc_info(es)
    ne = em.new_escalc([(k, es[k]) for k in i["names"]], kinds=dict(zip(i["names"], i["kinds"])),
                       colattrs={k: a for k, a in zip(i["names"], i["cattrs"]) if a},
                       attrs={"yi.names": ["yi"], "vi.names": ["vi"]}, digits=em.default_digits(3))
    return compare(n, OUT["new_escalc"]["RR_digits3"]) + compare(norm(ne), OUT["new_escalc"]["RR_digits3"])


@case("copy_escalc/original_after_modify")
def _():
    es = base()
    cp = em.copy_escalc(es)
    cp["yi"][0] = 99
    return compare(norm(es), OUT["copy_escalc"]["original_after_modify"])


@case("copy_escalc/copy_modified")
def _():
    es = base()
    cp = em.copy_escalc(es)
    cp["yi"][0] = 99
    return compare(norm(cp), OUT["copy_escalc"]["copy_modified"])


@case("escalc_info/subset_rows_2_4")
def _():
    return compare(norm(em.getitem_escalc(base(), [1, 3])), OUT["escalc_info"]["subset_rows_2_4"])


@case("escalc_info/subset_drop_cols")
def _():
    return compare(norm(em.getitem_escalc(base(), j=["yi", "vi"])), OUT["escalc_info"]["subset_drop_cols"])


@case("escalc_info/rbind")
def _():
    es = base()
    r = em.rbind_escalc(em.getitem_escalc(es, [0, 1, 2]), em.getitem_escalc(es, [3, 4, 5]))
    return compare(norm(r), OUT["escalc_info"]["rbind"])


@case("escalc_info/cbind")
def _():
    r = em.cbind_escalc(base(), extra=list(range(1, 7)))
    return compare(norm(r), OUT["escalc_info"]["cbind"])


@case("escalc_info/aggregate")
def _():
    r = em.aggregate_escalc(base(), cluster=D["cl"], struct="ID")
    return compare(norm(r), OUT["escalc_info"]["aggregate"])


@case("escalc_info/summary_names")
def _():
    s = em.summary_escalc(base())
    got = list(em.escalc_info(s)["names"])
    exp = OUT["escalc_info"]["summary_names"]
    return [] if got == exp else ["%r != %r" % (got, exp)]


@case("default_digits/all_nine_equal_4")
def _():
    got = em.default_digits()
    exp = OUT["default_digits"]
    bad = [] if got == exp else ["%r != %r" % (got, exp)]
    if list(got) != list(exp):
        bad.append("order %r != %r" % (list(got), list(exp)))
    return bad


def run():
    failed = []
    for name, f in CASES:
        try:
            bad = f()
        except Exception as e:  # record, do not hide
            bad = ["EXC %s: %s" % (type(e).__name__, e), traceback.format_exc(limit=2)]
        print("%s  %s" % ("PASS" if not bad else "FAIL", name))
        for b in bad:
            print("      " + b)
        if bad:
            failed.append(name)
    print("\nsummary: %d passed, %d failed of %d" % (len(CASES) - len(failed), len(failed), len(CASES)))
    return failed


def test_r50_escalc_container_helpers():
    assert not run()


if __name__ == "__main__":
    sys.exit(1 if run() else 0)
