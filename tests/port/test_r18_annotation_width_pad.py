# SPDX-License-Identifier: GPL-2.0-only
"""R's annotation columns are padded with formatC(<character>, width = w), which pads to max(w, longest string in the
column). A stored or user 'width' smaller than the content therefore never leaves the column unpadded. Expected strings
are R metafor 5.3-4 output (R 4.6.0), 12 December 2026 (apply() trace of the annotation matrix). Lane:
planning/w5/fix-python-src-metafor-forest-plot-py-forest-environment-width-for-rma-mv-and-src-metafor-addpoly-plot-py-109-12dec."""
import numpy as np

import metafor as mf

YI = np.array([0.1, -0.2, 0.35, 0.05])
VI = np.array([0.04, 0.05, 0.03, 0.06])


def labels(tr, n=1):
    return [r["args"]["labels"] for r in tr.records if r["fn"] == "text" and r["args"].get("labels") is not None
            and any("[" in str(s) for s in np.atleast_1d(r["args"]["labels"]))][-n:]


def test_addpoly_after_rma_mv_forest_pads_to_column():
    y9 = np.array([0.1, 0.3, 0.2, 0.5, 0.4, 0.6, 0.2, 0.1, 0.3])
    v9 = np.array([0.04, 0.05, 0.04, 0.06, 0.05, 0.07, 0.04, 0.05, 0.06])
    mv = mf.rma_mv(yi=y9, V=v9, random="~ 1 | g", data=dict(g=np.array([1, 1, 1, 2, 2, 3, 3, 3, 3.])), sigma2=[0.05])
    fo = mf.forest(mv, addfit=False, ylim=[-3, 12], rows=list(range(3, 12)), draw=False)
    out = mf.addpoly(np.array([0.1, -0.2]), sei=np.array([0.2, 0.3]), rows=[1, 0], trace=fo["trace"], draw=False)
    assert list(labels(out["trace"])[0]) == [" 0.10 [-0.29, 0.49]", "-0.20 [-0.79, 0.39]"]


def test_addpoly_width_smaller_than_content():
    u = mf.rma(YI, VI, method="DL")
    fo = mf.forest(u, addfit=False, ylim=[-3, 8], rows=[3, 4, 5, 6], draw=False)
    out = mf.addpoly(np.array([0.1, -0.2]), sei=np.array([0.2, 0.3]), rows=[1, 0], width=1, trace=fo["trace"],
                     draw=False)
    assert list(labels(out["trace"])[0]) == [" 0.10 [-0.29, 0.49]", "-0.20 [-0.79, 0.39]"]


def test_forest_width_smaller_than_content():
    u = mf.rma(YI, VI, method="DL")
    want = [" 0.05 [-0.43, 0.53]", " 0.35 [ 0.01, 0.69]", "-0.20 [-0.64, 0.24]", " 0.10 [-0.29, 0.49]"]  # R order
    got = list(labels(mf.forest(u, width=2, addfit=False, draw=False)["trace"], 2)[0])
    assert got == want
    got = list(labels(mf.forest(YI, VI, width=2, draw=False)["trace"], 2)[0])
    assert got == want
