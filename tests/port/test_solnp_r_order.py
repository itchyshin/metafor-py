"""Rsolnp::solnp() in R's own arithmetic: selmodel(type = "stepcon") against live R 4.6.0 / metafor 5.3-4 / Rsolnp 2.0.1 (vecLib BLAS).

solnp's finite-difference gradients (delta = 1e-7) amplify the last bits of its linear algebra, so a port that rounds one product differently
follows another path and, where the likelihood is flat or the run stops early, ends somewhere else.  Until 19 December 2026 that was the
case for the tau^2 = 0 refit of bcg_mod/2 (test_pyfix17_stepcon.py): LRT.tau2 3.5759 in the port against 3.7225 in R, the port's parameters
leaving R's at the 35th objective evaluation by 6e-15 relative.

With the linear algebra of .subnp done as R does it (%*% left to right through the BLAS R loads, chol() and solve() of reference LAPACK,
qr.solve() through LINPACK dqrdc2 / dqrcf, .vnorm with R's sum() and ^), every objective evaluation of both solnp runs of that case (803 and
145 evaluations) has R's parameter vector and R's value, bit for bit (oracle_solnp_r_order_19dec/bcg_mod2_r_evals.txt, written by
make_trace.R), and the results are R's doubles.

The stepcon cases of oracle_pyfix18/pyfix18.json (R with vecLib) are checked here as well: hack/less, leh/3, raud/3, bang/3 and cur/less
now agree with that oracle at the tolerance of the comparison lanes, |port - R| <= 1e-12 + 1e-10 |R|.  Not included: mcd/two, where the ML
refit that supplies the start values (rma_uni, k = 160) differs from R's by 5 ulp in tau^2, so solnp starts 1 ulp away from R's start and
ends elsewhere (ll 6.3705826 against R 6.3706449).

Older tests on the same cases: test_pyfix17_stepcon.py::test_stepcon[bcg_mod/2] failed before this change and passes with it.  Four tests of
test_pyfix18.py (test_stepcon_reaches_profile_optimum_where_r_stops_early[mcd/two], [cur/less] and
test_stepcon_refit_lands_on_reference_blas_r_value[leh/3], [bang/3]) state that the port ends somewhere else than R with vecLib; they failed
before this change as well (base of this change, same machine; the cause was not examined here) and still fail: the port now ends where R with
vecLib ends (cur/less, leh/3, bang/3) or, for mcd/two, at a log-likelihood within 4e-9 relative of R with the reference BLAS.  They are left as
they are.

The R arithmetic is on where the R-order switch of the package is on (macOS arm64 with Accelerate by default) and inside
rma_uni._r_linalg_scope(); elsewhere the earlier numpy arithmetic runs unchanged and the R-value tests skip.
"""
import json
import os
import warnings

import numpy as np
import pytest

import metafor._selmodel as SM
import metafor._solnp as SO
from metafor import _mv_optim as _mvo
from metafor.rma_uni import rma_uni

HERE = os.path.dirname(os.path.abspath(__file__))
_D = os.path.join(HERE, "oracle_solnp_r_order_19dec")
O = json.load(open(os.path.join(_D, "bcg_mod2.json")))
SC = json.load(open(os.path.join(HERE, "oracle_pyfix18", "pyfix18.json")))["stepcon"]

r_order = pytest.mark.skipif(not _mvo._R_LINALG, reason="R-order arithmetic is off here (on by default on macOS arm64 with Accelerate only)")


def _hx(v):
    return np.array([float.fromhex(z) for z in (v if isinstance(v, list) else [v])])


def _r_trace():
    out = {}
    for line in open(os.path.join(_D, "bcg_mod2_r_evals.txt")):
        t = line.split()
        out.setdefault(int(t[0]), []).append([float.fromhex(z) for z in t[1:]])
    return out


@pytest.fixture(scope="module")
def traced():
    """selmodel(stepcon, steps = c(0.05, 1)) on the BCG model with every solnp objective evaluation recorded."""
    res = rma_uni(yi=_hx(O["yi"]), vi=_hx(O["vi"]), mods=_hx(O["ablat"]).reshape(-1, 1), method="REML")
    ev, outs, n = {}, [], [0]
    orig = SO.solnp

    def wrap(pars, fun, *a, **k):
        n[0] += 1
        i = n[0]

        def f2(par):
            v = fun(par)
            ev.setdefault(i, []).append([float(z) for z in np.asarray(par, float)] + [float(v)])
            return v
        r = orig(pars, f2, *a, **k)
        outs.append(r)
        return r

    SO.solnp = wrap
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            sel = SM.selmodel(res, type="stepcon", steps=[0.05, 1])
    finally:
        SO.solnp = orig
    return sel, ev, outs


@r_order
@pytest.mark.parametrize("call", [1, 2])
def test_every_objective_evaluation_is_rs(traced, call):
    _, ev, _ = traced
    R = _r_trace()[call]
    assert len(ev[call]) == len(R)
    first = next((i for i, (a, b) in enumerate(zip(R, ev[call])) if a != b), None)
    assert first is None, (first, R[first], ev[call][first])


@r_order
def test_solnp_results_are_rs_doubles(traced):
    sel, _, outs = traced
    for o, r in zip(outs, O["calls"]):
        assert np.array_equal(np.asarray(o["pars"], float), _hx(r["pars"]))
        assert np.array_equal(np.asarray(o["values"], float), _hx(r["values"]))
        assert (o["convergence"], o["outer_iter"], o["nfuneval"]) == (r["convergence"], r["outer.iter"], r["nfuneval"])
    assert float(sel.ll) == _hx(O["ll"])[0]
    assert float(sel.LRT_tau2) == _hx(O["LRT.tau2"])[0]
    assert float(np.ravel(sel.tau2)[0]) == _hx(O["tau2"])[0]
    assert np.array_equal(np.ravel(np.asarray(sel.beta, float)), _hx(O["beta"]))
    assert np.array_equal(np.ravel(np.asarray(sel.delta, float)), _hx(O["delta"]))


@r_order
@pytest.mark.parametrize("cid", ["hack/less", "leh/3", "raud/3", "bang/3", "cur/less"])
def test_stepcon_equals_r_with_veclib(cid):
    m = SC[cid]
    res = rma_uni(yi=np.array(m["yi"], float), vi=np.array(m["vi"], float), method=m["method"])
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r = SM.selmodel(res, **dict(m["args"]))
    bad = {}
    for q, got in (("ll", r.ll), ("beta", r.beta), ("tau2", r.tau2), ("delta", r.delta), ("LRT.tau2", r.LRT_tau2)):
        e = np.array([np.nan if z is None else z for z in (m[q] if isinstance(m[q], list) else [m[q]])], float)
        g = np.ravel(np.asarray(got, float))
        assert g.shape == e.shape
        d = [(i, a, b) for i, (a, b) in enumerate(zip(g, e)) if not ((np.isnan(a) and np.isnan(b)) or abs(a - b) <= 1e-12 + 1e-10 * abs(b))]
        if d:
            bad[q] = d
    assert not bad, bad


def _problem(ro, monkeypatch):
    """A small problem with an inequality constraint and bounds (all branches of .subnp: qr.solve, chol, solve, the BFGS update)."""
    monkeypatch.setattr(_mvo, "_R_LINALG", ro)
    assert SO._r_order() is ro
    f = lambda p: (p[0] - 1.5) ** 2 + (p[1] + 0.5) ** 2 + 0.3 * p[0] * p[1] + (p[2] - 0.2) ** 4   # noqa: E731
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return SO.solnp(np.array([0.3, 0.2, 0.1]), f, ineqfun=lambda p: np.array([p[0] + p[1]]), ineqLB=[0.0], ineqUB=[1.0],
                        LB=[-2.0, -2.0, -2.0], UB=[2.0, 2.0, 2.0], control={"trace": 0})


def test_both_arithmetics_solve_a_constrained_problem(monkeypatch):
    a = _problem(False, monkeypatch)
    b = _problem(True, monkeypatch)
    assert a["convergence"] == 0 and b["convergence"] == 0
    np.testing.assert_allclose(a["pars"], b["pars"], rtol=0, atol=1e-5)
    assert abs(a["values"][-1] - b["values"][-1]) <= 1e-8


def test_scope_turns_the_r_arithmetic_on(monkeypatch):
    from metafor.rma_uni import _r_linalg_scope
    monkeypatch.setattr(_mvo, "_R_LINALG", False)
    assert not SO._r_order()
    with _r_linalg_scope():
        assert SO._r_order()
    assert not SO._r_order()
