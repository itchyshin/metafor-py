# SPDX-License-Identifier: GPL-2.0-or-later
"""forest.default, forest.rma and forest.cumul.rma argument branches (annosym, efac, olim, rowadj, shade, subset, order, plim, at, alim,
xlim, textpos, ylim, xlab forms, NA rows, ilab lengths, unknown arguments) and the errors R raises, against real-R traces:
oracle_plots/oracle-cov-forest2.json.gz, made by data/make_cov_forest2_oracle.R with metafor 5.3-4 (R 4.6.0).  Comparison as in
test_cov_forest.py (rtol 1e-10)."""
import os
import sys
import warnings

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plot_compare  # noqa: E402
import oracle_paths as _op  # noqa: E402
import test_plots_forest_funnel as W  # noqa: E402  (its fits: resD, resMD, data)
from metafor.cumul_plot import cumul  # noqa: E402
from metafor.forest_plot import forest_cumul, forest_default, forest_rma  # noqa: E402

CASES = _op.load_json(_op.here("oracle_plots", "oracle-cov-forest2.json"))["cases"]
resD, resMD = W.resD, W.resMD
yi, vi, slab, year = W.yi, W.vi, W.slab, W.year
tpos, cpos = W.tpos, W.cpos
cu = cumul(resD)
ci1, ci2 = yi - 1.96 * np.sqrt(vi), yi + 1.96 * np.sqrt(vi)
EXP = np.exp


def F(x, **kw):
    return forest_rma(x, draw=False, **kw)


def FD(*a, **kw):
    return forest_default(*a, measure="RR", draw=False, **kw)


def FC(x, **kw):
    return forest_cumul(x, draw=False, **kw)


RUN = {
    "efac2": lambda: FD(yi,vi,slab=slab,efac=(1.0,2.0)),
    "annosym3": lambda: FD(yi,vi,slab=slab,annosym=[" (","; ",")"]),
    "annosym4": lambda: FD(yi,vi,slab=slab,annosym=[" (",", ",")","~"]),
    "annosym.err": lambda: FD(yi,vi,slab=slab,annosym=["a","b"]),
    "olim3": lambda: FD(yi,vi,slab=slab,olim=(-1,0,1)),
    "olimNA": lambda: FD(yi,vi,slab=slab,olim=(np.nan,1)),
    "olim": lambda: FD(yi,vi,slab=slab,olim=(-1,0.5)),
    "rowadj1": lambda: FD(yi,vi,slab=slab,rowadj=0.1),
    "rowadj2": lambda: FD(yi,vi,slab=slab,rowadj=(0.1,0.2)),
    "xlabadj1": lambda: FD(yi,vi,slab=slab,xlab="Effect",xlabadj=0.5),
    "cilen": lambda: FD(yi,ci_lb=ci1[:5],ci_ub=ci2,slab=slab),
    "cilen2": lambda: FD(yi,ci_lb=ci1[:5],ci_ub=ci2[:5],slab=slab),
    "sei": lambda: FD(yi,sei=np.sqrt(vi),slab=slab),
    "vilen": lambda: FD(yi,vi[:5],slab=slab),
    "noerr": lambda: FD(yi,slab=slab),
    "slabNA": lambda: FD(yi,vi,slab=np.nan),
    "shade.all": lambda: FD(yi,vi,slab=slab,shade="all"),
    "shade.z1": lambda: FD(yi,vi,slab=slab,shade="zebra1"),
    "shade.z2": lambda: FD(yi,vi,slab=slab,shade="zebra2"),
    "shade.bad": lambda: FD(yi,vi,slab=slab,shade="oops"),
    "shade.num": lambda: FD(yi,vi,slab=slab,shade=[2,5,9]),
    "subset.lgl": lambda: FD(yi,vi,slab=slab,subset=np.resize([True,False],13)),
    "subset.num": lambda: FD(yi,vi,slab=slab,subset=[1,3,5,7,9]),
    "order.len": lambda: FD(yi,vi,slab=slab,order=list(range(1,6))),
    "order.vec": lambda: FD(yi,vi,slab=slab,order=list(range(13,0,-1))),
    "ilab.psize.shade": lambda: FD(yi,vi,slab=slab,ilab=np.c_[tpos,cpos].astype(float),ilab_xpos=[-6,-4],psize=np.linspace(0.5,2,13),shade=True,xlim=(-9,5)),
    "vi0": lambda: FD(yi,np.r_[vi[:2],0,vi[3:]],slab=slab),
    "plim1": lambda: FD(yi,vi,slab=slab,plim=(1.0,)),
    "plim3": lambda: FD(yi,vi,slab=slab,plim=(0.5,2,4)),
    "vsame": lambda: FD(yi,np.full(13,0.04),slab=slab),
    "atNA": lambda: FD(yi,vi,slab=slab,at=[-1,np.nan,1]),
    "atInf": lambda: FD(yi,vi,slab=slab,at=[-1,np.inf,1]),
    "alimNA": lambda: FD(yi,vi,slab=slab,alim=(np.nan,1)),
    "alim.arrows": lambda: FD(yi,vi,slab=slab,alim=(-0.6,0.2)),
    "xlim3": lambda: FD(yi,vi,slab=slab,xlim=(1,2,3)),
    "xlim1": lambda: FD(yi,vi,slab=slab,xlim=(-6.0,)),
    "textpos1": lambda: FD(yi,vi,slab=slab,textpos=(-5.0,)),
    "textposNA": lambda: FD(yi,vi,slab=slab,textpos=(np.nan,np.nan)),
    "ylim1": lambda: FD(yi,vi,slab=slab,ylim=(-2.0,)),
    "xlab2": lambda: FD(yi,vi,slab=slab,xlab=["Left","Right"]),
    "xlab3": lambda: FD(yi,vi,slab=slab,xlab=["Left","Mid","Right"]),
    "xlab4": lambda: FD(yi,vi,slab=slab,xlab=["a","b","c","d"]),
    "yiNA": lambda: forest_default(np.r_[yi[:2], np.nan, yi[3:]], vi, slab=slab, draw=False),
    "yiNA.pass": lambda: forest_default(np.r_[yi[:2], np.nan, yi[3:]], vi, slab=slab, ilab=year[:, None].astype(float), ilab_xpos=-5, xlim=(-8, 5), draw=False),
    "ilab.noxpos": lambda: FD(yi,vi,slab=slab,ilab=year.astype(float)),
    "ilab.xposlen": lambda: FD(yi,vi,slab=slab,ilab=np.c_[tpos,cpos].astype(float),ilab_xpos=[-6.0]),
    "ilab.lablen": lambda: FD(yi,vi,slab=slab,ilab=np.c_[tpos,cpos].astype(float),ilab_xpos=[-6,-4],ilab_lab=["a","b","c"]),
    "width.len": lambda: FD(yi,vi,slab=slab,width=[5,5]),
    "clim": lambda: FD(yi,vi,slab=slab,clim=(-1,0.5)),
    "unknown": lambda: FD(yi,vi,slab=slab,zzz=1),
    "na.fail": lambda: FD(np.r_[yi[:2],np.nan,yi[3:]],vi,slab=slab,na_action="na.fail"),
    "r.showw.err": lambda: F(resD,showweights="a"),
    "r.slabNA": lambda: F(resD,slab=np.nan),
    "r.alim3": lambda: F(resD,alim=(1,2,3)),
    "r.alimNA": lambda: F(resD,alim=(np.nan,1)),
    "r.textpos1": lambda: F(resD,textpos=(-5.0,)),
    "r.textposNA": lambda: F(resD,textpos=(np.nan,np.nan)),
    "r.alim.arrows": lambda: F(resD,alim=(-0.6,0.2)),
    "r.ilab.pos1": lambda: F(resD,ilab=np.c_[tpos,cpos].astype(float),ilab_xpos=[-7,-5],ilab_pos=2,xlim=(-10,5)),
    "r.ilab.xposlen": lambda: F(resD,ilab=np.c_[tpos,cpos].astype(float),ilab_xpos=[-7.0]),
    "r.width.len": lambda: F(resD,width=[5,5]),
    "r.xlab3": lambda: F(resD,xlab=["a","b","c"]),
    "r.pred.num": lambda: F(resD,addpred=True,predstyle="polygon"),
    "r.pred.diam": lambda: F(resD,addpred=True,predstyle="diamond",level=90),
    "r.pred.line2": lambda: F(resD,addpred=True,predstyle="line2"),
    "r.psize.ilab.shade": lambda: F(resD,psize=np.linspace(0.5,2,13),ilab=year[:,None].astype(float),ilab_xpos=-5,shade=True,xlim=(-8,5)),
    "r.mod.slabs": lambda: F(resMD,slab=["S %d" % i for i in range(1,14)]),
    "r.mod.pred": lambda: F(resMD,addpred=True),
    "c.clim": lambda: FC(cu,clim=(-1,0.5)),
    "c.transf": lambda: FC(cu,transf=EXP),
    "c.lty1": lambda: FC(cu,lty="dashed"),
    "c.efac2": lambda: FC(cu,efac=(1.0,2.0)),
    "c.efac3": lambda: FC(cu,efac=(1.0,2.0,3.0)),
    "c.rowadj1": lambda: FC(cu,rowadj=0.1),
    "c.rowadj2": lambda: FC(cu,rowadj=(0.1,0.2)),
    "c.annosym4": lambda: FC(cu,annosym=[" (",", ",")","~"]),
    "c.annosym.err": lambda: FC(cu,annosym=["a","b"]),
    "c.shade.bad": lambda: FC(cu,shade="oops"),
    "c.shade.z1": lambda: FC(cu,shade="zebra1"),
    "c.shade.num": lambda: FC(cu,shade=[2,5]),
    "c.atNA": lambda: FC(cu,at=[-1,np.nan,1]),
    "c.atInf": lambda: FC(cu,at=[-1,np.inf,1]),
    "c.xlim3": lambda: FC(cu,xlim=(1,2,3)),
    "c.textpos1": lambda: FC(cu,textpos=(-5.0,)),
    "c.textposNA": lambda: FC(cu,textpos=(np.nan,np.nan)),
    "c.ylim1": lambda: FC(cu,ylim=(-2.0,)),
    "c.xlab2": lambda: FC(cu,xlab=["Left","Right"]),
    "c.xlab3": lambda: FC(cu,xlab=["Left","Mid","Right"]),
    "c.alim.arrows": lambda: FC(cu,alim=(-0.6,0.2)),
    "c.ilab.noxpos": lambda: FC(cu,ilab=year.astype(float)),
    "c.ilab.xposlen": lambda: FC(cu,ilab=np.c_[tpos,cpos].astype(float),ilab_xpos=[-6.0]),
    "c.ilab.lablen": lambda: FC(cu,ilab=np.c_[tpos,cpos].astype(float),ilab_xpos=[-6,-4],ilab_lab=["a","b","c"]),
    "c.width.len": lambda: FC(cu,width=[5,5]),
    "c.unknown": lambda: FC(cu,zzz=1),
}

# differences from R found by this oracle (reported, not fixed: src is not touched here); strict xfail
KNOWN_BUG = {
    "unknown": "forest.default(zzz=1): R ignores an unknown argument (it falls into ...), the port raises TypeError",
    "c.unknown": "forest.cumul.rma(zzz=1): R ignores an unknown argument, the port raises TypeError",
    "na.fail": "forest.default(na_action='na.fail') is not accepted by the port (TypeError); R takes na.action",
}


def _check(name):
    ref = CASES[name]
    if "error" in ref:
        with pytest.raises(Exception):
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                RUN[name]()
        return
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        res = RUN[name]()
    plt.close("all")
    pt = [{"fn": r["fn"], "args": dict(r["args"]), **({"usr": r["usr"]} if "usr" in r else {})} for r in res.trace.records]
    errs, gap, skipped = [], plot_compare.Gap(), []
    plot_compare.compare_trace(ref["trace"], pt, plot_compare.RTOL_DEFAULT, errs, gap, skipped)
    assert not errs, "; ".join(errs[:6])


@pytest.mark.parametrize("name", sorted(set(CASES) - set(KNOWN_BUG)))
def test_forest_trace_equals_r(name):
    _check(name)


@pytest.mark.xfail(strict=True, reason="differs from R, see KNOWN_BUG")
@pytest.mark.parametrize("name", sorted(KNOWN_BUG))
def test_known_divergence_from_r(name):
    _check(name)


def test_every_oracle_case_has_a_port_call():
    assert set(CASES) == set(RUN), sorted(set(CASES) ^ set(RUN))
