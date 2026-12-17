"""E2 (17 Dec 2026): port side of the R2 evidence rows of e2_r2_live_R.R, same data (design-oe.json), same calls.  Writes e2-r2-port.tsv (case, item, value).
Usage: PYTHONPATH=<export>/src python e2_r2_port.py"""
import json, os, sys, tempfile, warnings
import numpy as np
import metafor as mf
HERE = os.path.dirname(os.path.abspath(__file__))
des = json.load(open(os.path.join(HERE, "design-oe.json")))
rows = []
def add(case, item, value): rows.append((case, item, " ".join(str(v) for v in np.atleast_1d(value)) if not isinstance(value, str) else value))
T = {k: np.array([np.nan if z is None else z for z in v], dtype=object if k == "grp" else float) for k, v in des["data"]["T"].items()}
for k, ctor in (("mh", mf.rma_mh), ("peto", mf.rma_peto)):
    cid = f"emm/slots/e_{k}"
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        fit = ctor(ai="ai", bi="bi", ci="ci", di="di", data=T)
        g = mf.emmprep(fit)
    bd = g.bhat if isinstance(g.bhat, dict) else {}; bh, V = np.array(list(bd.values()), float), np.asarray(g.V, float)
    add(cid, "class of the fit", type(fit).__name__); add(cid, "coef(fit)", repr(float(np.ravel(fit.beta)[0])))
    add(cid, "length of emmprep(fit)@bhat", len(bh)); add(cid, "emmprep(fit)@bhat", "NA" if (len(bh) == 0 or np.isnan(bh[0])) else repr(float(bh[0])))
    add(cid, "length of emmprep(fit)@bhat names", len(bd))
    add(cid, "dim of emmprep(fit)@V", list(V.shape))
for nm, cid in (("RCONSTY", "rep/edge/const-yi/file"), ("RZEROV", "rep/edge/zero-vi/file")):
    d = {k: np.array([np.nan if z is None else z for z in v], dtype=object if isinstance(v[0], str) else float) for k, v in des["data"][nm].items()}
    fit = mf.rma(yi="yi", vi="vi", data=d)
    add(cid, "QE", repr(float(fit.QE)) if fit.QE == fit.QE else "NA"); add(cid, "I2", repr(float(fit.I2)) if fit.I2 == fit.I2 else "NA")
    add(cid, "H2", repr(float(fit.H2)) if fit.H2 == fit.H2 else "NA"); add(cid, "tau2", repr(float(fit.tau2)))
    tmp = tempfile.mkdtemp()
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            r = mf.reporter(fit, dir=tmp, filename="rep", open=False, format="html_document")
        add(cid, "reporter() result", "no error"); add(cid, "reporter() error message", "")
    except Exception as e:
        add(cid, "reporter() result", "error"); add(cid, "reporter() error message", str(e))
    add(cid, "reporter() error call", "")
with open(os.path.join(HERE, "e2-r2-port.tsv"), "w") as fh:
    fh.write("case\titem\tvalue\n")
    for r in rows: fh.write("\t".join(r) + "\n")
print(len(rows), "rows")
