# SPDX-License-Identifier: GPL-2.0-only
"""Leave out the test modules whose R reference file is not in this checkout.

Some reference files are over 5 MB and are deliberately not in git (see .gitignore).  A module is left out only
when a file it needs, itself or through a test module it imports, is absent (plain or gzip-compressed).  With the
files present nothing is left out.  The end of the run names what was left out and which files were missing."""
import os

_HERE = os.path.dirname(os.path.abspath(__file__))

_FOREST = "oracle_plots/oracle-cov-forest.json"
_FOREST2 = "oracle_plots/oracle-cov-forest2.json"
_ADDPOLY = "oracle_plots/oracle-cov-addpoly.json"
_W3B = "oracle_plots/oracle-w3-b.json"
_W3C = "oracle_plots/oracle-w3-c.json"
_TR = "oracle_tr/Missing_plot_methods_and_plot_family_exports.json"
_USER = "plots_user_path_oracle.json"

_NEEDS = {
    "test_cov_addpoly.py": (_ADDPOLY, _W3B),
    "test_cov_forest.py": (_FOREST, _W3C),
    "test_cov_forest2.py": (_FOREST2, _W3C),
    "test_cov_plots.py": (_W3C,),
    "test_cov_plots3.py": (_W3C,),
    "test_plots_addpoly_gosh.py": (_W3B,),
    "test_plots_forest_funnel.py": (_W3C,),
    "test_plots_user_path.py": (_USER,),
    "test_r18_forest_default_dots.py": (_FOREST2, _W3C),
    "test_tr_Missing_plot_methods_and_plot_family_exports.py": (_TR,),
    "test_tr_missing_plot_methods.py": (_TR,),
    "test_w5_wp4.py": (_ADDPOLY, _W3B, _FOREST, _W3C),
}


def _present(name):
    path = os.path.join(_HERE, name)
    return os.path.exists(path) or os.path.exists(path + ".gz")


_MISSING = {module: [n for n in needs if not _present(n)] for module, needs in _NEEDS.items()}
_MISSING = {module: names for module, names in _MISSING.items() if names}

collect_ignore = sorted(_MISSING)


def pytest_terminal_summary(terminalreporter):
    if not _MISSING:
        return
    terminalreporter.write_sep("=", "%d test modules NOT RUN: reference files absent from this checkout" % len(_MISSING))
    for module in sorted(_MISSING):
        names = ", ".join("tests/port/" + n + "[.gz]" for n in _MISSING[module])
        terminalreporter.write_line("tests/port/%s: missing %s" % (module, names))
