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
ALLOWED = tuple(SP.DISPLAY[k] for k in ("measured", "gaps", "recorded", "nv")) + (NA_LABEL,)
BASE_ALLOWED = ("confirmed", "confirmed (pattern)", "not confirmed yet")
_KEY_OF_EFF = {"measured": "measured", "measured with gaps": "gaps", "recorded as matching": "recorded", "not verified": "nv", "not applicable": "na"}
_CLASS = {**SP.CSS, "na": "partial"}
_GLOSS = {**SP.GLOSS, "na": "There is no function to compare: the R entry is a help page or a method with no separate code."}
ENTRY_LABEL = None      # set by gen.py: callable(fstem, entry) -> label key shared with the reference pages (see gen.final_labels)


def show(key: str) -> str:
    return NA_LABEL if key == "na" else SP.DISPLAY[key]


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
_PASSES = re.compile(r"(\d+) (?:Python )?passes against (\d+) R cases")
_TEXT_FIX = [
    ("plot half only; profile computation NOT VERIFIED.",
     "the plotting step matched R in 2 of 2 recorded cases; the profile calculation that feeds the plot is recorded separately (profile: 30 of 30 cases, with profile plots listed as NOT VERIFIED), so the plot as a whole is not verified."),
    ("IRR hart cor pval 35 (relative)", "IRR hart cor pval relative gap 35 (35 means a 3500% relative difference from R's value)"),
    ("UM.RS se up to 0.10 relative", "UM.RS se relative gap up to 0.10 (10%)"),
    ("136 of 336 within 1e-4", "136 of the 334 scored cases (336 listed) within 1e-4"),
    ("R cases 336 (MORNING.md writes '336 / 339'; 2 not run in the provenance table))", "R cases 336 listed, 334 scored (MORNING.md writes '336 / 339'; 2 not run in the provenance table))"),
]
_NAME_EXTRA = {
    "fitstats": " Caution: logLik and AIC were checked against R in one worked example only (the REML example), not in the recorded test reports.",
    "hatvalues": " Caution: the records disagree for rma.mv, so a match with R for rma.mv hatvalues is not established.",
    "permutest": " Random numbers: permutest uses the code's own copy of R's generator, so a given seed reproduces R's permutations; only if you pass rng= does it use NumPy's generator, which does not match R.",
    "ranef": " Caution: the records disagree about ranef for rma.mv, so a match with R for rma.mv ranef is not established.",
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
    if notol:
        t = t.replace("measured within tolerance", "recorded as matching R; tolerance not recorded")
    lab = classify(e["match_with_R"])
    if lab in ("measured", "measured with gaps") and unrec:
        lab = "recorded as matching"
        if t.lower().startswith("measured with gaps:"):
            t = "Recorded as matching R, with gaps (" + SP.NOT_RECONCILED.lower() + "):" + t[len("measured with gaps:"):]
    if lab == "measured" and notol:
        lab = "recorded as matching"
    return lab, t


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


def ref_targets(e: dict, exports: list, namemap: dict) -> list[str]:
    """Export names whose reference page belongs to this entry (empty when there is no such page)."""
    ex = set(exports)
    found: list[str] = []
    for tok in _TOK.findall(e.get("native_name") or ""):
        base = tok.split(".")[0]
        if base in ex and base not in found:
            found.append(base)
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
    "uniroot": {"note": "Translated from R's method (Brent) so that it follows R's steps. The steps (iterates) were not compared with R. extendInt is handled only in w4_bias.uniroot_ext. Not scipy.brentq."},
    "optimize": {"note": "Not scipy.optimize.minimize_scalar; translated from R's Brent_fmin. The steps (iterates) were not compared with R."},
    "rank": {"note": "Returns 1-based ranks (like R). Missing values: R's rank() default is na.last=\"keep\" (an NA stays NA); scipy rankdata propagates NaN in recent SciPy. Other na.last settings were not checked."},
    "rowSums / colSums / rowMeans": {"status": "unconfirmed",
        "note": "axis=1 is rows; NaN propagates like R with na.rm=FALSE. Only .sum(axis=1) is at the cited line (_glmm.py:176); the line does not call np.any or np.mean, so those uses are not confirmed there."},
}


def base_rows(here: Path) -> list[dict]:
    rows = json.loads((here / "base-functions.json").read_text(encoding="utf-8"))
    return [{**r, **BASE_FIX.get(r["r"], {})} for r in rows]


def base_page(here: Path) -> str:
    rows = base_rows(here)
    n = len(rows)
    cnt = {k: sum(1 for r in rows if base_status(r["status"])[0] == k) for k in BASE_ALLOWED}
    intro = (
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
        "It is used by <code>permutest</code> (for <code>rma.uni</code> and <code>rma.ls</code>) and by the bootstrap in <code>hettest</code>. "
        "NumPy's generator is used in only two places: when you pass <code>rng=</code> to <code>permutest</code> (those draws do not match R), and to pick a seed when you give <code>hettest</code> none. "
        "The envelope of <code>qqnorm</code> and the random subsets of <code>gosh</code> are not implemented. See the last theme.</li></ul>"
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
    cnt = {k: 0 for k in ("measured", "gaps", "recorded", "nv", "na")}
    for _f, e in items:
        cnt[entry_key(_f, e)] += 1
    intro = (
        f"<p>One entry for most R metafor functions or help topics ({len(items)} entries; a few, such as plain <code>rma</code> and <code>profile.rma</code>, have no entry of their own and their reference pages use the label of their group), grouped in the {len(secs)} sections of R metafor's "
        "reference index. Each entry gives the R name, the name used here, renamed arguments, how the returned result differs, "
        "differences in behaviour, and the status of the comparison with R. Every status is worked out by the one site rule (see Verification) from the project's recorded "
        "comparison data; nothing is added. The Reference index counts group results per exported name, so its counts are not the same as the counts of entries here.</p>"
        "<p><strong>Status labels.</strong> The same one rule gives the status on every page of this site; a function in a group, or an entry joined to that group, carries the weakest status of the members, so a function never has two different labels.</p><ul>"
        + "".join(f'<li><span class="badge {_CLASS[k]}">{esc(show(k))}</span> ({cnt[k]}): {esc(_GLOSS[k])}</li>' for k in ("measured", "gaps", "recorded", "nv", "na")) + "</ul>"
        '<p class="note">Most counts are for a whole group of functions that were tested together, not for one function alone. The '
        "recorded text under <em>What was recorded</em> says which group a count belongs to. An entry marked <em>not confirmed yet</em> "
        "has a record that the project has not finished checking.</p>"
        '<p>Each entry links to its reference page where one exists. There is no search box: use the section list below or your '
        "browser's find.</p>")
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
            here_name = (f'<code>{esc(e["native_name"])}</code>' if e.get("native_name") else "none (no function of this name here)")
            if tg:
                here_name += " &rarr; reference: " + ", ".join(f'<a href="reference/{esc(stems[n])}.html"><code>{esc(n)}</code></a>' for n in tg)
            beh = e.get("behaviour_differences") or []
            behh = "<ul>" + "".join(f"<li>{_plain(b)}</li>" for b in beh) + "</ul>" if beh else "none recorded"
            conf = ('' if e["status"] == "confirmed" else ' <span class="badge nv">not confirmed yet</span>')
            weaker = _KEY_OF_EFF[eff(e)[0]] != lab
            rech = (f'<dt>What was recorded</dt><dd>{_plain(rec)}'
                    + (' <span class="small">(The status above is the weakest in the group this entry belongs to, so it can be weaker than this sentence.)</span>' if weaker else "")
                    + '</dd>\n')
            wh = f'<dt>In the source</dt><dd><code>{esc(e["where"])}</code></dd>\n' if e.get("where") else ""
            out.append(raw(
                f'<article class="cmp" id="{cid}">\n<h3><code>{esc(e["r_name"])}</code> '
                f'<span class="badge {_CLASS[lab]}">{esc(show(lab))}</span>{conf}</h3>\n<dl class="ev">\n'
                f'<dt>Name here</dt><dd>{here_name}</dd>\n<dt>Argument renames</dt><dd>{_renames(e)}</dd>\n'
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
        want = show(entry_key(fstem_by_id[cid], e))
        if not labs or labs[0] not in ALLOWED or labs[0] != want:
            bad.append(f"compared-with-r: {e['r_name']}: status {labs[:1]} is not the allowed label {want!r}")
        for n in ref_targets(e, exports, namemap):
            href = f'href="reference/{stems[n]}.html"'
            if href not in body:
                bad.append(f"compared-with-r: {e['r_name']}: no link to reference page {stems[n]}.html")
            if not (root / "reference" / f"{stems[n]}.html").exists():
                bad.append(f"compared-with-r: {e['r_name']}: reference page {stems[n]}.html missing")
    return bad
