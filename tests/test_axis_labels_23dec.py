"""Axis labels and column headers of the plots equal R's .setlab() (metafor 5.3-4) for every measure."""
import csv
import pathlib

import metafor as mf
from metafor.plot_trace import setlab

HERE = pathlib.Path(__file__).parent
PLOTMATH = {'"Fisher\'s " * z[phi]': "Fisher's z[phi]", '"Fisher\'s " * z[r]': "Fisher's z[r]", "R^2": "R\u00b2",
            "z[R^2]": "z[R\u00b2]", "arcsin(sqrt(p))": "arcsin(sqrt(p))", '"Alpha"[HW]': "Alpha[HW]",
            '"Alpha"[B]': "Alpha[B]"}


def test_labels_equal_r():
    rows = list(csv.DictReader(open(HERE / "test_axis_labels_23dec.tsv", encoding="utf8"), delimiter="\t", quoting=csv.QUOTE_NONE))
    assert len(rows) == 7254
    bad = []
    for r in rows:
        fun = "FALSE" if r["function"] == "none" else r["function"]
        short = r["short"] == "true"
        got = setlab(r["measure"], fun if r["argument"] == "transf" else "FALSE",
                     fun if r["argument"] == "atransf" else "FALSE", 3 if short else 1, short=short)
        want = r["label"]
        if want.startswith("EXPR:"):
            want = PLOTMATH.get(want[5:], "Phi^-1(p)")
        if got != want:
            bad.append((r, got))
    assert not bad, bad[:5]


def test_forest_header_of_a_standardized_mean_change():
    d = mf.escalc("SMCR", m1i=[30.6, 23.5, 0.5, 53.4], m2i=[38.5, 26.8, 0.7, 75.9], sd1i=[15.0, 3.1, 0.1, 14.5], ni=[20, 50, 9, 10], ri=[0.47, 0.64, 0.77, 0.89])
    p = mf.forest(mf.rma("yi", "vi", data=d), draw=False)
    texts = [str(t) for rec in p.trace for t in [rec.get("args", rec).get("labels", "")]]
    assert any("SMC [95% CI]" in t for t in texts), texts
