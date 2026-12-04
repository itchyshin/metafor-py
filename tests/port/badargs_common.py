# SPDX-License-Identifier: GPL-2.0-or-later
"""Shared runner for the "what does R do with this call" oracles (data/make_cov_badargs_oracle.R): each case is an R call and the
equivalent Python call in data/cov_badargs_<group>.txt ("name ;; R code ;; Python code"); the oracle JSON records whether R raised
(and the message), warned (and the messages) or ran.  The port must raise where R raises (same message after dropping quotes and
punctuation), run where R runs, and warn where R warns."""
import json
import os
import re
import warnings

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))


def _col(v):
    vals = [None if x in ("NA", None) else x for x in v]
    if all(x is None or isinstance(x, (int, float)) for x in vals):
        return np.array([np.nan if x is None else x for x in vals], float)
    return np.array(vals, dtype=object)


def load(group):
    with open(os.path.join(HERE, "data", "cov_badargs_%s_R.json" % group)) as fh:
        ora = json.load(fh)
    ns = {k: {c: _col(v) for c, v in d.items()} for k, d in ora["data"].items()}
    for d in ns.values():            # integer-valued numeric columns stay float: harmless for the port
        pass
    code = {}
    with open(os.path.join(HERE, "data", "cov_badargs_%s.txt" % group)) as fh:
        for ln in fh:
            ln = ln.rstrip("\n")
            if not ln or ln.startswith("#"):
                continue
            p = ln.split(" ;; ")
            code[p[0]] = p[2]
    return ora["cases"], ns, code


def norm(s):
    return re.sub(r"[^a-z0-9]", "", str(s).split("\n")[0].lower())


def _asym(v, off=0.01):
    m = np.diag(np.asarray(v, float))
    m[0, 1] = off
    return m


def _notpd():
    m = np.full((56, 56), 0.9)
    np.fill_diagonal(m, 0.1)
    return m


def run(code, ns):
    env = dict(ns)
    env.update(np=np, _asym=_asym, _notpd=_notpd)
    from metafor import rma_uni, rma_mv  # noqa: F401
    env.update(rma_uni=rma_uni, rma_mv=rma_mv)
    import metafor
    for n_ in dir(metafor):
        if not n_.startswith("_"):
            env.setdefault(n_, getattr(metafor, n_))
    extra = env.pop("_extra", {})
    env.update(extra)
    err, warns = None, []
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        try:
            eval(code, env)
        except Exception as e:      # noqa: BLE001
            err = e
        warns = [str(x.message) for x in w]
    return err, warns


def check(name, ref, code, ns, msg_ok=None):
    """Assert the port does what R did; msg_ok (set of case names) skips the message comparison where the wording differs."""
    err, warns = run(code, ns)
    if ref.get("err") is not None:
        assert err is not None, "R raised %r, the port ran (warnings %r)" % (ref["err"], warns)
        if not (msg_ok and name in msg_ok):
            assert norm(ref["err"]) in norm(err) or norm(err) in norm(ref["err"]), "R: %r | port: %r" % (ref["err"], str(err))
    else:
        assert err is None, "R ran, the port raised %r" % (err,)
        rw = [norm(w) for w in ref["warns"]]
        pw = [norm(w) for w in warns]
        for w in rw:
            assert any(w in p or p in w for p in pw if p), "R warned %r, the port warned %r" % (w, pw)
