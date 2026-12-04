# SPDX-License-Identifier: GPL-2.0-or-later
"""Resolve oracle files that ship inside the repository (no machine-specific absolute paths).

Search order for ``oracle_path(subdir, name)``:
1. the directory named by the environment variable ``METAFOR_ORACLE_DIR`` (if set), then
2. ``tests/port/<subdir>/<name>`` next to this file.
A ``FileNotFoundError`` listing the places tried is raised when nothing matches.

``here(subdir, name)`` is the plain path ``tests/port/<subdir>/<name>`` (no search, the file need not exist),
``load_json(path)`` reads a JSON file stored plain or gzip-compressed (``<path>.gz``), and ``output_path(name)`` is
a file in ``output_dir()`` for results that a test writes.

Oracle folders (copies of the R reference files, made with R metafor 5.3-4): ``oracle_stage`` (first staged
checks), ``oracle_escalc_helpers`` (escalc, reshape, helpers), ``oracle_uni`` (rma.uni, methods, printing,
Mantel-Haenszel and Peto), ``oracle_plots`` (plot traces, gzip), ``oracle_methods`` (profile, robust, influence,
selection models, permutation tests; with the Julia results that some tests compare against), ``oracle_mv``
(vcalc, matreg, rma.mv) and ``oracle_glmm_util`` (utilities, with the data sets they use as CSV).
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def oracle_path(subdir, name):
    tried = []
    env = os.environ.get("METAFOR_ORACLE_DIR")
    if env:
        tried.append(os.path.join(env, name))
    tried.append(os.path.join(HERE, subdir, name))
    for p in tried:
        if os.path.exists(p):
            return p
    raise FileNotFoundError("oracle file %r not found; tried: %s" % (name, ", ".join(tried)))


def output_dir():
    """Writable scratch directory for files a test produces (env METAFOR_TEST_OUT, else the system temp dir)."""
    import tempfile
    d = os.environ.get("METAFOR_TEST_OUT") or tempfile.gettempdir()
    os.makedirs(d, exist_ok=True)
    return d


def here(subdir, name):
    """tests/port/<subdir>/<name> (with a trailing separator when ``name`` is empty)."""
    return os.path.join(HERE, subdir, name)


def output_path(name):
    """File ``name`` in ``output_dir()``."""
    return os.path.join(output_dir(), name)


def load_json(path):
    """Read a JSON file; when ``path`` does not exist, its gzip copy ``path + '.gz'`` is read."""
    import gzip
    import json
    if not os.path.exists(path) and os.path.exists(path + ".gz"):
        with gzip.open(path + ".gz", "rt") as fh:
            return json.load(fh)
    with open(path) as fh:
        return json.load(fh)
