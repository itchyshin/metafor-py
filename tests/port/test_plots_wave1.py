# SPDX-License-Identifier: GPL-2.0-or-later
"""R 5.3-4 oracle tests for the GOSH, qqnorm, Baujat, L'Abbe, profile and VIF plots.

Covered: gosh() with random subsets drawn by the translation of R's generator (same subsets as R, in R's
order); plot.gosh.rma(trim=) and its scatterplot matrix for models with moderators; qqnorm() with rstudent
residuals of rma.mh / rma.peto fits and with the simulated envelope (R's own normal draws); baujat() of
person-time rma.mh fits; labbe(ci=) of rma.mh fits; plot.profile.rma() of several components; plot.vif.rma()
of this package's own vif(sim=) results.

Oracle: tests/port/oracle_plots_wave1/plots_wave1.json.gz (generator make_plots_wave1.R, simulated data) and
r_sample.json (generator make_r_sample.R, hexadecimal doubles).  Every graphics primitive R calls is compared
in order (plot_compare), numbers at rtol 1e-10 (1e-8 where a fit is iterative).
Run: python tests/port/test_plots_wave1.py   (also collected by pytest).
"""
import gzip
import io
import contextlib
import json
import os
import sys
import warnings

import matplotlib

matplotlib.use("Agg")
import numpy as np
import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plot_compare  # noqa: E402

import metafor as mf  # noqa: E402
from metafor import r_rng  # noqa: E402
from metafor.gosh_plot import _fmt_count, gosh, plot_gosh, random_subsets  # noqa: E402
from metafor.r_sample import dbinom, sample_noreplace, sample_prob_replace  # noqa: E402
from metafor.qqnorm_plot import qqnorm, r_rnorm  # noqa: E402
from metafor.baujat_plot import baujat  # noqa: E402
from metafor.labbe_plot import labbe  # noqa: E402
from metafor.profile_plot import plot_profile  # noqa: E402
from metafor.tr_missing_plot_methods import plot_vif  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
with gzip.open(os.path.join(HERE, "oracle_plots_wave1", "plots_wave1.json.gz"), "rt") as fh:
    O = json.load(fh)
with open(os.path.join(HERE, "oracle_plots_wave1", "r_sample.json")) as fh:
    S = json.load(fh)
C, D, G = O["cases"], O["data"], O["gosh"]
RTOL = 1e-10
RTOL_FIT = 1e-8       # results of iterative fits (leave-one-out refits, moderators)
NESTED = ("breaks", "counts", "density", "mids", "x", "y", "bw")

yi, vi, x1, x2 = (np.array(D[k], float) for k in ("yi", "vi", "x1", "x2"))
slab = list(D["slab"])
dat = dict(yi=yi, vi=vi, x1=x1, x2=x2, cl=np.array(D["cl"]), es=np.array(D["es"]))
d8 = {k: v[:8] for k, v in dat.items()}
cnt = {k: np.array(D[k], float) for k in ("ai", "n1i", "ci", "n2i", "t1i", "t2i")}
slab2 = list(D["slab2"])

with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    FITS = dict(
        res=mf.rma(yi, vi, method="DL", slab=slab),
        resM=mf.rma(yi, vi, mods="~ x1", data=dat, method="DL", slab=slab),
        res9=mf.rma(yi[:9], vi[:9], method="DL", slab=slab[:9]),
        resM8=mf.rma(d8["yi"], d8["vi"], mods="~ x1", data=d8, method="DL"),
        resM2=mf.rma(yi, vi, mods="~ x1 + x2", data=dat, method="DL"),
        mhOR=mf.rma_mh(ai=cnt["ai"], n1i=cnt["n1i"], ci=cnt["ci"], n2i=cnt["n2i"], measure="OR", slab=slab2),
        mhRR=mf.rma_mh(ai=cnt["ai"], n1i=cnt["n1i"], ci=cnt["ci"], n2i=cnt["n2i"], measure="RR", slab=slab2),
        mhIRR=mf.rma_mh(x1i=cnt["ai"], x2i=cnt["ci"], t1i=cnt["t1i"], t2i=cnt["t2i"], measure="IRR", slab=slab2),
        mhIRD=mf.rma_mh(x1i=cnt["ai"], x2i=cnt["ci"], t1i=cnt["t1i"], t2i=cnt["t2i"], measure="IRD", slab=slab2),
        peto=mf.rma_peto(ai=cnt["ai"], n1i=cnt["n1i"], ci=cnt["ci"], n2i=cnt["n2i"], slab=slab2),
    )


def _num(v):
    return np.array([np.nan if e in ("NA", "NaN", None) else e for e in np.atleast_1d(v)], float)


def _port_trace(res):
    return json.loads(json.dumps(res["trace"].to_json()))


def _cmp_trace(ref, got, rtol=RTOL):
    errs, gap, skipped = [], plot_compare.Gap(), []
    rfn = [t["fn"] for t in ref]
    pfn = [t["fn"] for t in got]
    if rfn != pfn:
        return ["fn sequence differs: R %s vs here %s" % (rfn, pfn)]
    flat_r, flat_p = [], []
    for rt, pt in zip(ref, got):
        ra, pa = dict(rt["args"]), dict(pt["args"])
        if rt["fn"] == "pairs":                 # the scatterplot matrix: values, symbols, colors, labels
            rl = [s.strip('"') if s.startswith('"') else "expression(%s)" % s for s in ra.pop("labels")]
            if rl != list(pa.pop("labels")):
                errs.append("pairs.labels: R %s vs here %s" % (rl, pt["args"]["labels"]))
            plot_compare.cmp_vals(ra.pop("cex"), pa.pop("cex"), rtol, gap, "pairs.cex", errs)
            ra.pop("ncol")
        if isinstance(ra.get("x"), dict):       # lines(<density>): the x / y of the density object
            rd, pd = ra.pop("x"), pa.pop("x", None)
            if not isinstance(pd, dict):
                errs.append("%s: nested x missing" % rt["fn"])
            else:
                for sk in NESTED:
                    if sk in rd and rd[sk] is not None and sk in pd:
                        plot_compare.cmp_vals(rd[sk], pd[sk], rtol, gap, "%s.x.%s" % (rt["fn"], sk), errs)
                for sk in ("x", "y"):
                    if sk not in pd:
                        errs.append("%s: missing x.%s" % (rt["fn"], sk))
        r2, p2 = dict(rt), dict(pt)
        r2["args"], p2["args"] = ra, pa
        flat_r.append(r2)
        flat_p.append(p2)
    plot_compare.compare_trace(flat_r, flat_p, rtol, errs, gap, skipped, check_ret=True)
    return errs


def _check(case, res, rtol=RTOL, ret_keys=()):
    ref = C[case]
    errs = _cmp_trace(ref["trace"], _port_trace(res), rtol)
    gap = plot_compare.Gap()
    for k in ret_keys:
        plot_compare.cmp_vals(ref["ret"][k], res[k], rtol, gap, "ret." + k, errs)
    assert not errs, "%s: %s" % (case, errs[:6])


# ---- R's sample(), dbinom(), rnorm() ---------------------------------------------------------------------------------

@pytest.mark.parametrize("i", range(len(S["cases"])))
def test_r_sample(i):
    """sample(p:k, n, TRUE, prob=dbinom(...)) and sample(k, m) equal R's draws; the stream ends where R's does."""
    c = S["cases"][i]
    p, k = c["p"], c["k"]
    rd = [float.fromhex(h) for h in c["d"]]
    d = [dbinom(x, k, 0.5) for x in range(p, k + 1)]
    # the oracle is R on arm64; R on x86-64 (and dbinom() here on such a machine) differs from it by up to 1e-13
    np.testing.assert_allclose(d, rd, rtol=1e-12)
    r_rng.set_seed(42 + k)
    j = sample_prob_replace(k - p + 1, 300, rd) + p - 1
    assert list(j) == list(c["j"])
    inc = [",".join(str(v + 1) for v in sorted(sample_noreplace(k, m))) for m in j[:20]]
    assert inc == c["inc"]
    assert r_rng.unif_rand() == float.fromhex(c["u"])


def test_r_rnorm():
    r_rng.set_seed(7)
    z = r_rnorm(50)
    np.testing.assert_allclose(z, [float.fromhex(h) for h in S["rnorm"]], rtol=1e-15)


# ---- gosh(): random subsets -----------------------------------------------------------------------------------------

def _gosh_check(name, g, rtol):
    ref = G[name]
    incl = _num(ref["incl"]).reshape(ref["nrow"], -1, order="F").astype(bool)
    assert g["incl"].shape == incl.shape
    assert np.array_equal(g["incl"], incl), name + ": the subsets differ from R's"
    assert list(g["res"]) == list(ref["names"])
    for nm in ref["names"]:
        np.testing.assert_allclose(np.asarray(g["res"][nm], float), _num(ref["res"][nm]), rtol=rtol, atol=1e-12,
                                   err_msg="%s %s" % (name, nm))
    assert list(np.asarray(g["fit"], bool)) == list(np.atleast_1d(ref["fit"]))


def _prob_arg(ref, p, k):
    """R's dbinom() probabilities when this platform's are not bit-identical to them (the order of nearly
    equal probabilities decides the draws); None when they are, so that the default path is exercised."""
    rd = [float.fromhex(h) for h in ref["prob"]]
    d = [dbinom(x, k, 0.5) for x in range(p, k + 1)]
    np.testing.assert_allclose(d, rd, rtol=1e-12)
    return None if d == rd else rd


@pytest.mark.parametrize("name,rtol", [("rand.DL", RTOL), ("rand.mods", RTOL_FIT), ("rand.mh", RTOL_FIT)])
def test_gosh_random_r_draws(name, rtol):
    ref = G[name]
    x = FITS[ref["fit_name"]]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        g = gosh(x, subsets=ref["subsets"], seed=ref["seed"], progbar=False, _prob=_prob_arg(ref, int(x.p), int(x.k)))
    _gosh_check(name, g, rtol)


def test_gosh_random_continues_stream():
    """Without seed= the subsets come from the current stream (R: set.seed(77); runif(3); gosh(...); runif(1))."""
    ref = G["rand.stream"]
    x = FITS["res"]
    r_rng.set_seed(ref["preseed"])
    r_rng.runif(ref["predraws"])
    g = gosh(x, subsets=ref["subsets"], progbar=False, _prob=_prob_arg(ref, 1, int(x.k)))
    _gosh_check("rand.stream", g, RTOL)
    assert r_rng.unif_rand() == float.fromhex(ref["after"])


@pytest.mark.parametrize("name,rtol", [("exact.9", RTOL), ("exact.M8", RTOL_FIT)])
def test_gosh_exact(name, rtol):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        g = gosh(FITS[G[name]["fit_name"]], progbar=False)
    _gosh_check(name, g, rtol)


def test_gosh_progbar_message():
    def msg(*a, **k):
        buf = io.StringIO()
        with contextlib.redirect_stderr(buf):
            gosh(*a, **k)
        return buf.getvalue()
    assert msg(FITS["res9"]) == O["gosh_msgs"]["exact"]
    assert msg(FITS["res"], subsets=20, seed=1) == O["gosh_msgs"]["random"]
    assert msg(FITS["res9"], progbar=False) == ""
    got = ["Fitting %s models" % _fmt_count(n) for n in (1e5, 1e6, 123456, 3e5, 1200000, 4095)]
    assert got == O["gosh_msgs"]["paste0"]


def test_random_subsets_sizes():
    inc = random_subsets(12, 2, 500, seed=1)
    assert inc.shape == (500, 12) and inc.sum(axis=1).min() >= 2


# ---- plot.gosh.rma(): trim, scatterplot matrix ---------------------------------------------------------------------

_GOBJ = {}


def _g(name):
    if name not in _GOBJ:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            if name == "gRM":
                ref = G["rand.mods"]
                _GOBJ[name] = gosh(FITS["resM"], subsets=150, seed=5, progbar=False, _prob=_prob_arg(ref, 2, 12))
            else:
                _GOBJ[name] = gosh(FITS[name], progbar=False)
    return _GOBJ[name]


GOSH_PLOTS = {
    "plot.gosh.trim": ("res9", dict(trim=0.05)),
    "plot.gosh.trim.list": ("res9", dict(het="tau2", trim=[[0.1, 0.02], 0.03], out=2)),
    "plot.gosh.trim.vec": ("res9", dict(het="QE", trim=[0.02, 0.1], yhist=False)),
    "plot.gosh.pairs": ("resM8", {}),
    "plot.gosh.pairs.out": ("resM8", dict(het="QE", out=3, breaks=12, adjust=1.3)),
    "plot.gosh.pairs.trim": ("resM8", dict(het="tau2", trim=0.02, col="blue", alpha=[0.3, 0.4], lwd=0)),
    "plot.gosh.pairs.rand": ("gRM", dict(het="H2")),
}


@pytest.mark.parametrize("case", sorted(GOSH_PLOTS))
def test_plot_gosh(case):
    name, kw = GOSH_PLOTS[case]
    res = plot_gosh(_g(name), draw=False, **kw)
    _check(case, res, RTOL_FIT if name != "res9" else RTOL)
    assert res["value"] == C[case].get("ret")


def test_plot_gosh_pairs_draws():
    import matplotlib.pyplot as plt
    res = plot_gosh(_g("resM8"), out=3)
    assert res["fig"] is not None and res["ax"].shape == (3, 3)
    plt.close("all")


# ---- qqnorm() -----------------------------------------------------------------------------------------------------------

QQ = {
    "qqnorm.mh.rstudent": ("mhOR", dict(type="rstudent"), RTOL_FIT),
    "qqnorm.mh.rstudent.l": ("mhRR", dict(type="rstudent", label=3, grid=True), RTOL_FIT),
    "qqnorm.irr.rstudent": ("mhIRR", dict(type="rstudent", label="all", pos=24), RTOL_FIT),
    "qqnorm.peto.rstudent": ("peto", dict(type="rstudent", label=2), RTOL_FIT),
    "qqnorm.env.seed": ("res", dict(seed=4), RTOL),
    "qqnorm.env.raw": ("resM", dict(reps=300, smooth=False, bonferroni=True, seed=2), RTOL),
    "qqnorm.env.out": ("res", dict(reps=200, seed=9, label="out", level=60), RTOL),
    "qqnorm.env.rstudent": ("res", dict(type="rstudent", reps=120, seed=31), RTOL_FIT),
}


@pytest.mark.parametrize("case", sorted(QQ))
def test_qqnorm(case):
    name, kw, rtol = QQ[case]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        res = qqnorm(FITS[name], draw=False, **kw)
    _check(case, res, rtol, ret_keys=("x", "y"))


def test_qqnorm_envelope_continues_stream():
    """Without seed= the envelope uses the current stream (R: set.seed(5); qqnorm(res, reps=150))."""
    r_rng.set_seed(5)
    res = qqnorm(FITS["res"], reps=150, draw=False)
    _check("qqnorm.env.stream", res, RTOL, ret_keys=("x", "y"))


# ---- baujat() -----------------------------------------------------------------------------------------------------------

BAUJAT = {"baujat.irr": ("mhIRR", {}), "baujat.ird": ("mhIRD", dict(symbol="slab", progbar=True)),
          "baujat.mh.pb": ("mhOR", dict(progbar=True, symbol=19))}


@pytest.mark.parametrize("case", sorted(BAUJAT))
def test_baujat(case):
    name, kw = BAUJAT[case]
    res = baujat(FITS[name], draw=False, **kw)
    _check(case, res, RTOL_FIT, ret_keys=("x", "y", "ids", "slab"))


# ---- labbe(ci=, pi=) ---------------------------------------------------------------------------------------------------

LABBE = {"labbe.mhRR.ci": ("mhRR", dict(ci=True, transf=np.exp)),
         "labbe.irr.ci": ("mhIRR", dict(ci="gray80", legend=True)),
         "labbe.mh.pi.err": ("mhOR", dict(ci=True, pi=True)),
         "labbe.ird.pi.err": ("mhIRD", dict(pi=True)),
         "labbe.peto.err": ("peto", dict(ci=True))}


@pytest.mark.parametrize("case", sorted(LABBE))
def test_labbe(case):
    name, kw = LABBE[case]
    ref = C[case]
    if "error" in ref:
        with pytest.raises(Exception) as ei:
            labbe(FITS[name], draw=False, **kw)
        assert str(ei.value) == ref["error"]
        return
    res = labbe(FITS[name], draw=False, **kw)
    _check(case, res, RTOL_FIT, ret_keys=("x", "y", "cex", "ids", "slab"))


# ---- plot.profile.rma(): several components ------------------------------------------------------------------------

def _profile_obj():
    parts = []
    for p in O["profile_obj"]["parts"]:
        d = {"sigma2": _num(p["sigma2"]), "ll": _num(p["ll"])}
        d.update({k: p[k] for k in ("xlim", "ylim", "vc", "maxll", "method", "xlab", "title", "exp", "comps")})
        parts.append(d)
    return {"parts": parts, "comps": O["profile_obj"]["comps"]}


PROFILE = {"plot.profile.multi": {},
           "plot.profile.multi.opts": dict(cline=True, xlab="value", main=["A", "B"], refline=False, pch=21),
           "plot.profile.multi.ylab": dict(ylab=["L1", "L2"], cline=0.9, xlim=[0, 0.2])}


@pytest.mark.parametrize("case", sorted(PROFILE))
def test_plot_profile_multi(case):
    res = plot_profile(_profile_obj(), draw=False, **PROFILE[case])
    _check(case, res)
    ref_plots = [t for t in C[case]["trace"] if t["fn"] == "plot"]
    got_plots = [t for t in res["trace"] if t["fn"] == "plot"]
    for r, g in zip(ref_plots, got_plots):
        assert g["args"]["ylab"] == r["args"]["ylab"]          # no "Restricted " prefix, as in R
        for k in ("main", "xlab"):
            if not str(r["args"][k]).startswith(("sigma", '"Profile')):
                assert g["args"][k] == r["args"][k]
    assert res["trace"].groups == [(0, (2, 1))]


def test_plot_profile_multi_own_object():
    """profile() of an rma.mv fit with two variance components, plotted through the plot() generic."""
    import matplotlib.pyplot as plt
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        mv = mf.rma_mv(yi, vi, random="~ 1 | cl/es", data=dat)
        pm = mf.profile(mv, steps=6, progbar=False)
    res = mf.plot(pm)
    ref = C["plot.profile.multi"]["trace"]
    assert [t["fn"] for t in res["trace"]] == [t["fn"] for t in ref]
    for r, g in zip(ref, res["trace"]):
        if r["fn"] == "plot":
            np.testing.assert_allclose(np.asarray(g["args"]["x"], float), _num(r["args"]["x"]), rtol=1e-4, atol=1e-6)
            np.testing.assert_allclose(np.asarray(g["args"]["y"], float), _num(r["args"]["y"]), rtol=1e-6)
            assert g["args"]["ylab"] == "Log-Likelihood"
    assert len(res["fig"].axes) >= 2
    plt.close("all")


# ---- plot.vif.rma() of this package's own vif(sim=) ------------------------------------------------------------------

VIF = {"plot.vif.sim": {}, "plot.vif.sim.opts": dict(lwd=[2, 1], breaks=8, freq=True)}


@pytest.mark.parametrize("case", sorted(VIF))
def test_plot_vif_own_sim(case):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        v = mf.vif(FITS["resM2"], sim=120, seed=1, progbar=False)
    res = plot_vif(v, draw=False, **VIF[case])
    _check(case, res, RTOL_FIT)


# ---- hist(breaks = "FD") as used by plot(<vif>) / plot(<permutest>) ------------------------------------------------

def test_hist_breaks_fd():
    from metafor.r_graphics_funs import r_hist
    from metafor.tr_missing_plot_methods import _breaks_value, _nclass_fd
    with open(os.path.join(HERE, "oracle_plots_wave1", "nclass_fd.json")) as fh:
        F = json.load(fh)
    for x, nc, br in zip(F["x"], F["nclass"], F["breaks"]):
        x = np.array(x, float)
        assert _nclass_fd(x) == nc
        np.testing.assert_allclose(r_hist(x, _breaks_value(x, "FD"))["breaks"], br, rtol=RTOL, atol=1e-12)
    x = np.array(F["x"][0], float)
    np.testing.assert_allclose(r_hist(x, _breaks_value(x, "Free"))["breaks"], F["breaks_abbrev"], rtol=RTOL)
    with pytest.raises(ValueError):
        _breaks_value(x, "zz")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        v = mf.vif(FITS["resM2"], sim=40, seed=2, progbar=False)
    assert plot_vif(v, breaks="FD", draw=False)["trace"] is not None


if __name__ == "__main__":
    n = 0
    for nm, f in sorted(globals().items()):
        if nm.startswith("test_") and callable(f):
            ps = getattr(getattr(f, "pytestmark", [None])[0], "args", None) if hasattr(f, "pytestmark") else None
            if ps:
                names = [s.strip() for s in ps[0].split(",")]
                for v in ps[1]:
                    f(**(dict(zip(names, v)) if len(names) > 1 else {names[0]: v}))
                    n += 1
            else:
                f()
                n += 1
    print("PASS %d checks" % n)
