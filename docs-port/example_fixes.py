"""Corrections to the example code as the site shows it (docs-port/gen.py, _reader_example()).

The examples on the reference pages are made from the test-run scripts in examples/rd/.  Those scripts try calls inside
`with step(...)` blocks that swallow errors, and use helpers of the test harness; once the recording lines are taken out,
some of them no longer run from top to bottom.  This module holds what the generator needs to show code that does run:

* MTCARS: the four columns of R's `mtcars` table that the matreg examples use, typed in (the table is not bundled).
* PATCHES: per help topic, text replacements applied to the shown code.  A patch whose text is no longer found is
  reported by gen.py (STALE list), so a change in examples/rd/ cannot silently undo a fix.
* readable prints (example_prints.json, written by tools/readable_prints.py): print(x) calls whose object shows only a
  one-line summary are shown through the accessor that prints the values.

Nothing here changes what the test run compares with R; it only changes what a reader copies from a page.
"""
from __future__ import annotations

import ast
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
STALE: list[tuple[str, str]] = []           # (topic, start of the patch text that was not found)

NOT_YET = "# Not available in metafor for Python yet: "

MTCARS = '''# four columns of R's 'mtcars' table (R datasets package), typed in so that the example runs on its own
_cols = ["mpg", "hp", "wt", "am"]
mtcars = np.column_stack([
    [21, 21, 22.8, 21.4, 18.7, 18.1, 14.3, 24.4, 22.8, 19.2, 17.8, 16.4, 17.3, 15.2, 10.4, 10.4,
     14.7, 32.4, 30.4, 33.9, 21.5, 15.5, 15.2, 13.3, 19.2, 27.3, 26, 30.4, 15.8, 19.7, 15, 21.4],            # mpg
    [110, 110, 93, 110, 175, 105, 245, 62, 95, 123, 123, 180, 180, 180, 205, 215,
     230, 66, 52, 65, 97, 150, 150, 245, 175, 66, 91, 113, 264, 175, 335, 109],                              # hp
    [2.62, 2.875, 2.32, 3.215, 3.44, 3.46, 3.57, 3.19, 3.15, 3.44, 3.44, 4.07, 3.73, 3.78, 5.25, 5.424,
     5.345, 2.2, 1.615, 1.835, 2.465, 3.52, 3.435, 3.84, 3.845, 1.935, 2.14, 1.513, 3.17, 2.77, 3.57, 2.78],  # wt
    [1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 1],          # am
])'''
_MTCARS_RE = re.compile(r'(?m)^(?:# mtcars \(R datasets package\)[^\n]*\n)?_cols = \[[^\]\n]*\]\n_mtd = data\("mtcars"\)\n'
                        r'mtcars = np\.column_stack\(\[_mtd\[c\] for c in _cols\]\)$')

# topic -> [(old, new)] literal replacements, or (pattern, new, "re") regular expressions (multi-line mode)
PATCHES: dict[str, list[tuple]] = {
    "coef.rma": [
        ("# the package has no coef(summary(res)) table accessor for rma.uni; the table columns are taken from the fit itself\n",
         "# Python: there is no coef(summary(res)); the coefficient table is part of the printed model\n"),
    ],
    "conv.delta": [
        # notes about what the test run recorded on these lines
        (r'^(\s*print\(dat\))   # Escalc\.(?:yi/\.vi follow the var_names|ni is the attribute of the yi variable)[^\n]*$', r"\1", "re"),
    ],
    "matreg": [
        # the columns are now mpg, hp, wt, am (positions 1 to 4)
        ("res = matreg(y=1, x=[4, 6, 9], R=(S, _cols), cov=True, means=mu, n=n)",
         "res = matreg(y=1, x=[2, 3, 4], R=(S, _cols), cov=True, means=mu, n=n)   # Python: positions in the four columns above"),
    ],
    "emmprep": [
        (r'^# R recorded nothing for those lines, so they are run only to check that they do not fail\.\n', "", "re"),
        # emmprep() takes a model fitted to an escalc object; the workaround of the test run and its note are not needed
        (r'^# Python: emmprep\(\) fails [^\n]*\n# so the models below are fitted with a plain dict of columns instead\.\n'
         r'dat = \{k: np\.asarray\(dat\[k\]\) for k in dat\.keys\(\)\}\n', "", "re"),
        (r'^(dat = escalc\(measure="ZCOR", ri="ri", ni="ni", data=mc\)\n)dat = \{k: np\.asarray\(dat\[k\]\) for k in dat\.keys\(\)\}\n', r"\1", "re"),
        ('sav.emmeans("1", weights="proportional")\n',
         NOT_YET + 'sav.emmeans("1", weights="proportional")   (emmeans() has no weights argument)\n'),
        ('sav.emmeans("1", weights="equal")\n',
         'sav.emmeans("1")   # Python: emmeans() always uses equal cell weighting; it has no weights argument\n'),
        ('sav.emmeans("1", by="ablat")\n',
         NOT_YET + 'sav.emmeans("1", by="ablat")   (emmeans() has no by argument)\n'),
    ],
    "forest.cumul.rma": [
        (r'^# the exported forest\(\) does not take a cumul object;[^\n]*\n', "", "re"),
        (r'^x3 = cumul_plot_data\([^\n]*\n', "", "re"),
        (r'^forest\(x3[^\n]*\n', "", "re"),
        ('   # exported cumul (influence-diagnostics version)', ""),
    ],
    "funnel": [
        # R evaluates pch and col inside the full data set (13 studies), also when the model uses a subset
        ("yi_ = np.asarray(res.yi); vi_ = np.asarray(res.vi)\n",
         'yi_ = np.asarray(dat["yi"], dtype=float); vi_ = np.asarray(dat["vi"], dtype=float)   # all 13 studies, as R does\n'),
    ],
    "plot.permutest.rma.uni": [
        # the model fit belongs before the part that R does not run
        ('### random-effects model\n# ---- not run by default',
         '### random-effects model\nres = rma("yi", "vi", data=dat)\nprint(res)\n\n# ---- not run by default'),
        (r'(# ---- end of the part not run by default ----\n)res = rma\("yi", "vi", data=dat\)\nprint\(res\)\n?', r"\1", "re"),
    ],
    "predict.rma": [
        # abbreviated names in newmods are accepted, as in R: the note that said otherwise is out of date
        (r'^(print\(predict\(res, newmods=\{"sys": 0, "ran": 0, "abl": 30\}\)\))[ \t]*#[^\n]*$', r"\1", "re"),
    ],
    "regplot": [
        # the test run tries three spellings in turn; the first one (R's own) works, so only it is shown
        ('res = None\n# Python: poly() is tried first, then the explicit polynomial terms\n'
         'res = rma("yi", "vi", mods="~ poly(anum, degree=2, raw=TRUE)", data=dat)\n'
         'if res is None:\n'
         '    res = rma("yi", "vi", mods="~ poly(anum, 2, raw=TRUE)", data=dat)   # positional degree\n'
         'if res is None:      # fall back to the explicit polynomial terms\n'
         '    res = rma("yi", "vi", mods=np.column_stack([dat["anum"], dat["anum"] ** 2]), data=dat)\n',
         'res = rma("yi", "vi", mods="~ poly(anum, degree=2, raw=TRUE)", data=dat)\n'),
    ],
    "regtest": [
        (r'^def rr\(key, reg\):\n    print\(reg\)[^\n]*\n+', "", "re"),
        (r'^(\s*)rr\("L\d+", (.*)\)[ \t]*$', r"\1print(\2)", "re"),
        (", ret_fit=True", ""),
        (r'^print\("ni attribute on yi:"[^\n]*\n', "", "re"),
    ],
    "rma.glmm": [
        (r'^print\(rma_glmm\(measure="(RR|RD)", (.*)\)\)$', NOT_YET + r'print(rma_glmm(measure="\1", \2))', "re"),
        ('### binomial-normal model with measure="PLN" (uses a log link)\n'
         'res = rma_glmm(measure="PLN", xi="xi", ni="ni", data=dat)\nprint(predict(res, transf=np.exp))\n',
         '### binomial-normal model with measure="PLN" (uses a log link)\n'
         + NOT_YET + 'res = rma_glmm(measure="PLN", xi="xi", ni="ni", data=dat)\n'
         + NOT_YET + 'print(predict(res, transf=np.exp))\n'),
        ('### binomial-normal model with measure="PR" (uses an identity link)\n'
         'res = rma_glmm(measure="PR", xi="xi", ni="ni", data=dat)\nprint(predict(res))\n',
         '### binomial-normal model with measure="PR" (uses an identity link)\n'
         + NOT_YET + 'res = rma_glmm(measure="PR", xi="xi", ni="ni", data=dat)\n'
         + NOT_YET + 'print(predict(res))\n'),
        ('from scipy.stats import norm, cauchy\n', '# (the link argument: only the logit link is available so far)\n'),
        (r'^(res = rma_glmm\(measure="PLO", xi="xi", ni="ni", data=dat, link="(?:probit|cauchit|cloglog)"\))$', NOT_YET + r"\1", "re"),
        (r'^(print\(predict\(res, transf=(?:norm\.cdf|cauchy\.cdf|lambda x: 1 - np\.exp\(-np\.exp\(x\)\))\)\))$', NOT_YET + r"\1", "re"),
    ],
    "vif": [
        # the test run flattens the result into a dict; a reader prints the result itself
        (r'^def vifrec\(v, rename=None\):\n(?:    [^\n]*\n)+\n*', "", "re"),
        (r'^print\(\{"beta": vifrec\(v\.beta\), "alpha": vifrec\(v\.alpha\)\}\)$', "print(v)", "re"),
        (r'^print\(vifrec\((.*?)(?:, rename=True)?\)\)$', r"print(\1)", "re"),
    ],
    "methods.vif.rma": [
        (r'^def _vif_named\(sav, by\):\n(?:    [^\n]*\n)+\n*', "", "re"),
        (r'^print\(_vif_named\(sav, "(?:coefname|coefs)"\)\)$', "print(sav)", "re"),
    ],
    "formatters": [
        # the calls return text and a script prints nothing by itself: print it
        (r'^((?:fmtp|fmtp2|fmtx|fmtt)\(.*\))$', r"print(\1)", "re"),
    ],
    "formula.rma": [
        (r'^(formula_rma\(.*\))$', r"print(\1)", "re"),
    ],
    "trimfill": [
        # the test run draws each funnel plot a second time without cex; R's own call works, so only it is shown
        (r'^(funnel\(taf, cex=1\.2, legend=\{"show": "cis"\}\))[^\n]*\nfunnel\(taf, legend=\{"show": "cis"\}\)\n', r"\1\n", "re"),
    ],
}

_PRINTS_FILE = HERE / "example_prints.json"
PRINTS: dict[str, list] = json.loads(_PRINTS_FILE.read_text(encoding="utf-8")) if _PRINTS_FILE.exists() else {}
# how an object whose print() shows no values is shown instead
WRAP = {
    "pandas": "{}.to_pandas()",            # RDataFrame: a pandas table
    "format": "{}.format()",               # RFrame, NamedVec: the text R prints
    "permutest": "render_permutest({})",   # the result of permutest()
    "list_anova": "format_list_anova({})", # several Wald tests from one anova() call
    "values": '{}["values"]',              # one value per study or cluster (Cook's distances of an rma_mv fit)
    "dict": "dict({})",
}


def print_calls(src: str) -> list[tuple]:
    """Every print(<one argument>) call of the code, in order: (text of the argument, start offset, end offset, line)."""
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return []
    starts = [0]
    for ln in src.splitlines(keepends=True):
        starts.append(starts[-1] + len(ln.encode("utf-8")))
    raw = src.encode("utf-8")
    out = []
    for node in ast.walk(tree):
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "print"
                and len(node.args) == 1 and not node.keywords and not isinstance(node.args[0], ast.Starred)):
            a = node.args[0]
            b0 = starts[a.lineno - 1] + a.col_offset
            b1 = starts[a.end_lineno - 1] + a.end_col_offset
            out.append((raw[b0:b1].decode("utf-8"), b0, b1, node.lineno))
    out.sort(key=lambda x: x[1])
    return out


def readable_prints(t: str, src: str) -> str:
    """Wrap the argument of the print() calls listed for this topic (by argument text and its occurrence number)."""
    want = {(a, int(n)): k for a, n, k in PRINTS.get(t, [])}
    if not want:
        return src
    seen: dict[str, int] = {}
    edits = []
    for arg, b0, b1, _ln in print_calls(src):
        n = seen.get(arg, 0)
        seen[arg] = n + 1
        k = want.pop((arg, n), None)
        if k:
            edits.append((b0, b1, WRAP[k].format(arg)))
    for (arg, _n) in want:
        STALE.append((t, "print: " + arg[:60]))
    raw = src.encode("utf-8")
    for b0, b1, new in sorted(edits, reverse=True):
        raw = raw[:b0] + new.encode("utf-8") + raw[b1:]
    return raw.decode("utf-8")


def patch(t: str, src: str) -> str:
    """The shown code of help topic t with the corrections applied (before the import line is completed)."""
    src = src.rstrip("\n") + "\n"
    src, n = _MTCARS_RE.subn(lambda _m: MTCARS, src)
    if 'data("mtcars")' in src:
        STALE.append((t, 'data("mtcars")'))
    for p in PATCHES.get(t, []):
        old, new = p[0], p[1]
        if len(p) > 2 and p[2] == "re":
            src, k = re.subn("(?m)" + old, new, src)
        else:
            k = src.count(old)
            src = src.replace(old, new)
        if not k:
            STALE.append((t, old[:70]))
    return src
