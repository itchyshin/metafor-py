"""RArray.format of zero-row / empty matrices: compared line by line against live R metafor 5.3-4."""
import os, shutil, subprocess, numpy as np, pytest
from metafor.reshape import _wrap

RSCRIPT = shutil.which("Rscript")
RLIB = "/Users/z3437171/metafor-work/Rlib-5.3-4"
CASES = {
    "r0c3": ("matrix(numeric(0),0,3)", (0, 3), None),
    "r0c3_cn": ('matrix(numeric(0),0,3,dimnames=list(NULL,c("a","bb","c")))', (0, 3), [None, ["a", "bb", "c"]]),
    "r0c2_rn0": ('matrix(numeric(0),0,2,dimnames=list(character(0),c("a","b")))', (0, 2), [[], ["a", "b"]]),
    "r0c1": ("matrix(numeric(0),0,1)", (0, 1), None),
    "r2c0": ("matrix(numeric(0),2,0)", (2, 0), None),
    "r0c0": ("matrix(numeric(0),0,0)", (0, 0), None),
}


@pytest.mark.skipif(not (RSCRIPT and os.path.isdir(RLIB)), reason="needs R")
@pytest.mark.parametrize("name", list(CASES))
def test_rarray_zero_row_format(name):
    code, shape, dn = CASES[name]
    env = dict(os.environ, R_LIBS_SITE="", R_LIBS=RLIB)
    out = subprocess.run([RSCRIPT, "-e", "print(%s)" % code], capture_output=True, text=True, env=env, check=True).stdout
    assert _wrap(np.zeros(shape), dn).format().split("\n") == out.rstrip("\n").split("\n")
