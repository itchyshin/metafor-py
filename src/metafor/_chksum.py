# SPDX-License-Identifier: GPL-2.0-or-later
"""The bookkeeping elements ``chksumyi``, ``chksumvi``, ``chksumX``, ``chksumV`` and ``version`` of fitted models.

R stores ``digest::digest(as.vector(yi))`` and similar (an md5 of R's serialization, format version 2, with the 14-byte
header skipped) in every fit.  This module rebuilds that byte stream for the only objects R digests here: a plain double
vector and a double matrix with ``dim`` and ``dimnames`` attributes, so the port's values equal R's.  The values are
computed on first access, so a fit pays nothing for them.
"""
import hashlib
import struct
from abc import ABCMeta

import numpy as np

__all__ = ["Rma", "METAFOR_VERSION", "digest_vector", "digest_matrix"]

METAFOR_VERSION = "5.3.4"   # R: packageVersion("metafor"), the version of metafor this port follows


def _i32(n):
    return struct.pack(">i", int(n))


def _charsxp(s):
    b = s.encode("utf-8")
    flags = 0x00040009 if b.isascii() else 0x00008009   # ASCII_MASK, else UTF8_MASK
    return _i32(flags) + _i32(len(b)) + b


def _strsxp(v):
    return _i32(0x10) + _i32(len(v)) + b"".join(_charsxp(str(s)) for s in v)


def _doubles(a):
    return _i32(len(a)) + np.asarray(a, dtype=">f8").tobytes()


def digest_vector(x):
    """md5 of ``digest::digest(as.vector(x))`` for a numeric vector."""
    a = np.ravel(np.asarray(x, dtype=float))
    return hashlib.md5(_i32(0x0E) + _doubles(a)).hexdigest()


def digest_matrix(x, rownames=None, colnames=None):
    """md5 of ``digest::digest(x)`` for a numeric matrix with optional dimnames (column-major, as R stores it)."""
    a = np.asarray(x, dtype=float)
    if a.ndim < 2:
        a = a.reshape(-1, 1)
    nil = _i32(0xFE)
    attrs = _i32(0x402) + _i32(1) + _i32(0x00040009) + _i32(3) + b"dim" + _i32(0x0D) + _i32(2) + _i32(a.shape[0]) + _i32(a.shape[1])
    if rownames is not None or colnames is not None:
        dn = _i32(0x13) + _i32(2) + (_strsxp(rownames) if rownames is not None else nil) \
            + (_strsxp(colnames) if colnames is not None else nil)
        attrs += _i32(0x402) + _i32(1) + _i32(0x00040009) + _i32(8) + b"dimnames" + dn
    attrs += nil
    body = _i32(0x20E) + _doubles(a.ravel(order="F")) + attrs
    return hashlib.md5(body).hexdigest()


def _x_rownames(obj):
    """R's X keeps the row names of the model frame (the original row numbers, NA rows dropped) when mods is a formula."""
    if getattr(obj, "formula_mods", None) is None:
        return None
    ids = getattr(obj, "ids", None)
    nn = getattr(obj, "not_na", None)
    X = getattr(obj, "X", None)
    if ids is None or nn is None or X is None:
        return None
    ids, nn = np.asarray(ids), np.asarray(nn, dtype=bool)
    if len(ids) != len(nn):
        return None
    out = [("%d" % i) for i in ids[nn]]
    return out if len(out) == np.shape(X)[0] else None


class _ChksumMixin:
    """Adds R's ``chksum*`` and ``version`` elements to a fitted-model class (``_chk`` lists the ones R has there)."""
    _chk = ("yi", "vi", "X")

    @property
    def version(self):
        return METAFOR_VERSION

    @property
    def chksumyi(self):
        return digest_vector(self.yi)

    @property
    def chksumvi(self):
        if "vi" not in self._chk:
            raise AttributeError("chksumvi")
        return digest_vector(self.vi)

    @property
    def chksumX(self):
        if "X" not in self._chk:
            raise AttributeError("chksumX")
        names = getattr(self, "X_names", None)
        if names is None:
            names = getattr(self, "xnames", None)
        if names is None:
            names = getattr(self, "beta_names", None)
        return digest_matrix(self.X, _x_rownames(self), list(names) if names is not None else None)

    @property
    def chksumV(self):
        if "V" not in self._chk:
            raise AttributeError("chksumV")
        return digest_matrix(self.V)


class Rma(_ChksumMixin, metaclass=ABCMeta):
    """Common base of the fitted-model classes (R's class "rma")."""

    time: float | None = None  # Elapsed fit time in seconds, when recorded.

    @property
    def call(self):
        """Return the recorded matched call with copied mappings, or None if absent."""
        from .tr_rma_model_object_utilities import _getcall
        return _getcall(self)
