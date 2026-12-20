# SPDX-License-Identifier: GPL-2.0-or-later
"""Run R code against live metafor 5.3-4: stop message, warnings and values (behaviour lane, 20 Dec 2026).

Nothing is stored; every expected value comes from R at test time.  METAFOR_R_LIB points at the library."""
import json
import os
import shutil
import subprocess
import tempfile
import warnings

import pytest

RLIB = os.environ.get("METAFOR_R_LIB", "/Users/z3437171/metafor-work/Rlib-5.3-4")

PRELUDE = r'''
suppressPackageStartupMessages(library(metafor, lib.loc=Sys.getenv("RLIB")))
stopifnot(as.character(packageVersion("metafor")) == "5.3.4")
dat <- escalc(measure="RR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg)
dat$grp <- rep(1:4, length.out=13)
dat$two <- rep(c("x","y"), length.out=13)
dat$one <- rep(c("a","b","b"), length.out=13)
out <- list()
run <- function(id, expr) {
  w <- character()
  r <- tryCatch({ v <- withCallingHandlers(expr, warning=function(c) { w <<- c(w, conditionMessage(c)); invokeRestart("muffleWarning") })
                  list(value=if (is.numeric(v)) sprintf("%.17g", v) else character()) }, error=function(e) list(error=conditionMessage(e)))
  r$warnings <- as.list(w)
  out[[id]] <<- r
}
'''


def r_run(cases):
    """cases: {id: R expression}."""
    rscript = shutil.which("Rscript")
    if rscript is None or not os.path.isdir(RLIB):
        pytest.skip("live R with metafor 5.3-4 is not available")
    code = "".join("run(%s, {%s})\n" % (json.dumps(k), v) for k, v in cases.items())
    with tempfile.TemporaryDirectory() as d:
        script, res = os.path.join(d, "s.R"), os.path.join(d, "o.json")
        with open(script, "w") as fh:
            fh.write(PRELUDE + code + "jsonlite::write_json(out, Sys.getenv('OUT'), auto_unbox=FALSE)\n")
        p = subprocess.run([rscript, script], env=dict(os.environ, RLIB=RLIB, OUT=res), capture_output=True, text=True,
                           timeout=900)
        assert p.returncode == 0, p.stderr[-3000:]
        with open(res) as fh:
            return json.load(fh)


def norm(s):
    for a in "'‘’“”\"":
        s = s.replace(a, "'")
    return " ".join(str(s).split())


def port(call):
    """(value or None, stop message or None, warning messages)."""
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        try:
            v, err = call(), None
        except Exception as e:  # noqa: BLE001
            v, err = None, str(e)
    from metafor._warn import MetaforWarning
    return v, err, [norm(str(x.message)) for x in w if issubclass(x.category, MetaforWarning)]


def same_stop(call, rec):
    assert "error" in rec, "R did not stop"
    assert norm(port(call)[1]) == norm(rec["error"][0])


def same_warnings(call, rec):
    assert "error" not in rec, rec.get("error")
    v, err, w = port(call)
    assert err is None, err
    assert sorted(w) == sorted(norm(x[0]) for x in rec["warnings"])
    return v
