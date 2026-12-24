# SPDX-License-Identifier: GPL-2.0-or-later
"""vcalc() against the real-R oracle planning/w5/oracle-w5-vcalc.json (metafor 5.3.4, made by make-w5-vcalc.R).
Every case: matrix equal to R at rtol 1e-10 (atol 1e-14), or both raise an error.  Writes planning/w5/out-py-vcalc.json."""
import json
import warnings

import numpy as np

from metafor import vcalc

import oracle_paths as _op  # noqa: E402
ORACLE = _op.here("oracle_mv", "oracle-w5-vcalc.json")
OUT = _op.output_path("out-py-vcalc.json")
with open(ORACLE) as fh:
    _O = json.load(fh)
CASES = _O["cases"]


def _conv(z, data):
    if isinstance(z, str) and z.startswith("col:"):
        return z[4:]
    if isinstance(z, dict) and "mat" in z:
        return (np.array(z["mat"], dtype=float), [str(n) for n in z["names"]])
    if isinstance(z, list):
        return [_conv(e, data) for e in z]
    return z


def run(case):
    spec = case["spec"]
    data = {k: np.array(v) for k, v in _O["datasets"][spec["data"]].items()}
    args = {k: _conv(v, data) for k, v in spec["args"].items()}
    vi = args.pop("vi")
    cluster = args.pop("cluster")
    if "rvars" in args:
        args["rvars"] = list(args["rvars"])
    V = vcalc(vi, cluster, data=data, **args)
    return V.toarray() if hasattr(V, "toarray") else V   # sparse=TRUE returns a scipy sparse matrix


def main():
    out, npass, nfail, nerr_ok = {}, 0, 0, 0
    for c in CASES:
        with warnings.catch_warnings(record=True) as wl:
            warnings.simplefilter("always")
            try:
                V = run(c)
                err = None
            except Exception as e:  # noqa: BLE001
                V, err = None, "%s: %s" % (type(e).__name__, e)
        if "error" in c:
            ok = err is not None
            msg = "R error: %s | port: %s" % (c["error"], err)
        else:
            if err is not None:
                ok, msg = False, "port error: %s" % err
            else:
                exp = np.array(c["V"], dtype=float)
                ok = V.shape == exp.shape and np.allclose(V, exp, rtol=1e-10, atol=1e-14)
                gap = float(np.max(np.abs(V - exp))) if V.shape == exp.shape else float("nan")
                msg = "max abs gap %.3g" % gap
        out[c["id"]] = {"V": None if V is None else np.asarray(V).tolist(), "error": err}
        if "error" in c and ok:
            nerr_ok += 1
        npass += ok
        nfail += (not ok)
        print("%-4s %-26s %s" % ("ok" if ok else "FAIL", c["id"], msg if not ok else ""))
    with open(OUT, "w") as fh:
        json.dump(out, fh)
    print("vcalc oracle cases: %d, matched R: %d (of which error cases matched: %d), NOT matched: %d" % (len(CASES), npass, nerr_ok, nfail))
    return nfail


def test_vcalc_oracle():
    assert main() == 0


if __name__ == "__main__":
    main()
