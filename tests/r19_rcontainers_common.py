"""Shared loader for tests/test_r19_rcontainers_*.py.

Oracle: tests/oracle_r19/rcontainers.json, written by tests/r19_rcontainers_make_oracle.R (base R; run from the
tests folder with Rscript).  Numbers there: NA -> None, NaN -> "NaN"."""
import json
import math
import os
import struct

import numpy as np

ORACLE = json.load(open(os.path.join(os.path.dirname(__file__), "oracle_r19", "rcontainers.json")))


def is_r_na(x):
    x = float(x)
    return math.isnan(x) and (struct.unpack("<Q", struct.pack("<d", x))[0] & 0xFFFFFFFF) == 1954


def enc(x):
    """One Python value in the oracle's coding (NA -> None, NaN -> "NaN", bool stays bool)."""
    if x is None:
        return None
    if isinstance(x, (bool, np.bool_)):
        return bool(x)
    x = float(x)
    if math.isnan(x):
        return None if is_r_na(x) else "NaN"
    return x


def arr(x):
    """The oracle's {dim, values (column-major), dimnames} of an array-like."""
    a = np.asarray(x)
    dn = getattr(x, "dimnames", None)
    if dn is not None and all(d is None for d in dn):
        dn = None
    return {"dim": [int(s) for s in a.shape], "values": [enc(v) for v in a.ravel(order="F").tolist()],
            "dimnames": None if dn is None else [None if d is None else list(d) for d in dn]}


def nv(x):
    """The oracle's {names, values} of a NamedVec."""
    return {"names": [str(k) for k in x.keys()], "values": [enc(v) for v in x.values()]}


def same(py, r):
    """Values compare as numbers (the oracle writes 1 for 1.0, and 15 significant digits)."""
    if isinstance(r, dict):
        return set(py) == set(r) and all(same(py[k], r[k]) for k in r)
    if isinstance(r, list):
        return isinstance(py, list) and len(py) == len(r) and all(same(a, b) for a, b in zip(py, r))
    if isinstance(r, bool) or isinstance(py, bool):
        return py is r if isinstance(r, bool) and isinstance(py, bool) else False
    if isinstance(r, (int, float)) and isinstance(py, (int, float)):
        return math.isclose(py, r, rel_tol=1e-13, abs_tol=0.0)   # jsonlite writes 15 significant digits
    return py == r
