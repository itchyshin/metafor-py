"""print(vif(rma.ls fit)) against live R 5.3-4 (oracle_vif_print_16dec).

R's print.vif.rma for a location-scale fit shows the p-value column with ONE digit (0.3, <.1) when digits is missing or a named vector (the outer
object stores no digits, so .get.digits() has nothing to name; the named values are dropped), and with the requested digits when digits is an
unnamed number.  The rma.uni table keeps 4 digits.  The port copies R (owner ruling of 16 December 2026).
"""
import json
import os

import numpy as np
import pytest

import metafor as mf
from metafor.tr_r_style_printing_of_bias_heterogeneity_influence_results import render_vif

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "oracle_vif_print_16dec")
O = json.load(open(os.path.join(HERE, "oracle.json")))
D = {k: np.array(v, dtype=float) for k, v in O["data"].items()}
DIG = {"default": None, "named_pval4": {"pval": 4}, "named_est2_pval3": {"est": 2, "pval": 3}, "unnamed3": 3, "unnamed2": 2}


def _fit(model):
    df = {"yi": D["yi"], "vi": D["vi"], "ac": D["ac"]}
    if model == "ls":
        return mf.rma(yi="yi", vi="vi", mods="~ac", scale="~ac", data=df)
    return mf.rma(yi="yi", vi="vi", mods="~ac", data=df)


def _lines(s):
    return [l.rstrip() for l in str(s).splitlines() if l.strip()]


@pytest.mark.parametrize("c", O["cases"], ids=lambda c: c["id"])
def test_render_vif_matches_R(c):
    v = mf.vif(_fit(c["model"]), table=c["table"])
    dg = DIG[c["digits"]]
    got = render_vif(v) if dg is None else render_vif(v, digits=dg)
    assert _lines(got) == _lines("\n".join(c["printed"]))
