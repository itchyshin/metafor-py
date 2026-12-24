"""Formula gaps found by comparing 1063 formulas with R metafor 5.3-4 (values from tests/formula_gaps22_R.txt,
made by tests/formula_gaps22.R): variables of deleted terms are still evaluated, '--x' has no terms, R's
contrast-or-dummy coding rule (terms.formula 'factors' matrix: 1 or 2), nested relevel()/droplevels(), and their
extra arguments.

Run: PYTHONPATH=src python -m pytest tests/test_formula_gaps22.py
"""
import math
import os
import warnings

import numpy as np
import pandas as pd
import pytest

import metafor as mf

HERE = os.path.dirname(__file__)


def _data():
    d = pd.read_csv(os.path.join(HERE, "formula_gaps22_data.csv"), keep_default_na=False, na_values=[""])
    d["b"] = pd.array([None if (isinstance(v, float) and math.isnan(v)) else (v in (True, "TRUE")) for v in d["b"]],
                      dtype="boolean")
    d["g"] = pd.Categorical(d["g"], categories=["a", "b", "c", "u"])
    d["h"] = pd.Categorical(d["h"])
    d["droplevels"] = pd.Categorical(d["droplevels"], categories=["m", "n", "o", "pp"])
    return d


def _cases():
    out = []
    for line in open(os.path.join(HERE, "formula_gaps22_R.txt")).read().splitlines():
        f, res = line.split(" ==> ")
        out.append((f.strip(), res.strip()))
    return out


@pytest.mark.parametrize("formula,res", _cases(), ids=[c[0] for c in _cases()])
def test_matches_r(formula, res):
    d = _data()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        if res.startswith("err"):
            with pytest.raises(Exception):
                mf.rma("yi", "vi", mods="~ " + formula, data=d, method="REML")
            return
        fit = mf.rma("yi", "vi", mods="~ " + formula, data=d, method="REML")
    status, rest = res.split(" ", 1)
    names, hexes = rest.rsplit(" ", 1)
    assert list(fit.beta_names) == names.split("|")
    want = [float.fromhex(z) for z in hexes.split(";")]
    np.testing.assert_allclose(np.ravel(fit.beta), want, rtol=1e-12, atol=1e-14)


def test_droplevels_exclude_keeps_na_level():
    """Second data set (g has a missing value): droplevels(g, exclude) with an exclude that has no NA keeps NA as a level."""
    d = pd.read_csv(os.path.join(HERE, "formula_gaps22_data2.csv"), keep_default_na=False, na_values=[""])
    d["g"] = pd.Categorical(d["g"], categories=["a", "b", "c", "u"])
    for line in open(os.path.join(HERE, "formula_gaps22_R2.txt")).read().splitlines():
        f, res = line.split(" ==> ")
        f = f.strip()
        fit = mf.rma("yi", "vi", mods="~ " + f, data=d, method="REML")
        _, rest = res.strip().split(" ", 1)
        names, hexes = rest.rsplit(" ", 1)
        assert list(fit.beta_names) == names.split("|"), f
        np.testing.assert_allclose(np.ravel(fit.beta), [float.fromhex(z) for z in hexes.split(";")], rtol=1e-12, atol=1e-14)
