# SPDX-License-Identifier: GPL-2.0-or-later
"""L8 (17 Dec 2026): reporter(render = TRUE) refits the model in R for the forest and funnel chunks.  The refit must keep R's slab.null: a model
fitted without slab= is labelled "Study 1", ... by R's forest(); passing the default labels as slab= made the PDF/HTML forest plot read "1", "2", ...
Live R (R_LIBS = metafor-work/Rlib-5.3-4 or METAFOR_RLIB); skipped when R or rmarkdown is missing."""
import os
import shutil
import subprocess
import sys

import numpy as np
import pytest

import metafor as mf
from metafor import mf_options as mfo

_RLIB = os.environ.get("METAFOR_RLIB", "/Users/z3437171/metafor-work/Rlib-5.3-4")
pytestmark = pytest.mark.skipif(shutil.which("Rscript") is None or not os.path.isdir(_RLIB), reason="needs Rscript and the metafor 5.3-4 library")

YI = np.array([-0.89, -1.59, -1.35, -1.44, -0.22, -0.79, 0.02, -0.47])
VI = np.array([0.325, 0.195, 0.415, 0.02, 0.051, 0.008, 0.227, 0.018])


def _slab_null_in_saved_model(x, tmp_path):
    f = str(tmp_path / "m.rdata")
    mfo._reporter_save_model(x, f, "")
    env = dict(os.environ, R_LIBS_SITE="", R_LIBS=_RLIB)
    code = 'suppressMessages(library(metafor)); load("%s"); cat("SLABNULL", x$slab.null, "\\n"); cat("SLAB", as.character(x$slab), "\\n")' % f
    r = subprocess.run(["Rscript", "-e", code], capture_output=True, text=True, env=env, timeout=120)
    assert r.returncode == 0, r.stderr
    return r.stdout


def test_default_slab_stays_null(tmp_path):
    out = _slab_null_in_saved_model(mf.rma(yi=YI, vi=VI), tmp_path)
    assert "SLABNULL TRUE" in out, out


def test_given_slab_is_kept(tmp_path):
    out = _slab_null_in_saved_model(mf.rma(yi=YI, vi=VI, slab=["a", "b", "c", "d", "e", "f", "g", "h"]), tmp_path)
    assert "SLABNULL FALSE" in out and "SLAB a b c d e f g h" in out, out
