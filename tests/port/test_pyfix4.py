# SPDX-License-Identifier: GPL-2.0-or-later
"""Three behaviours checked against real R (metafor 5.3-4); oracle files in oracle_pyfix4/, made by
oracle_pyfix4/make_pyfix4.R.

1. Default of ``add`` in rma() / rma_uni(): 1/2, but 0 for AS, PHI, ZPHI, RTET, ZTET, IRSD, PAS, PFT, IRS and IRFT
   unless the user gives ``add`` (R: rma.uni() and escalc() test whether ``add`` was given).  Every 2x2 table,
   two-group rate, proportion and rate measure is run on data with zero cells through escalc(), rma(), and
   (where they apply) rma_mh(), rma_peto() and rma_glmm(), with ``add`` not given, 1/2, 0 and 0.1 and with
   ``to`` = "only0", "all" and "if0all".
2. vif(sim=): simulated design matrices whose refit fails are left out of the proportions, as R's
   mean(..., na.rm=TRUE) does (they used to stay in the denominator).
3. plot(profile(...)): the points are joined by lines (R: type="o").

Tolerances: escalc() values and the equal-effects / DerSimonian-Laird fits are closed-form, rtol 1e-9 (atol 1e-12);
RTET and ZTET come from an iterative maximisation in both programs, rtol 1e-6.  Runs under pytest or as a script.
"""
import json
import os
import sys
import warnings

import matplotlib

matplotlib.use("Agg")
import numpy as np  # noqa: E402
import pytest  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import metafor as mf  # noqa: E402

with open(os.path.join(HERE, "oracle_pyfix4", "pyfix4_add.json")) as fh:
    OA = json.load(fh)
RTOL, ATOL = 1e-9, 1e-12
ITER_RTOL = 1e-6         # RTET / ZTET: iterative estimate of the tetrachoric correlation
ADD0 = ("AS", "PHI", "ZPHI", "RTET", "ZTET", "IRSD", "PAS", "PFT", "IRS", "IRFT")
VAR = {"dflt": {}, "half": {"add": 0.5}, "zero": {"add": 0}, "all": {"to": "all"}, "if0all": {"to": "if0all"},
       "half_all": {"add": 0.5, "to": "all"}, "tenth": {"add": 0.1}}
V2 = {"dflt": {}, "half": {"add": 0.5}, "zero": {"add": 0}, "pair": {"add": [0.5, 0.5], "to": ["only0", "only0"]},
      "all": {"to": "all"}, "pair_all": {"add": [0.3, 0.1], "to": ["all", "if0all"]}, "nodrop": {"drop00": False}}
_SPECIAL = {"NA": np.nan, "NaN": np.nan, "Inf": np.inf, "-Inf": -np.inf, None: np.nan}


def num(v):
    """Oracle vector -> float array (NA and NaN both nan)."""
    if not isinstance(v, list):
        v = [v]
    return np.array([_SPECIAL[x] if (x is None or isinstance(x, str)) else x for x in v], float)


DATA = {dn: {k: num(v) for k, v in d.items()} for dn, d in OA["data"].items()}


def close(a, b, rtol):
    a, b = np.asarray(a, float).ravel(), np.asarray(b, float).ravel()
    if a.shape != b.shape:
        return "shape %s against %s" % (a.shape, b.shape)
    if not np.array_equal(np.isnan(a), np.isnan(b)):
        return "missing values differ: R %s, Python %s" % (np.flatnonzero(np.isnan(a)), np.flatnonzero(np.isnan(b)))
    ok = ~np.isnan(a)
    inf = np.isinf(a[ok]) | np.isinf(b[ok])
    if not np.array_equal(a[ok][inf], b[ok][inf]):
        return "infinite values differ"
    fa, fb = a[ok][~inf], b[ok][~inf]
    bad = np.abs(fa - fb) > ATOL + rtol * np.abs(fa)
    if bad.any():
        j = int(np.argmax(np.abs(fa - fb)))
        return "R %r, Python %r (largest gap %.3g)" % (fa[j], fb[j], np.max(np.abs(fa - fb)))
    return None


def run(fn, **kw):
    """Call fn; an error becomes {"error": text} as in the oracle."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            return fn(**kw)
        except Exception as e:  # noqa: BLE001
            return {"error": str(e)}


def check(ref, got, fields, rtol, what):
    errs = []
    if "error" in ref or isinstance(got, dict):
        if ("error" in ref) != isinstance(got, dict):
            errs.append("%s: R %s, Python %s" % (what, ref.get("error", "ran"), got["error"] if isinstance(got, dict) else "ran"))
        return errs
    for f in fields:
        m = close(num(ref[f]), getattr(got, f) if not isinstance(got, tuple) else got[fields.index(f)], rtol)
        if m:
            errs.append("%s %s: %s" % (what, f, m))
    return errs


def _rtol(measure):
    return ITER_RTOL if measure in ("RTET", "ZTET") else RTOL


# ---------------------------------------------------------------- 1. default of add
def _esc_case(key):
    dn, m, vn = key.split("|")
    e = run(mf.escalc, measure=m, **DATA[dn], **VAR[vn])
    if isinstance(e, dict):
        return check(OA["esc"][key], e, (), 0, key)
    return check(OA["esc"][key], (np.asarray(e["yi"], float), np.asarray(e["vi"], float)), ("yi", "vi"), _rtol(m), "escalc " + key)


def _uni_case(key):
    dn, m, vn, meth = key.split("|")
    ref = OA["uni"][key]
    r = run(mf.rma, measure=m, method=meth, **DATA[dn], **VAR[vn])
    errs = check(ref, r, ("add", "k", "yi", "vi", "beta", "se", "tau2", "QE"), _rtol(m), "rma " + key)
    if not errs and "error" not in ref and r.to != ref["to"]:
        errs.append("rma %s to: R %r, Python %r" % (key, ref["to"], r.to))
    return errs


def _mh_case(key):
    dn, m, vn = key.split("|")
    r = run(mf.rma_mh, measure=m, **DATA[dn], **V2[vn])
    errs = check(OA["mh"][key], r, ("add", "k", "yi", "vi", "beta", "se", "QE"), RTOL, "rma_mh " + key)
    if not errs and list(r.to) != list(OA["mh"][key]["to"]):
        errs.append("rma_mh %s to: R %r, Python %r" % (key, OA["mh"][key]["to"], r.to))
    return errs


def _peto_case(key):
    dn, vn = key.split("|")
    r = run(mf.rma_peto, **DATA[dn], **V2[vn])
    errs = check(OA["peto"][key], r, ("add", "k", "yi", "vi", "beta", "se", "QE"), RTOL, "rma_peto " + key)
    if not errs and list(r.to) != list(OA["peto"][key]["to"]):
        errs.append("rma_peto %s to: R %r, Python %r" % (key, OA["peto"][key]["to"], r.to))
    return errs


def _glmm_case(key):
    # the fit itself is checked elsewhere; here: the stored add / to and the yi / vi values they lead to
    dn, m, vn = key.split("|")
    kw = dict(DATA[dn]); kw.update(VAR[vn])
    if m in ("OR", "IRR"):
        kw["model"] = "UM.FS"
    r = run(mf.rma_glmm, measure=m, **kw)
    errs = check(OA["glmm"][key], r, ("add", "k", "yi", "vi"), RTOL, "rma_glmm " + key)
    if not errs and r.to != OA["glmm"][key]["to"]:
        errs.append("rma_glmm %s to: R %r, Python %r" % (key, OA["glmm"][key]["to"], r.to))
    return errs


# Known gap, not part of this fix: a table with exactly one zero cell (dat.nielweise2007, study 4: 0/130 against
# 7/136) and no adjustment.  The likelihood is flat in the correlation there, R's optimiser stops at -0.9751 where
# the Hessian is exactly singular (variance NA, study dropped), this code stops at -0.9654 (variance 1.4e7, study
# kept).  The gap comes from last-digit differences in the bivariate normal probabilities.
_FLAT = {"nw|RTET|%s" % v for v in ("dflt", "zero", "all", "if0all")}


def _keys(section):
    return [pytest.param(k, marks=pytest.mark.xfail(reason="flat tetrachoric likelihood, see comment", strict=False))
            if "|".join(k.split("|")[:3]) in _FLAT else k for k in sorted(OA[section])]


@pytest.mark.parametrize("key", _keys("esc"))
def test_escalc_add(key):
    errs = _esc_case(key)
    assert not errs, errs


@pytest.mark.parametrize("key", _keys("uni"))
def test_rma_add(key):
    errs = _uni_case(key)
    assert not errs, errs


@pytest.mark.parametrize("key", sorted(OA["mh"]))
def test_rma_mh_add(key):
    errs = _mh_case(key)
    assert not errs, errs


@pytest.mark.parametrize("key", sorted(OA["peto"]))
def test_rma_peto_add(key):
    errs = _peto_case(key)
    assert not errs, errs


@pytest.mark.parametrize("key", sorted(OA["glmm"]))
def test_rma_glmm_add(key):
    errs = _glmm_case(key)
    assert not errs, errs


def test_add_default_is_zero_only_when_not_given():
    """R: rma(measure="AS", ...) stores add = 0; with add given, the given value is used."""
    d = DATA["li"]
    for m in ADD0[:5]:
        if m in ("RTET", "ZTET"):
            continue
        assert mf.rma(measure=m, method="DL", **d).add == 0
        assert mf.rma(measure=m, method="DL", add=0.5, **d).add == 0.5
    assert mf.rma(measure="OR", method="DL", **d).add == 0.5


# ---------------------------------------------------------------- 2. vif(sim=) with failed refits
with open(os.path.join(HERE, "oracle_pyfix4", "pyfix4.json")) as fh:
    O = json.load(fh)
BCG = mf.load_dataset("dat.bcg")


def _bcg_fit(maxiter):
    e = mf.escalc(measure="RR", ai=np.asarray(BCG["tpos"], float), bi=np.asarray(BCG["tneg"], float),
                  ci=np.asarray(BCG["cpos"], float), di=np.asarray(BCG["cneg"], float))
    data = dict(ablat=np.asarray(BCG["ablat"], float), year=np.asarray(BCG["year"], float), alloc=list(BCG["alloc"]))
    return mf.rma(np.asarray(e["yi"], float), np.asarray(e["vi"], float), mods="~ ablat + year + alloc", data=data,
                  control=dict(maxiter=maxiter))


def _r_prop(vifs, simmat):
    """R: apply(vifs >= t(vif.sim), 1, mean, na.rm=TRUE), written out."""
    out = []
    for j in range(simmat.shape[1]):
        cmp_ = [vifs[j] >= s for s in simmat[:, j] if not np.isnan(s)]
        out.append(sum(cmp_) / len(cmp_) if cmp_ and not np.isnan(vifs[j]) else np.nan)
    return np.array(out)


@pytest.mark.parametrize("name", sorted(O["vif"]))
def test_vif_sim_failed_refits_against_r(name):
    """Fits whose refits with permuted moderators partly fail (few Fisher scoring iterations): the same refits
    fail as in R, and the proportions are means over the refits that worked."""
    ref = O["vif"][name]
    kw = dict(btt=[[2, 3], [4, 5]]) if ref.get("btt") else {}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        v = mf.vif(_bcg_fit(ref["maxiter"]), sim=ref["sim"], seed=ref["seed"], progbar=False, **kw)
    rsim = np.column_stack([num(c) for c in ref["simmat"]])
    assert ref["nfail"] > 0
    errs = [m for m in (close(num(ref["vifs"]), v.vifs, 1e-8), close(rsim, np.asarray(v.sim, float), 1e-6)) if m]
    assert not errs, errs
    assert int(np.isnan(np.asarray(v.sim, float)[:, 0]).sum()) == ref["nfail"]
    m = close(num(ref["prop"]), v.prop, RTOL)
    assert m is None, "prop: " + m


def test_vif_sim_forced_failures(monkeypatch):
    """Every third refit is made to fail; the proportions must follow R's formula on the simulated values that
    are left (and must differ from the ones that keep the failed refits in the denominator)."""
    from metafor import bias_tests
    orig, calls = bias_tests._fit, [0]

    def flaky(*a, **kw):
        calls[0] += 1
        if calls[0] % 3 == 0:
            raise RuntimeError("Fisher scoring algorithm did not converge.")
        return orig(*a, **kw)

    monkeypatch.setattr(bias_tests, "_fit", flaky)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        v = mf.vif(_bcg_fit(100), sim=60, seed=5, progbar=False)
    sim = np.asarray(v.sim, float)
    assert int(np.isnan(sim[:, 0]).sum()) == 20
    want = _r_prop(np.asarray(v.vifs, float), sim)
    assert close(want, v.prop, RTOL) is None, (want, v.prop)
    kept_in_denominator = np.array([np.mean(v.vifs[j] >= sim[:, j]) for j in range(sim.shape[1])])
    assert np.any(np.abs(kept_in_denominator - want) > 1e-3)


def test_vif_sim_prop_missing():
    """A (G)VIF that is missing, or a column without any simulated value, gives a missing proportion (R: NaN)."""
    from metafor.bias_tests import _vif_sim_prop
    sim = np.array([[1.0, np.nan, 2.0], [np.nan, np.nan, 1.0], [3.0, np.nan, np.inf]])
    p = _vif_sim_prop(np.array([2.0, 2.0, np.nan]), sim)
    assert p[0] == 0.5 and np.isnan(p[1]) and np.isnan(p[2])
    assert _vif_sim_prop(np.array([1.5]), sim[:, 2:])[0] == pytest.approx(1 / 3)


# ---------------------------------------------------------------- 3. plot(profile(...)): joined points
def _joined(ax):
    """The lines of an axes that join more than two data points (reference lines and single symbols left out)."""
    return [ln for ln in ax.get_lines() if len(ln.get_xdata()) > 2 and ln.get_linestyle() not in ("None", "", " ")]


def _symbols(ax):
    xs = [float(ln.get_xdata()[0]) for ln in ax.get_lines() if len(ln.get_xdata()) == 1 and ln.get_marker() not in ("None", "", None)]
    return np.array(xs)


def _profile(name):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        if name == "mv":
            K = mf.load_dataset("dat.konstantopoulos2011")
            sl = slice(24, 56)
            r = mf.rma_mv(np.asarray(K["yi"], float)[sl], np.asarray(K["vi"], float)[sl], random="~ 1 | district/school",
                          data=dict(district=np.asarray(K["district"])[sl], school=np.asarray(K["school"])[sl]))
            return mf.profile(r, plot=False, progbar=False, steps=4)
        e = mf.escalc(measure="RR", ai=np.asarray(BCG["tpos"], float), bi=np.asarray(BCG["tneg"], float),
                      ci=np.asarray(BCG["cpos"], float), di=np.asarray(BCG["cneg"], float))
        return mf.profile(mf.rma(np.asarray(e["yi"], float), np.asarray(e["vi"], float)), plot=False, progbar=False, steps=9)


@pytest.mark.parametrize("name", sorted(O["profile"]))
def test_profile_points_are_joined(name):
    """R: points(x, y, type="o"): one line through all profile points of a panel, with the symbols on it."""
    import matplotlib.pyplot as plt
    ref = O["profile"][name]
    kw = dict(cline=True, pch=21) if name == "uni.cline" else {}
    out = mf.plot_profile(_profile(name), draw=True, **kw)
    try:
        pts = [r for r in out["trace"].records if r["fn"] == "points"]
        assert [r["args"].get("type") for r in pts] == [p["type"] for p in ref] == ["o"] * len(ref)
        axes = [a for a in out["fig"].axes if a.get_lines()]
        assert len(axes) == len(ref)
        rtol = 1e-6 if name == "mv" else RTOL      # rma.mv profile: every value is an iterative fit
        for ax, p in zip(axes, ref):
            lines = _joined(ax)
            assert len(lines) == 1, "%d joining lines in the panel" % len(lines)
            errs = [m for m in (close(num(p["x"]), lines[0].get_xdata(), rtol), close(num(p["y"]), lines[0].get_ydata(), rtol),
                                close(np.sort(num(p["x"])), np.sort(_symbols(ax)), rtol)) if m]
            assert not errs, errs
    finally:
        plt.close("all")


@pytest.mark.parametrize("typ, joined, steps, symbols", [("p", 0, None, 4), ("l", 1, "default", 0), ("o", 1, "default", 4),
                                                         ("b", 1, "default", 4), ("s", 1, "steps-post", 0),
                                                         ("S", 1, "steps-pre", 0), ("n", 0, None, 0)])
def test_renderer_follows_type(typ, joined, steps, symbols):
    """points(), lines() and plot() records are drawn as their ``type`` says (R: plot.xy())."""
    import matplotlib.pyplot as plt
    from metafor.plot_render import render
    from metafor.plot_trace import Trace
    x, y = np.array([1.0, 2.0, 3.0, 4.0]), np.array([1.0, 3.0, 2.0, 4.0])
    for fn in ("points", "lines"):
        tr = Trace()
        tr.plot(x, y, type="n", xlab="x", ylab="y")
        getattr(tr, fn)(x, y, type=typ, pch=19)
        fig, ax = render(tr)
        try:
            lines = _joined(ax)
            assert len(lines) == joined, fn
            if joined:
                assert lines[0].get_drawstyle() == steps
            assert len(_symbols(ax)) == symbols, fn
        finally:
            plt.close("all")


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))
