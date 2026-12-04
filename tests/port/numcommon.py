# SPDX-License-Identifier: GPL-2.0-or-later
"""Shared runner for the numeric R oracles (data/make_cov_num_oracle.R): each case in data/cov_num_<group>.txt is an R call that returns
numbers and the equivalent Python call; the oracle JSON holds R 5.3-4's values (or its error message, and its warnings).  The port
must raise where R raises, and return the same numbers where R does (rtol 1e-5, atol 1e-7, NaN equal NaN)."""
import json
import os
import re
import warnings

import numpy as np

import badargs_common as B

HERE = os.path.dirname(os.path.abspath(__file__))


def G(o, f):
    """Concatenate the named fields of a result (R names with '.'); matrices flatten row by row."""
    out = []
    for k in f.split():
        v = o.get(k) if isinstance(o, dict) else getattr(o, k.replace(".", "_"), None)
        if v is None:
            continue
        out.append(np.ravel(np.asarray(v, dtype=float)))
    return np.concatenate(out)


def load(group):
    with open(os.path.join(HERE, "data", "cov_num_%s_R.json" % group)) as fh:
        ora = json.load(fh)
    ns = {k: {c: B._col(v) for c, v in d.items()} for k, d in ora["data"].items()}
    code, pre = {}, []
    with open(os.path.join(HERE, "data", "cov_num_%s.txt" % group)) as fh:
        for ln in fh:
            ln = ln.rstrip("\n")
            if not ln or ln.startswith("#") or ln.startswith("@R "):
                continue
            if ln.startswith("@P "):
                pre.append(ln[3:])
                continue
            p = ln.split(" ;; ")
            code[p[0]] = p[2]
    env = dict(ns)
    env.update(np=np, G=G)
    import metafor
    for n in dir(metafor):
        if not n.startswith("_"):
            env.setdefault(n, getattr(metafor, n))
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        for ln in pre:
            exec(ln, env)
    return ora["cases"], env, code


def _num(v):
    return np.array([np.nan if x in ("NA", "NaN", None) else (np.inf if x == "Inf" else (-np.inf if x == "-Inf" else x)) for x in v], float)


def check(name, ref, code, env, rtol=1e-5, atol=1e-7, msg_ok=False):
    err, val, warns = None, None, []
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        try:
            val = np.ravel(np.asarray(eval(code, dict(env)), dtype=float))
        except Exception as e:      # noqa: BLE001
            err = e
        warns = [str(x.message) for x in w]
    if ref.get("err") is not None:
        assert err is not None, "R raised %r, the port returned %r" % (ref["err"], val)
        if not msg_ok:
            assert B.norm(ref["err"]) in B.norm(err) or B.norm(err) in B.norm(ref["err"]), "R: %r | port: %r" % (ref["err"], str(err))
        return
    assert err is None, "R ran, the port raised %r" % (err,)
    exp = _num(ref["val"])
    assert val.shape == exp.shape, "shape: R %r, port %r" % (exp.shape, val.shape)
    np.testing.assert_allclose(val, exp, rtol=rtol, atol=atol, equal_nan=True)
    for wmsg in ref.get("warns", []):
        key = B.norm(wmsg)[:40]
        assert any(key in B.norm(x) for x in warns), "R warned %r; port warnings %r" % (wmsg, warns)
