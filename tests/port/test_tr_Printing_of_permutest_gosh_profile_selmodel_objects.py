# SPDX-License-Identifier: GPL-2.0-or-later
"""R 5.3-4 cross-check of print.permutest.rma.uni / print.gosh.rma / print.profile.rma and the selmodel branch of
print.rma.uni against oracle_tr/Printing_of_permutest_gosh_profile_selmodel_objects.json (generator
make_Printing_of_permutest_gosh_profile_selmodel_objects.R; simulated data only).  The objects are rebuilt from the
fields that R's print method reads; the console text must match character for character.
Run: python tests/port/test_tr_Printing_of_permutest_gosh_profile_selmodel_objects.py   (also collected by pytest)."""
import json
import math
import os
from types import SimpleNamespace

import numpy as np

from metafor.tr_print_permutest_gosh_profile_selmodel import render_gosh, render_permutest, render_profile, render_selmodel

HERE = os.path.dirname(os.path.abspath(__file__))
O = json.load(open(os.path.join(HERE, "oracle_tr", "Printing_of_permutest_gosh_profile_selmodel_objects.json")))
CASES = O["cases"]


def _na(v):
    if v is None:
        return float("nan")
    if isinstance(v, list):
        return [_na(z) for z in v]
    return v


def _obj(f):
    kw = {}
    for k, v in f.items():
        key = k.replace(".", "_")
        if isinstance(v, dict) and "names" in v and "values" in v:
            kw[key] = np.array(_na(v["values"]), dtype=float)
            kw[key + "_names"] = list(v["names"])
        elif k in ("digits", "fit.stats", "ptable", "class", "R2", "btt", "att", "QMdf", "QSdf"):
            kw[key] = v
        else:
            kw[key] = _na(v)
    if "beta_names" in kw:
        pass
    if "alpha_names" in kw:
        pass
    return SimpleNamespace(**kw)


def _args(a):
    a = {} if isinstance(a, list) else dict(a)
    out = {}
    for k, v in a.items():
        k2 = k.replace(".", "_")
        out[k2] = float("nan") if (k == "legend" and v is None) else v
    return out


def render(case):
    f, a = case["fields"], _args(case["args"])
    if case["kind"] == "permutest":
        return render_permutest(_obj(f), **a)
    if case["kind"] == "gosh":
        res = {nm: np.array(_na(f["res"][nm]), dtype=float) for nm in f["res_names"]}
        return render_gosh({"res": res, "fit": f["fit"], "method": f["method"], "digits": f["digits"]}, **a)
    if case["kind"] == "profile":
        parts = [{p["names"][0]: np.array(_na(p["v1"]), dtype=float), p["names"][1]: np.array(_na(p["v2"]), dtype=float),
                  "comps": 1} for p in f["parts"]]
        if f["comps"] == 1:
            return render_profile(parts[0])
        return render_profile({"parts": parts, "part_names": f["part_names"], "comps": f["comps"]})
    if case["kind"] == "selmodel":
        x = _obj(f)
        if f["ptable"] is not None:
            x.ptable = dict(zip(f["ptable"]["names"], f["ptable"]["k"]))
        x.delta_fix = np.atleast_1d(np.asarray(f["delta.fix"], dtype=bool))
        x.tau2_fix = bool(f["tau2.fix"])
        return render_selmodel(x, **a)
    raise ValueError(case["kind"])


def _check(case):
    got = render(case)
    assert got.endswith("\n")
    return got[:-1] == case["text"], got[:-1]


def test_all_cases():
    bad = [c["name"] for c in CASES if not _check(c)[0]]
    assert not bad, bad


if __name__ == "__main__":
    nbad = 0
    for c in CASES:
        ok, got = _check(c)
        if not ok:
            nbad += 1
            print("FAIL", c["name"])
            g, e = got.split("\n"), c["text"].split("\n")
            for i in range(max(len(g), len(e))):
                gl, el = (g[i] if i < len(g) else "<none>"), (e[i] if i < len(e) else "<none>")
                if gl != el:
                    print("  line %d\n   got: %r\n   exp: %r" % (i + 1, gl, el))
                    break
    print("%d/%d cases match" % (len(CASES) - nbad, len(CASES)))
