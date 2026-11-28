# SPDX-License-Identifier: GPL-2.0-or-later
"""Loader for datasets of the R package metadat, read from a CSV export directory that the user supplies.

No dataset is bundled with this package: the licence status of the metadat data sets is unresolved (see
planning/w6/dataset-rights.csv), so the port reads files the user has exported from their own R installation, e.g.

    R:      write.csv(metadat::dat.bcg, "export/dat.bcg.csv", row.names = FALSE)
    Python: load_metadat("dat.bcg", dir="export")

``dir`` has no default: calling without it raises.  The columns come back as a dict of numpy arrays in file order
(numeric columns as float64 with NaN for NA, anything else as an object array of str with None for NA), the same shape
that rma_glmm(), escalc() and the other ``data=`` arguments of this port accept."""
import csv
import os

import numpy as np

__all__ = ["load_metadat", "list_metadat"]

_NA = ("NA", "", "NaN")


def _path(name, dir):
    if dir is None:
        raise ValueError("Argument 'dir' is required: this package bundles no datasets. Export the data set from R "
                         "(write.csv(metadat::%s, file, row.names = FALSE)) and pass the directory as 'dir'." % (name or "dat.xxx"))
    if not isinstance(dir, (str, os.PathLike)):
        raise ValueError("Argument 'dir' must be a character string.")
    dir = os.fspath(dir)
    if not os.path.isdir(dir):
        raise ValueError("Specified directory does not exist.")
    return dir


def _stem(name):
    s = str(name)
    if s.lower().endswith(".csv"):
        s = s[:-4]
    return s if s.startswith("dat.") else "dat." + s


def list_metadat(dir=None):
    """Names (without .csv) of the dat.*.csv files in ``dir``."""
    d = _path(None, dir)
    return sorted(f[:-4] for f in os.listdir(d) if f.startswith("dat.") and f.endswith(".csv"))


def load_metadat(name, dir=None):
    """Read ``dat.<name>.csv`` from the export directory ``dir`` (no default).  ``name`` may be 'dat.bcg', 'bcg' or
    'dat.bcg.csv'."""
    d = _path(name, dir)
    stem = _stem(name)
    path = os.path.join(d, stem + ".csv")
    if not os.path.isfile(path):
        raise ValueError("Cannot find '%s.csv' in the directory '%s'." % (stem, d))
    with open(path, newline="") as fh:
        rows = list(csv.reader(fh))
    if not rows:
        raise ValueError("File '%s' is empty." % path)
    head, body = rows[0], rows[1:]
    out = {}
    for j, col in enumerate(head):
        vals = [r[j] if j < len(r) else "" for r in body]
        try:
            out[col] = np.array([np.nan if v in _NA else float(v) for v in vals], dtype=float)
        except ValueError:
            out[col] = np.array([None if v == "NA" else v for v in vals], dtype=object)
    return out
