# SPDX-License-Identifier: GPL-2.0-or-later
"""R 5.0-1 cross-check: model_matrix and reporter_rmd against oracle_r50/design_matrix_and_reporter_text.json
(metafor 5.0-1, R 4.6.0; make_design_matrix_and_reporter_text.R; simulated data only).
model_matrix: names and values at 1e-8 relative (atol 1e-12).  reporter_rmd: the R side stores rendered-HTML text
(the Rmd source is deleted by reporter()), so the comparison is on the numeric tokens of the Results section plus
the model description sentences; the date line and citation markup are not compared.  The moderator case checks that
a refusal is raised and that its text equals R's.  Nothing loosened; failures are recorded and listed.
No pytest needed: run `python tests/port/test_r50_design_matrix_and_reporter_text.py`."""
import json
import os
import re
import warnings

import numpy as np

from metafor import rma_uni, reporter_rmd, model_matrix

HERE = os.path.dirname(os.path.abspath(__file__))
O = json.load(open(os.path.join(HERE, "oracle_r50", "design_matrix_and_reporter_text" + os.environ.get("METAFOR_ORACLE_SUFFIX", "") + ".json")))
IN, OUT = O["inputs"], O["outputs"]
RT, AT = 1e-8, 1e-12
DD = IN["data"]
K = len(DD["yi"])
DATA = dict(yi=np.array(DD["yi"], float), vi=np.array(DD["vi"], float), x1=np.array(DD["x1"], float),
            x2=np.array(IN["x2"], dtype=object), study=np.array(IN["study"]))


def mm_case(i):
    c = OUT["model_matrix"][i]
    X, names = model_matrix(c["formula"], DATA, K)
    X = np.asarray(X, float)
    e = np.array(c["matrix"], float)
    if list(names) != c["colnames"]:
        return False, "colnames %s vs %s" % (list(names), c["colnames"])
    if X.shape != e.shape:
        return False, "shape %s vs %s" % (X.shape, e.shape)
    if not np.allclose(X, e, rtol=RT, atol=AT):
        return False, "max abs diff %.3g" % np.max(np.abs(X - e))
    return True, "ok"


def _norm(s):
    s = s.replace("\\(", " ").replace("\\)", " ").replace("$", " ").replace("&gt;", ">").replace("&amp;", "&")
    return re.sub(r"\s+", " ", s)


NUM = re.compile(r"-?\d+\.\d+|\bk=\d+|\(\d+\)")


def rep_intercept():
    rlines = OUT["reporter_rmd"]["intercept_only"]
    m = rma_uni(DATA["yi"], DATA["vi"], method="REML")
    py = _norm("\n".join(reporter_rmd(m)))
    rt = _norm(" ".join(rlines))
    rres = rt[rt.index("Results"):rt.index("References") if "References" in rt else len(rt)]
    # R has extra sections (outlier/influence/figures); compare the numbers R reports up to the first figure caption
    nums = [n for n in NUM.findall(rres)]
    pytoks = NUM.findall(py)
    missing = [n for n in dict.fromkeys(nums) if n not in pytoks]
    probs = []
    if missing:
        probs.append("numeric tokens in R text missing from Python Rmd: %s" % missing)
    for ph in ("random-effects model was fitted", "restricted maximum-likelihood estimator",
               "prediction interval", "Studentized residuals", "rank correlation test", "regression test"):
        if ph.lower() not in py.lower():
            probs.append("phrase missing: %r" % ph)
    return (not probs), ("; ".join(probs) if probs else "ok")


def rep_mods():
    exp = OUT["reporter_rmd"]["mods_x1"]
    m = rma_uni(DATA["yi"], DATA["vi"], mods=DATA["x1"].reshape(-1, 1))
    try:
        reporter_rmd(m)
    except Exception as ex:  # noqa: BLE001
        msg = str(ex)
        if exp.replace("ERROR: ", "") in msg or msg in exp:
            return True, "ok"
        return False, "refused but text differs: python %r vs R %r" % (msg, exp)
    return False, "no error raised for model with moderators (R: %r)" % exp


CASES = [("model_matrix[%d] %s %s" % (i, c["fn"], c["formula"]), (lambda i=i: mm_case(i)))
         for i, c in enumerate(OUT["model_matrix"])]
CASES += [("reporter_rmd intercept_only", rep_intercept), ("reporter_rmd mods_x1", rep_mods)]


def run(f):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            return f()
        except Exception as ex:  # noqa: BLE001
            return False, "%s: %s" % (type(ex).__name__, ex)


def test_design_matrix_and_reporter_text():
    bad = ["%s %s" % (n, r[1]) for n, f in CASES for r in [run(f)] if not r[0]]
    assert not bad, "\n".join(bad)


def main():
    npass, fails = 0, []
    for n, f in CASES:
        ok, msg = run(f)
        print("%-4s %-40s %s" % ("ok" if ok else "FAIL", n, msg))
        if ok:
            npass += 1
        else:
            fails.append("%s: %s" % (n, msg))
    print("\nR 5.0-1 design_matrix_and_reporter_text: %d passed, %d failed of %d" % (npass, len(fails), len(CASES)))
    for f in fails:
        print("  FAILED", f)


if __name__ == "__main__":
    main()
