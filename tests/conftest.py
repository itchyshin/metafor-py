# SPDX-License-Identifier: GPL-2.0-only
"""Make the optional add-on metafor-estmeansd (addons/estmeansd) importable from a checkout, so the tests of
conv_fivenum methods "qe", "bc" and "mln" run without installing it."""
import os
import sys

_ADDON_SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "addons", "estmeansd", "src")
if os.path.isdir(_ADDON_SRC) and _ADDON_SRC not in sys.path:
    sys.path.insert(0, _ADDON_SRC)
