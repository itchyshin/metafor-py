"""regtest(model="lm", ret.fit=TRUE) print: compared line by line against live R metafor 5.3-4."""
import io, os, shutil, subprocess, contextlib, pytest
import metafor as mf

RSCRIPT = shutil.which("Rscript")
RLIB = "/Users/z3437171/metafor-work/Rlib-5.3-4"
E10 = dict(yi=[0.42, 0.11, 0.68, -0.05, 0.31, 0.93, 0.18, 0.55, -0.12, 0.74],
           vi=[0.050, 0.012, 0.090, 0.008, 0.030, 0.150, 0.020, 0.065, 0.015, 0.110],
           x1=[0.5, 1.8, 0.2, 2.6, 1.1, 0.1, 1.5, 0.7, 2.2, 0.4], x2=[1, 0, 1, 0, 0, 1, 1, 0, 1, 0])
CASES = {"u_DL": ('method="DL"', dict(method="DL")),
         "u_REML": ('method="REML"', dict(method="REML")),
         "u_REML_m12": ('method="REML", mods=~x1+x2', dict(method="REML", mods="~ x1 + x2"))}


def _r(args):
    d = ",".join("%s=c(%s)" % (k, ",".join(map(repr, v))) for k, v in E10.items())
    code = "suppressMessages(library(metafor)); dat<-data.frame(%s); res<-rma(yi,vi,data=dat,%s); print(regtest(res, model='lm', ret.fit=TRUE))" % (d, args)
    env = dict(os.environ, R_LIBS_SITE="", R_LIBS=RLIB)
    return subprocess.run([RSCRIPT, "-e", code], capture_output=True, text=True, env=env, check=True).stdout


@pytest.mark.skipif(not (RSCRIPT and os.path.isdir(RLIB)), reason="needs R")
@pytest.mark.parametrize("name", list(CASES))
def test_regtest_lm_retfit_print(name):
    rargs, pyargs = CASES[name]
    out = _r(rargs)
    kw = dict(pyargs)
    if "mods" in kw:
        kw["mods"] = "~ x1 + x2"
    res = mf.rma(E10["yi"], E10["vi"], data=E10, **kw)
    rt = mf.regtest(res, model="lm", ret_fit=True)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        print(rt)
    py = buf.getvalue()
    norm = lambda s: [l.rstrip() for l in s.strip("\n").split("\n")]
    assert norm(py) == norm(out)
