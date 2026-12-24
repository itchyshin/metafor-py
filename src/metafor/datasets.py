# SPDX-License-Identifier: GPL-2.0-or-later
"""Datasets of the R package metadat.

Bundled data (package resource ``metafor/data/``): 110 datasets of metadat 1.6-0 (licence GPL (>= 2)), exported from
the R package with a JSON codebook each (title, description, column descriptions and types, factor levels, source
citation).  Four datasets with doubtful source rights are not bundled; ``data/index.json`` lists them with the reason.

    load_dataset("dat.bcg")            # pandas DataFrame, columns typed from the codebook
    dataset_info("dat.bcg")            # prints the codebook and the source citation
    list_datasets()                    # names of the bundled datasets
    vcv_phylo(load_dataset("dat.moura2021", "tree"))   # Brownian-motion covariance of a tree (numpy only)

Column types follow the codebook (R class): integer -> int64 (float64 when the column has NA, as pandas does),
numeric -> float64 (NaN for NA), character -> object of str (None for NA), factor / ordered factor ->
``pandas.Categorical`` with R's level order (NaN for NA), logical -> bool (object with None when it has NA).
pandas is imported only when a dataset is loaded (it is in the ``tables`` extra).

``load_metadat(name, dir=...)`` reads a CSV that the user exported from their own R installation (``dir`` has no
default), e.g. ``write.csv(metadat::dat.bcg, "export/dat.bcg.csv", row.names = FALSE)``, and returns a dict of numpy
arrays."""
import csv
import io
import json
import os
from importlib import resources

import numpy as np

__all__ = ["load_metadat", "list_metadat", "load_dataset", "dataset_info", "list_datasets", "datasets_dir",
           "vcv_phylo"]

_NA = ("NA", "", "NaN")


def _path(name, dir):
    if dir is None:
        raise ValueError("Argument 'dir' is required: load_metadat() reads your own CSV export (for the bundled datasets "
                         "use load_dataset()). Export the data set from R "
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


# ---- bundled datasets --------------------------------------------------------------------------------------------

def _data():
    return resources.files(__package__).joinpath("data")


def _text(file):
    return _data().joinpath(file).read_text(encoding="utf-8")


def datasets_dir():
    """Directory that holds the bundled CSV, Newick and JSON codebook files (a file-system path for a normal
    installation; for a zipped installation use ``importlib.resources.files("metafor") / "data"``)."""
    return str(_data())


def _index():
    return json.loads(_text("index.json"))


def list_datasets():
    """Names of the bundled metadat datasets (sorted)."""
    return sorted(d["name"] for d in _index()["datasets"])


def _bundled(name):
    s = str(name)
    s = s if s.startswith("dat.") else "dat." + s
    idx = _index()
    if s not in {d["name"] for d in idx["datasets"]}:
        for e in idx["excluded"]:
            if e["name"] == s:
                raise ValueError("Dataset '%s' is not bundled (%s). Load it from the R package metadat." % (s, e["reason"]))
        raise ValueError("Cannot find the dataset '%s'. See list_datasets()." % s)
    return s


def _codebook(name):
    return json.loads(_text(_bundled(name) + ".json"))


def _format_columns(cols, indent="  "):
    w = max([len(c["name"]) for c in cols] + [4])
    out = []
    for c in cols:
        typ = c["r_class"]
        if c.get("levels"):
            typ += " (levels: %s)" % ", ".join(c["levels"])
        if c.get("n_missing"):
            typ += ", %d NA" % c["n_missing"]
        out.append("%s%-*s  %s: %s" % (indent, w, c["name"], c.get("description") or "", typ))
    return out


def dataset_info(name, show=True):
    """Print the codebook of a bundled dataset: title, description, columns (description, R class, factor levels,
    missing count), details and the source citation.  With ``show=False`` nothing is printed and the codebook comes
    back as a dict (read from ``data/<name>.json``)."""
    cb = _codebook(name)
    if not show:
        return cb
    lines = ["%s: %s" % (cb["name"], cb["title"]), "", cb["description"], ""]
    if cb["kind"] == "data.frame":
        lines.append("A data frame with %d rows and %d columns:" % (cb["nrow"], cb["ncol"]))
        lines += _format_columns(cb["columns"])
    else:
        lines.append("A list with %d elements (load one with load_dataset(%r, element)):" % (len(cb["elements"]), cb["name"]))
        for e in cb["elements"]:
            if e["kind"] == "data.frame":
                lines.append("  %s: data frame, %d rows and %d columns" % (e["name"], e["nrow"], e["ncol"]))
                lines += _format_columns(e["columns"], "    ")
            elif e["kind"] == "phylo":
                lines.append("  %s: phylogenetic tree (Newick string), %d tips, %s branch lengths"
                             % (e["name"], e["n_tips"], "with" if e["has_branch_lengths"] else "no"))
            elif e["kind"] == "matrix":
                lines.append("  %s: %d x %d matrix" % (e["name"], e["nrow"], e["ncol"]))
            else:
                lines.append("  %s: numeric vector of length %d%s" % (e["name"], e["length"],
                                                                      (" (%s)" % e["description"]) if e.get("description") else ""))
    if cb.get("details"):
        lines += ["", "Details:", cb["details"]]
    if cb.get("source"):     # some list datasets (e.g. dat.metap) give their sources per element in 'details'
        lines += ["", "Source:", cb["source"], "",
                  "From the R package metadat %s (licence %s); cite the original source above."
                  % (cb["metadat_version"], cb["licence"])]
    else:
        lines += ["", "From the R package metadat %s (licence %s); cite the original sources named above."
                  % (cb["metadat_version"], cb["licence"])]
    print("\n".join(lines))
    return None


def _rows(file):
    rows = list(csv.reader(io.StringIO(_text(file), newline="")))
    return rows[0], rows[1:]


def _column(vals, cb):
    """One CSV column -> a numpy array or pandas.Categorical, typed by the codebook entry ``cb``."""
    import pandas as pd
    t, rc, has_na = cb["csv_type"], cb.get("r_class"), cb.get("n_missing", 0) > 0
    if t in ("integer", "double"):
        x = np.array([np.nan if v == "" else float(v) for v in vals], dtype=float)
        return x.astype(np.int64) if t == "integer" and not has_na else x
    if t == "logical":
        if has_na:
            return np.array([None if v == "" else v == "TRUE" for v in vals], dtype=object)
        return np.array([v == "TRUE" for v in vals], dtype=bool)
    # strings are quoted in the file and NA is an unquoted empty field; csv drops the quotes, so the codebook's
    # missing count decides (no bundled string column has both NA and empty strings)
    x = [None if (has_na and v == "") else v for v in vals]
    if rc in ("factor", "ordered factor"):
        return pd.Categorical(x, categories=cb["levels"], ordered=bool(cb.get("ordered")))
    return np.array(x, dtype=object)


def _read_table(file, columns, row_names=None):
    import pandas as pd
    head, body = _rows(file)
    out = {}
    for j, cb in enumerate(columns):
        if head[j] != cb["name"]:
            raise ValueError("Column %d of '%s' is '%s', the codebook says '%s'." % (j + 1, file, head[j], cb["name"]))
        out[head[j]] = _column([r[j] for r in body], cb)
    return pd.DataFrame(out, index=pd.Index(row_names) if row_names is not None else None)


def _read_element(el):
    import pandas as pd
    k = el["kind"]
    if k == "data.frame":
        df = _read_table(el["file"], el["columns"], el.get("row_names"))
        _keep_ni(df, el["columns"], el)     # e.g. dat.metap$cholest$p carries R's attr(p, "ni")
        return df.copy()                    # see load_dataset()
    if k == "vector":
        head, body = _rows(el["file"])
        j = head.index(el["name"])
        x = _column([r[j] for r in body], {"csv_type": el["csv_type"], "n_missing": el["n_missing"]})
        if head[0] == "name":
            return pd.Series(x, index=[r[0] for r in body], name=el["name"])
        return x
    if k == "matrix":
        head, body = _rows(el["file"])
        return pd.DataFrame(np.array([[float(v) for v in r[1:]] for r in body], dtype=float),
                            index=[r[0] for r in body], columns=head[1:])
    if k == "phylo":
        return _text(el["file"]).strip()
    raise ValueError("Unknown element kind '%s'." % k)


def _keep_ni(df, columns, cb=None):
    """R's per-study ``attr(yi, "ni")`` of an escalc data set (codebook ``escalc_ni``), kept in ``df.attrs`` with the
    row labels so that rma(), rma_mv(), regtest(), selmodel() and conv_delta() find it (see ``_rhelp.pandas_ni``).

    Also kept: R's ``attr(yi, "measure")`` of every column that has one (codebook ``escalc_measure``, "GEN" included)
    and, from the codebook ``cb`` of the data frame, R's class and its object attributes ``yi.names``, ``vi.names``
    and ``digits`` (``df.attrs[PANDAS_ESCALC_KEY]``; read by ``escalc_info()``, ``copy_escalc()``,
    ``summary_escalc()``, ``aggregate_escalc()`` and the escalc printers)."""
    import pandas as pd
    from ._rhelp import PANDAS_NI_KEY
    from ._rhelp import ni_row_keys
    store = {}
    names = tuple(str(c) for c in df.columns)
    top = cb
    for cb in columns:
        if cb.get("escalc_ni") is not None:
            nm = cb["name"]
            # plain tuples, not Series: pandas compares ``attrs`` with ``==`` when it combines frames (concat, merge),
            # and Series equality has no truth value.  ``rows`` is a fingerprint of every row (all columns), so that
            # ``pandas_ni`` can tell rows apart that share a yi value but not their sample size.
            store[nm] = {"labels": tuple(df.index.tolist()),
                         "ni": tuple(float(v) for v in cb["escalc_ni"]),
                         "names": names,
                         "rows": ni_row_keys(df, names)}
    if store:
        df.attrs[PANDAS_NI_KEY] = store
    from ._rhelp import PANDAS_MEASURE_KEY, _ni_cell_key
    meas = {}
    for cb in columns:
        m = cb.get("escalc_measure")
        if m and cb["name"] in df.columns:      # R: also "GEN" (dat.mccurdy2020, dat.riley2003)
            meas[cb["name"]] = {"measure": str(m), "labels": tuple(df.index.tolist()),
                                "vals": tuple(_ni_cell_key(v) for v in df[cb["name"]].tolist())}
    if meas:
        df.attrs[PANDAS_MEASURE_KEY] = meas
    _keep_escalc(df, columns, top)


def _keep_escalc(df, columns, cb):
    """R's class and object attributes of a bundled data frame (plain tuples and dicts: pandas compares ``attrs``
    with ``==``): ``class``, R's storage type per column (``kinds``), whether the row names were given, and, for an
    escalc data set, ``yi.names``, ``vi.names`` and ``digits`` (absent when R has no such attribute)."""
    from .escalc_methods import PANDAS_ESCALC_KEY
    cb = cb or {}
    rc = cb.get("r_class") or ["data.frame"]
    meta = {"class": tuple([rc] if isinstance(rc, str) else rc),
            "kinds": {c["name"]: c.get("r_class") for c in columns},
            "row_names_given": cb.get("row_names") is not None}
    esc = cb.get("escalc")
    if isinstance(esc, dict):
        for key in ("yi.names", "vi.names"):
            if esc.get(key) is not None:
                meta[key] = tuple(esc[key])
        dg = esc.get("digits")
        if dg is not None:      # R: a single number (dat.begg1989: 4) or the named vector est, se, ..., het
            meta["digits"] = dict(dg) if isinstance(dg, dict) else (dg[0] if len(dg) == 1 else tuple(dg))
    df.attrs[PANDAS_ESCALC_KEY] = meta


def load_dataset(name, element=None):
    """Load a bundled metadat dataset as a ``pandas.DataFrame``.  ``name`` may be 'dat.bcg' or 'bcg'.

    Column types come from the codebook (see the module docstring); factors are ``pandas.Categorical`` with R's level
    order.  A dataset that is a list in R (dat.lim2014, dat.maire2019, dat.metap, dat.moura2021) comes back as a dict
    of its elements, or only the element ``element``: data frames as DataFrames, matrices as DataFrames with row and
    column names, numeric vectors as float64 arrays, phylogenetic trees as Newick strings (see ``vcv_phylo()``)."""
    cb = _codebook(name)
    try:
        import pandas  # noqa: F401
    except ImportError:
        raise ImportError("load_dataset() needs pandas (pip install 'metafor[tables]').") from None
    if cb["kind"] == "data.frame":
        if element is not None:
            raise ValueError("Dataset '%s' is a data frame; 'element' applies only to list datasets." % cb["name"])
        df = _read_table(cb["file"], cb["columns"], cb.get("row_names"))
        _keep_ni(df, cb["columns"], cb)
        # a copy: _keep_ni() read the columns before ``attrs`` was set, and pandas keeps those attribute-less columns
        # in its item cache; in the copy ``df["yi"].attrs`` holds the frame's attrs, as for any pandas frame
        return df.copy()
    els = {e["name"]: e for e in cb["elements"]}
    if element is not None:
        if element not in els:
            raise ValueError("Dataset '%s' has no element '%s' (elements: %s)." % (cb["name"], element, ", ".join(els)))
        return _read_element(els[element])
    return {k: _read_element(e) for k, e in els.items()}


# ---- Brownian-motion covariance of a Newick tree (numpy only) -----------------------------------------------------

def _parse_newick(s):
    """Newick string -> (parent, length, label, is_tip) lists; node 0 is the root.  Tips are numbered in the order they
    appear, as in ape::read.tree()."""
    s = s.strip()
    if not s.endswith(";"):
        s += ";"
    parent, length, label, tip = [-1], [None], [""], [False]
    cur, i, n = 0, 0, len(s)

    def read_label(i):
        if s[i] == "'":
            j, buf = i + 1, []
            while j < n:
                if s[j] == "'":
                    if j + 1 < n and s[j + 1] == "'":
                        buf.append("'")
                        j += 2
                        continue
                    return "".join(buf), j + 1
                buf.append(s[j])
                j += 1
            raise ValueError("Unterminated quoted label in the Newick string.")
        j = i
        while j < n and s[j] not in "(),:;[":
            j += 1
        return s[i:j].strip(), j

    expect_node = True   # after '(' or ',' a new child starts
    while i < n:
        c = s[i]
        if c.isspace():
            i += 1
        elif c == "[":
            j = s.find("]", i)
            if j < 0:
                raise ValueError("Unterminated comment in the Newick string.")
            i = j + 1
        elif c == "(":
            parent.append(cur); length.append(None); label.append(""); tip.append(False)
            cur = len(parent) - 1
            i += 1
            expect_node = True
        elif c == ",":
            if expect_node:
                tip[cur] = True        # an empty tip, e.g. "(,A)"
            cur = parent[cur]
            parent.append(cur); length.append(None); label.append(""); tip.append(False)
            cur = len(parent) - 1
            i += 1
            expect_node = True
        elif c == ")":
            if expect_node:
                tip[cur] = True        # an empty tip, e.g. "(,)"
            cur = parent[cur]
            i += 1
            expect_node = False
        elif c == ":":
            j = i + 1
            while j < n and s[j] not in "(),;[":
                j += 1
            try:
                length[cur] = float(s[i + 1:j])
            except ValueError:
                raise ValueError("Cannot read the branch length '%s' in the Newick string." % s[i + 1:j]) from None
            i = j
        elif c == ";":
            if expect_node and cur != 0:
                tip[cur] = True
            break
        else:
            lab, i = read_label(i)
            label[cur] = lab
            if expect_node:
                tip[cur] = True
                expect_node = False
    if cur != 0:
        # R: the text of ape::read.tree()
        raise ValueError("numbers of left and right parentheses in Newick string not equal")
    if s.lstrip()[0] != "(":   # a single-tip tree
        tip[0] = True
    return parent, length, label, tip


def vcv_phylo(tree, corr=False):
    """Brownian-motion covariance matrix of the tips of a tree, as ape::vcv.phylo(): element (i, j) is the length of
    the path that tips i and j share from the root (a root edge is ignored).  ``tree`` is a Newick string (for example
    ``load_dataset("dat.moura2021", "tree")``).  With ``corr=True`` the correlation matrix is returned.

    Returns ``(matrix, tip_labels)``, tips in the order they appear in the Newick string (ape's order); the tuple can
    be passed as an element of ``R=`` in ``rma_mv()``.  A tree without branch lengths raises an error (in R, give it
    lengths first, e.g. ``ape::compute.brlen()``)."""
    if not isinstance(tree, str):
        raise ValueError("Argument 'tree' must be a Newick string.")
    parent, length, label, tip = _parse_newick(tree)
    m = len(parent)
    missing = [length[k] is None for k in range(1, m)]
    if missing and all(missing):
        raise ValueError("the tree has no branch lengths")         # R: the text of ape::vcv.phylo()
    if any(missing):
        raise ValueError("Some branch lengths of the tree are missing; vcv_phylo() needs all of them "
                         "(in R: ape::compute.brlen()).")
    tips = [k for k in range(m) if tip[k]]
    pos = {k: t for t, k in enumerate(tips)}
    below = [[] for _ in range(m)]          # tip positions under each node
    for k in tips:
        a = k
        while a != -1:
            below[a].append(pos[k])
            a = parent[a]
    C = np.zeros((len(tips), len(tips)))
    for k in range(1, m):
        if length[k]:
            idx = np.array(below[k])
            C[np.ix_(idx, idx)] += length[k]
    if corr:
        d = np.sqrt(np.diag(C))
        with np.errstate(invalid="ignore", divide="ignore"):
            C = C / np.outer(d, d)
        np.fill_diagonal(C, 1.0)          # R's cov2cor() sets the diagonal to exactly 1 (also for a zero variance)
    return C, [label[k] for k in tips]
