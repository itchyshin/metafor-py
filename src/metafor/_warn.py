# SPDX-License-Identifier: GPL-2.0-or-later
"""Warnings raised by metafor, and R's ``.chkviarg`` check.

R shows every warning of every call.  Python's default filter shows a warning only once per code
location, so a fit repeated in a loop would hide later warnings.  All metafor warnings therefore use
the :class:`MetaforWarning` category, for which an ``"always"`` filter is appended at import time
(appended, so a filter the user sets, such as ``warnings.simplefilter("error")``, still wins).
:func:`warn` points the warning at the user's own line rather than at a line inside the package.
"""
import os
import re
import sys
import warnings

__all__ = ["MetaforWarning", "warn", "chkviarg"]


class MetaforWarning(UserWarning):
    """Category of every warning metafor gives (a UserWarning, so existing filters still apply)."""


warnings.filterwarnings("always", category=MetaforWarning, append=True)

_PKG_DIR = os.path.dirname(os.path.abspath(__file__))


def _user_stacklevel():
    """Stack level of the first frame outside the metafor package (the user's call)."""
    f = sys._getframe(2)   # the caller of warn()
    level = 2
    while f is not None and os.path.dirname(os.path.abspath(f.f_code.co_filename)) == _PKG_DIR:
        f = f.f_back
        level += 1
    return level


def warn(msg, category=MetaforWarning):
    """Give a warning as R would: every time, attributed to the user's line."""
    warnings.warn(msg, category, stacklevel=_user_stacklevel())


# R: .chkviarg(); R runs the check once per session (it sets 'runvicheck' to FALSE after warning)
_RUNVICHECK = [True]


def chkviarg(x):
    """R: ``.chkviarg(mf$vi)``.  ``x`` is how the user named the 'vi' argument (a column name);
    anything else (an array, None) cannot be checked and is skipped, as R skips a non-name."""
    if not _RUNVICHECK[0] or not isinstance(x, str):
        return
    xl = x.lower()
    ok = True
    if xl.startswith("se") or xl.startswith("std") or xl.endswith("se") or xl.endswith("std"):
        ok = False
    if re.match(r"^[a-z][a-z0-9_.]*\$(se|std)", xl):
        ok = False
    if "^" in xl or "*" in xl or "(" in xl:
        ok = True
    if not ok:
        warn("The 'vi' argument should be used to specify sampling variances,\nbut '%s' sounds like this variable "
             "may contain standard\nerrors (maybe use 'sei=%s' instead?)." % (x, x))
        _RUNVICHECK[0] = False
