"""Two extra pages for the metafor-py site, built from data files that already sit in docs-port/.

  * base-functions.html   from base-functions.json       (R base functions and what the Python code calls instead)
  * compared-with-r.html  from comparison/*.json         (every R function, name here, and recorded status)

gen.py calls build(...) once.  check.py calls check(...) once.  Nothing here changes a number or a status:
status labels and their wording are copied from the JSON; the short label is only the leading phrase of the recorded text.
No dataset is bundled and nothing outside docs-port/source is written.
"""
from __future__ import annotations

import html as _html
import json
import re
from pathlib import Path

import status_policy as SP

# ONE vocabulary for the whole site (status_policy.DISPLAY); "Not applicable" exists only on this page.
NA_LABEL = "Not applicable"
ALLOWED = tuple(SP.DISPLAY[k] for k in ("measured", "matches", "partly", "nv")) + (NA_LABEL,)   # plus "Checked against R (translation test, N of M)" (SP.is_label)
BASE_ALLOWED = ("confirmed", "confirmed (pattern)", "not confirmed yet")
_KEY_OF_EFF = {"measured": "measured", "matches": "matches", "partly": "partly", "not verified": "nv", "not applicable": "na"}
_CLASS = {**SP.CSS, "na": "na"}
_GLOSS = {**SP.GLOSS,
          "measured": SP.GLOSS["measured"] + " The count here also includes entries whose names read Measured, K cases set aside: for those, K recorded R cases did not match and are set aside "
                      "as R numerical noise or under the owner's set-aside rules, each listed with its rule on the reference page of the name; every other recorded case matched.",
          "na": "There is no function to compare: the R entry is a help page or a method with no separate code."}
ENTRY_NV = None          # set by gen.py: callable(fstem, entry) -> exported names the entry covers that have no record (NOT VERIFIED)
ENTRY_SUPERSEDED = None  # set by gen.py: callable(fstem, entry) -> True when a fresh comparison has replaced this entry's record for every name it covers
ENTRY_LABEL = None      # set by gen.py: callable(fstem, entry) -> label key shared with the reference pages (see gen.final_labels)
NAME_LABEL = None       # set by gen.py: callable(export name) -> label key of that name (the same on every page)
NAME_DISPLAY = None     # set by gen.py: callable(export name) -> shown label of that name (includes N of M for a translation test)
R_PAGE_FOR = None       # set by gen.py: callable(R name) -> address of R's own function page, or ""
R_EXPORTS = None        # set by gen.py: callable(R name) -> exports that a help page names as the Python version of that R function


def name_show(n: str) -> str:
    return NAME_DISPLAY(n) if NAME_DISPLAY is not None else show(NAME_LABEL(n))


def show(key: str) -> str:
    return NA_LABEL if key == "na" else SP.DISPLAY[key]


def entry_show(fstem: str, e: dict, tg: list) -> str:
    """The shown label of an entry: its key's text, except that an entry that reads Measured and covers only names that read 'Measured, K cases set aside' shows that label."""
    key = entry_key(fstem, e)
    if key == "measured" and NAME_LABEL is not None and tg:
        shown = {name_show(n) for n in tg}
        if len(shown) == 1 and SP.key_of_display(next(iter(shown))) == "mk":
            return next(iter(shown))
    return show(key)


def entry_key(fstem: str, e: dict) -> str:
    if ENTRY_LABEL is not None:
        return ENTRY_LABEL(fstem, e)
    return _KEY_OF_EFF[eff(e)[0]]


THEMES = ["Distributions", "Optimisation and root finding", "Linear algebra", "Vectors, indexing and missing values", "Random numbers"]
_THEME_OF = {}
_THEME_ROWS = {
    THEMES[0]: ["qnorm", "pnorm", "dnorm", "qt", "pt", "dt", "pchisq", "qchisq", "pf / qf", "lgamma", "pbinom / dbinom / dpois / choose"],
    THEMES[1]: ["optim", "nlminb", "nlm", "uniroot", "optimize", "integrate", "numDeriv::hessian", "optimHess / numDeriv"],
    THEMES[2]: ["solve", "chol", "chol2inv(chol(A))", "qr / rankMatrix", "crossprod / tcrossprod", "outer", "kronecker", "diag",
                "det / determinant", "eigen", "cov2cor", "rbind / cbind", "rowSums / colSums / rowMeans", "model.matrix / model.frame"],
    THEMES[4]: ["set.seed / rnorm / runif / sample"],
}
for _t, _rows in _THEME_ROWS.items():
    for _r in _rows:
        _THEME_OF[_r] = _t


def theme_of(r: str) -> str:
    return _THEME_OF.get(r, THEMES[3])


def esc(s) -> str:
    return _html.escape(str(s), quote=True)


def slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def _plain(s: str) -> str:
    """Escape, then keep the page free of the word 'port' (the data says 'port of ...' in places)."""
    s = re.sub(r"\bPorts shift\b", "The Python code shifts", s)
    s = re.sub(r"\b([Aa]n? )?(?:own )?port of\b", lambda m: (m.group(0)[:-len("port of")] + "translation of"), s)
    s = re.sub(r"\bports\b", "translations", s)
    s = re.sub(r"\bported\b", "translated", s)
    s = re.sub(r"\bport\b", "translation", s)
    s = esc(s)
    return re.sub(r"\bPORT\b", "<code>PORT</code>", s)


def classify(text: str) -> str:
    """Short label for a recorded match text.  Conservative: any mention of gaps wins over 'measured'."""
    t = text.strip().lower()
    if t.startswith("not applicable"):
        return "not applicable"
    if "measured with gaps" in t:
        return "measured with gaps"
    if t.startswith("not verified"):
        return "not verified"
    if "measured within tolerance" in t or t.startswith("measured"):
        return "measured"
    raise ValueError(f"unrecognised status text: {text!r}")


_TOL = re.compile(r"\d(?:\.\d+)?e-\d+")
_GAPWORDS = re.compile(r"not implemented|not checked|not verified|\bdiffers?\b|\b[1-9]\d* fail", re.I)
_PASSES = re.compile(r"(\d+) (?:Python )?passes against (\d+) R cases")
_TEXT_FIX = [
    ("plot half only; profile computation NOT VERIFIED.",
     "the plotting step matched R in 2 of 2 recorded cases; the profile calculation that feeds the plot is recorded separately (profile: 30 of 30 cases, with profile plots listed as NOT VERIFIED), so the plot as a whole is not verified."),
    ("IRR hart cor pval 35 (relative)", "IRR hart cor pval relative gap 35 (35 means a 3500% relative difference from R's value)"),
    ("UM.RS se up to 0.10 relative", "UM.RS se relative gap up to 0.10 (10%)"),
    ("136 of 336 within 1e-4", "136 of the 334 scored cases (336 listed) within 1e-4"),
    ("R cases 336 (MORNING.md writes '336 / 339'; 2 not run in the provenance table))", "R cases 336 listed, 334 scored (MORNING.md writes '336 / 339'; 2 not run in the provenance table))"),
]
# ONE account of the fit statistics, used on the fitstats, logLik, deviance, AIC, BIC, nobs and df_residual reference pages, on Verification
# and in the fitstats entry here, so the siblings tell the same story.
FIT_STORY = ("Each of fitstats, logLik, deviance, AIC, BIC, nobs, df_residual and fitted has groups of its own in the recorded comparisons with R metafor 5.3-4: the methods comparison and the fits comparison "
             "(one group per function), and for fitstats, logLik, AIC and BIC also the comparison of predict, confint and the fit statistics on every model class; fitted also the comparison of residuals and influence. "
             "The counts are in the group lines of each page; an earlier version of this note said these names had no group result of their own, which was out of date. "
             "Besides those groups they were checked in one worked example (the REML example on the Examples pages): "
             "logLik and AIC as full-precision numbers, and the printed block (logLik, deviance, AIC, BIC, AICc) as R's rounded printed text, which matches; "
             "nobs and df_residual were not checked there. A separate R 5.3-4 cross-check on simulated data (first run against R 5.0-1 and re-run against 5.3-4 with identical results; "
             "it is not one of the recorded test reports, so it does not change any status here) compared logLik, deviance, AIC, BIC, nobs, df_residual and fitted: 72 of 73 checks match, and the one left is fitted for an "
             "rma_mv ML fit (2.9e-8 relative).")
NOBS_EXTRA = (" The same cross-check's review found nobs(..., all=True) wrong for rma_mv fits with a subset: it adds up the positions of the kept rows instead of "
              "counting them (13 kept rows of 14 give 78 instead of 13).")
_NAME_EXTRA = {
    "fitstats": " Caution: " + FIT_STORY,
    "hatvalues": " Caution: for rma.mv, the 3 December comparison builds the model with the variance components held at R's estimates, so it checks the hat matrix itself but not the estimation of those components.",
    "permutest": " Random numbers: permutest uses the code's own copy of R's generator, so a given seed reproduces R's permutations; only if you pass rng= does it use NumPy's generator, which does not match R.",
    "ranef": " Note: for an rma_mv fit, ranef hands the fit to ranef_mv, and the rma_mv cases of the comparisons are counted for ranef_mv.",
}


def eff(e: dict) -> tuple[str, str]:
    """(label, text to show).  Only ever more cautious than the recorded text; no number is changed."""
    t = e["match_with_R"]
    for a, b in _TEXT_FIX:
        t = t.replace(a, b)
    head = e["r_name"].split(" (")[0].strip()
    if head in _NAME_EXTRA:
        t += _NAME_EXTRA[head]
    m = _PASSES.search(t)
    unrec = bool(m and m.group(1) != m.group(2))
    if "2254 pass" in t and "2491" in t:
        unrec = True
    if "446 R cases" in t and ("692" in t or "689" in t):
        unrec = True            # influence family: 446 R cases against 689 or 692 passes
    low = t.strip().lower()
    if unrec and SP.NOT_RECONCILED.lower() not in low:
        if m:
            det = f"{m.group(1)} passes are recorded against {m.group(2)} R cases"
        elif "2254" in t:
            det = "2254 passes with no failures are recorded against 2491 R cases"
        else:
            det = "446 R cases are recorded against 689 or 692 passes"
        t += " " + SP.not_reconciled_sentence(det)
    notol = not _TOL.search(t) or "no cumul-only count" in t
    lab = classify(e["match_with_R"])
    # the one site rule (status_policy.RULE): any gap, failure or count that does not agree -> Partly matches R;
    # otherwise no tolerance -> Matches R, tolerance not recorded; otherwise Measured
    if lab == "measured with gaps" or (lab == "measured" and (unrec or _GAPWORDS.search(t))):
        lab = "partly"
    elif lab == "measured" and notol:
        lab = "matches"
    return lab, neutral(t, notol)


# The recorded text opens with the recorder's own short verdict ("measured with gaps: ..."). That verdict is not the site's status
# (the heading gives the status by the one rule), so the body states the same facts without status words.
_NEUTRAL = [
    (re.compile(r"^measured with gaps for (\w+) only \(([^)]*)\):"), r"For \1 only, the record lists gaps (\2):"),
    (re.compile(r"\bmeasured with gaps for (\w+):"), r"For \1 the record lists gaps:"),
    (re.compile(r"\brecorded as matching\b"), "recorded as agreeing with R"),
    (re.compile(r"^measured with gaps:"), "The record lists gaps:"),
    (re.compile(r"^measured within tolerance\b"), "The record reports agreement within tolerance"),
    (re.compile(r"\bmeasured within tolerance\b"), "agreement within tolerance is recorded"),
]
STATUS_WORDS = re.compile(r"measured with gaps|measured within tolerance|recorded as matching|record incomplete|partly matches R|matches R, tolerance not recorded", re.I)


def neutral(t: str, notol: bool) -> str:
    if notol:
        t = re.sub(r"^measured within tolerance\b", "The record reports agreement with R but gives no numerical tolerance", t)
        t = re.sub(r"\bmeasured within tolerance\b", "agreement with R is recorded, with no numerical tolerance,", t)
    for pat, rep_ in _NEUTRAL:
        t = pat.sub(rep_, t)
    return t


def load_comparison(here: Path) -> list[tuple[str, dict]]:
    out = []
    for f in sorted((here / "comparison").glob("*.json")):
        for e in json.loads(f.read_text(encoding="utf-8")):
            out.append((f.stem, e))
    return out


# -------- which reference section an R name belongs to --------------------------------------------------------------
_FILE_FALLBACK = {"sections-11-12": "Other Methods", "sections-9-10": "Extractor Functions", "sections-1-2": "Package Introduction",
                  "sections-3-4": "Plots / Figures", "sections-5-6": "Inference Methods", "sections-7-8": "Model Diagnostics"}


def section_for(e: dict, fstem: str, rd_first: dict, namemap: dict) -> str:
    head = e["r_name"].split(" (")[0].strip()
    parts = head.split(".")
    while parts:
        c = ".".join(parts)
        if c in rd_first:
            return rd_first[c]
        parts = parts[:-1]
    nn = e.get("native_name")
    if nn in namemap and namemap[nn].get("section"):
        return namemap[nn]["section"]
    if head.startswith("print."):
        return "Print Methods"
    return _FILE_FALLBACK[fstem]


_TOK = re.compile(r"[A-Za-z_]\w*(?:\.\w+)*")
# the fitstats help page also documents logLik, AIC and BIC; the data field 'native_name' lists only fitstats, deviance, nobs and df_residual
_EXTRA_TARGETS = {"fitstats": ("logLik", "AIC", "BIC")}


def ref_targets(e: dict, exports: list, namemap: dict) -> list[str]:
    """Export names whose reference page belongs to this entry (empty when there is no such page)."""
    ex = set(exports)
    found: list[str] = []
    for tok in _TOK.findall(e.get("native_name") or ""):
        base = tok.split(".")[0]
        if base in ex and base not in found:
            found.append(base)
    for n in _EXTRA_TARGETS.get(e["r_name"].split(" (")[0].strip(), ()):
        if n in ex and n not in found:
            found.append(n)
    if not found and R_EXPORTS is not None:
        found = [n for n in R_EXPORTS(e["r_name"].split(" (")[0].strip()) if n in ex]
    if not found:
        head = e["r_name"].split(" (")[0].strip()
        for n, v in namemap.items():
            if n in ex and head in v.get("r_names", []) and n not in found:
                found.append(n)
    return found


# -------- Base functions page ---------------------------------------------------------------------------------------
def base_status(s: str) -> tuple[str, str]:
    return {"confirmed": ("confirmed", "ok"), "confirmed (pattern)": ("confirmed (pattern)", "partial"),
            "unconfirmed": ("not confirmed yet", "nv")}[s]


# Wording that is more cautious than the data file (the data file is not changed): row key -> fields that replace the recorded ones.
BASE_FIX = {
    "set.seed / rnorm / runif / sample": {
        "python": "own copy of R's generator (Mersenne-Twister with R's seeding, sample(), inversion normals); NumPy only where stated in the note",
        "note": "Used by permutest (rma.uni and rma.ls: seed, then draws as R does) and by the hettest bootstrap, so a given seed reproduces R's draws. NumPy's generator is used only when permutest is given rng=, and to choose a seed when hettest is given none; those draws do not match R's."},
    "uniroot": {"note": "Translated from R's method (Brent) so that it follows R's steps. The steps (iterates) were not compared with R. extendInt is handled only in bias_tests.uniroot_ext. Not scipy.brentq."},
    "optimize": {"note": "Not scipy.optimize.minimize_scalar; translated from R's Brent_fmin. The steps (iterates) were not compared with R."},
    "rank": {"note": "Returns 1-based ranks (like R). Missing values: R's rank() default is na.last=TRUE, which gives an NA the last rank (rank(c(3, NA, 1)) is 2 3 1); na.last=\"keep\" keeps it NA. scipy rankdata propagates NaN in recent SciPy, which is neither. How the Python code handles a missing value in a rank was not checked against R."},
    "rowSums / colSums / rowMeans": {"status": "unconfirmed",
        "note": "axis=1 is rows; NaN propagates like R with na.rm=FALSE. Only .sum(axis=1) is at the cited line (_glmm.py:176); the line does not call np.any or np.mean, so those uses are not confirmed there."},
}


def base_rows(here: Path) -> list[dict]:
    # this site names Python and R only: the test folder of the other version is described, not named
    rows = json.loads((here / "base-functions.json").read_text(encoding="utf-8").replace(" (Metafor.jl test/port/oracle_basefn)", " (a recorded test of R's base functions)"))
    return [{**r, **BASE_FIX.get(r["r"], {})} for r in rows]


def base_page(here: Path) -> str:
    rows = base_rows(here)
    n = len(rows)
    cnt = {k: sum(1 for r in rows if base_status(r["status"])[0] == k) for k in BASE_ALLOWED}
    intro = (
        '<p class="small">This page is for developers and auditors; you do not need it to use metafor.</p>'
        f"<p>R's own functions (<code>qnorm</code>, <code>optim</code>, <code>solve</code> and so on) are not available in Python. "
        f"metafor for Python therefore calls a Python function instead. In most rows below that is a function that already exists in "
        f"NumPy or SciPy, so R's own code is not copied. Where the result depends on the exact steps R takes (the root finder "
        f"<code>uniroot</code>, the one-dimensional minimiser <code>optimize</code> and R's random numbers), the code has its own "
        f"translation of the R method. The table lists {n} rows, grouped by theme.</p>"
        "<p>Three kinds of difference matter most for users:</p><ul>"
        "<li><strong>Index start.</strong> R counts from 1; Python counts from 0. Rows such as <code>which.min</code> and "
        "<code>seq_len</code> return 0-based positions.</li>"
        "<li><strong>Missing values (NA).</strong> Python has no separate NA for whole numbers or logical values. The code stores a missing "
        "value as NaN, and NA and NaN are not told apart.</li>"
        "<li><strong>Random numbers.</strong> The code carries its own copy of R's generator, which reproduces R's <code>set.seed</code> streams. "
        "It is used by <code>permutest</code> (for <code>rma.uni</code> and <code>rma.ls</code>), by the bootstrap in <code>hettest</code>, by the envelope of <code>qqnorm</code> and by the random subsets of <code>gosh</code>. "
        "NumPy's generator is used in only two places: when you pass <code>rng=</code> to <code>permutest</code> (those draws do not match R), and to pick a seed when you give <code>hettest</code> none. "
        "Both of those last two equal R's output on fresh cases with the same seed. See the last theme.</li></ul>"
        "<p>Minimisers differ too: <code>optim</code>, <code>nlminb</code> and <code>nlm</code> are replaced by SciPy or by the code's own "
        "minimiser, so estimates agree only up to the optimiser's tolerance and the iteration paths differ.</p>"
        f'<p class="note"><strong>How to read the last column.</strong> <em>confirmed</em> ({cnt["confirmed"]} rows): the project\'s search of the '
        f'source code found the call. <em>confirmed (pattern)</em> ({cnt["confirmed (pattern)"]} row): there is no single function; '
        f'the code uses loops and list comprehensions. <em>not confirmed yet</em> ({cnt["not confirmed yet"]} rows): the search did not '
        "find a clear counterpart, so the entry is a lead, not a fact. These rows describe what the code calls; they say nothing about "
        "whether results match R (see Compared with R for that).</p>")
    out = ["---\norphan: true\n---\n", "# Base functions\n", raw(intro)]
    for t in THEMES:
        sel = [r for r in rows if theme_of(r["r"]) == t]
        if not sel:
            continue
        out.append(f"## {t}\n")
        h = ['<table class="ref base"><thead><tr><th>R base function</th><th>Python function the code uses</th><th>What differs</th>'
             "<th>Status</th></tr></thead><tbody>"]
        for r in sel:
            lab, cls = base_status(r["status"])
            where = f'<br><span class="small">In the source: <code>{esc(r["where"])}</code></span>' if r["where"] else ""
            h.append(f'<tr id="b-{slug(r["r"])}"><td><code>{esc(r["r"])}</code></td><td>{_plain(r["python"])}{where}</td>'
                     f'<td>{_plain(r["note"])}</td><td><span class="badge {cls}">{esc(lab)}</span></td></tr>')
        h.append("</tbody></table>")
        out.append(raw("\n".join(h)))
    return "\n".join(out)


def raw(h: str) -> str:
    assert "```" not in h
    return "```{raw} html\n" + h.strip("\n") + "\n```\n"


# -------- Compared with R page --------------------------------------------------------------------------------------
def _renames(e: dict) -> str:
    rn = e.get("argument_renames") or []
    if not rn:
        return "none (same argument names)" if e.get("native_name") else "none"
    return "; ".join(f"<code>{esc(a)}</code> is <code>{esc(b)}</code> here" for a, b in rn)


def card_id(e: dict, seen: dict) -> str:
    base = "c-" + slug(e["r_name"].split(" (")[0])
    seen[base] = seen.get(base, 0) + 1
    return base if seen[base] == 1 else f"{base}-{seen[base]}"


def compare_page(here: Path, exports: list, stems: dict, namemap: dict, pkg: dict) -> str:
    items = load_comparison(here)
    secs = [s["title"] for s in pkg["sections"]]
    rd_first = pkg["rd_first_section"]
    by_sec: dict[str, list] = {s: [] for s in secs}
    seen: dict[str, int] = {}
    fstem_of: dict = {}
    for fstem, e in items:
        cid_ = card_id(e, seen)
        fstem_of[cid_] = fstem
        by_sec[section_for(e, fstem, rd_first, namemap)].append((cid_, e))
    cnt = {k: 0 for k in ("measured", "matches", "partly", "nv", "na")}
    for _f, e in items:
        cnt[entry_key(_f, e)] += 1
    intro = (
        f"<p>One entry for most R metafor functions or help topics ({len(items)} entries; a few, such as plain <code>rma</code> and <code>profile.rma</code>, have no entry of their own and their reference pages use the label of their group), grouped in the {len(secs)} sections of R metafor's "
        "reference index. Each entry gives the R name, the name used here, renamed arguments, how the returned result differs, "
        "differences in behaviour, and the status of the comparison with R. Every status is worked out by the one site rule (see Verification) from the project's recorded "
        "comparison data; nothing is added. " + esc(SP.RULE) + " The Reference index counts group results per exported name, so its counts are not the same as the counts of entries here.</p>"
        "<p><strong>Status labels.</strong> The same one rule gives the status on every page of this site. Each exported name has one status, the same on its reference page, on Verification and here; "
        "a function in a group carries the weakest status of the group's members. An entry that covers several exported names shows the weakest of their statuses in its heading, "
        "and each name's own status next to its link under <em>Name here</em>. The text under <em>What was recorded</em> states what the record says; it is not a status.</p><ul>"
        + "".join(f'<li><span class="badge {_CLASS[k]}">{esc(show(k))}</span> ({cnt[k]}): {esc(_GLOSS[k])}</li>' for k in ("measured", "matches", "partly", "nv", "na")) + "</ul>"
        '<p class="note">Most counts are for a whole group of functions that were tested together, not for one function alone. The '
        "recorded text under <em>What was recorded</em> says which group a count belongs to. An entry marked <em>not confirmed yet</em> "
        "has a record that the project has not finished checking.</p>"
        '<p>Each entry links to its reference page where one exists. There is no search box: use the section list below or your '
        "browser's find.</p>"
        "<p><strong>Differences that apply to many functions.</strong></p><ul>"
        "<li><strong>Missing values (na_action).</strong> In R, how studies with missing values are handled is set with <code>options(na.action = ...)</code>. "
        "In Python it is a module option: <code>metafor.set_na_action(&quot;na.exclude&quot;)</code> sets it (and returns the old value, as <code>options()</code> does) and "
        "<code>metafor.get_na_action()</code> reads it; the default is <code>&quot;na.omit&quot;</code>. <code>rma</code>, <code>rma_uni</code>, <code>rma_mh</code>, <code>rma_peto</code>, "
        "<code>rma_mv</code> and <code>rma_glmm</code> read the option. <code>na_action</code> is no longer a working argument of these functions: as in R, where it would fall into <code>...</code>, "
        "it is disregarded with the warning &quot;Extra argument (&#x27;na.action&#x27;) disregarded.&quot; The value in force at fit time is stored on the fit and is the default of the diagnostics, "
        "many of which keep an <code>na_action</code> keyword that overrides it for one call. <code>forest()</code> reads the option when it is called: with <code>&quot;na.pass&quot;</code> "
        "it keeps a row for each study with missing values (checked on a six-study example with one missing estimate: rows 1 to 6, against 1 to 5 under <code>&quot;na.omit&quot;</code>).</li>"
        "<li><strong>Digits of the axis labels (forest, funnel and the cumulative plots).</strong> R drops trailing zeros from axis labels only when <code>digits</code> is an R integer "
        "(<code>2L</code> gives -1, -0.5, 0) and keeps them when it is a double (<code>digits=2</code> gives -1.00, -0.50, 0.00). Python makes the same distinction. The default is an R-style integer 2, "
        "so the default labels are those of R. A plain Python int that you pass (<code>digits=1</code>) is read as an R double, as when an R user types <code>digits=1</code>, and the zeros are kept "
        "(-1.0, -0.5, 0.0). To get R&#x27;s <code>1L</code>, pass a NumPy integer such as <code>numpy.int32(1)</code>. Only the axis labels are affected, not the annotations. "
        "This is a change of behaviour for calls that pass <code>digits</code> as a plain int: earlier builds of the Python version did not make the distinction.</li>"
        "<li><strong>Known numerical difference: an uncentred year moderator.</strong> For the BCG data with <code>mods = ~ ablat + year</code> (year about 1948 to 1980, not centred), the weighted "
        "cross-product matrix of the model, X&#x27;WX, is ill-conditioned in every tool: its condition number is about 2.8e11 with fixed-effect weights and 2.2e11 with REML weights (the model matrix X itself: 4.96e5). Results then differ from R by about 1e-10 in relative terms, "
        "which is just above the tolerance used for most comparisons: 1.0e-10 to 1.8e-10 on the polygon of the forest plot, up to 9.1e-10 on the p-value of the Q-test, and up to 6.4e-9 in absolute terms "
        "on the influence diagnostics. The tolerance was not changed, and these cases are counted as differences. Centring year (for example <code>year - 1970</code>) removes the ill-conditioning and is the advice for R too. "
        "An independent check against an exact reference computed with 100 digits (4 December) found that, for fixed-effect and DL fits, Python is closer to the exact values than R on predictions, confidence-interval bounds and hat values: "
        "the largest relative error is 3.4e-10 for R and 3.6e-12 for Python on the predictions, and 1.9e-9 for R and 1.6e-11 for Python on the upper confidence bounds. "
        "This does not extend to REML fits: there R is the nearest to the exact values on the coefficients and the variances. Python itself carries errors of up to about 2e-10 on bounds that are close to zero.</li>"
        "<li><strong>Known difference from R&#x27;s default output: the Wald-type heterogeneity test of <code>rma_glmm</code> with <code>model=&quot;CM.EL&quot;</code>.</strong> "
        "For the BCG data R prints 268.45 by default and Python returns 163.0895. An independent check (4 December) found that the R value is a fault in R, which Python does not copy: R takes the statistic from a numerical Hessian (numDeriv), "
        "and with metafor&#x27;s setting <code>r=16</code> the step is about 5e-8 for coefficients near zero, which is too small. R&#x27;s value changes with the order of the studies (from 177.6 to 275.0). "
        "The exact value is 163.0895; R with <code>control=list(hessianCtrl=list(r=4))</code> gives 163.0902 and with <code>r=2</code> gives 163.0895. Where this statistic is compared, Python is compared with R at <code>r=4</code>; "
        "against R&#x27;s default output the case is counted as a difference.</li></ul>"
        '<p class="small">For developers and auditors: <a href="base-functions.html">R base functions and what the Python code calls instead</a> '
        "(not needed to use metafor).</p>")
    idx = ['<ul class="toc-list">' + "\n".join(
        f'<li><a href="#{slug(s)}">{esc(s)}</a> ({len(by_sec[s])})</li>' for s in secs) + "</ul>"]
    out = ["---\norphan: true\n---\n", "# Compared with R\n", raw(intro + "\n".join(idx))]
    for s in secs:
        out.append(f"## {s}\n")
        ent = by_sec[s]
        if not ent:
            out.append(raw('<p class="note">No entries in this section.</p>'))
            continue
        out.append(raw("<p class=\"small\">Entries in this section:</p><p class=\"anchors\">" + " &middot; ".join(
            f'<a href="#{cid}"><code>{esc(e["r_name"].split(" (")[0])}</code></a>' for cid, e in ent) + "</p>"))
        for cid, e in ent:
            rec = eff(e)[1]
            lab = entry_key(fstem_of[cid], e)
            tg = ref_targets(e, exports, namemap)
            _nat = (e.get("native_name") or "").strip()
            later = [n for n in tg if R_EXPORTS is not None and n in R_EXPORTS(e["r_name"].split(" (")[0].strip())
                     and n not in _TOK.findall(_nat)]
            here_name = (f'<code>{esc(_nat)}</code>' if _nat and _nat != "(none)" else
                         ("none when this record was written; now " + ", ".join(f"<code>{esc(n)}</code>" for n in later)) if later else "none (no function of this name here)")
            if tg:
                here_name += " &rarr; reference: " + ", ".join(
                    f'<a href="reference/{esc(stems[n])}.html"><code>{esc(n)}</code></a>'
                    + (f' <span class="badge {_CLASS[NAME_LABEL(n)]}" data-name="{esc(n)}">{esc(name_show(n))}</span>' if NAME_LABEL else "")
                    for n in tg)
            upd = (f'<dt>Update</dt><dd>This record was written before {", ".join(f"<code>{esc(n)}</code>" for n in later)} '
                   f'{"was" if len(later) == 1 else "were"} added, so where it says there is no Python version it is out of date. '
                   f'{"It is" if len(later) == 1 else "They are"} the Python version of this R function now; the status of each is shown next to its link under Name here.</dd>\n') if later else ""
            beh = e.get("behaviour_differences") or []
            behh = "<ul>" + "".join(f"<li>{_plain(b)}</li>" for b in beh) + "</ul>" if beh else "none recorded"
            conf = ('' if e["status"] == "confirmed" else ' <span class="badge nv">not confirmed yet</span>')
            own_nv = _KEY_OF_EFF[eff(e)[0]] in ("nv", "na")
            # the heading shows the status of each exported name the entry covers (the same label as on that name's reference page);
            # when the names differ, one badge per label, weakest first, each with its names.  An entry with no record of its own shows that.
            by_lab: dict = {}
            if NAME_LABEL is not None and not own_nv:
                for n in tg:
                    by_lab.setdefault(name_show(n), []).append(n)
            if len(by_lab) > 1:
                hbadges = " ".join(f'<span class="badge {_CLASS[SP.key_of_display(k)]}">{esc(k)}</span> <span class="small">({esc(", ".join(by_lab[k]))})</span>'
                                   for k in sorted(by_lab, key=lambda k: SP.ORDER[SP.key_of_display(k)]))
            else:
                _hs = entry_show(fstem_of[cid], e, tg if not own_nv else [])
                hbadges = f'<span class="badge {_CLASS[SP.key_of_display(_hs) or lab]}">{esc(_hs)}</span>'
            own_note = (' <span class="small">This R function itself has no comparison with R on record. The status next to each Python name above is that '
                        "function's own status, which comes from its own record (a recorded group comparison or a translation test).</span>") if (own_nv and tg and lab == "nv"
                                                                                                         and NAME_LABEL is not None and any(NAME_LABEL(n) != "nv" for n in tg)) else ""
            sup_note = (' <span class="small">This text records the 27 November comparison. For every Python name this entry covers, a comparison with R 5.3-4 made on 3 December 2026 '
                        'has replaced it; the status shown here comes from that comparison (see Verification).</span>') if (ENTRY_SUPERSEDED is not None and ENTRY_SUPERSEDED(fstem_of[cid], e)) else ""
            rech = f'<dt>What was recorded</dt><dd>{_plain(rec)}{own_note}{sup_note}</dd>\n'
            wh = f'<dt>In the source</dt><dd><code>{esc(e["where"])}</code></dd>\n' if e.get("where") else ""
            _rp = R_PAGE_FOR(e["r_name"].split(" (")[0].strip()) if R_PAGE_FOR is not None else ""
            if _rp:
                wh = f'<dt>R page</dt><dd><a href="{esc(_rp)}">R metafor: <code>{esc(e["r_name"].split(" (")[0].strip())}</code></a></dd>\n' + wh
            out.append(raw(
                f'<article class="cmp" id="{cid}">\n<h3><code>{esc(e["r_name"])}</code> '
                f'{hbadges}{conf}</h3>\n<dl class="ev">\n'
                f'<dt>Name here</dt><dd>{here_name}</dd>\n{upd}<dt>Argument renames</dt><dd>{_renames(e)}</dd>\n'
                f'<dt>How results differ</dt><dd>{_plain(e["returns_difference"])}</dd>\n'
                f'<dt>Behaviour differences</dt><dd>{behh}</dd>\n{rech}{wh}</dl>\n</article>'))
    return "\n".join(out)


# -------- hooks -----------------------------------------------------------------------------------------------------
def build(write, src: Path, here: Path, exports: list, stems: dict, namemap: dict, pkg: dict) -> None:
    write(src / "base-functions.md", base_page(here))
    write(src / "compared-with-r.md", compare_page(here, exports, stems, namemap, pkg))


_STRIP = re.compile(r"<pre\b.*?</pre>|<code\b.*?</code>|<script\b.*?</script>|<style\b.*?</style>|<[^>]+>", re.S)
_JARGON = re.compile(r"\b[WS][1-6]\b|MORNING|W\d-REPORT|PROVENANCE-|\blanes?\b|\bthe lead\b|planning/|\bm2/|development streams?|\b[Oo]racle\b")


def check(root: Path, here: Path, exports: list, stems: dict, namemap: dict) -> list[str]:
    """Return a list of problems (empty when all rules hold).  root is the built html folder."""
    bad: list[str] = []
    bf, cf = root / "base-functions.html", root / "compared-with-r.html"
    for f in (bf, cf):
        if not f.exists():
            bad.append(f"{f.name}: page missing")
    if bad:
        return bad
    for f in (bf, cf):
        txt = _html.unescape(_STRIP.sub(" ", f.read_text(encoding="utf-8")))
        if re.search(r"(?<![A-Za-z])ports?(?![A-Za-z])|(?<![A-Za-z])ported", txt, re.I):
            bad.append(f"{f.name}: the word 'port' in page text")
        m = _JARGON.search(txt)
        if m:
            bad.append(f"{f.name}: internal jargon {m.group(0)!r}")
    # base functions: one row per entry, status is one of the allowed labels and matches the data
    rows = base_rows(here)
    t = bf.read_text(encoding="utf-8")
    got = re.findall(r"<tr id=\"b-[^\"]*\">.*?<span class=\"badge [a-z]+\">([^<]*)</span></td></tr>", t, re.S)
    if len(got) != len(rows):
        bad.append(f"base-functions: {len(got)} rows on the page, {len(rows)} in the data")
    rows = [r for th in THEMES for r in rows if theme_of(r["r"]) == th]      # the page lists rows grouped by theme
    for lab, r in zip(got, rows):
        if lab not in BASE_ALLOWED or lab != base_status(r["status"])[0]:
            bad.append(f"base-functions: {r['r']}: status {lab!r} not allowed or not the data's")
    # compared with R
    items = load_comparison(here)
    t = cf.read_text(encoding="utf-8")
    cards = re.findall(r'<article class="cmp" id="([^"]+)">(.*?)</article>', t, re.S)
    if len(cards) != len(items):
        bad.append(f"compared-with-r: {len(cards)} entries on the page, {len(items)} in the data")
    ids = [c[0] for c in cards]
    if len(set(ids)) != len(ids):
        bad.append("compared-with-r: duplicate entry ids")
    seen: dict[str, int] = {}
    by_id = {}
    fstem_by_id = {}
    for _f, e in items:                                                      # ids are assigned in data order; the page groups by section
        _c = card_id(e, seen)
        by_id[_c], fstem_by_id[_c] = e, _f
    for cid, body in cards:
        e = by_id.get(cid)
        if e is None:
            bad.append(f"compared-with-r: unknown entry id {cid}")
            continue
        labs = re.findall(r'<h3>.*?<span class="badge [a-z]+">([^<]*)</span>', body, re.S)
        want = entry_show(fstem_by_id[cid], e, ref_targets(e, exports, namemap) if _KEY_OF_EFF[eff(e)[0]] not in ("nv", "na") else [])
        if not labs or not (labs[0] in ALLOWED or SP.is_label(labs[0])) or labs[0] != want:
            bad.append(f"compared-with-r: {e['r_name']}: status {labs[:1]} is not the allowed label {want!r}")
        rec_dd = re.search(r"<dt>What was recorded</dt><dd>(.*?)</dd>", body, re.S)
        if rec_dd and STATUS_WORDS.search(_html.unescape(re.sub(r'<span class="small">.*?</span>', "", rec_dd.group(1), flags=re.S))):
            bad.append(f"compared-with-r: {e['r_name']}: the recorded text uses a status phrase ({STATUS_WORDS.search(_html.unescape(rec_dd.group(1))).group(0)!r})")
        for n in ref_targets(e, exports, namemap):
            nb = re.search(r'<span class="badge [a-z]+" data-name="' + re.escape(n) + r'">([^<]*)</span>', body)
            pg = root / "reference" / f"{stems[n]}.html"
            if not nb:
                bad.append(f"compared-with-r: {e['r_name']}: no status shown for {n} under Name here")
            elif pg.exists() and f"<strong>{nb.group(1)}.</strong>" not in pg.read_text(encoding="utf-8") and not (nb.group(1) == SP.DISPLAY["nv"] and "NOT VERIFIED against R" in pg.read_text(encoding="utf-8")):
                bad.append(f"compared-with-r: {e['r_name']}: {n} is shown as {nb.group(1)!r}, not the status on its reference page")
            href = f'href="reference/{stems[n]}.html"'
            if href not in body:
                bad.append(f"compared-with-r: {e['r_name']}: no link to reference page {stems[n]}.html")
            if not (root / "reference" / f"{stems[n]}.html").exists():
                bad.append(f"compared-with-r: {e['r_name']}: reference page {stems[n]}.html missing")
    return bad
