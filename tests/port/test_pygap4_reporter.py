# SPDX-License-Identifier: GPL-2.0-only
"""reporter(): the R Markdown text on 27 fresh models against R 5.3-4 (line by line), the estimator names R prints,
the "DLIT"/"SJIT" stop, and the file handling (references.bib and apa.csl copy, render and open arguments).

The oracle (data/pygap4_reporter_oracle.json) was made by running R's reporter() on seeded data (RE methods HE, PM, SJ,
HSk, EB, ML, PMM, HS, DL, REML, MP, CO, VC; EE, CE, FE; tests z and knha; measures GEN, ZCOR, SMD, OR, RR, MD, PR, ROM,
PLO, IRR, AS, PAS, HR, COR; level 80 to 99; digits 2 to 4; the three formats; forest/funnel arguments; footnotes;
missing values and study labels)."""
import json
import os
import shutil
import warnings

import numpy as np
import pytest

import metafor as mf
from metafor import mf_options as W

HERE = os.path.dirname(os.path.abspath(__file__))
ORACLE = json.load(open(os.path.join(HERE, "data", "pygap4_reporter_oracle.json")))


def _fit(c):
    d = c["d"]
    kw = dict(c["fit"])
    yy = np.array([np.nan if v is None or v == "NA" else v for v in d["yi"]], float)
    if "slab" in kw:
        kw["slab"] = d["slab"]
    return mf.rma(yy, np.array(d["vi"]), **kw)


@pytest.mark.parametrize("cid", sorted(ORACLE))
def test_rmd_text_matches_r(cid):
    c = ORACLE[cid]
    r = {k: (v[0] if isinstance(v, list) else v) for k, v in c["rep"].items()}
    lines = W.reporter_rmd(_fit(c), dir_="<DIR>", filename="rep_" + cid, format=r.get("format", "html_document"),
                           digits=r.get("digits"), forest=r.get("forest"), funnel=r.get("funnel"),
                           footnotes=bool(r.get("footnotes", False)), object_name="res", call=c["call"])
    assert lines == c["rmd"]


@pytest.mark.parametrize("method", ["DLIT", "SJIT"])
def test_methods_r_cannot_report(method):
    x = mf.rma([0.1, 0.4, 0.2, 0.5, 0.3], [0.04, 0.05, 0.03, 0.06, 0.05], method=method)
    with pytest.raises(NameError, match="tau2.ref"):
        W.reporter_rmd(x)


def test_files_written_and_options(tmp_path):
    x = mf.rma([0.1, 0.4, 0.2, 0.5, 0.3], [0.04, 0.05, 0.03, 0.06, 0.05])
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        p = W.reporter(x, dir=str(tmp_path), filename="r1", open=True, object_name="res")
    assert os.path.basename(p) == "r1.rmd" and os.path.exists(p)
    assert any("open=True has no effect" in str(i.message) for i in w)
    if shutil.which("Rscript") and W._reporter_support_files() is not None:
        assert (tmp_path / "references.bib").exists() and (tmp_path / "apa.csl").exists()


@pytest.mark.skipif(not shutil.which("Rscript") or W._reporter_support_files() is None, reason="needs R with metafor")
def test_render_html_with_r(tmp_path):
    r = W._run_rscript('cat(requireNamespace("rmarkdown", quietly=TRUE) && nzchar(rmarkdown::pandoc_exec()))')
    if r.stdout.strip() != "TRUE":
        pytest.skip("needs rmarkdown and pandoc")
    x = mf.rma([0.1, 0.4, 0.2, 0.5, 0.3, 0.7], [0.04, 0.05, 0.03, 0.06, 0.05, 0.08])
    p = W.reporter(x, dir=str(tmp_path), filename="r2", object_name="res", call="rma(yi, vi)", render=True)
    assert p.endswith("r2.html") and os.path.getsize(p) > 10000
    assert (tmp_path / "r2.rdata").exists()
