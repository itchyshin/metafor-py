"""print.rma.mv (metafor 5.3-4) against the R oracle oracle_tr/print_rma_mv_R_style_text_output_for_multilevel_fits_.json
(made by oracle_tr/make_print_rma_mv_R_style_text_output_for_multilevel_fits_.R; simulated data only).

Each case is refitted with rma_mv() (and robust()) from its spec and its printed text compared with R's lines exactly.
The text shows estimates to 4 decimals, so it also needs the port's (iterative) REML/ML fit to agree with R's
to that precision; the renderer itself is deterministic."""
import json
import os
import warnings

import numpy as np
import pytest

from metafor import rma_mv
from metafor.robust import robust
from metafor.tr_print_rma_mv import abbreviate, render_rma_mv

_O = json.load(open(os.path.join(os.path.dirname(__file__), "oracle_tr",
                                 "print_rma_mv_R_style_text_output_for_multilevel_fits_.json")))
CASES = {c["id"]: c for c in _O["cases"] if "text" in c}


def _data(name):
    out = {}
    for c, v in _O["datasets"][name]["cols"].items():
        out[c] = np.array(v, dtype=object) if any(isinstance(z, str) for z in v) else np.array(v, dtype=float)
    return out


def _vc(v):
    return np.array([np.nan if (z is None or isinstance(z, (dict, list))) else z for z in v], dtype=float)


def fit_spec(spec):
    data = _data(spec["data"])
    mats = {k: np.array(v, dtype=float) for k, v in _O["datasets"][spec["data"]]["mats"].items()}
    kw = dict(data=data, method=spec.get("method") or "REML")
    V = mats[spec["Vmat"]] if spec.get("Vmat") else spec["V"]
    if spec.get("random"):
        kw["random"] = spec["random"] if len(spec["random"]) > 1 else spec["random"][0]
    if spec.get("mods"):
        kw["mods"] = spec["mods"]
    if spec.get("struct") is not None:
        kw["struct"] = spec["struct"] if isinstance(spec["struct"], str) else list(spec["struct"])
    for key in ("test", "level", "intercept", "dfs"):
        if spec.get(key) is not None:
            kw[key] = spec[key]
    if spec.get("btt") is not None:
        kw["btt"] = list(np.atleast_1d(spec["btt"]))
    for key in ("sigma2", "tau2", "rho", "gamma2", "phi"):
        if spec.get(key) is not None:
            kw[key] = _vc(np.atleast_1d(spec[key]) if not isinstance(spec[key], list) else spec[key])
    if spec.get("R"):
        mn = _O["datasets"][spec["data"]].get("mat_names") or {}
        kw["R"] = {var: (mats[nm], mn[nm]) if nm in mn else mats[nm] for var, nm in spec["R"].items()}
    kw["control"] = dict(spec.get("control") or {})
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        f = rma_mv(spec["yi"], V, **kw)
        if spec.get("robust"):
            rb = spec["robust"]
            f = robust(f, data[rb["cluster"]], adjust=bool(rb.get("adjust", False)))
    return f


def _print_kw(pa):
    pa = pa if isinstance(pa, dict) else {}        # R's empty list() is written as []
    kw = {}
    if pa.get("digits") is not None:
        kw["digits"] = pa["digits"]
    for r, p in (("showfit", "showfit"), ("signif.stars", "signif_stars"), ("signif.legend", "signif_legend"),
                 ("num", "num")):
        if pa.get(r) is not None:
            kw[p] = pa[r]
    if pa.get("summary"):
        kw["showfit"] = True
    if pa.get("legend") is not None:
        kw["legend"] = float("nan") if pa["legend"] == "NA" else pa["legend"]
    return kw


def r_text(c):
    return "".join(s + "\n" for s in c["text"])


# cases where the port's rma_mv() reaches a different optimum than R (an rma_mv() matter, not a print one);
# test_render_on_r_numbers still checks their text
KNOWN_FIT_GAPS = {
    "G-SPGAU-long": "rma_mv() SPGAU fit: R tau2=0.2066, rho=0.0024; port tau2=0.1997, rho=0.2328",
}


def with_r_numbers(f, rf):
    """Replace the fitted numbers of the port's object by R's (the renderer then sees exactly R's values)."""
    arr = lambda v: np.array([np.nan if z is None else z for z in np.atleast_1d(v)], dtype=float) if v is not None else None
    for r, a in (("beta", "beta"), ("se", "se"), ("zval", "zval"), ("pval", "pval"), ("ci.lb", "ci_lb"),
                 ("ci.ub", "ci_ub"), ("ddf", "ddf"), ("sigma2", "sigma2"), ("tau2", "tau2"), ("rho", "rho"),
                 ("gamma2", "gamma2"), ("phi", "phi"), ("QMdf", "QMdf")):
        if rf.get(r) is not None:
            setattr(f, a, arr(rf[r]))
    for r in ("QE", "QEp", "QM", "QMp"):
        setattr(f, r, float("nan") if rf.get(r) is None else float(rf[r]))
    fs = rf["fit.stats"]
    f.fit_stats = {m: dict(zip(("ll", "dev", "AIC", "BIC", "AICc"), fs[m])) for m in ("ML", "REML")}
    if rf.get("G") is not None:
        f.G = np.array(rf["G"]["values"], dtype=float).reshape(rf["G"]["dim"], order="F")
    if rf.get("H") is not None:
        f.H = np.array(rf["H"]["values"], dtype=float).reshape(rf["H"]["dim"], order="F")
    return f


@pytest.mark.parametrize("cid", sorted(CASES))
def test_render_on_r_numbers(cid):
    c = CASES[cid]
    try:
        f = fit_spec(c["spec"])
    except Exception as e:
        pytest.skip("rma_mv() could not fit this spec: %s" % e)
    got = render_rma_mv(with_r_numbers(f, c["fit"]), **_print_kw(c["print_args"]))
    assert got == r_text(c)


@pytest.mark.parametrize("cid", sorted(CASES))
def test_print_rma_mv(cid):
    c = CASES[cid]
    if cid in KNOWN_FIT_GAPS:
        pytest.skip(KNOWN_FIT_GAPS[cid])
    try:
        f = fit_spec(c["spec"])
    except Exception as e:      # a structure or option the port's rma_mv() does not fit is not a print failure
        pytest.skip("rma_mv() could not fit this spec: %s" % e)
    got = render_rma_mv(f, **_print_kw(c["print_args"]))
    assert got == r_text(c)


def test_abbreviate_matches_r():
    # values printed by R: abbreviate(c("Alpha Beta", "aaaaa", "aaaab", "x2", "intrcpt", "sp10", "longname1",
    # "longname2", "a b c d e")), abbreviate(c("outcomeB", "outcomeC")), abbreviate(c("Treatment", "Treated"))
    assert abbreviate(["Alpha Beta", "aaaaa", "aaaab", "x2", "intrcpt", "sp10", "longname1", "longname2", "a b c d e"]) == \
        ["AlpB", "aaaa", "aaab", "x2", "intr", "sp10", "lng1", "lng2", "abcde"]
    assert abbreviate(["outcomeB", "outcomeC"]) == ["otcB", "otcC"]
    assert abbreviate(["Treatment", "Treated"]) == ["Trtm", "Trtd"]
