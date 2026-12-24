# SPDX-License-Identifier: GPL-2.0-or-later
"""r_sample against R 4.6.0 (arm64): sample.int(n, 30, replace = TRUE, prob) after set.seed (uniform, skewed, tied and
zero-weight probabilities, n up to 1000 so Walker's alias method is used above 200 non-negligible weights),
sample.int(n, size) without replacement, and dbinom(x, n, p) over a grid including n = 1e5 (data/cov_sample_R.json)."""
import json
import os

import numpy as np
import pytest

from metafor import r_rng
from metafor.r_sample import FUSED, dbinom, sample_noreplace, sample_prob_replace

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "cov_sample_R.json")) as fh:
    CASES = json.load(fh)
PR = [c for c in CASES if c["type"] == "pr"]
NR = [c for c in CASES if c["type"] == "nr"]
DB = [c for c in CASES if c["type"] == "db"]


@pytest.mark.parametrize("i", range(len(PR)))
def test_sample_prob_replace_equals_r(i):
    c = PR[i]
    r_rng.set_seed(c["seed"])
    got = sample_prob_replace(c["n"], 30, np.atleast_1d(np.array(c["prob"], float)))
    assert list(got) == list(np.atleast_1d(c["res"])), c["n"]


@pytest.mark.parametrize("i", range(len(NR)))
def test_sample_noreplace_equals_r(i):
    c = NR[i]
    r_rng.set_seed(c["seed"])
    got = sample_noreplace(c["n"], c["size"])
    assert [int(v) + 1 for v in got] == list(np.atleast_1d(c["res"]))


@pytest.mark.parametrize("i", range(len(DB)))
def test_dbinom_equals_r(i):
    c = DB[i]
    # the oracle is from arm64 R (fused multiply-add): bit for bit there, a few ulps elsewhere
    assert dbinom(c["x"], c["n"], c["p"]) == pytest.approx(c["res"], rel=1e-14 if FUSED else 1e-12, abs=0.0)


def test_sample_prob_replace_errors_like_r():
    for n, p in [(3, [1, 2]), (2, [1, -1]), (2, [float("nan"), 1]), (2, [0, 0])]:
        with pytest.raises(ValueError):
            sample_prob_replace(n, 1, p)
    with pytest.raises(ValueError):
        sample_noreplace(3, 5)
