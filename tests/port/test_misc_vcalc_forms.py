# SPDX-License-Identifier: GPL-2.0-or-later
"""vcalc(): retdat, rho given as labelled matrices and lists, sparse results, and R's message texts, against
oracle_misc/vcalc_forms.json (R metafor 5.3-4, make_vcalc_forms.R; simulated data only).
Values at rtol 1e-10 (atol 1e-14); messages must equal R's text.
Run: python tests/port/test_misc_vcalc_forms.py   (also collected by pytest)."""
import json
import os
import warnings

import numpy as np

from metafor import vcalc

HERE = os.path.dirname(os.path.abspath(__file__))
O = json.load(open(os.path.join(HERE, "oracle_misc", "vcalc_forms.json")))
D = {k: np.array(v) for k, v in O["data"].items()}
CASES = {c["id"]: c for c in O["cases"]}
ROBS = (np.array([[1, .5, .2], [.5, 1, .4], [.2, .4, 1]]), ["1", "2", "3"])
RTYP = (np.array([[1, .3], [.3, 1]]), ["a", "b"])
RTYP2 = (np.array([[1, .3], [.3, 1]]), ["b", "a"])
NPD = (np.array([[1, .9, -.9], [.9, 1, .9], [-.9, .9, 1]]), ["1", "2", "3"])
BIG = lambda v, n, lab: (np.full((n, n), float(v)), lab)  # noqa: E731

CALLS = {
    "obs_matrix": lambda: vcalc("vi", "study", obs="obs", rho=ROBS, data=D),
    "type_matrix_perm": lambda: vcalc("vi", "study", type="type", rho=RTYP2, data=D),
    "obs_type_list_matrices": lambda: vcalc("vi", "study", obs="obs", type="type", rho=[ROBS, RTYP], data=D),
    "obs_type_list_mixed": lambda: vcalc("vi", "study", obs="obs", type="type", rho=[0.6, RTYP], data=D),
    "obs_type_vec": lambda: vcalc("vi", "study", obs="obs", type="type", rho=[0.6, 0.2], data=D),
    "obs_list1": lambda: vcalc("vi", "study", obs="obs", rho=[ROBS], data=D),
    "type_list1": lambda: vcalc("vi", "study", type="type", rho=[RTYP], data=D),
    "time_phi": lambda: vcalc("vi", "study", time1="tm", phi=0.7, data=D),
    "grp_time": lambda: vcalc("vi", "study", grp1="g1", grp2="g2", time1="tm", time2="tm", phi=0.5, data=D),
    "subgroup": lambda: vcalc("vi", "study", subgroup="type", obs="obs", rho=0.4, data=D),
    "nearpd": lambda: vcalc("vi", "study", obs="obs", rho=NPD, nearpd=True, data=D),
    "sparse_scalar": lambda: vcalc("vi", "study", obs="obs", rho=0.5, sparse=True, data=D),
    "sparse_class": lambda: vcalc("vi", "study", obs="obs", rho=0.5, sparse=True, data=D),
    "err_rho_nonsquare": lambda: vcalc("vi", "study", obs="obs", rho=(np.full((3, 2), .5), ["1", "2", "3"]), data=D),
    "err_rho_nodimnames": lambda: vcalc("vi", "study", obs="obs", rho=np.full((3, 3), .5), data=D),
    "err_rho_range": lambda: vcalc("vi", "study", obs="obs", rho=BIG(1.5, 3, ["1", "2", "3"]), data=D),
    "err_rho_missing_obs": lambda: vcalc("vi", "study", obs="obs", rho=BIG(.5, 2, ["1", "2"]), data=D),
    "err_rho_missing_type": lambda: vcalc("vi", "study", type="type", rho=(np.array([[.5]]), ["a"]), data=D),
    "err_rho_both_matrix": lambda: vcalc("vi", "study", obs="obs", type="type", rho=ROBS, data=D),
    "err_rho_both_len3": lambda: vcalc("vi", "study", obs="obs", type="type", rho=[.1, .2, .3], data=D),
    "err_rho_both_list_len3": lambda: vcalc("vi", "study", obs="obs", type="type", rho=[ROBS, RTYP, ROBS], data=D),
    "err_rho_type_len2": lambda: vcalc("vi", "study", type="type", rho=[.1, .2], data=D),
    "err_rho_obs_len2": lambda: vcalc("vi", "study", obs="obs", rho=[.1, .2], data=D),
    "err_rho_type_list2": lambda: vcalc("vi", "study", type="type", rho=[ROBS, RTYP], data=D),
    "err_rho_obs_list2": lambda: vcalc("vi", "study", obs="obs", rho=[ROBS, RTYP], data=D),
    "err_type_norho": lambda: vcalc("vi", "study", type="type", data=D),
    "err_obs_norho": lambda: vcalc("vi", "study", obs="obs", data=D),
    "err_novi": lambda: vcalc(None, "study", data=D),
    "err_nocluster": lambda: vcalc("vi", None, data=D),
    "err_k1": lambda: vcalc(0.1, 1),
    "err_phi_missing": lambda: vcalc("vi", "study", time1="tm", data=D),
    "err_phi_range": lambda: vcalc("vi", "study", time1="tm", phi=1.5, data=D),
    "err_time2_only": lambda: vcalc("vi", "study", time2="tm", phi=.5, data=D),
    "err_time2_nogrp2": lambda: vcalc("vi", "study", time1="tm", time2="tm", phi=.5, data=D),
    "err_grp2_only": lambda: vcalc("vi", "study", grp2="g2", data=D),
    "err_w2_only": lambda: vcalc("vi", "study", w2="g2", grp2="g2", grp1="g1", data=D),
    "err_w2_nogrp2": lambda: vcalc("vi", "study", w1="g2", w2="g2", data=D),
    "err_rvars_nodata": lambda: vcalc(D["vi"], D["study"], rvars=["a", "b"]),
    "err_cluster_len": lambda: vcalc(D["vi"], D["study"][:5]),
    "err_obs_len": lambda: vcalc(D["vi"], D["study"], obs=[1, 2, 3], rho=.5),
    "err_time1_nonnumeric": lambda: vcalc("vi", "study", time1="type", phi=.5, data=D),
    "warn_extra_arg": lambda: vcalc("vi", "study", data=D, foo=1),
    "warn_notpd": lambda: vcalc("vi", "study", obs="obs", rho=NPD, data=D),
}


def _run(cid):
    with warnings.catch_warnings(record=True) as wl:
        warnings.simplefilter("always")
        try:
            V, err = CALLS[cid](), None
        except Exception as e:  # noqa: BLE001
            V, err = None, str(e)
    return V, err, [str(w.message) for w in wl]


def _dense(V):
    return V.toarray() if hasattr(V, "toarray") else np.asarray(V)


def check_case(cid):
    c = CASES[cid]
    V, err, warns = _run(cid)
    if "error" in c:
        assert err == c["error"], (cid, err, c["error"])
        return
    assert err is None, (cid, err)
    assert np.allclose(_dense(V), np.array(c["V"], dtype=float), rtol=1e-10, atol=1e-14), cid
    assert warns == (c.get("warn") or []), (cid, warns, c.get("warn"))


def test_vcalc_cases():
    for cid in CALLS:
        check_case(cid)


def test_vcalc_sparse_type():
    from scipy import sparse
    V, _, _ = _run("sparse_class")
    assert sparse.issparse(V)
    assert not sparse.issparse(_run("obs_matrix")[0])


def _cmp_cols(df, ref):
    assert df.names == ref["names"]
    for pos, nm in enumerate(ref["names"]):
        got, exp = np.asarray(df[nm]), ref["cols"][nm] if "cols" in ref else None
        if exp is None:
            continue
        if ref["classes"][pos] == "character":
            assert [str(x) for x in got] == [str(x) for x in exp], nm
        else:
            assert np.allclose(got.astype(float), np.array(exp, dtype=float), rtol=1e-10, atol=1e-14), nm


def test_vcalc_retdat():
    d = D
    V = vcalc("vi", "study", obs="obs", type="type", rho=[0.6, 0.2], data=d, retdat=True)
    _cmp_cols(V, O["retdat"])
    V2 = vcalc("vi", "study", data=d, retdat=True)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        V2 = vcalc("vi", "study", data=d, retdat=True)
    _cmp_cols(V2, O["retdat_default"])
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        V3 = vcalc("vi", "study", subgroup="type", obs="obs", rho=.4, data=d, retdat=True)
    assert [str(x) for x in np.asarray(V3["cluster"])] == O["retdat_subgroup"]["cluster"]
    assert V3.names == O["retdat_subgroup"]["names"]


def test_vcalc_data_frame_rho():
    pd = __import__("pytest").importorskip("pandas")
    R = pd.DataFrame(ROBS[0], index=ROBS[1], columns=ROBS[1])
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        V = vcalc("vi", "study", obs="obs", rho=R, data=D)
    assert np.allclose(V, np.array(CASES["obs_matrix"]["V"], dtype=float), rtol=1e-10, atol=1e-14)


if __name__ == "__main__":
    n = 0
    for f in [test_vcalc_cases, test_vcalc_sparse_type, test_vcalc_retdat]:
        f()
        n += 1
        print("ok", f.__name__)
    print("%d tests passed" % n)
