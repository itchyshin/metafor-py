"""Analysis examples, function map, features and R parity, tips and cheat sheet for the metafor-py site.

Used by gen.py (build, once) and check.py (check, once).

Everything on these pages is generated from the shared content folder (CONTENT_SRC) at build time:
  * sync() copies that folder to docs-port/content/ and re-runs its small generator scripts there (they only
    read the saved JSON results and the saved export lists; no R, Python-package or Julia run is needed), so every
    number in the tables is computed from the JSON files, never typed here;
  * the page text is the shared draft text; this module only splits it into sections, turns the R, Python and Julia
    code blocks into tabs, and adds the licence notice.
Nothing is copied from the R project wiki.  No dataset rows are shown, only results.
"""
from __future__ import annotations

import html as _html
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import public_wording as PT   # Python-site wording that must be true for a public reader (install steps, data sets)

CONTENT_SRC = Path(os.environ["METAFOR_CONTENT_SHARED"]).expanduser() if "METAFOR_CONTENT_SHARED" in os.environ else (
    Path(os.environ.get("METAFOR_WORK", "~/metafor-work")).expanduser() / "content-shared"
)
PARTS = ("analyses-a", "analyses-b", "analyses-c", "analyses-d", "diagram-tips-features")
WAVES = ("mirror-wave1", "mirror-wave2")   # the mirrored pages, in the order of their ledgers
EXTRA_PARTS = WAVES + ("match-r",)   # the pages written after the first eleven analyses, and the "How closely we match R" page

LANGS = [("py", "Python", "python"), ("r", "R", "r")]   # this site shows Python first, R second (the reference); the Julia version has its own site
ROOT_SPLIT = ("tips.md", "cheatsheet.md", "parity-table.md", "diagram.md")   # root-page sources in diagram-tips-features split by audience.py
LEDGERS = Path(os.environ.get("METAFOR_LEDGERS", "~/Dropbox/Github Local/metafor-py/planning/overnight")).expanduser()   # recounted ledgers (LEDGER-RECOUNT.md)
ANALYSES = [  # slug, source part, name of the page fragment
    ("p1-bcg-metaregression", "analyses-a", "page-p1-bcg-metaregression.md"),
    ("p2-ee-vs-re-smd", "analyses-a", "page-p2-ee-vs-re-smd.md"),
    ("p3-tau2-estimators", "analyses-a", "page-p3-tau2-estimators.md"),
    ("p4-knha-prediction", "analyses-a", "page-p4-knha-prediction.md"),
    ("binary", "analyses-b", "binary/page.md"),
    ("multilevel", "analyses-b", "multilevel/page.md"),
    ("multilevel-vcalc", "analyses-d", "multilevel-vcalc/page.md"),
    ("multivariate", "analyses-b", "multivariate/page.md"),
    ("heterogeneity", "analyses-c", "heterogeneity/page.md"),
    ("pubbias", "analyses-c", "pubbias/page-pubbias.md"),
    ("influence", "analyses-c", "influence/page-influence.md"),
]
# images the page fragments point at (relative to the fragment), copied next to the built page
IMAGES = {"pubbias": "img/*.png", "influence": "influence-plot-*.png"}
SECTIONS = ["Description", "Steps", "Results", "Compared with R", "How to read it"]
SECTION_IDS = [re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-") for s in SECTIONS]
PAGES = {"function-map": "Function map", "features": "Features and R parity", "tips": "Tips", "cheat-sheet": "Python cheat sheet"}

GPL = ('<p class="note">metafor for Python is translated from R metafor by <strong>Wolfgang Viechtbauer</strong> (metafor 5.3-4, '
       "Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the "
       "ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. "
       "No dataset rows are shown, only results.</p>")


def esc(s) -> str:
    return _html.escape(str(s), quote=True)


def raw(h: str) -> str:
    assert "```" not in h
    return "```{raw} html\n" + h.strip("\n") + "\n```\n"


# ---------------------------------------------------------------------------- content folder
def sync(here: Path) -> Path:
    """Copy the shared content folder in (when it exists) and rebuild the generated fragments from the JSON files."""
    dst = here / "content"
    if CONTENT_SRC.exists():
        for p in PARTS:
            if (dst / p).exists():
                shutil.rmtree(dst / p)
            shutil.copytree(CONTENT_SRC / p, dst / p, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    for p in PARTS:
        if not (dst / p).exists():
            raise SystemExit(f"content folder {dst / p} missing and {CONTENT_SRC} not found")
    # the mirrored pages and the "How closely we match R" page: page text, figures and saved results (scripts stay behind)
    if CONTENT_SRC.exists():
        for p in EXTRA_PARTS:
            if (dst / p).exists():
                shutil.rmtree(dst / p)
            shutil.copytree(CONTENT_SRC / p, dst / p, ignore=shutil.ignore_patterns(
                "__pycache__", "*.pyc", "*.R", "*.py", "*.jl", "*.sh", "*.csv", "_env", "_tools", "_common", "CHECK-RESULTS.json"))
    for p in EXTRA_PARTS:
        if not (dst / p).exists():
            raise SystemExit(f"content folder {dst / p} missing and {CONTENT_SRC} not found")

    def run(cmd, cwd):
        subprocess.run([sys.executable] + cmd, cwd=cwd, check=True, stdout=subprocess.DEVNULL)

    run(["build_all.py"], dst / "analyses-a")
    run(["build_pages.py"], dst / "analyses-b")
    run(["build_page.py"], dst / "analyses-d")
    run(["build_pages.py"], dst / "analyses-c" / "heterogeneity")
    run(["build_pubbias.py"], dst / "analyses-c" / "pubbias")
    run(["build_influence.py"], dst / "analyses-c" / "influence")
    run(["build_outputs.py"], dst / "diagram-tips-features")
    run(["build_tips_md.py"], dst / "diagram-tips-features")
    if CONTENT_SRC.exists():
        # the three-way comparison page: rebuilt in the copy, from the recounted ledgers when they are available
        gen_match = CONTENT_SRC / "match-r" / "build_page.py"
        if gen_match.exists():
            shutil.copy2(gen_match, dst / "match-r" / "build_page.py")
            for lang in ("python", "julia"):
                if (LEDGERS / f"LEDGER-{lang}.csv").exists():
                    shutil.copy2(LEDGERS / f"LEDGER-{lang}.csv", dst / "match-r" / f"LEDGER-{lang}.csv")
            run(["build_page.py"], dst / "match-r")
            (dst / "match-r" / "build_page.py").unlink()
        # one source, two sites: every shared page is filtered to Python + R (page.python.md next to page.md in the copy);
        # --strict fails the build while a page still names the other version outside reviewed blocks
        aud = CONTENT_SRC / "_tools" / "audience.py"
        rep_dir = here / "_build" / "audience-reports"
        for args in (["--all"], [str(CONTENT_SRC / "diagram-tips-features" / f) for f in ROOT_SPLIT]):
            subprocess.run([sys.executable, str(aud), *args, "--strict", "--out-dir", str(dst), "--report-dir", str(rep_dir)],
                           check=True, stdout=subprocess.DEVNULL)
    return dst


def py_md(path: Path) -> Path:
    """The Python-site version of a shared page (page.md -> page.python.md)."""
    return path.with_name(path.stem + ".python.md")


# ---------------------------------------------------------------------------- text helpers
def clean(t: str) -> str:
    t = re.sub(r'library\(metafor, lib\.loc = "[^"]*"\)', "library(metafor)", t)
    t = re.sub(r"R R metafor ([0-9.]+), Python version python metafor dev, Julia version julia Metafor ([0-9.]+)",
               r"R metafor \1, the development version of metafor for Python", t)
    t = t.replace("—", ", ")
    return t


def split_h(md: str, level: int) -> tuple[str, list[tuple[str, str]]]:
    """Text before the first heading of this level, then [(heading, body)]."""
    pre, out, cur = [], [], None
    mark = "#" * level + " "
    infence = False
    for ln in md.split("\n"):
        if ln.startswith("```"):
            infence = not infence
        if not infence and ln.startswith(mark):
            cur = [ln[len(mark):].strip(), []]
            out.append(cur)
        elif cur is None:
            pre.append(ln)
        else:
            cur[1].append(ln)
    return "\n".join(pre).strip("\n"), [(h, "\n".join(b).strip("\n")) for h, b in out]


FENCE = re.compile(r"```(\w*)\n(.*?)\n```", re.S)


def tab_block(codes: dict, uid: str, label: str) -> str:
    ins, panels = [], []
    for i, (k, name, _) in enumerate([x for x in LANGS if x[0] in codes]):
        ins.append(f'<input type="radio" class="t-{k}" name="{uid}" id="{uid}-{k}"{" checked" if i == 0 else ""}>'
                   f'<label for="{uid}-{k}">{name}</label>')
        panels.append(f'<div class="tabpanel p-{k}"><pre><code>{esc(codes[k])}</code></pre></div>')
    return f'<div class="tabs" role="group" aria-label="{esc(label)}">{"".join(ins)}{"".join(panels)}</div>'


_LANG_KEY = {"r": "r", "python": "py"}


def tabify(md: str, uidbase: str) -> str:
    """Replace each run of python and r fenced blocks (only a short connecting line between them) by one tab block."""
    blocks = [(m.start(), m.end(), m.group(1), m.group(2)) for m in FENCE.finditer(md)]
    out, pos, n, i = [], 0, 0, 0
    while i < len(blocks):
        s, e, lang, code = blocks[i]
        if lang not in _LANG_KEY:
            i += 1
            continue
        grp = {_LANG_KEY[lang]: code}
        j, end = i + 1, e
        while j < len(blocks) and blocks[j][2] in _LANG_KEY and _LANG_KEY[blocks[j][2]] not in grp:
            gap = md[end:blocks[j][0]].strip()
            if gap and not (len(gap) < 40 and gap.endswith(":")):
                break
            grp[_LANG_KEY[blocks[j][2]]] = blocks[j][3]
            end = blocks[j][1]
            j += 1
        out.append(md[pos:s])
        n += 1
        out.append("\n" + raw(tab_block(grp, f"{uidbase}-{n}", "Code in Python and R")) + "\n")
        pos, i = end, j
    out.append(md[pos:])
    return "".join(out)


def shift(md: str, by: int) -> str:
    """Move headings by `by` levels (negative moves up), outside code fences."""
    res, infence = [], False
    for ln in md.split("\n"):
        if ln.startswith("```"):
            infence = not infence
        m = re.match(r"(#+)( .*)", ln)
        if m and not infence:
            ln = "#" * max(1, len(m.group(1)) + by) + m.group(2)
        res.append(ln)
    return "\n".join(res)


# ---------------------------------------------------------------------------- analysis pages
def _steps(body: str, uid: str) -> str:
    """Steps text, then one tab block built from the ### Python and ### R sub-sections."""
    pre, subs = split_h(body, 3)
    codes, tails = {}, []
    for h, b in subs:
        k = {"R": "r", "Python": "py"}.get(h)
        m = FENCE.search(b)
        if k is None or not m:
            tails.append(f"### {h}\n\n{b}")
            continue
        codes[k] = m.group(2)
        rest = (b[:m.start()] + b[m.end():]).strip()
        if rest:
            tails.append(rest)
    return pre + "\n\n" + raw(tab_block(codes, uid, "Code in Python and R")) + "\n" + tabify("\n\n".join(tails), uid + "-more")


def analysis_md(slug: str, text: str) -> str:
    text = PT.apply(slug, clean(text))
    # links between analysis pages: MyST resolves the source file, not the built .html name
    slugs = "|".join(re.escape(s) for s, _, _ in ANALYSES)
    text = re.sub(r"\]\((" + slugs + r")\.html(#[^)]*)?\)", lambda m: f"]({m.group(1)}.md{m.group(2) or ''})", text)
    title_line, rest = text.split("\n", 1)
    title = title_line.lstrip("# ").strip()
    _, secs = split_h(rest, 2)
    d = dict(secs)
    # pages that keep their reading notes inside Results: the text after the last table becomes "How to read it"
    if "How to read it" not in d:
        res = d["Results"].split("\n")
        last = max(i for i, ln in enumerate(res) if ln.startswith("|"))
        d["Results"] = "\n".join(res[:last + 1])
        d["How to read it"] = "\n".join(res[last + 1:]).strip()
    out = [f"# {title}\n", raw(f'<p class="crumb"><a href="index.html">Analysis examples</a> / {esc(title)}</p>')]
    if r_title_line("analyses", slug):
        out.append(r_title_line("analyses", slug) + "\n")
    for name in SECTIONS:
        body = d[name]
        if name == "Steps":
            body = _steps(body, f"tabs-{slug}")
        out.append(f"## {name}\n\n{body}\n")
    out.append("## Licence and credit\n\n" + raw(GPL))
    res, n_r, kind = one_figure("\n".join(out), f"analyses/{slug}")
    if n_r:
        ONE_FIG_LOG.append((f"analyses/{slug}", n_r, kind))
    res, n_s = drop_r_summary(res)
    return link_bare_doku(restructure_page(res.rstrip("\n") + "\n", "analyses", slug))


def _title_of(text: str) -> str:
    return text.split("\n", 1)[0].lstrip("# ").strip()


SUMMARY = {
    "p1-bcg-metaregression": "BCG vaccine trials: a random-effects model, then meta-regression on latitude and year (dat.bcg).",
    "p2-ee-vs-re-smd": "Equal-effects against random-effects models for standardised mean differences in nine trials (dat.normand1999).",
    "p3-tau2-estimators": "Seven estimators of the between-trial variance tau^2, each with a confidence interval.",
    "p4-knha-prediction": "The usual z test against the Knapp-Hartung test, with confidence and prediction intervals.",
    "binary": "Odds ratios and risk ratios from 2 x 2 tables: inverse variance, Mantel-Haenszel and Peto (dat.bcg).",
    "multilevel": "A three-level model with schools nested in districts, using rma_mv (dat.konstantopoulos2011).",
    "multilevel-vcalc": "A multilevel model with a known sampling covariance matrix built by vcalc (correlation 0.6), with simulated data and the glmmTMB quantities mapped to rma_mv.",
    "multivariate": "Two correlated outcomes with a given sampling covariance matrix, using rma_mv (dat.berkey1998).",
    "heterogeneity": "Q, tau^2, I^2 and H^2 with their confidence intervals, the prediction interval, and the heterogeneity left after a moderator (dat.bcg).",
    "pubbias": "Funnel plots, regression and rank tests, trim and fill, fail-safe N, excess significance and selection models (dat.hackshaw1998).",
    "influence": "Residuals, leave-one-out fits, Cook's distance, DFBETAS and the influence plot, then a refit without the flagged study (dat.normand1999).",
}


def _count_word(n: int) -> str:
    w = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen".split()
    return w[n] if n < len(w) else str(n)


def rcheck_index_md() -> str:
    """R checks: one evidence page per lesson, grouped by type of page."""
    groups = {"analyses": "Analysis examples", "plots": "Plots", "examples": "Worked examples", "": "Documentation and help, data sets, tips, FAQ and recipes", "notes": "Tips and notes"}
    body = ["<p>Each lesson on this site shows the Python results only. For every lesson there is a page here that sets the Python value beside the R "
            "<code>metafor</code> 5.3-4 value, with the difference and whether it is within the tolerance of the check. These pages are for readers who want "
            "to see the match with R; the lessons do not need them. The summary across the whole package is on <a href=\"../match-r.html\">How closely we match R</a>.</p>"]
    import plots_pages as PP
    for sec, lab in groups.items():
        if sec == "plots":
            rows = [(p["name"], f'plots/{p["id"]}.html', "figures compared by eye", "") for p in PP.PLOTS]
            rows += [(c["short"], f'plots/{c["name"]}.html', f'{c["n"]} values' if c["n"] else "figures compared by eye", "") for c in CHECKS.values() if c["sec"] == "plots"]
            body.append('<h2 id="plots">Plots</h2><table class="ref aidx"><thead><tr><th>Lesson</th><th>Basis of the check</th></tr></thead><tbody>'
                        + "".join(f'<tr><td><a href="{h}">{esc(n)}</a></td><td>{esc(b)}</td></tr>' for n, h, b, _ in sorted(rows, key=lambda r: r[0].lower())) + "</tbody></table>")
            continue
        items = sorted((c for c in CHECKS.values() if c["sec"] == sec), key=lambda c: c["short"].lower())
        if not items:
            continue
        body.append(f"<h2 id=\"{sec or 'root'}\">{lab}</h2><table class=\"ref aidx\"><thead><tr><th>Lesson</th><th>Values compared</th><th>Largest difference</th><th>Above tolerance</th></tr></thead><tbody>"
                    + "".join(f'<tr><td><a href="{(sec + "/") if sec else ""}{c["name"]}.html">{esc(c["short"])}</a></td><td>{c["n"] if c["n"] or not c.get("basis") else esc(c["basis"])}</td><td>{_fmt_sci(c["big"]) if c["n"] or not c.get("basis") else "none"}</td><td>{c["bad"] if c["n"] or not c.get("basis") else "none"}</td></tr>' for c in items)
                    + "</tbody></table>")
    body.append('<h2 id="about-r">Pages about the differences from R</h2><p>These pages are about R and the differences from it. They are kept as they are '
                'and are not lessons. Each is a page where R is the subject.</p><table class="ref aidx"><thead><tr><th>Page</th><th>What it is about</th></tr></thead><tbody>'
                '<tr><td><a href="../base-functions.html">Base functions</a></td><td>R base functions and what the Python code calls instead</td></tr>'
                '<tr><td><a href="../notes/rma-vs-lm-lme-lmer.html">rma() next to lm(), lme() and lmer()</a></td><td>How rma() compares with R tools that Python does not have</td></tr>'
                '</tbody></table>')
    parts = re.split(r'<h2 id="[^"]*">(.*?)</h2>', "".join(body))
    md = raw(parts[0]) + "".join(f"\n## {t}\n\n" + raw(b) for t, b in zip(parts[1::2], parts[2::2]))
    tree = "\n".join([(f"{c['sec']}/" if c["sec"] else "") + c["name"] for c in sorted(CHECKS.values(), key=lambda c: (c["sec"], c["name"]))]
                      + [f"plots/{p['id']}" for p in PP.PLOTS])
    return "# R checks\n\n" + md + "\n```{toctree}\n:hidden:\n:maxdepth: 1\n\n" + tree + "\n```\n\n## Licence and credit\n\n" + raw(GPL) + "\n"


def _chk_link(sec: str, name: str) -> str:
    return ""


def index_md(dst: Path) -> str:
    rows = []
    for slug, part, f in ANALYSES:
        t = clean(py_md(dst / part / f).read_text(encoding="utf-8"))
        rows.append(f'<tr><td><a href="{slug}.html">{esc(_title_of(t))}</a>{_chk_link("analyses", slug)}</td><td>{esc(SUMMARY[slug])}</td></tr>')
    wrows = wave_pages(dst)
    wtab = ('<h2 id="more-analyses">Analyses of published data sets</h2>'
            "<p>These pages reproduce the analyses of classic meta-analyses from the literature, each named after its source paper. The layout is the same: description, the code in Python, what it prints, the results and a note on how to read them.</p>"
            '<table class="ref aidx"><thead><tr><th>Analysis</th><th>What it shows</th></tr></thead><tbody>\n' + wave_index_rows(wrows) + "\n</tbody></table>")
    body = (f"<p>{_count_word(len(ANALYSES) + sum(1 for r in wrows if r['slug'].startswith('analyses-'))).capitalize()} worked analyses. Each page gives a plain description, the code in Python, what it prints, "
            "the results and a note on how to read the numbers. The numbers were produced by running the code shown on the page. "
            "A page that sets the Python numbers beside R metafor 5.3-4 is linked from each lesson.</p>"
            '<table class="ref aidx"><thead><tr><th>Analysis</th><th>What it shows</th></tr></thead><tbody>\n' + "\n".join(rows) + "\n</tbody></table>" + wtab)
    return ("# Analysis examples\n\n" + raw(body) + "\n## Licence and credit\n\n" + raw(GPL) + "\n```{toctree}\n:hidden:\n:maxdepth: 1\n\n"
            + "\n".join([s for s, _, _ in ANALYSES] + [r["name"] for r in wrows if r["sec"] == "analyses"]) + "\n```\n")


# ---------------------------------------------------------------------------- mirrored pages (analyses, plots, tips, help, FAQ)
def wave_root(dst: Path | None = None) -> Path:
    """The folder that holds the mirrored pages (mirror-wave1, mirror-wave2): the shared folder when it exists, else the copy made at the last build."""
    if CONTENT_SRC.exists():
        return CONTENT_SRC
    return Path(__file__).resolve().parent / "content"


def wave_rows(base: Path | None = None) -> list[dict]:
    """One dict per page of the ledgers PAGES.md of every wave, in ledger order: slug, title, group, status, note, wave."""
    base = base or wave_root()
    rows = []
    for w in WAVES:
        for ln in (base / w / "PAGES.md").read_text(encoding="utf-8").splitlines():
            parts = [x.strip() for x in ln.split(" | ")]
            if len(parts) < 5:
                continue
            slug, title, group, status = parts[:4]
            rows.append(dict(slug=slug, title=clean(title), group=group, status=status, note=" | ".join(parts[4:]), wave=w))
    return rows


def wave_target(slug: str) -> tuple[str, str]:
    """(section folder, page name) of a mirrored page on the site; the paths are the ones in content-shared/PAGE-PATHS.md."""
    if slug in ("help", "faq", "datasets", "recipes", "updates", "credits-and-links"):
        return "", slug
    if slug == "tips":
        return "notes", "index"
    for pre, sec in (("analyses-", "analyses"), ("plots-", "plots"), ("tips-", "notes")):
        if slug.startswith(pre):
            return sec, slug[len(pre):]
    raise ValueError(slug)


def wave_n_analyses() -> int:
    return len(ANALYSES) + sum(1 for r in wave_rows() if r["slug"].startswith("analyses-"))


def _rel(frm: str, to_sec: str, name: str) -> str:
    """Relative source path from a page in folder `frm` to page `name` in folder `to_sec`."""
    if frm == to_sec:
        return f"{name}.md"
    up = "../" if frm else ""
    return f"{up}{to_sec + '/' if to_sec else ''}{name}.md"


def _first_sentence(page: str, limit: int = 230) -> str:
    m = re.search(r"^## Description\s*\n+(.*?)(?=\n\s*\n|\n## )", page, re.S | re.M)
    t = " ".join((m.group(1) if m else "").split())
    t = re.sub(r"[`*]", "", t)
    cut = re.search(r"(?<=[a-z0-9\)])\.\s", t)
    t = t[:cut.start() + 1] if cut else t
    if len(t) > limit:
        t = t[:limit].rsplit(" ", 1)[0] + " ..."
    return t


_HEAD_LANG = re.compile(r"^### (R|Python)(?: \((.+)\))?\s*$")


def _tab_runs(md: str, uid: str) -> str:
    """Turn each run of '### Python' and '### R' sections (with the same bracket label) into one tab block.
    Each section's fenced code goes into its tab; any other text of the section (a figure, a note) stays after the block."""
    lines = md.split("\n")
    # find sections outside fences
    out, i, n, infence = [], 0, 0, False
    secs = []   # (start, end, lang, label) for each language heading
    heads = []
    for k, ln in enumerate(lines):
        if ln.startswith("```"):
            infence = not infence
        if not infence and re.match(r"^#{1,6} ", ln):
            heads.append(k)
    heads.append(len(lines))
    for a, b in zip(heads, heads[1:]):
        m = _HEAD_LANG.match(lines[a])
        if m:
            secs.append((a, b, m.group(1), m.group(2) or ""))
    used = set()
    pos = 0
    res = []
    j = 0
    while j < len(secs):
        run = [secs[j]]
        while (j + len(run) < len(secs) and len(run) < len(LANGS) and secs[j + len(run)][0] == run[-1][1]
               and secs[j + len(run)][3] == secs[j][3] and secs[j + len(run)][2] not in [r[2] for r in run]):
            run.append(secs[j + len(run)])
        if len(run) == len(LANGS):
            res.append("\n".join(lines[pos:run[0][0]]))
            codes, extra = {}, []
            for a, b, lang, lab in run:
                body = "\n".join(lines[a + 1:b])
                fences = FENCE.findall(body)
                codes[_LANG_KEY[lang.lower()]] = "\n\n".join(f[1] for f in fences)
                rest = FENCE.sub("", body).strip()
                if rest:
                    extra.append(rest)
            n += 1
            label = f"**{run[0][3][0].upper() + run[0][3][1:]}**\n\n" if run[0][3] else ""
            res.append(label + raw(tab_block(codes, f"{uid}-{n}", "Code in Python and R")) + ("\n" + "\n\n".join(extra) + "\n" if extra else "\n"))
            pos = run[-1][1]
            j += len(run)
        else:
            j += 1
    res.append("\n".join(lines[pos:]))
    return "\n".join(res)


def _fig_alt_title(img_line: str) -> str:
    alt = re.match(r"!\[([^\]]*)\]", img_line).group(1)
    alt = re.sub(r",? \(?(Python|R)\)?$", "", alt).strip()
    alt = re.sub(r"^(?:Python|R)(?: metafor)?[:,]\s*", "", alt).strip()
    return alt[:1].upper() + alt[1:]


def figure_headings(md: str) -> str:
    """Figures whose caption is printed below them (a run of image paragraphs, then one prose paragraph) get a sub-heading
    of their own when they follow a table or another such figure, so that a caption is never read as the caption of the
    figure that comes next, and the figure does not read as part of the table section above it."""
    blocks, cur, infence = [], [], False
    for ln in md.split("\n"):
        if ln.startswith("```"):
            infence = not infence
        if not infence and not ln.strip():
            if cur:
                blocks.append("\n".join(cur))
                cur = []
            continue
        cur.append(ln)
    if cur:
        blocks.append("\n".join(cur))
    is_img = lambda b: b.startswith("![") and all(x.startswith("![") for x in b.split("\n"))   # noqa: E731
    is_prose = lambda b: not re.match(r"[#|!`*>\-<\d]", b) and not b.rstrip().endswith(":")   # noqa: E731
    out, i, prev_caption = [], 0, False
    while i < len(blocks):
        b = blocks[i]
        if is_img(b):
            j = i
            while j < len(blocks) and is_img(blocks[j]):
                j += 1
            has_cap = j < len(blocks) and is_prose(blocks[j]) and re.match(r"(The|Each) ", blocks[j]) is not None   # a caption describes the figure
            before = out[-1] if out else ""
            if has_cap and (before.startswith("|") or prev_caption):
                out.append(f"### Figure: {_fig_alt_title(b.split(chr(10))[0])}")
                for im in blocks[i:j]:                   # a short label above each figure says whose drawing it is
                    m = re.search(r",? \(?(Python|R)\)?\]", im) or re.match(r"!\[(Python|R)\b", im)
                    if m:
                        out.append("**Python**" if m.group(1) == "Python" else "**R** (reference, metafor 5.3-4)")
                    out.append(im)
                out.append(blocks[j])
                i, prev_caption = j + 1, True
                continue
            out.extend(blocks[i:j])
            i, prev_caption = j, False
            continue
        out.append(b)
        prev_caption = False
        i += 1
    return "\n\n".join(out)


# ---------------------------------------------------------------------------- links to R's own pages, one line under the title
def _fn_links(fns: list[str]) -> str:
    return ", ".join(f"[`{f}`]({RL.REF}{f}.html)" for f in fns)


def r_title_line(sec: str, name: str) -> str:
    """One line under the page title that points to R's own page for this analysis or note ('' when there is none to point to)."""
    if sec == "analyses":
        if name in RL.ANALYSIS_DOKU:
            pid, kind = RL.ANALYSIS_DOKU[name]
            lead = {"exact": "R version of this analysis", "data": "R write-up on the same data", "related": "Related R write-up"}[kind]
            return f"{lead}: [the metafor project page]({RL.wiki(pid)})."
        if name in RL.ANALYSIS_FUNCS:
            return f"R functions used here: {_fn_links(RL.ANALYSIS_FUNCS[name])} (R has no separate write-up of this analysis)."
    elif sec == "plots":
        if name in RL.PLOT_DOKU:
            return f"R version of this plot: [the metafor project page]({RL.wiki(RL.PLOT_DOKU[name])})."
    elif sec == "notes":
        if name in RL.NOTE_DOKU:
            return f"R version of this note: [the metafor project tip]({RL.wiki(RL.NOTE_DOKU[name])})."
        if name in RL.NOTE_FUNCS:
            return f"R functions used here: {_fn_links(RL.NOTE_FUNCS[name])} (R has no separate tip on this)."
    return ""


_BARE_DOKU = re.compile(r"(?<![(\[<\"'/])(https://www\.metafor-project\.org/doku\.php/[A-Za-z0-9:_.%/-]*[A-Za-z0-9_/-])")


def link_bare_doku(md: str) -> str:
    """Make the plain-text addresses of the metafor project wiki (the credit paragraph) clickable."""
    out, infence = [], False
    for ln in md.split("\n"):
        if ln.startswith("```"):
            infence = not infence
        if not infence and "metafor-project.org" in ln:
            ln = _BARE_DOKU.sub(lambda m: f"[{m.group(1)}]({m.group(1)})", ln)
        out.append(ln)
    return "\n".join(out)


# the R-only table that opens the Results of an analysis page repeats the R column of the tables below it
_R_SENT = re.compile(r"(?:summary|R 5\.3-4 values|R 5\.3-4 results|tables? after (?:it|that)|tables? below set R)", re.I)


def drop_r_summary(md: str) -> tuple[str, int]:
    """Remove the table of R values alone that opens an analysis page's Results, with the sentence that introduces it."""
    blocks, cur, infence = [], [], False
    for ln in md.split("\n"):
        if ln.startswith("```"):
            infence = not infence
        if not infence and not ln.strip():
            if cur:
                blocks.append(cur)
                cur = []
            continue
        cur.append(ln)
    if cur:
        blocks.append(cur)
    n, out, in_results, seen_sub = 0, [], False, False
    for i, b in enumerate(blocks):
        h = b[0]
        if h.startswith("## "):
            in_results, seen_sub = h.strip() == "## Results", False
        elif h.startswith("### "):
            seen_sub = True
        if (in_results and not seen_sub and b[0].startswith("|") and "Python" not in b[0] and out and "R 5.3-4" in "\n".join(out[-1])
                and not out[-1][0].startswith("|")):
            n += 1
            pre = " ".join(" ".join(out[-1]).split())
            sents = re.split(r"(?<=[.;:])\s+", pre)
            keep = [x for x in sents if not _R_SENT.search(x)]
            if keep:
                out[-1] = [" ".join(keep)]
            else:
                out.pop()
                out.append(["The tables below set the Python value beside the R 5.3-4 value."])
            continue
        out.append(b)
    return "\n\n".join("\n".join(b) for b in out) + "\n", n


# ---------------------------------------------------------------------------- one figure per page (the Python one)
# Pages show only the Python figure and point to R's own page; the pages that exist to compare figures keep both
# (the Plots gallery and the plot pages under plots/, three-way, match-r). The R figures stay in the content folder.
_MP = "https://www.metafor-project.org/doku.php/"
_REF = "https://wviechtb.github.io/metafor/reference/"
import r_links as RL   # noqa: E402  (every address of R's own pages used on the page lines)
R_PAGE = {   # page (section/name) -> R metafor project page of the same analysis; every address is fetched and its text checked (verify_r_links.py)
    **{f"analyses/{n}": RL.wiki(i) for n, (i, k) in RL.ANALYSIS_DOKU.items() if k in ("exact", "data")},
    **{f"notes/{n}": RL.wiki(i) for n, i in RL.NOTE_DOKU.items()},
}
R_REF = {    # page -> (R function, reference address) when there is no project page of its own: the R function that draws the figure
    "analyses/cumulative-lau1992": [("forest", "forest.cumul.rma")], "analyses/funnel-asymmetry-magnesium": [("funnel", "funnel")],
    "analyses/influence": [("plot.infl.rma.uni", "plot.infl.rma.uni")], "analyses/lipsey2001": [("forest", "forest.rma")],
    "analyses/network-senn2013": [("forest", "forest.default")], "analyses/pubbias": [("funnel", "funnel")],
    "analyses/selection-models": [("plot.rma.uni.selmodel", "plot.rma.uni.selmodel")], "notes/deltamethod": [("regplot", "regplot")],
    "recipes": [("forest", "forest.rma"), ("funnel", "funnel")], "datasets": [("forest", "forest.rma"), ("funnel", "funnel")],
}
# pages whose R figure is drawn by code written for the page, so there is no R page to point to: the sentence is left out
ONE_FIG_LOG: list[tuple[str, int, str]] = []   # (page, R figures removed, pointer kind), filled while building

# caption wording that spoke of two figures; (old, new) per page, every one must match
ONE_FIG_TEXT = {
    "analyses/berkey1995": [("Each panel is drawn by that language's own `regplot`:", "The figure is drawn by `regplot`:")],
    "analyses/cumulative-lau1992": [("written for this page with base graphics (R) and matplotlib (Python).", "written for this page with matplotlib.")],
    "analyses/funnel-asymmetry-magnesium": [("The R and Python figures come from each package's `funnel` function, with a legend added by base graphics and by matplotlib.",
                                             "The figure comes from the `funnel` function, with a legend added by matplotlib.")],
    "analyses/henmi2010": [("The two forest plots are drawn by the plot function of each package; they show", "The forest plot is drawn by the plot function; it shows")],
    "analyses/influence": [(" The two influence plots show the same points and cut-offs, but R draws with its base graphics and Python with matplotlib, so fonts, sizes and axis ticks differ a little.", "")],
    "analyses/ishak2007": [("Each panel is drawn with the plotting tools of its own language (base graphics in R, matplotlib in Python). Grey", "The figure is drawn with matplotlib. Grey")],
    "analyses/kalaian1996": [("Each panel is drawn with the plotting tools of its own language (base graphics in R, matplotlib in Python): the observed", "The figure is drawn with matplotlib: the observed")],
    "analyses/konstantopoulos2011": [("Each plot is drawn by the plot function of that package.", "Each plot is drawn by the plot function.")],
    "analyses/lipsey2001": [("The forest plots are drawn by the plot function of each package and show", "The forest plot is drawn by the plot function and shows")],
    "analyses/matreg-craft2003": [("Each panel is written for this page with base graphics (R), and matplotlib (Python).", "Each panel is written for this page with matplotlib.")],
    "analyses/miller1978": [("The same plot drawn in Python and in R, on the proportion scale (Python first, then R).", "{LINK} The plot is on the proportion scale.")],
    "analyses/morris2008": [("The same plot drawn in Python and in R (Python first, then R).", "{LINK}")],
    "analyses/normand1999": [("The same forest plot of the length-of-stay data drawn in Python and in R (Python first, then R).", "{LINK}")],
    "analyses/network-hasselblad1998": [("Each figure is drawn with the plotting tools of that language (base graphics, matplotlib).", "The figure is drawn with matplotlib.")],
    "analyses/network-senn2013": [("Each figure is drawn by the `forest` function of that package from", "The figure is drawn by the `forest` function from")],
    "analyses/phylogenetic-lim2014": [("Each panel is drawn with the plotting tools of its own language (base graphics in R, matplotlib in Python): the correlation", "The figure is drawn with matplotlib: the correlation")],
    "analyses/proportions-glmm": [("The two figures are drawn with base graphics (R) and matplotlib (Python) from the numbers", "The figure is drawn with matplotlib from the numbers")],
    "analyses/rare-events-nissen2007": [("The two figures are drawn with base graphics (R) and matplotlib (Python) from the fitted models.", "The figure is drawn with matplotlib from the fitted models.")],
    "analyses/pubbias": [
        ("Standard error axis with significance contours (Python, R):", "Standard error axis with significance contours:"),
        ("After trim and fill (R and Python draw the added studies as light grey circles with a black outline):", "After trim and fill (the added studies are light grey circles with a black outline):"),
        ("The positions of the points and the contour lines agree between R and Python. Small cosmetic differences remain: the shading outside the outermost contour is a lighter grey in Python than in R, and axis tick labels differ slightly. Figures are judged by eye; no numbers were extracted from them. The plots mark", "The plots mark"),
        ("The two curves agree. R and Python mark the observed p-values as a rug along the bottom axis.", "The observed p-values are marked as a rug along the bottom axis.")],
    "analyses/raudenbush1985": [("The two figures below come from `regplot` in Python and in R, with", "The figure below comes from `regplot`, with"),
                                ("The figures are not pixel-identical: R and Python draw with their own graphics engines, so fonts, panel proportions and marker sizes differ. The data points, line and bands are the same.", "")],
    "analyses/spatial-maire2019": [("are written for this page with base graphics (R) and matplotlib (Python). The second figure is each package's own profile plot of the", "are written for this page with matplotlib. The second figure is the profile plot of the")],
    "analyses/viechtbauer2005": [("drawn by each package's own `forest` function.", "drawn by the `forest` function.")],
    "analyses/viechtbauer2007a": [("from each package's `profile` plot", "from the `profile` plot")],
    "notes/assembling-data-or": [("The two forest plots show the assembled data on the odds ratio scale, produced by each package's own `forest` function", "The forest plot shows the assembled data on the odds ratio scale, produced by the `forest` function")],
    "notes/assembling-data-smd": [("The two forest plots show the assembled standardized mean differences, each drawn by that package's own `forest` function", "The forest plot shows the assembled standardized mean differences, drawn by the `forest` function")],
    "notes/blup-ranef-multilevel": [("The left panel of each figure shows", "The left panel of the figure shows")],
    "notes/bootstrapping-with-ma": [("Each figure is drawn in its own language from its own bootstrap replicates (case resampling):", "The figure is drawn from the bootstrap replicates (case resampling):")],
    "notes/ci-for-r2": [("The two figures show the same bootstrap distribution, drawn by R and Python (matplotlib).", "The figure shows the bootstrap distribution, drawn with matplotlib.")],
    "notes/computing-adjusted-effects": [("The same plot was drawn in R and Python with each package's own forest and addpoly functions.", "The plot is drawn with the `forest` and `addpoly` functions.")],
    "notes/convergence-problems-rma": [("Each figure is drawn by the plot function of its own language, from", "The figure is drawn by the plot function, from")],
    "notes/diff-omnibus-vs-individual-tests": [("single-predictor regression; each language draws it with its own plot function.", "single-predictor regression.")],
    "notes/different-tau2-across-subgroups": [("with their intervals, each language with its own forest function.", "with their intervals, drawn with the forest function.")],
    "notes/hunter-schmidt-method": [("The same funnel plot from the two packages, with", "The funnel plot, with"),
                                    (" The shading and the axis ticks differ a little\nbetween the two drawing systems; the points are the same.", "")],
    "notes/increasing-tau2-when-adding-moderators": [("confidence band, in the two packages. Circle", "confidence band. Circle")],
    "notes/models-with-or-without-intercept": [("Each figure is drawn by the regression plot function of its own language, for", "The figure is drawn by the regression plot function, for")],
    "notes/non-linear-meta-regression": [("for the cubic model in each package.", "for the cubic model.")],
    "notes/random-effects-mh-method": [("drawn by the `forest` function of each package.", "drawn by the `forest` function.")],
    "notes/two-stage-analysis": [("lie almost on top of each other in both figures.", "lie almost on top of each other.")],
    "notes/weights-in-rma-mv-models": [("The two figures show the same trials, weights and pooled estimates; they differ only in styling (fonts, spacing, the wording of the right-hand column heading).", "The figure shows the trials, their weights and the pooled estimates.")],
    "recipes": [("The two forest plots and the two funnel plots show the same numbers. Fonts, spacing and the size of the drawing area differ, because each language uses its own graphics system (base R graphics and matplotlib).", "")],
}

_ALT_R = re.compile(r"(?:^|[\s,:(])R(?:$|[\s:,)])")
_IMG = re.compile(r"!\[([^\]]*)\]\(([^)]*)\)")
_LABEL_R = re.compile(r"^(?:\*\*R\*\*(?: \(reference, (?:<code>)?metafor(?:</code>)? [0-9.-]+\))?|R:|R (?:<code>)?metafor(?:</code>)? [0-9.-]+:|.*, drawn in R:)$")
_LABEL_PY = re.compile(r"^(?:\*\*Python\*\*|Python:|(?:<code>)?metafor(?:</code>)? for Python:|.*, drawn in Python:)$")
_NOTE_R = re.compile(r"^\*R, .*\*$")


def _is_r_img(line: str) -> bool:
    m = _IMG.fullmatch(line.strip())
    return bool(m and _ALT_R.search(m.group(1)))


def one_figure(md: str, key: str) -> tuple[str, int, str]:
    """Drop the R figure from a page: the Python figure stays, with a sentence that points to R's own page.
    Returns (markdown, number of R figures removed, the kind of pointer: 'page', 'reference' or '')."""
    for old, new in ONE_FIG_TEXT.get(key, []):
        assert old in md, f"one_figure: {key}: text not found: {old[:60]}"
    link_sentence, kind = "", ""
    what = "this note" if key.startswith("notes/") else "this analysis"
    if key in R_PAGE:
        kind = "page"
        link_sentence = f"The R version of {what}, with its own figure, is at [the metafor project page]({R_PAGE[key]})."
    elif key in R_REF:
        kind = "reference"
        link_sentence = ""   # no generic "R draws this figure" pointer on a lesson (Wolfgang's own page, where there is one, stays)
    for old, new in ONE_FIG_TEXT.get(key, []):
        md = md.replace(old, new.replace("{LINK}", link_sentence))
    placed = "{LINK}" in "".join(n for _, n in ONE_FIG_TEXT.get(key, [])) and bool(link_sentence)
    blocks, cur, infence = [], [], False
    for ln in md.split("\n"):
        if ln.startswith("```"):
            infence = not infence
        if not infence and not ln.strip():
            if cur:
                blocks.append(cur)
                cur = []
            continue
        cur.append(ln)
    if cur:
        blocks.append(cur)
    if any(_is_r_img(x) or x.startswith("| Python | R |") for b in blocks for x in b):   # labels that named the Python figure are no longer needed
        blocks = [b for k, b in enumerate(blocks) if not (len(b) == 1 and _LABEL_PY.match(b[0].strip()) and k + 1 < len(blocks)
                                                          and all(_IMG.fullmatch(x.strip()) for x in blocks[k + 1]))]   # only a label standing over a figure
    out, removed, last = [], 0, None
    for b in blocks:
        if all(_is_r_img(x) for x in b):                   # an R figure on its own: take it and the label above it
            removed += len(b)
            while out and (_LABEL_R.match(out[-1][0].strip()) and len(out[-1]) == 1):
                out.pop()
            last = len(out)
            continue
        if b[0].startswith("| Python | R |") and len(b) == 3 and b[1].startswith("|---"):   # a table that only holds the two figures
            cells = [c.strip() for c in b[2].strip().strip("|").split(" | ")]
            if len(cells) == 2 and _IMG.fullmatch(cells[0]) and _is_r_img(cells[1]):
                removed += 1
                out.append([cells[0]])
                last = len(out)
                continue
        if len(b) == 1 and _NOTE_R.match(b[0].strip()) and out and last == len(out):   # the italic note under an R figure
            continue
        out.append(b)
    last = min(last, len(out)) if last is not None else None
    res = ["\n".join(b) for b in out]
    if removed and link_sentence and not placed:
        assert last is not None
        # after the figure, and after the caption sentence that follows it when there is one
        nxt = out[last] if last < len(out) else None
        caption = bool(nxt) and re.match(r"[A-Z][a-z]", nxt[0]) and len(nxt) < 6 and not nxt[0].startswith("Part ")
        pos = last + 1 if caption else last
        res.insert(pos, link_sentence)
    return "\n\n".join(res), removed, kind


# ---------------------------------------------------------------------------- learner pages show Python only; the side-by-side tables live on a -check page
ORIG_BODY: dict[str, str] = {}   # page body before the R figure is taken out: the evidence page shows the R figures
CHECKS: dict[str, dict] = {}   # "analyses/name" -> {"title": ..., "md": the check page's markdown}
_R_COL = re.compile(r"^(?:R(?:\b.*)?|Check|Python minus .*|R minus .*|Result)$")
_SENT_DROP = re.compile(r"(?:results_(?:R|Python)|results file|saved results|Python minus R|\btolerance\b|R 5\.3-4 value|side by side|beside the R|set R and Python|agree[sd]? (?:with R|to)|largest absolute difference|same code is run in R|^Versions:|line by line|each language|R 5\.3-4|\bas R\b|\bin R and Python\b|\bR and Python\b|the R values|identical in R|across languages|two figures|\(R, Python\)|both figures)", re.I)


def _blocks_of(text: str) -> list[list[str]]:
    blocks, cur, infence = [], [], False
    for ln in text.split("\n"):
        if ln.startswith("```"):
            infence = not infence
        if not infence and not ln.strip():
            if cur:
                blocks.append(cur)
                cur = []
            continue
        cur.append(ln)
    if cur:
        blocks.append(cur)
    return blocks


def _cells(row: str) -> list[str]:
    return [c.strip() for c in re.split(r"(?<!\\)\|", row.strip().strip("|"))]   # an escaped pipe (\\|) stays inside its cell


_EVID_HEAD = re.compile(r"(?:\bfrom R\b|\bR metafor\b|mice imputations|^R$)")


def _is_sbs(b: list[str]) -> bool:
    """A table that sets Python beside R (or lists differences from R): it belongs to the evidence page."""
    if not (b[0].startswith("|") and len(b) > 1 and b[1].startswith("|-")):
        return False
    h = _cells(b[0])
    return (any(x.startswith("Python minus") for x in h) or ("Python" in h and any(re.match(r"R\b", x) for x in h))
            or any(_EVID_HEAD.search(x) for x in h[1:]))


def _py_only(b: list[str]) -> list[str] | None:
    h = _cells(b[0])
    if "Python" not in h:   # a table with no Python column of its own (R only, or differences from R) stays on the evidence page
        return None
    keep = [i for i, x in enumerate(h) if i == 0 or not _R_COL.match(x)]
    if len(keep) < 2:
        return None
    return ["| " + " | ".join(_cells(r)[i] if i < len(_cells(r)) else "" for i in keep) + " |" if k != 1 else "|" + "|".join("---" for _ in keep) + "|"
            for k, r in enumerate(b)]


_STRICT_DROP = re.compile(r"(?:\bR manual|\bR documentation|R community|\bR pages|\bR function|\bin R\b|\bR[\u2019']s\b|\bR package|\bR users|\bagainst R\b)")


_STRICT_W2 = re.compile(_STRICT_DROP.pattern + r"|\b[Ii]n R\b|\bR fail|\bR stops\b|\bR\u2019s\b|R's|\bthan R\b|\bfrom R\b|\bto R\b|\bwith R\b|\(R |, R |\bR (?:gives|reports|uses|returns|has|needs|does|draws|prints|takes|code|snippet)"
                        r"|[Dd]iffers? from R|same as R|R only|R-only|\bboth languages\b|\bwithin a language\b|\bR and Python\b|\bPython and R\b|\bPython,? and R\b")


def _filter_sentences(text: str, strict: bool = False) -> str:
    out = []
    for para in text.split("\n\n"):
        if para.startswith(("|", "!", "#", "```", "<")):
            out.append(para)
            continue
        lines = para.split("\n")
        if len(lines) > 1 and all(re.match(r"\s*(?:[-*]|\d+\.) ", x) or x.startswith("  ") for x in lines):   # a list: filter item by item
            items, cur = [], []
            for x in lines:
                if re.match(r"\s*(?:[-*]|\d+\.) ", x) and cur:
                    items.append("\n".join(cur))
                    cur = []
                cur.append(x)
            items.append("\n".join(cur))
            _sd = _STRICT_W2 if strict == "w2" else _STRICT_DROP
            items = [it for it in items if not (_SENT_DROP.search(it) or re.search(r"\bCompare the numbers with R\b", it) or (strict and _sd.search(it)))]
            if items:
                out.append("\n".join(items))
            continue
        sents = re.split(r"(?<=[.!?])\s+(?=[A-Z`*(])", " ".join(para.split()))
        _sd = _STRICT_W2 if strict == "w2" else _STRICT_DROP
        keep = [x for x in sents if not _SENT_DROP.search(x) and not (strict and _sd.search(x))]
        if keep:
            out.append(" ".join(keep) if len(keep) != len(sents) else para)
    return "\n\n".join(out)


def _condense_read(body: str, n: int = 6) -> str:
    """Existing reading notes, cut to a few plain sentences: bold lead-ins dropped, anything about R or the check left out."""
    txt = re.sub(r"^\s*[-*] ", "", body, flags=re.M)
    txt = re.sub(r"\*\*[^*]+\.\*\*\s*", "", txt)
    txt = " ".join(txt.split())
    sents = re.split(r"(?<=[.!?])\s+(?=[A-Z`(])", txt)
    bad = re.compile(r"(?:\bR\b|metafor-project|Credit|Inspired by|written for this project|\bJulia\b|tolerance|largest (?:absolute )?difference|\bagree)", re.I)
    sents = [x for x in sents if not bad.search(x)]
    return " ".join(sents[:n])


HOWREAD: dict[str, str] = {   # "analyses/name" -> hand-written 'How to read this' text (3 to 6 sentences)
    "analyses/viechtbauer2007b": (
        "The random-effects model pools the 24 usable trials to a risk ratio of 1.74 (95% CI 1.43 to 2.12), so on average the extract does better than placebo. "
        "But tau2 = 0.139 and I2 = 73% say the trials differ by more than chance, and the prediction interval of 0.82 to 3.71 means a new trial could show anything from a small harm to a large benefit. "
        "Publication year explains part of that spread: the log risk ratio falls by 0.068 per year (p = 0.0004), R2 is 30%, and the residual tau2 drops from 0.139 to 0.097, although the residual Q test (QE) still points to heterogeneity that year does not explain. "
        "The predicted risk ratio goes from 5.33 in 1980 to 2.70 in 1990 and 1.37 in 2000, and the 1980 value rests on very few trials. "
        "The major-depression indicator on its own has a coefficient of -0.47 (p = 0.018, R2 = 11%), but next to year it shrinks to -0.009, so it adds little once year is in the model. "
        "These are comparisons between trials, not effects of time or of the sample type."),
}
HOWREAD.update({
    "analyses/cumulative-lau1992": (
        "All 33 trials together give a pooled risk ratio of 0.79 with I2 of only 2 percent, so the trials agree closely. "
        "Adding the trials in year order, the upper limit of the cumulative interval first falls below 0 on the log scale (a risk ratio below 1) after trial 14 (Austrian) and stays below it from trial 19 (European 3) on; from 1971 on the point estimate stays between 0.79 and 0.89 while the interval keeps narrowing. "
        "The first year whose interval lies wholly below 1 and stays there is 1979 (19 trials), seven years before the 1986 to 1988 trials. "
        "A cumulative analysis describes the past; it is not a stopping rule, because each step re-tests the same accumulating data and no multiplicity correction is made here."),
    "analyses/rothman2008": (
        "The pooled odds ratio is 2.054 by Mantel-Haenszel and 2.001 by inverse variance; with sparse strata the Mantel-Haenszel weights are steadier, because they do not divide by per-stratum variance estimates, which are poorly determined when counts are small. "
        "The CMH test (p = 0.00046) says the pooled association differs from no effect. "
        "Tarone's test (p = 0.0860) finds no clear evidence that the stratum odds ratios differ, but with eight small strata such a test has little power, and the inverse-variance Q test (p = 0.1847) says much the same. "
        "On the same tables the pooled risk ratio is 1.949 and the pooled risk difference is 0.0462."),
    "analyses/selection-models": (
        "The step, half-normal, negative exponential and logistic selection functions all lower the pooled mean, to between 0.07 and 0.13, and none of the tests of selection is significant (p = 0.18, 0.26, 0.20, 0.36 and 0.31). "
        "A selection model is best read as a sensitivity analysis: how much could the conclusion change under a plausible selection process? "
        "Extra cutpoints do not help, because the second does not improve the fit (p = 0.33) and each further weight rests on fewer studies. "
        "The power function gives a negative mean (-0.26, interval -0.81 to 0.30) with a much larger tau^2 (0.26), and the beta function a mean of 0.53 (interval -0.23 to 1.28), so the answer depends on the shape assumed for the selection."),
    "analyses/spatial-maire2019": (
        "Treated as independent, the 35 stations give a mean trend of 187.6 (standard error 20.0). "
        "Letting nearby stations be correlated moves the mean to 179.8 and raises its standard error to 31.5, about 1.6 times larger, because the stations carry less independent information than 35 independent estimates would. "
        "The prediction interval (-25 to 384) reaches below zero, so a new station could show a falling trend even though the average is clearly positive. "
        "With exponential decay and rho = 38.4 km, the random-effect correlation is 0.77 at 10 km, 0.27 at 50 km and 0.07 at 100 km, so it matters only between stations a few tens of kilometres apart. "
        "The four shapes give rho between 38 and 209 km but mean trends of only 179.8 to 184.2."),
    "analyses/cluster-robust": (
        "The model-based and robust standard errors of the average are nearly equal (0.0237 against 0.0237); when they are far apart, the working model is missing something. "
        "Treating all 113 correlations as independent gives a standard error of 0.0109, too small because dependent estimates are counted as separate evidence, and its CR2 version is 0.0170 with only 11.4 degrees of freedom. "
        "The estimate itself (0.1156) still comes from the poorer weights, so a good working model plus the robust step is better than the robust step alone. "
        "In the meta-regression the Satterthwaite degrees of freedom run from 3.0 to 6.4, far below the 13 that CR1 assumes for every coefficient."),
    "analyses/p3-tau2-estimators": (
        "The estimates of tau^2 run from 0.280 (ML) to 0.346 (SJ), with REML at 0.313; ML is lowest because it does not correct for the degrees of freedom used up by estimating the mean. "
        "Across estimators the pooled log risk ratio stays between -0.717 and -0.711, a spread of 0.006 against a standard error near 0.18, so with 13 trials the average is stable whichever estimator is used. "
        "The standard errors of tau^2 differ more (0.144 to 0.230) and assume a roughly normal sampling distribution, a poor approximation with so few trials, so prefer the intervals. "
        "I^2 follows tau^2 and lies between 91.4% and 92.9%."),
    "analyses/morris2008": (
        "The change in means is divided by the SD before the intervention, a quantity the intervention has not touched; dividing by the SD of the change scores instead gives a different effect size (SMCC) whose size depends on the before-after correlation, which is the main reason to prefer SMCR when a pre-test SD is reported. "
        "The raw ratio overstates the true effect slightly in small samples, so it is multiplied by a correction factor below one that approaches one as the sample grows: here it runs from 0.945 (n = 15) to 0.988 (n = 62). "
        "The approximate form 1 - 3 / (4 df - 1) differs from the exact gamma-function form by at most 1.7e-04 in these data."),
    "analyses/miller1978": (
        "On the raw scale a count of zero gives a variance of exactly zero, which breaks inverse-variance weighting; on the double arcsine scale the variance is roughly 1 / (n + 0.5), so every sample, including those with zero events, gets a usable weight. "
        "A pooled estimate is not tied to any one sample, so its back-transformation needs a single n, and the harmonic mean of the eight sample sizes is the compromise built into `transf.ipft.hm`. "
        "Each sample can be back-transformed with its own n, but there is no such choice for the pooled value, which is why the two functions exist. "
        "The interval limits are transformed with the same function, so they are exact on the transformed scale and asymmetric on the proportion scale."),
    "analyses/proportions-glmm": (
        "On the logit scale a study's estimate and its variance are tied together: the closer a study is to 0% or 100%, the larger its variance, so studies at 100% get a corrected value below 100% and the largest sampling variances of all, are pulled down and then down-weighted, and the pooled value is biased toward 50%. "
        "Measures such as the Freeman-Tukey transformation have variances that depend only on the sample size, which removes that tie. "
        "The price is the back-transformation, which needs a sample size: using the harmonic mean (12.6 here) is a convention that can misbehave when the sample sizes differ a lot. "
        "With proportions near 1 the intervals leave the range."),
})
HOWREAD.update({
    "notes/assembling-data-or": 'Entering the three trials as published odds ratios with confidence intervals recovers the log odds ratio to within 0.0149 and the sampling variance to within 0.0053 of the version computed from counts. The only source of the difference is the rounding of the published values. The random-effects model on the assembled data gives a pooled log odds ratio of -0.7445 (standard error 0.1857, tau squared 0.3361), which is 0.0006 from the fit that uses all 13 trials as counts (-0.7452). Prefer counts when a paper gives them, and use the converted values only when it does not.',
    "notes/ci-for-r2": 'The moderators explain 11.5 percent of the heterogeneity (tau squared falls from 0.0467 to 0.0413), but 44 studies cannot pin that down. The percentile interval runs from 0 to 69.6 percent and the BCa interval from 0 to 52.7 percent. About 22 percent of the resamples give an R squared of exactly 0, because the estimate is cut off there, so the bootstrap mean (21.1) lies above the estimate. The basic interval starts at -46.6 percent, which is impossible, so report the percentile or BCa interval.',
    "notes/models-with-or-without-intercept": 'The first two fits have the same tau squared (0.3615), the same QE (132.37) and the same fitted values. Only the meaning of the coefficients changes. With an intercept, the coefficients for random and systematic allocation (-0.4478 and 0.0890) are differences from alternate allocation (-0.5180), and QM = 1.7675 (p = 0.4132) tests whether the methods differ. Without an intercept the three coefficients are the three group means, and QM = 15.9842 (p = 0.0011) only says that the means are not all zero. Use the intercept form, or a contrast matrix, to compare levels.',
    "notes/convergence-problems-rma-mv": 'Five optimisers reach the same REML log-likelihood (-10.4788) for the easy three-level model, so that answer can be trusted. For the unstructured model the default optimiser reaches -7.2230. Nelder-Mead stops without converging at first, and with 10000 iterations it ends about 0.0005 lower, so it is slightly short of the best value. Impossible starting correlations stop the fit before it begins, because no 4 x 4 correlation matrix can have all its correlations equal to -0.5.',
    "notes/convergence-problems-rma": 'The four fits of tau squared by REML (default and three refits) differ by only 1.5e-05, because the search stops as soon as an update is smaller than the threshold. A difference in the fifth decimal place is therefore not a failure, and the printed tau squared is 0.0159. If estimates differ in the first or second digit, look at the likelihood instead. With 12 effects the profile of the restricted log-likelihood is shallow: it changes by about 0.11 between tau squared 0 and 0.02.',
    "notes/different-tau2-across-subgroups": 'Fitted separately, grades 1 to 3 have tau squared of 0.0412, 0.0421 and 0.1150 (grade 2 has only 6 studies), while the common model gives 0.0539 for all 48 studies. The likelihood ratio test of one tau squared against four is 1.116 on 3 degrees of freedom (p = 0.773), and the permutation test gives p = 0.580. There is no evidence that the heterogeneity differs between grades. The group means also differ only weakly (QM p = 0.113).',
    "notes/effect-size-conversion": 'The three routes rebuild different 2 x 2 tables from the same margins. For the second study (total 200) the odds ratio gives cells 48, 42, 72, 38, the phi coefficient gives 47, 43, 73, 37 and the chi-square statistic gives 61, 29, 59, 51. Counts are whole numbers, so the log odds ratio of a rebuilt table is close to the reported one but not equal to it (0.981 against 0.916 for the first study). The variance of a converted estimate comes from the interval first, then the z value, then the p value, and a study with only a z value and no estimate cannot be recovered. The pooled ratio from the six usable studies is 1.235.',
    "notes/increasing-tau2-when-adding-moderators": 'Adding grade as a moderator moves tau squared from 0.0499 to 0.0538, so it goes up. That can happen: when the moderator explains nothing, both values estimate the same variance, each with its own sampling error. The slope is 0.0148 per grade (standard error 0.0377), the omnibus test gives p = 0.6951 and the likelihood ratio test p = 0.7089. The fitted line in the figure is almost flat, so there is nothing here for the moderator to explain.',
    "notes/model-selection-with-glmulti-and-mumin": 'All 128 models are fitted by maximum likelihood so that their AICc values can be compared, and the chosen model is refitted by REML for reporting. With 41 studies and up to 9 parameters the AICc correction matters, and a smaller AICc is better. The first figure ranks the models, and the second shows how strongly each moderator is supported, with 0.8 as a rough guide and not a test. The multimodel prediction for the chosen profile has a 95% interval of 0.0399 to 0.3904.',
    "notes/model-selection-with-glmulti": 'Ranked by AICc, the best of the eight models has latitude (ablat) as its only moderator (AICc 24.04, weight 0.83). The runner-up has latitude and year (28.29, weight 0.10). Summed over the models, latitude has weight 0.94, year 0.12 and allocation 0.01. With 13 trials the ranking describes these data, and the p values of the chosen model do not account for the selection.',
    "notes/meta-regression-with-log-rr": 'The intercept (-0.5180) is the mean log risk ratio for alternate allocation, and its exponential is 0.60 (95% CI 0.25 to 1.41). The coefficient for random allocation (-0.4478) is a difference on the log scale, so its exponential, 0.64, is a ratio of two risk ratios. To get the risk ratio under random allocation, add the coefficient to the intercept and then exponentiate: 0.38 (95% CI 0.23 to 0.64). The figure draws the fitted risk ratio as a curve with its confidence band.',
    "notes/rma-uni-vs-rma-mv": 'For these data rma() and rma_mv() fit the same model: the mean log risk ratio is -0.7452 and the heterogeneity 0.3378 in both, and the REML log-likelihood is -12.5757. With t tests, rma_mv widens the interval to (-1.1505, -0.3399) and leaves the standard error at 0.1860. The Knapp and Hartung adjustment changes the standard error to 0.1867. Because the log-likelihoods agree, models from the two functions can be compared with the same information criteria.',
})
HOWREAD["faq"] = ("Each answer has the numbers that the code above printed. I squared, H squared and R squared are descriptive: they say how much of the variation between studies is "
                  "more than sampling error, and how much of that a moderator accounts for. A prediction interval is wider than a confidence interval because it also includes the "
                  "heterogeneity between studies. With few studies all of these are imprecise, so read them as rough guides.")
HOWREAD["recipes"] = ("Each recipe is a short piece of code that you can copy, with what it prints under Output. Recipe 1 creates the data that recipes 2 to 10 use, so run them in order. "
                      "Most recipes use the BCG vaccine trials, where the effect size is a log risk ratio unless the recipe says otherwise. Read each printed table as the result of the call just above it.")
HOWREAD["notes/regression-with-rma"] = ("The tables show the same regression fitted in two ways: an ordinary weighted regression and a meta-regression with rma(). "
                                        "The coefficients agree when the weights are the inverse sampling variances. The standard errors differ, because rma() treats the sampling variances as known "
                                        "and ordinary regression estimates a residual variance from the data.")
HOWREAD["help"] = (
    "The summary is a random-effects model of the 13 BCG trials. The estimate is the pooled log risk ratio (-0.7145, standard error 0.1798); a negative value means fewer cases among the vaccinated. "
    "tau squared (0.3132) is the spread of the true effects between trials, and I squared (92.2 percent) says that most of the variation between trials is real, not sampling noise. "
    "The Q statistic (152.2 on 12 degrees of freedom) tests that heterogeneity. Ask for the description of any function with the help call shown above.")
HOWREAD["datasets"] = (
    "The first table counts the data sets of the metadat collection (114, of which metafor for Python ships 110) and adds up their rows, columns and missing values. A shipped data set is loaded by its name with `load_dataset`. "
    "Four data sets (dat.lim2014, dat.maire2019, dat.metap and dat.moura2021) hold several objects and load as a dict. "
    "The loader inside metafor offers 110 of the 114 names; dat.crede2010, dat.hannum2020, dat.landenberger2005 and dat.lopez2019 are not shipped. The table at the end lists every data set of the collection with its title, size and topics.")
ONLY_KEYS: set[str] | None = None   # None: every analysis page is converted (wave 1); notes, recipes, FAQ and the rest are wave 2


def _tab_codes(text: str) -> dict:
    """Code of each tab (py, r) in the raw html tab blocks of a section."""
    return {k: _html.unescape(m.group(1)) for k in ("py", "r") for m in [re.search(r'<div class="tabpanel p-%s"><pre><code>(.*?)</code></pre></div>' % k, text, re.S)] if m}


def _fmt_sci(x: float) -> str:
    return "0" if x == 0 else f"{x:.1e}"


def _badge(tables: list[list[str]]) -> tuple[int, float, int]:
    """(rows compared, largest |Python minus R|, rows not ok) from the side-by-side tables, which are computed from the saved results at build time."""
    n = bad = 0
    big = 0.0
    for b in tables:
        h = _cells(b[0])
        di = next((i for i, x in enumerate(h) if x.startswith("Python minus R")), None)
        ci = h.index("Check") if "Check" in h else None
        for r in b[2:]:
            c = _cells(r)
            if di is None or di >= len(c):
                continue
            try:
                big = max(big, abs(float(c[di])))
            except ValueError:
                continue
            n += 1
            if ci is not None and ci < len(c) and not c[ci].lower().startswith("ok"):
                bad += 1
    return n, big, bad


def _pairs_to_check_dir(sec: str, name: str) -> str:
    return f"r-check/{sec}/{name}"


OUTDIR = Path(__file__).resolve().parent / "outputs"   # what the lesson script prints, stored beside the generator (outputs/<page>.txt)
OUTPUT_STATS: dict[str, dict] = {}


def _num_in(v: float, text: str) -> bool:
    """Is the number v printed in text, at the precision the print method uses (4, 3 or 2 decimals, or 4 significant digits)?"""
    cands = {f"{v:.4f}", f"{v:.3f}", f"{v:.2f}", f"{v:.4g}", f"{v:.3g}"}
    return any(c in text for c in cands if c not in ("0", "-0", "0.00", "-0.00"))


def _table_rows_found(b: list[str], text: str) -> tuple[int, int]:
    h = _cells(b[0])
    pi = h.index("Python") if "Python" in h else 1
    tot = got = 0
    for r in b[2:]:
        c = _cells(r)
        try:
            v = float(c[pi])
        except (ValueError, IndexError):
            continue
        tot += 1
        got += _num_in(v, text)
    return tot, got


CONVERT_ROOT = {"help", "datasets", "faq", "recipes"}   # root pages converted (Getting started is written by gen.py and has no R column)
KEEP_AS_IS = {"notes/rma-vs-lm-lme-lmer", "notes/rma-vs-lm-and-lme", "notes/index"}     # about R tools that Python lacks, or an index: kept as they are (listed on the R checks index)


def is_lesson(sec: str, name: str) -> bool:
    """A mirrored page that becomes a Python-only lesson with an evidence twin on r-check/."""
    if f"{sec}/{name}" in KEEP_AS_IS:
        return False
    return sec in ("analyses", "plots", "notes") or (not sec and name in CONVERT_ROOT)


def out_name(sec: str, name: str) -> str:
    """Name of the stored printed output (outputs/<this>.txt)."""
    return f"{sec}-{name}" if sec == "notes" else name
_TABS = re.compile(r"```\{raw\} html\n<div class=\"tabs\".*?\n```\n?", re.S)


def _drop_lang_labels(text: str, rcodes: list) -> str:
    """Leftover language labels: an `R:` fenced block goes to the evidence page, `Python:` before a block and `R, Python:` at the end of a line go."""
    def rblock(m):
        rcodes.append(m.group(1).rstrip("\n"))
        return ""
    text = re.sub(r"(?m)^R:\n\n```r\n(.*?)\n```\n\n?", rblock, text, flags=re.S)
    text = re.sub(r"(?m)^Python:\n\n(```python)", r"\1", text)
    text = re.sub(r"(?m)[ ]+R, Python:$", "", text)
    text = re.sub(r"(?m)^Both languages draw [^\n]*\n?", "", text)
    return text


def _detab(text: str, rcodes: list) -> str:
    """Each tab block becomes its Python code as a plain fenced block; the R code is kept for the R check page."""
    def one(m):
        c = _tab_codes(m.group(0))
        if "r" in c:
            rcodes.append(c["r"].rstrip("\n"))
        return ("```python\n" + c["py"].rstrip("\n") + "\n```\n") if "py" in c else ""
    return _TABS.sub(one, text)


def _rc_paths(sec: str, name: str) -> tuple[str, str, str, str]:
    """(link from the lesson to its check page, link back, link to the R checks index, check-page source path under SRC)."""
    if sec:
        return f"../r-check/{sec}/{name}.md", f"../../{sec}/{name}.md", "../index.md", f"r-check/{sec}/{name}.md"
    return f"r-check/{name}.md", f"../{name}.md", "index.md", f"r-check/{name}.md"


def _drop_empty_headings(text: str) -> str:
    """A heading with nothing under it (its tables moved to the evidence page) goes; a heading followed by a deeper heading is a parent and stays."""
    lines = text.split("\n")
    out, k, infence = [], 0, False
    while k < len(lines):
        ln = lines[k]
        if ln.startswith("```"):
            infence = not infence
        m = re.match(r"(#{2,6}) ", ln) if not infence else None
        if m:
            j = k + 1
            while j < len(lines) and not lines[j].strip():
                j += 1
            nxt = re.match(r"(#{1,6}) ", lines[j]) if j < len(lines) else None
            if j >= len(lines) or (nxt and len(nxt.group(1)) <= len(m.group(1))):
                k = j
                continue
        out.append(ln)
        k += 1
    return "\n".join(out)


_EVID_SUB = re.compile(r"\bR 5\.3-4\b|\(R only\)|\bR only\b|against mice|\(R values|R values\)|drawn in R|\bin R and Python\b|differences? from R\b|against the R\b")


def _split_evidence_subsections(text: str) -> tuple[str, str]:
    """A sub-heading that names R values (R 5.3-4 values, R only, ...) takes its whole sub-section to the evidence page."""
    lines = text.split("\n")
    keep, moved, k, infence = [], [], 0, False
    while k < len(lines):
        ln = lines[k]
        if ln.startswith("```"):
            infence = not infence
        m = re.match(r"(#{3,6}) (.*)", ln) if not infence else None
        if m and _EVID_SUB.search(m.group(2)):
            lvl = len(m.group(1))
            j = k + 1
            fence = False
            while j < len(lines):
                if lines[j].startswith("```"):
                    fence = not fence
                mm = re.match(r"(#{1,6}) ", lines[j]) if not fence else None
                if mm and len(mm.group(1)) <= lvl:
                    break
                j += 1
            moved += lines[k:j]
            k = j
            continue
        keep.append(ln)
        k += 1
    return "\n".join(keep), "\n".join(moved)


def _count_line(n: int, big: float, bad: int) -> str:
    """The one line of an evidence page that the lesson's badge repeats: values in the tables of this page, largest difference, rows above the tolerance."""
    return (f'<p class="count-line" data-n="{n}" data-big="{_fmt_sci(big)}" data-bad="{bad}"><strong>Values listed on this page: {n}</strong> '
            f'(Python beside R, in the tables below). Largest difference {_fmt_sci(big)}; {bad} above the tolerance of the check. The badge on the lesson shows these same numbers.</p>')


def _unit_note(cmp_body: str, n: int) -> str:
    """When the summary text counts values or quantities with a number other than the rows listed on this page, say what the two counts are."""
    nums = {int(x) for x in re.findall(r"\b(\d+) (?:values|quantities)\b", cmp_body)}
    if not nums or nums == {n}:
        return ""
    return (f"*About the counts.* The tables on this page list {n} values. The text below may count saved quantities that are not all listed in a table "
            f"(it names {', '.join(str(x) for x in sorted(nums))}), so its numbers can differ from the {n} listed here.\n\n")


_SM_INTRO = ("This code imports statsmodels, which metafor for Python does not install and which is not in the environment that builds this site. "
             "Install it yourself first (`python -m pip install statsmodels`) to run the code. "
             "The output below was printed by a run in a separate Python 3.13 environment that already had statsmodels 0.15.0 (NumPy 2.3.3, SciPy 1.16.2, pandas 2.3.3); nothing was installed to make it. "
             "What the code prints:")
_OUT_INTRO = {"notes/regression-with-rma": _SM_INTRO, "notes/two-stage-analysis": _SM_INTRO}   # pages whose code needs statsmodels
_OUT_INTRO["analyses/crede2010"] = ("What the code above prints, once the data set has been exported from R as the comment at the top of the code says "
                                    "(it is not bundled with the Python package):")


def restructure_page(md: str, sec: str, name: str) -> str:
    """Lesson page (Python only: code, Python results, one figure, how to read this, links, a badge that links to the evidence page).
    The tables that set Python beside R go to the evidence page r-check/<sec>/<name>."""
    if ONLY_KEYS is not None and f"{sec}/{name}" not in ONLY_KEYS:
        return md
    head, sep, rest = md.partition("\n## ")
    if not sep:
        return md
    pre, secs = split_h("## " + rest, 2)
    d = dict(secs)
    wave2 = sec == "notes" or (not sec and name in ("faq", "recipes"))
    if "Results" not in d and sec != "plots" and not wave2:
        return md
    if sec != "plots" and not wave2 and not any(_is_sbs(b) for b in _blocks_of(d["Results"])):
        return md
    d.setdefault("Results", "")
    if not any(h == "Results" for h, _ in secs):
        _at = next((i for i, (h, _) in enumerate(secs) if h in ("Agreement across languages", "Notes", "Compared with R", "How to read it", "Not yet available", "Credit", "Source", "Source of the idea", "Licence and credit")), len(secs))
        secs = secs[:_at] + [("Results", "")] + secs[_at:]
    title = head.split("\n", 1)[0].lstrip("# ").strip()
    key = f"{sec}/{name}" if sec else name
    _on = out_name(sec, name)
    out_txt = (OUTDIR / f"{_on}.txt").read_text(encoding="utf-8").strip("\n") if (sec in ("analyses", "notes") or name in ("faq", "recipes")) and (OUTDIR / f"{_on}.txt").exists() else ""
    main_res, chk_blocks, pending = [], [], None
    _res_text, _moved = _split_evidence_subsections(d["Results"])
    rblocks = _blocks_of(_res_text)
    ev_moved = [_blocks_of(_moved)] if _moved.strip() else []
    for k, b in enumerate(rblocks):
        if b[0].startswith("#"):
            nxt = next((x for x in rblocks[k + 1:] if x[0].startswith("#") or _is_sbs(x)), None)
            pending = b if nxt is not None and _is_sbs(nxt) else None
            main_res.append(b)
            continue
        if _is_sbs(b):
            if pending:
                chk_blocks.append(pending)
                pending = None
            chk_blocks.append(b)
            py = _py_only(b)
            if py and out_txt:   # the printed output is shown: a table whose values the output already prints is left to the evidence page
                tot, got = _table_rows_found(b, out_txt)
                st = OUTPUT_STATS.setdefault(name, dict(tot=0, got=0, kept=0, dropped=0))
                st["tot"] += tot
                st["got"] += got
                if tot and got / tot >= 0.6:
                    st["dropped"] += 1
                    py = None
                else:
                    st["kept"] += 1
            if py:
                main_res.append(py)
            continue
        main_res.append(b)
    res_txt = _filter_sentences("\n\n".join("\n".join(b) for b in main_res), strict="w2" if wave2 else True)
    res_txt = _drop_empty_headings(res_txt)
    read = HOWREAD.get(key) or _condense_read(d.get("How to read it", ""))
    tl = r_title_line(sec, name) if sec else ""
    lead_, _, tail_ = tl.partition(": ")
    link = ({"R version of this analysis": "Wolfgang Viechtbauer's own explanation",
             "R write-up on the same data": "Wolfgang Viechtbauer's write-up on the same data",
             "Related R write-up": "A related write-up by Wolfgang Viechtbauer",
             "R functions used here": "Wolfgang Viechtbauer's reference pages for the functions used here",
             "R version of this plot": "Wolfgang Viechtbauer's own page on this plot"}.get(lead_, "") + ": " + re.sub(r" \(R has no separate [^)]*\)", "", tail_)) if tail_ and lead_ in (
        "R version of this analysis", "R write-up on the same data", "Related R write-up", "R functions used here", "R version of this plot") else ""
    rcodes: list = []
    out = [head.rstrip("\n") + "\n\n@@BADGE@@\n"]
    for h, b in secs:
        if h in ("Compared with R", "How to read it", "Agreement across languages", "What differs from the R packages", "Licence and credit"):
            continue
        if h == "Results":
            if out_txt and not any(x.startswith("## Output") for x in out):   # a page without a Steps section prints its output before the results
                _add = OUTDIR / f"{_on}.add.py"
                if _add.exists():   # the code above prints nothing: the lines that print the results are shown, as on the pages with a Steps section
                    out.append("## Output\n\nThe code above fits the models and prints nothing. Add these lines at the end to print the results:\n\n```python\n"
                               + _add.read_text(encoding="utf-8").strip("\n") + "\n```\n\nWhat the code prints with those lines added:\n\n```text\n" + out_txt + "\n```\n")
                else:
                    out.append("## Output\n\n" + _OUT_INTRO.get(key, "What the code above prints:") + "\n\n```text\n" + out_txt + "\n```\n")
            if res_txt.strip():
                out.append(f"## Results\n\n{res_txt}\n")
            out.append("## How to read this\n\n" + (read + "\n\n" if read else "") + (link + "\n" if link else ""))
            continue
        b = _drop_lang_labels(b, rcodes)
        b, _mv = _split_evidence_subsections(b)
        if _mv.strip():
            ev_moved.append(_blocks_of(_mv))
        body = _detab(b, rcodes)
        _bl, _extra = [], []
        for _b in _blocks_of(body):
            if _is_sbs(_b):
                _extra.append(_b)
                _py = _py_only(_b)
                if _py:
                    _bl.append(_py)
            else:
                _bl.append(_b)
        if _extra:
            chk_blocks += _extra
        _keepsec = ("Not yet available", "Credit", "Source", "Source of the idea", "Reproducibility", "Notes", "Licence and credit")
        body = _filter_sentences("\n\n".join("\n".join(x) for x in _bl), strict=("w2" if wave2 else True) if ((h in ("Description", "Steps", "Runnable part")) or (wave2 and h not in _keepsec)) else False).strip()
        if wave2 and h in ("Notes", "Not yet available"):   # lines that talk about both languages or R only go
            body = re.sub(r"(?m)^[-*] (?:Language idioms|Not yet available: nothing needed)[^\n]*(?:\n(?:  |\t)[^\n]*)*\n?", "", body)
            body = "\n\n".join(p for p in body.split("\n\n") if not re.search(r"in both languages|R-only part of the original", p)).strip()
        if h == "Notes":
            body = body.replace("Tested differences from R that you may run into:", "Things to watch in Python:")
        if h == "Steps":   # a step that only says "compare with R" goes; "..., then compare with R" loses its tail
            body = re.sub(r"(?m)^\d+\. (?:Compare|Check)\b[^\n]*\bR\b[^\n]*\n?", "", body)
            body = re.sub(r"(?m)^(\d+\. [^\n]*?),? (?:then |and )compare (?:the numbers )?(?:with R|R and Python)\.$", r"\1.", body)
        if h == "Description":
            body = "\n\n".join(body.split("\n\n")[:2])
        _hd = "Code" if h == "Steps" else h
        if wave2 and h == "Not yet available":
            body = re.sub(r"^(?:---\s*)+", "", body).strip()
            if body.startswith("Inspired by"):
                _hd = "Source of the idea"
        out.append(f"## {_hd}\n\n{body}\n")
        if h == "Steps" and out_txt:
            _add = OUTDIR / f"{_on}.add.py"
            if _add.exists():
                out.append("## Output\n\nThe code above fits the models and prints nothing. Add these lines at the end to print the results:\n\n```python\n"
                           + _add.read_text(encoding="utf-8").strip("\n") + "\n```\n\nWhat the code prints with those lines added:\n\n```text\n" + out_txt + "\n```\n")
            else:
                out.append("## Output\n\n" + _OUT_INTRO.get(key, "What the code above prints:") + "\n\n```text\n" + out_txt + "\n```\n")
    out.append("## Licence and credit\n\n" + d["Licence and credit"] + "\n")
    chk_txt = "\n\n".join("\n".join(b) for b in chk_blocks)
    for _mb in ev_moved:
        chk_txt += "\n\n" + "\n\n".join("\n".join(x) for x in _mb)
    # the badge counts exactly the tables the evidence page prints: the side-by-side tables and the ones moved from the lesson's own sections
    n, big, bad = _badge([b for b in chk_blocks if _is_sbs(b)] + [b for _mb in ev_moved for b in _mb if _is_sbs(b)]
                         + [b for b in _blocks_of(d.get("Compared with R", "")) if _is_sbs(b)])   # the tables of the summary section are printed on the evidence page too
    if sec == "plots":   # a plot lesson's evidence page is the page as it was: count the tables it really prints
        n, big, bad = _badge([b for b in _blocks_of(md) if _is_sbs(b)])
    to_ev, back, to_idx, ev_path = _rc_paths(sec, name)
    _orig = ORIG_BODY.get(key, "")
    r_imgs = [m for m in _IMG.finditer(_orig) if _ALT_R.search(m.group(1)) or re.search(r"[-_]R\.png$", m.group(2))] if sec != "plots" else []
    if not n and (sec == "plots" or r_imgs):
        badge = f"Checked against R metafor 5.3-4 by eye, not by numbers: the Python and R figures were put side by side. [Details]({to_ev})"
    elif not n:
        badge = f"The R version of the code for this page, and what was recorded about it, is on the [details page]({to_ev})."
    elif bad:
        badge = (f"Checked against R metafor 5.3-4: {n} values, {bad} of them above the tolerance of the check (largest difference {_fmt_sci(big)}). "
                 f"The recorded reason is on the [details page]({to_ev}).")
    else:
        badge = f"Checked against R metafor 5.3-4: {n} values, largest difference {_fmt_sci(big)}. [Details]({to_ev})"
    main = _drop_empty_headings("\n".join(out)).replace("@@BADGE@@", badge)
    # the evidence page
    cmp_body = d.get("Compared with R", "")
    crumb = f'<a href="{"../" if sec else ""}index.html">R checks</a> / {esc(title)}'
    if sec == "plots":   # the evidence page of a plot lesson is the page as it was, with both figures
        o_head, o_sep, o_rest = md.partition("\n## ")
        o_body = o_head.split("\n", 1)[1] if "\n" in o_head else ""
        m_ = re.match(r"(\n*```\{raw\} html\n<p class=\"crumb\">.*?\n```\n)", o_body, re.S)
        o_after = o_body[m_.end():] if m_ else o_body
        o_after = re.sub(r"\]\(\.\./([^)]+)\)", lambda m_: "](../../" + m_.group(1) + ")", o_after + o_sep + o_rest)
        o_after = re.sub(r"\]\((?!https?:|#|\.\./|/)([^)]+?\.(?:png|md)(?:#[^)]*)?)\)", lambda m_: "](../../plots/" + m_.group(1) + ")", o_after)
        full = (f"# Figures checked against R: {title}\n\n" + raw(f'<p class="crumb"><a href="../index.html">R checks</a> / {esc(title)}</p>')
                + f"\n[Back to the lesson: {title}]({back})\n\n" + (raw(_count_line(n, big, bad)) + "\n\n" if n else "") + o_after.lstrip("\n"))
        CHECKS[key] = {"title": f"Figures checked against R: {title}", "name": name, "sec": sec, "short": title, "md": full, "n": n, "big": big, "bad": bad, "path": ev_path}
        return main
    ep = [f"# Numbers checked against R: {title}\n", raw(f'<p class="crumb">{crumb}</p>'),
          f"This page is for readers who want to see how closely the numbers of [{title}]({back}) match R `metafor` 5.3-4. "
          "The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.\n",
          f"[Back to the lesson: {title}]({back})\n"]
    if n:
        ep.append(raw(_count_line(n, big, bad)))
    if rcodes:
        ep.append("## R code\n\n```r\n" + "\n\n".join(rcodes) + "\n```\n")
    if chk_txt.strip():
        ep.append("## Python beside R\n\n" + chk_txt + "\n")
    if r_imgs:
        _pre = ("../../" + sec + "/") if sec else "../"
        ep.append("## Figures drawn in R\n\nThe lesson shows the Python figure. The same figure drawn by R:\n\n"
                  + "\n\n".join(f"![{m.group(1)}]({_pre}{m.group(2)})" for m in r_imgs) + "\n")
    if cmp_body.strip():
        ep.append("## Summary of the check\n\n" + _unit_note(cmp_body, n) + cmp_body + "\n")
    ep.append("## Licence and credit\n\n" + d["Licence and credit"] + "\n")
    CHECKS[key] = {"title": f"Numbers checked against R: {title}", "name": name, "sec": sec, "short": title, "md": "\n".join(ep),
                   "n": n, "big": big, "bad": bad, "path": ev_path}
    return main


def wave_md(row: dict, text: str, fig_dir: str, known: dict) -> str:
    """One mirrored page as MyST markdown: tabs for the three languages, links between mirrored pages rewritten to the
    site paths, figures pointed at the copies, and the licence notice."""
    slug = row["slug"]
    sec, name = wave_target(slug)
    text = clean(text).replace("agree to about", "agree to within about")
    # the lists of scripts behind the saved results name all three files; this site lists the R and Python ones
    text = re.sub(r"(`[\w.-]+\.R`), `\.py`, `\.jl`", r"\1 and `.py`", text)
    text = re.sub(r"(`[\w.-]+\.R`), (`[\w.-]+\.py`), (?:and )?`[\w.-]*\.jl`", r"\1 and \2", text)
    text = re.sub(r"(`[\w.-]+\.R`), `\.py` and `\.jl`", r"\1 and `.py`", text)
    # three-way wording the filter leaves when it only counts languages (this site shows two)
    for old, new in (("because the three languages behave differently", "because R and Python behave differently"),
                     ("in all three languages", "in both languages"), ("Result in all three languages", "Result in both languages"),
                     ("\n### The three figures\n", "\n### The two figures\n")):
        text = text.replace(old, new)   # the pages state measured differences; one wording on both sites
    def link(m):
        tgt = m.group(1)
        if tgt not in known:
            return m.group(0)
        s2, n2 = known[tgt]
        return "](" + _rel(sec, s2, n2) + (m.group(2) or "") + ")"
    text = re.sub(r"\]\(\.\./([a-z0-9-]+)/page\.md(#[^)]*)?\)", link, text)
    # figures sit next to the page: <name>_files/<file>
    text = re.sub(r"(!\[[^\]]*\]\()([^)/:]+\.png)\)", lambda m: f"{m.group(1)}{fig_dir}/{m.group(2)})", text)
    title_line, rest = text.split("\n", 1)
    title = title_line.lstrip("# ").strip()
    if not sec and name == "datasets":   # Python-only title on the lesson
        title = title.replace("in R and Python", "in Python")
    if sec == "analyses":
        crumb = '<a href="index.html">Analysis examples</a>'
    elif sec == "notes":
        crumb = '<a href="index.html">Tips and notes</a>' if name != "index" else ""
    elif sec == "plots":
        crumb = '<a href="../plots.html">Plots</a>'
    else:
        crumb = ""
    head = f"# {title}\n\n" + (raw(f'<p class="crumb">{crumb} / {esc(title)}</p>') + "\n" if crumb else "")
    tl = r_title_line(sec, name)
    if tl:
        head += tl + "\n\n"
    if not sec and name == "updates":   # one change history: no internal file names, no copy of R's news (a link instead)
        for old_, new_ in (("Each entry is taken from the project's working notes for that day (the list of entries with the note behind each one is kept in `entries.json` beside this page).",
                            "Each entry is taken from the project's notes for that day."),
                           ("The history of the R package itself is in its own news file, which this site shows on the News page.",
                            f"The history of the R package itself is in [its own news file]({RL.NEWS})."),
                           ("(the worst case in the working notes is", "(the worst case recorded is"),
                           ("are quoted from the working notes of that day", "are quoted from the project's notes of that day"),
                           ("Dates are local dates of the working notes.", "Dates are local dates.")):
            assert old_ in rest, f"updates: {old_[:50]}"
            rest = rest.replace(old_, new_)
    if not sec and name == "datasets":   # each data set row links its page on the metadat site (addresses are fetched and checked after the build)
        a_, b_ = rest.index("### All datasets"), rest.index("### ", rest.index("### All datasets") + 5)
        rest = rest[:a_] + re.sub(r"^\| `(dat\.[A-Za-z0-9_]+)` \|", lambda m: f"| [`{m.group(1)}`]({RL.META}{m.group(1)}.html) |", rest[a_:b_], flags=re.M) + rest[b_:]
    if not sec and name == "datasets":   # the table has one column that says "yes" in every row: dropped
        a_ = rest.index("### All datasets")
        b_ = rest.index("### ", a_ + 5)
        tbl = rest[a_:b_].split("\n")
        rows = [x for x in tbl if x.startswith("| ")]
        assert rows and all(x.rstrip().endswith("| yes |") for x in rows[2:]), "datasets: the last column is no longer all yes"
        tbl = ["|" + "|".join(x.strip().strip("|").split("|")[:-1]) + "|" if x.startswith("|") else x for x in tbl]
        rest = rest[:a_] + "\n".join(tbl) + rest[b_:]
        old_ = "the last column says whether Python gives the same number of objects, rows, columns and missing values and the same sum of all numbers."
        assert old_ in rest
        rest = rest.replace(old_, "Python gives the same number of objects, rows, columns and missing values and the same sum of all numbers for every dataset.")
    if not sec and name == "recipes":   # the recipes carry Python and R as two labelled blocks: one tab pair, Python first, like every other page
        rest = tabify(re.sub(r"^(?:Python|R)\n\n(?=```)", "", rest, flags=re.M), "tabs-recipes")
        rest = re.sub(r"^(## (?:[2-9]|10)\. .*)\n", lambda m: m.group(1) + "\n\n*Uses the data frame `dat` built in recipe 1: run recipe 1 first.*\n", rest, flags=re.M)
    body = figure_headings(_tab_runs(rest, f"tabs-{slug}"))
    ORIG_BODY[f"{sec}/{name}" if sec else name] = body
    if sec != "plots":   # the plot pages exist to compare the two drawings; every other page keeps the Python figure only
        body, n_r, kind = one_figure(body, f"{sec}/{name}" if sec else name)
        if n_r:
            ONE_FIG_LOG.append((f"{sec}/{name}" if sec else name, n_r, kind))
    body = body.replace("- Documentation and help (`help`)", f"- [Documentation and help]({_rel(sec, '', 'help')})").replace("- Frequently asked questions (`faq`)", f"- [Frequently asked questions]({_rel(sec, '', 'faq')})")
    if sec in ("analyses", "notes"):
        body, n_s = drop_r_summary(body)
        if n_s:
            ONE_FIG_LOG.append((f"{sec}/{name}", 0, "summary"))
    page = head + body.strip() + "\n\n## Licence and credit\n\n" + raw(GPL) + "\n"
    if is_lesson(sec, name):
        page = restructure_page(page, sec, name)
        if sec == "plots" and f"plots/{name}" in CHECKS:
            page, _n, _k = one_figure(page, f"plots/{name}")
    return link_bare_doku(page)


def wave_pages(dst: Path) -> list[dict]:
    """All mirrored pages with their text read, in the order of the ledger."""
    rows = wave_rows(dst)
    for r in rows:
        r["dir"] = dst / r["wave"] / r["slug"]
        r["text"] = PT.apply(r["slug"], (r["dir"] / "page.python.md").read_text(encoding="utf-8"))   # wording for a public reader, applied once, before the text is used anywhere
        r["sec"], r["name"] = wave_target(r["slug"])
    return rows


def wave_plots_md() -> str:
    """Section of the Plots page that lists the mirrored plot pages, and the hidden toctree that gives them a sidebar."""
    rows = [r for r in wave_rows() if r["slug"].startswith("plots-")]
    li = []
    for r in rows:
        sec, name = wave_target(r["slug"])
        li.append(f'<tr><td><a href="plots/{name}.html">{esc(r["title"])}</a></td></tr>')
    body = ('<p>These pages go with the plots of the R metafor project: each one fits the same models in Python and R, draws the figure with both, '
            'and tabulates the numbers behind it.</p><table class="ref aidx"><thead><tr><th>Plot page</th></tr></thead><tbody>\n' + "\n".join(li) + "\n</tbody></table>")
    return ("\n## More plot pages\n\n" + raw(body) + "\n```{toctree}\n:hidden:\n:maxdepth: 1\n\n"
            + "\n".join(f"plots/{wave_target(r['slug'])[1]}" for r in rows) + "\n```\n")


def notes_index_extra(rows: list[dict]) -> str:
    """The tips index page lists 30 notes; two superseded notes are listed here so every page is reachable."""
    shown = set(re.findall(r"\(\.\./(tips-[a-z0-9-]+)/page\.md", next(r["text"] for r in rows if r["slug"] == "tips")))
    old = [r for r in rows if r["slug"].startswith("tips-") and r["slug"] not in shown and f"notes/{r['name']}" not in EVIDENCE_STYLE]
    if not old:
        return ""
    items = "\n".join(f"- [{r['title']}]({r['name']}.md)" for r in old)
    return "\n\n## Older notes kept for their links\n\n" + items + "\n"


def wave_index_rows(rows: list[dict]) -> str:
    out = []
    for r in rows:
        if not r["slug"].startswith("analyses-"):
            continue
        out.append(f'<tr><td><a href="{r["name"]}.html">{esc(r["title"])}</a>{_chk_link("analyses", r["name"])}</td><td>{esc(_first_sentence(r["text"]))}</td></tr>')
    return "\n".join(out)


# pages that cover the same plot or tip: each says so and links the other (the old addresses stay, so no link breaks)
COMPANIONS = {
    "plots/gosh": ("gosh-plot", "the step-by-step page on the same plot, with the data typed in and each step explained"),
    "plots/gosh-plot": ("gosh", "the short page with the Python and R figures side by side"),
    "plots/labbe": ("labbe-plot", "the step-by-step page on the same plot"),
    "plots/labbe-plot": ("labbe", "the short page with the Python and R figures side by side"),
    "plots/orchard": ("forest-plot-orchard-style", "the step-by-step page that builds the orchard-style forest plot"),
    "plots/forest-plot-orchard-style": ("orchard", "the short page with the Python and R figures side by side"),
    "plots/funnel": ("funnel-plot-with-limit-estimate", "the funnel plot with the limit estimate (adjusted for small-study effects)"),
    "plots/funnel-plot-with-limit-estimate": ("funnel", "the basic funnel plot, which this page builds on"),
    "plots/contour-enhanced-funnel-plot-2": ("funnel", "the basic funnel plot, which this page builds on"),
    "notes/model-selection-with-glmulti": ("model-selection-with-glmulti-and-mumin", "the same tip, extended to a second model-selection package"),
    "notes/model-selection-with-glmulti-and-mumin": ("model-selection-with-glmulti", "the shorter version that uses glmulti alone"),
}
# a page whose topic is now covered elsewhere becomes a short page that sends the reader on (and the browser, after a moment)
REDIRECTS = {"notes/rma-vs-lm-and-lme": ("rma-vs-lm-lme-lmer", "rma() next to lm(), lme() and lmer()")}


EVIDENCE_STYLE = {"notes/rma-vs-lm-lme-lmer", "notes/rma-vs-lm-and-lme"}   # pages about R differences: reachable only from the R checks index, not from the learner sidebar
EVIDENCE_BANNER = ('<p class="note"><strong>Evidence-style page, not a lesson.</strong> This page is about differences from R: it sets <code>rma()</code> beside R\'s <code>lm()</code>, '
                   '<code>lme()</code> and <code>lmer()</code>, which Python does not have, and it shows the numbers of both. It has no separate R check page, because the R numbers are on this page. '
                   'It is listed on the <a href="../r-check/index.html#pages-about-the-differences-from-r">R checks</a> page under "Pages about the differences from R".</p>')


def merge_pointers(sec: str, name: str, md: str) -> str:
    key = f"{sec}/{name}"
    md = _merge_pointers(sec, name, md)
    return _evidence_style(key, md) if key in EVIDENCE_STYLE else md


def _evidence_style(key: str, md: str) -> str:
    """Mark the page as an evidence-style page: a banner under the title, and no place in any learner toctree (orphan)."""
    title, _, rest = md.partition("\n")
    if key in REDIRECTS:
        return "---\norphan: true\n---\n\n" + md
    return "---\norphan: true\n---\n\n" + title + "\n\n" + raw(EVIDENCE_BANNER) + "\n" + rest.lstrip("\n")


def _merge_pointers(sec: str, name: str, md: str) -> str:
    key = f"{sec}/{name}"
    if key in REDIRECTS:
        tgt, ttl = REDIRECTS[key]
        title = md.split("\n", 1)[0]
        return (f"{title}\n\n" + raw(f'<meta http-equiv="refresh" content="3; url={tgt}.html"><p class="note"><strong>This page has moved.</strong> '
                                       f'Its topic is covered by <a href="{tgt}.html">{esc(ttl)}</a>; you are taken there in a few seconds.</p>')
                + "\n## Licence and credit\n\n" + raw(GPL) + "\n")
    if key in COMPANIONS:
        tgt, what = COMPANIONS[key]
        line = f"*Related page on the same subject:* [{tgt.replace('-', ' ')}]({tgt}.md), {what}.\n\n"
        head, sep, rest = md.partition("\n## ")
        return head.rstrip("\n") + "\n\n" + line + sep + rest if sep else md
    return md


def build_wave(write, SRC: Path, dst: Path) -> None:
    rows = wave_pages(dst)
    known = {r["slug"]: (r["sec"], r["name"]) for r in rows}
    for r in rows:
        sec, name = r["sec"], r["name"]
        outdir = SRC / sec if sec else SRC
        fig_dir = f"{name}_files"
        md = wave_md(r, r["text"], fig_dir, known)
        md = merge_pointers(sec, name, md)
        if r["slug"] == "tips":
            md = md.replace("\n## Licence and credit", notes_index_extra(rows) + "\n## Licence and credit", 1)
            md += "\n```{toctree}\n:hidden:\n:maxdepth: 1\n\n" + "\n".join(x["name"] for x in rows if x["sec"] == "notes" and x["name"] != "index" and f"notes/{x['name']}" not in EVIDENCE_STYLE) + "\n```\n"
        write(outdir / f"{name}.md", md)
        for img in sorted(r["dir"].glob("*.png")):
            (outdir / fig_dir).mkdir(parents=True, exist_ok=True)
            shutil.copy2(img, outdir / fig_dir / img.name)
    for key, c in CHECKS.items():
        write(SRC / c["path"], c["md"])
    mt = (dst / "match-r" / "page.md").read_text(encoding="utf-8")
    tw = three_way_md(mt, dst, rows)   # "What is new since the last build" stays here: its bullets name the Julia port, which only this page may do
    write(SRC / "three-way.md", tw)
    write(SRC / "match-r.md", match_python_md(dst) + "\n```{toctree}\n:hidden:\n:maxdepth: 1\n\nr-check/index\n```\n")
    write(SRC / "r-check" / "index.md", rcheck_index_md())


# ---------------------------------------------------------------------------- the one three-way page, and this site's own summary
THREE_WAY_EXTRA: list[str] = []      # sections gen.py adds (the per-function table and the evidence groups); markdown with raw html
JULIA_SITE = ""                       # base address of the Julia site (set by gen.py from site-links.json)
REPORTS = Path(__file__).resolve().parent / "_build" / "audience-reports"


def _sci(x: float) -> str:
    return "0" if x == 0 else f"{x:.1e}"


def page_agreement(dst: Path) -> list[dict]:
    """Per worked page: number of values compared and the largest |a - b| / max(1, |a|) for Python and for Julia against R."""
    import math
    pol = json.loads((dst / "match-r" / "agreement-policy.json").read_text(encoding="utf-8"))
    out = []
    dirs = [(r["slug"], r["title"], dst / r["wave"] / r["slug"]) for r in wave_rows(dst)]
    dirs.append(("multilevel-vcalc", "Multilevel model with vcalc", dst / "analyses-d" / "multilevel-vcalc"))
    for slug, title, d in dirs:
        files = [d / f"results_{l}.json" for l in ("R", "Python", "Julia")]
        if not all(f.exists() for f in files):
            continue
        p = pol["pages"].get(slug, {})
        tol = p.get("tol", pol["default_tol"])
        ex = [re.compile(x) for x in p.get("exclude", [])]
        L = [dict(_flat(json.loads(f.read_text(encoding="utf-8")))) for f in files]
        row = dict(slug=slug, title=title, tol=tol)
        for i, lang in ((1, "py"), (2, "jl")):
            worst, n = 0.0, 0
            for k, a in L[0].items():
                if k not in L[i] or any(e.search(k) for e in ex):
                    continue
                b = L[i][k]
                if math.isnan(a) or math.isnan(b):
                    continue
                n += 1
                worst = max(worst, abs(a - b) / max(1.0, abs(a)))
            row[lang], row["n_" + lang] = worst, n
        out.append(row)
    return out


def visible_notes() -> list[tuple[str, str]]:
    """(page, note) for every visible note on R recorded by audience.py (r-exception, r-issue)."""
    out = []
    for f in sorted(REPORTS.glob("*.md")):
        for ln in f.read_text(encoding="utf-8").splitlines():
            if ln.startswith("Visible notes: "):
                for x in json.loads(ln[len("Visible notes: "):]):
                    out.append((f.stem.split("__")[-2] if "__" in f.stem else f.stem, x["text"]))
    return out


def three_way_md(text: str, dst: Path, rows: list[dict]) -> str:
    """R, Python and Julia side by side, in one place: the shared comparison page, then the per-page table, the
    per-function table and the evidence groups (from gen.py), and the notes on R."""
    text = re.sub(r"\]\(([a-z-]+)\.html(#[^)]*)?\)", lambda m: f"]({m.group(1)}.md{m.group(2) or ''})", clean(text))
    for _o, _n in PT.PAGE["three-way"]:
        text = PT.sub_once(text, _o, _n, "three-way")
    title, rest = text.split("\n", 1)
    known = {r["slug"]: (r["sec"], r["name"]) for r in rows}
    intro = ('<p class="note">This is the one page of this site that shows R, Python and Julia side by side. Every other page shows Python and R only. '
             + (f'The Julia version has <a href="{esc(JULIA_SITE)}">its own site</a>. ' if JULIA_SITE else "")
             + 'R metafor is by Wolfgang Viechtbauer: <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>.</p>')
    ag = page_agreement(dst)
    trs = []
    for r in ag:
        sec, name = known.get(r["slug"], ("analyses", r["slug"]))
        href = f"{sec + '/' if sec else ''}{name}.html"
        jl = (f'<a href="{esc(JULIA_SITE + href)}">Julia</a>' if JULIA_SITE else "")
        ok = lambda x: x <= r["tol"]   # noqa: E731
        verdict = "within tolerance" if ok(r["py"]) and ok(r["jl"]) else "over tolerance: " + " and ".join(n for n, k in (("Python", "py"), ("Julia", "jl")) if not ok(r[k]))
        trs.append(f'<tr><td><a href="{href}">{esc(r["title"])}</a>' + (f' <span class="small">({jl})</span>' if jl else "") + f'</td><td>{r["n_py"]}</td>'
                   f'<td>{_sci(r["py"])}</td><td>{_sci(r["jl"])}</td><td>{r["tol"]:g}</td><td>{esc(verdict)}</td></tr>')
    sec7 = ("## 7. Every worked page, Python and Julia against R\n\n" + raw(
        f"<p>All {len(ag)} worked pages with saved results from R, Python and Julia. A difference is |a - b| / max(1, |a|), the largest over the values of the page; "
        "the build fails when a page goes over its tolerance. Values that the policy file excludes (random draws, run times, optimiser flags) are left out, as in section 2.</p>"
        '<div class="table-scroll"><table class="ref prose-table"><thead><tr><th>Page</th><th>Values compared</th><th>Largest Python minus R</th><th>Largest Julia minus R</th>'
        "<th>Tolerance</th><th>Verdict</th></tr></thead><tbody>" + "".join(trs) + "</tbody></table></div>") + "\n")
    notes = visible_notes()
    sec10 = ("## 10. Notes on R shown on the worked pages\n\n" + raw(
        "<p>Places where a worked page says, in a visible note, that R could not be run as written or has no result for an option. Each note is on the page itself, for both versions.</p>"
        + ("<ul>" + "".join(f"<li><code>{esc(pg)}</code>: {esc(t)}</li>" for pg, t in notes) + "</ul>" if notes else "<p>None recorded.</p>")) + "\n")
    if (LEDGERS / "LEDGER-python.csv").exists():   # the scoreboard was built from the recounted ledgers of the project notes
        rest = rest.replace("recounted on 2026-12-01) in the shared content folder of this project.",
                            "recounted on 2026-12-01; final recount of that evening, as in the project's ledger recount note).")
    body = rest.split("\n## Where the numbers come from", 1)
    tail = "\n## Where the numbers come from" + body[1] if len(body) > 1 else ""
    return ("# R, Python and Julia compared\n\n" + raw(intro) + "\n" + body[0].strip() + "\n\n" + sec7 + "\n".join(THREE_WAY_EXTRA) + "\n" + sec10
            + tail + "\n\n## Licence and credit\n\n" + raw(GPL) + "\n")


def match_python_md(dst: Path) -> str:
    """How closely metafor for Python matches R: this site's own summary; the side-by-side view is three-way.html."""
    import csv
    from collections import Counter
    rows = list(csv.DictReader(open(dst / "match-r" / "LEDGER-python.csv", encoding="utf-8")))
    c = Counter(r["status"] for r in rows)
    fams: dict = {}
    for r in rows:
        fams.setdefault(r["family"], Counter())[r["status"]] += 1
    ftab = "".join(f"<tr><td>{esc(k)}</td><td>{sum(v.values())}</td><td>{v['DONE']}</td><td>{v['PARTIAL']}</td><td>{v['MISSING']}</td></tr>"
                   for k, v in sorted(fams.items(), key=lambda kv: (-sum(kv[1].values()), kv[0])))
    ag = page_agreement(dst)
    bins = [("below 1e-12", 0, 1e-12), ("1e-12 to 1e-9", 1e-12, 1e-9), ("1e-9 to 1e-6", 1e-9, 1e-6), ("1e-6 to 1e-3", 1e-6, 1e-3), ("1e-3 or more", 1e-3, float("inf"))]
    btab = "".join(f"<tr><td>{a}</td><td>{sum(1 for r in ag if lo <= r['py'] < hi)}</td></tr>" for a, lo, hi in bins)
    partly = [r for r in rows if r["status"] == "PARTIAL"]
    h = (f"<p>R metafor 5.3-4 is the reference for everything on this site. R exports {len(rows)} names (functions and methods); "
         f"metafor for Python matches R on <strong>{c['DONE']}</strong> of them; {c['PARTIAL']} are partly covered, {c['MISSING']} missing and "
         f"{sum(v for k, v in c.items() if k.startswith('NA'))} not applicable (specific to R itself). A name is Done only where a second person checked it against R 5.3-4 and it passed. "
         "<strong>We do not claim to be perfect</strong>: Done does not mean that every option was compared.</p>"
         "<p>The <a href=\"verification.html\">Verification</a> page counts exported names by recorded comparison reports (27 November, and the fresh comparisons with R of 3 December); this page counts R's names by independent review.</p>"
         '<table class="ref"><thead><tr><th>Status</th><th>Python</th></tr></thead><tbody>'
         f"<tr><td>Done (matches R)</td><td>{c['DONE']}</td></tr><tr><td>Partly</td><td>{c['PARTIAL']}</td></tr><tr><td>Missing</td><td>{c['MISSING']}</td></tr>"
         f"<tr><td>Not applicable</td><td>{sum(v for k, v in c.items() if k.startswith('NA'))}</td></tr><tr><td>Total names</td><td>{len(rows)}</td></tr></tbody></table>"
         "<h2 id=\"by-family\">By family of R functions</h2>"
         '<table class="ref"><thead><tr><th>Family of R functions</th><th>Names</th><th>Matches R (done)</th><th>Partly</th><th>Missing</th></tr></thead><tbody>' + ftab + "</tbody></table>"
         '<h2 id="partly">Names that are partly covered</h2><ul>' + "".join(f"<li><code>{esc(r['r_name'])}</code></li>" for r in partly) + "</ul>"
         '<h2 id="worked-pages">The worked pages</h2>'
         f"<p>{len(ag)} worked pages save their results in R and in Python. A difference is |a - b| / max(1, |a|); for each page the table counts the largest. "
         "The build of this site fails if a page drifts beyond its tolerance (1e-6 unless a wider one is recorded with its reason).</p>"
         '<table class="ref"><thead><tr><th>Largest difference from R on a page</th><th>Pages</th></tr></thead><tbody>' + btab + "</tbody></table>"
         '<h2 id="check-pages">The numbers behind each lesson</h2><p>The lessons on this site show the Python results only. The page <a href="r-check/index.html">R checks</a> lists, for each lesson, the page that sets the Python value beside the R value.</p>'
         '<h2 id="more">More detail</h2><p>The optimiser <code>nlminb</code> (bitwise equal to R on the recorded test problems), the deliberate differences from R, the known gaps, '
         'the agreement of every worked page and the status of every R function are on <a href="three-way.html">R, Python and Julia compared</a>, '
         'the one side-by-side page of this site. The per-function evidence is on the <a href="verification.html">Verification</a> and <a href="compared-with-r.html">Compared with R</a> pages.</p>')
    parts = re.split(r'<h2 id="[^"]*">(.*?)</h2>', h)          # headings as markdown, so the page has its "On this page" list
    body = raw(parts[0]) + "".join(f"\n## {t}\n\n" + raw(b) for t, b in zip(parts[1::2], parts[2::2]))
    return "# How closely we match R\n\n" + body + "\n\n## Licence and credit\n\n" + raw(GPL) + "\n"


def wave_match_md(text: str) -> str:
    text = re.sub(r"\]\(([a-z-]+)\.html(#[^)]*)?\)", lambda m: f"]({m.group(1)}.md{m.group(2) or ''})", clean(text))   # MyST resolves the source file
    return text.strip() + "\n\n## Licence and credit\n\n" + raw(GPL) + "\n"


# ---------------------------------------------------------------------------- agreement of R, Python and Julia on the worked pages
def _flat(o, p=""):
    if isinstance(o, bool) or o is None:
        return
    if isinstance(o, (int, float)):
        yield p, float(o)
    elif isinstance(o, dict):
        for k, v in o.items():
            if k not in ("version", "language", "item"):
                yield from _flat(v, p + "/" + k)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from _flat(v, p + f"[{i}]")


def agreement_problems(dst: Path) -> tuple[list[str], int]:
    """Compare the saved results of R, Python and Julia for every mirrored page and for multilevel-vcalc.
    A value counts as |a - b| / max(1, |a|); a page whose largest difference exceeds its tolerance (agreement-policy.json)
    is a problem, and so is a page without results from all three languages. Returns (problems, pages compared)."""
    import math
    pol = json.loads((dst / "match-r" / "agreement-policy.json").read_text(encoding="utf-8"))
    probs, npages = [], 0
    dirs = [(r["slug"], dst / r["wave"] / r["slug"]) for r in wave_rows(dst)]
    dirs.append(("multilevel-vcalc", dst / "analyses-d" / "multilevel-vcalc"))
    for slug, d in dirs:
        files = [d / f"results_{l}.json" for l in ("R", "Python", "Julia")]
        have = [f.exists() for f in files]
        if not any(have):
            continue   # an index, or a page that runs no code
        if not all(have):
            probs.append(f"{slug}: results missing for {[f.name for f, h in zip(files, have) if not h]}")
            continue
        npages += 1
        p = pol["pages"].get(slug, {})
        tol = p.get("tol", pol["default_tol"])
        ex = [re.compile(x) for x in p.get("exclude", [])]
        L = [dict(_flat(json.loads(f.read_text(encoding="utf-8")))) for f in files]
        for i, lang in ((1, "Python"), (2, "Julia")):
            worst, wk, n = 0.0, "", 0
            for k, a in L[0].items():
                if k not in L[i] or any(e.search(k) for e in ex):
                    continue
                b = L[i][k]
                if math.isnan(a) or math.isnan(b):
                    continue
                n += 1
                dd = abs(a - b) / max(1.0, abs(a))
                if dd > worst:
                    worst, wk = dd, k
            if n == 0:
                probs.append(f"{slug}: no number to compare between R and {lang}")
            elif worst > tol:
                probs.append(f"{slug}: {lang} differs from R by {worst:.2e} at {wk} (tolerance {tol:g})")
    return probs, npages


# ---------------------------------------------------------------------------- the other pages
REF_STEMS: dict = {}                  # export name -> page name under reference/ (set by gen.py)
R_REFERENCE_OF = None                 # callable(R name) -> address of R's function page or "" (set by gen.py)


def python_svg(svg: str) -> str:
    """The shared function map is drawn for both versions; this site shows presence in Python only.
    A name present in Python is teal, a name missing in Python is the yellow dashed 'R only' box; the hover text,
    the legend and the counts name R and Python only."""
    svg = svg.replace("their presence in the Python and Julia versions", "their presence in the Python version")
    svg = re.sub(r"(\d+) names: Py (\d+), Jl \d+", r"\1 names: Python \2", svg)
    svg = re.sub(r"(\d+) names \| all three (\d+) \| Python only (\d+) \| Julia only (\d+) \| R only (\d+)",
                 lambda m: f"{m.group(1)} names | in Python {int(m.group(2)) + int(m.group(3))} | R only {int(m.group(4)) + int(m.group(5))}", svg)
    svg = re.sub(r" \| Julia: [^<]*</title>", "</title>", svg)
    # legend: drop the two one-version entries, rename the others, close the gap
    legend = re.compile(r'<rect x="([\d.]+)" y="(-?[\d.]+)" width="16" height="14" rx="(\d+)"([^>]*)/><text x="([\d.]+)" y="(-?[\d.]+)" class="leg">([^<]*)</text>')
    shift = 0.0
    def leg(m):
        nonlocal shift
        lab = m.group(7)
        if lab in ("R and Python only", "R and Julia only"):
            shift += 22 + len(lab) * 6.4 + 22
            return ""
        lab = {"in R, Python and Julia": "in R and Python", "R only (missing in both)": "R only (missing in Python)"}.get(lab, lab)
        rx, tx = float(m.group(1)) - shift, float(m.group(5)) - shift
        return (f'<rect x="{rx:g}" y="{m.group(2)}" width="16" height="14" rx="{m.group(3)}"{m.group(4)}/>'
                f'<text x="{tx:g}" y="{m.group(6)}" class="leg">{lab}</text>')
    svg = legend.sub(leg, svg)
    # boxes: in R and Python only -> teal; in R and Julia only -> R only (missing in Python)
    svg = re.sub(r'fill="#4c78a8"', 'fill="#2a9d8f"', svg)
    svg = re.sub(r'fill="#a05195"/>(<text [^>]*)fill="#ffffff"', r'fill="#f2c14e" stroke="#8a6d00" stroke-dasharray="3 2"/>\1fill="#222222"', svg)
    assert "Julia" not in svg and "#a05195" not in svg, "function map: the Julia view is still in the SVG"
    # every box is a link: the Python name goes to its reference page, a name that is only in R goes to R's own function page
    def box(m):
        rn, py = m.group(1), m.group(2).strip()
        if py in REF_STEMS:
            href = f"reference/{REF_STEMS[py]}.html"
        elif R_REFERENCE_OF is not None and R_REFERENCE_OF(rn):
            href = R_REFERENCE_OF(rn)
        else:
            return m.group(0)
        return f'<a href="{esc(href)}"><g><title>R: {rn} | Python: {py}</title>' + m.group(3) + "</g></a>"
    svg = re.sub(r"<g><title>R: ([^|<]+?) \| Python: ([^<]*?)</title>(.*?)</g>", box, svg, flags=re.S)
    return svg


def function_map_md(dst: Path) -> str:
    d = dst / "diagram-tips-features"
    svg = python_svg((d / "function-diagram.svg").read_text(encoding="utf-8"))
    text = clean((d / "diagram.python.md").read_text(encoding="utf-8"))
    # the figure goes in as inline SVG so that the hover text works; the markdown image line is replaced
    text = re.sub(r"!\[[^\]]*\]\(function-diagram\.svg\)", "@@SVG@@", text)
    text = text.replace("## Function map\n", "")
    pre, post = text.split("@@SVG@@")
    return ("# Function map\n\n" + pre.strip() + "\n\n" + raw('<p class="fmap-hint small">Click a box to open its reference page (a name that exists only in R opens R\'s own page). The map is wider than a phone screen: scroll sideways inside it to see every column.</p><div class="fmap">' + svg + "</div>") + "\n" + shift(post, -1).strip()
            + "\n\n## Licence and credit\n\n" + raw(GPL) + "\n")


def features_md(dst: Path) -> str:
    d = dst / "diagram-tips-features"
    text = clean((d / "parity-table.python.md").read_text(encoding="utf-8"))
    text = text.replace("## Features and R parity\n", "", 1)
    return "# Features and R parity\n\n" + shift(text, -1).strip() + "\n\n## Licence and credit\n\n" + raw(GPL) + "\n"


def tips_md(dst: Path) -> str:
    d = dst / "diagram-tips-features"
    text = clean((d / "tips.python.md").read_text(encoding="utf-8"))
    head, rest = text.split("\n", 1)
    body = tabify(shift(rest, -1), "tabs-tip")
    body += ("\n\nFor the argument names that change between R and Python, see the "
             "[cheat sheet](cheat-sheet.md).\n")
    return "# Tips\n\n" + body.strip() + "\n\n## Licence and credit\n\n" + raw(GPL) + "\n"



# ---------------------------------------------------------------------------- the Tips page as a Python-only lesson
TIPS_TEXT = {   # tip number -> (heading, plain text before the code, reading note after the output)
    1: ("Name columns with strings",
        "Pass the name of a column as a string, for example `ai=\"tpos\"`, and give the table with `data=`. You can also pass the vectors themselves, which is handy for values computed on the fly. "
        "The same holds for every argument that points at a column, such as `ai`, `slab`, the terms of a `mods` formula or `cluster`.",
        "The two numbers are the log risk ratio ({0}) and its sampling variance ({1}) of the first BCG trial."),
    2: ("Pick the effect size measure before the model",
        "The `measure` argument of `escalc` decides what every later number means, so choose it first and write it down. For two-group event counts the usual choices are the log risk ratio (`RR`), "
        "the log odds ratio (`OR`) and the risk difference (`RD`). Switching is a one-word change, and `escalc` handles zero cells for you.",
        "The pooled values are {0} (log risk ratio), {1} (log odds ratio) and {2} (risk difference). The first two are logs of ratios and the third is a difference of proportions, so compare their direction and precision, not their size."),
    3: ("Compare heterogeneity estimators, then keep one",
        "The default estimator of the between-study variance is restricted maximum likelihood (`REML`). DerSimonian-Laird (`DL`), maximum likelihood (`ML`), Paule-Mandel (`PM`), empirical Bayes (`EB`) and Hedges (`HE`) give slightly different values of tau squared. "
        "Refit with several to see how much the conclusion depends on the choice, decide on one before you look at the results, and treat the others as a sensitivity check.",
        "tau squared is {0} (DL), {1} (REML), {2} (ML), {3} (PM), {4} (EB) and {5} (HE). The values lie between 0.28 and 0.33, so for these 13 trials the estimator changes tau squared a little."),
    4: ("Write moderators as a formula string",
        "Give the moderators as a formula inside quotation marks: `mods=\"~ ablat + year\"` works as you would expect, including `factor()` and interactions. Keep the tilde. "
        "The coefficients come back in the order of the formula, with the intercept first, and the omnibus test of the moderators is `QMp`.",
        "The intercept is {0}, the slope for absolute latitude is {1} per degree (the farther from the equator, the lower the log risk ratio), and the p value of the moderator test is {2}."),
    5: ("Get one coefficient per group with factor() and no intercept",
        "A categorical moderator goes into the formula as `factor(...)`. By default the first level is the reference and the other coefficients are differences from it. "
        "To read the estimate of each group directly, remove the intercept with `- 1`. Levels are sorted by name, not by their order of first appearance, so check the order before you label a table.",
        "The three values are the pooled log risk ratios for alternate ({0}), random ({1}) and systematic ({2}) allocation, in that order."),
    6: ("subset= counts from 1",
        "Positions given to `subset` start at 1, so the first study is number 1, not 0. Inside a metafor call the numbering starts at 1; outside it, your own lists and slices start at 0. "
        "When in doubt, print `res.k` or the study labels of the fit to confirm which studies were used.",
        "The fit used {0} studies, numbers 1 to 5, and the pooled estimate is {1}."),
    7: ("Missing effect sizes are dropped, and you are told",
        "When an effect size, a variance or a moderator is missing, the study is left out of the fit and the number of studies that remain is reported in `k`. Use `NaN` (or `None` in a column). "
        "A warning says that a study was omitted; read it, because a silent loss of studies changes the weights. The snippet blanks the second study and refits.",
        "The count drops from 13 to {0} and the pooled estimate becomes {1}. The warning is printed to the screen, not shown in the output block."),
    8: ("Use test=\"knha\" when the number of studies is small",
        "The default Wald test treats the estimated tau squared as if it were known, which makes confidence intervals too narrow when there are few studies. "
        "The Knapp-Hartung adjustment, `test=\"knha\"`, uses a t distribution and a corrected standard error, and is a good default for random-effects models with a modest number of studies.",
        "The 95% confidence interval runs from {0} to {1}. It is wider than the default interval of the same model."),
    9: ("Back-transform with transf and look at the prediction interval",
        "Pooled log ratios are hard to read, so ask `predict` to transform the results back with `transf=numpy.exp`. The result holds the pooled estimate, its confidence interval and the prediction interval, "
        "which tells you where the effect of a new study might fall. Report both: with heterogeneous studies the prediction interval is much wider.",
        "The pooled risk ratio is {0} (95% confidence interval {1} to {2}). The prediction interval, {3} to {4}, includes 1: a new trial could show no benefit."),
    10: ("Draw a forest plot with matplotlib and save it",
         "`forest` draws on the current matplotlib figure and returns the layout it used, so you save the figure the usual way with `plt.savefig`. On a computer without a display, select the `Agg` backend first.",
         "The snippet saves the figure to forest.png and prints the layout: {0} rows (one per study) and an x axis that runs from {1} to {2}. Look at the picture itself to judge the plot."),
    11: ("Switch the optimiser when a multilevel model does not converge",
         "Multilevel models fitted with `rma_mv` maximise a likelihood with a numerical optimiser. If a fit warns about convergence, or you want a check on the answer, pass a different optimiser through `control`, a dictionary. "
         "A well-behaved model gives the same variance components with any sound optimiser. If two optimisers disagree, suspect an over-parameterised random-effects structure and simplify the model.",
         "Both optimisers give the same two variance components: {0} (districts) and {1} (schools), shown as the first pair for `nlminb` and the second for `optim` with BFGS."),
    12: ("Add cluster-robust standard errors to a multilevel model",
         "When the same district or lab contributes several effect sizes, errors within a cluster are not independent. A multilevel model deals with this through its random effects, and `robust` adds a second safeguard: "
         "standard errors that stay valid even if the variance model is only roughly right. Pass the cluster identifier as a vector, here the district column. The call returns a new object, so keep the original fit if you still need it.",
         "The cluster-robust standard error of the overall effect is {0}."),
    13: ("Arguments keep their names",
         "Calls keep the argument names of the function: `method`, `test`, `level`, `mods`, `transf`. A dot in a name becomes an underscore (`rma_uni`, `transf_ilogit`), and `True`, `False` and `None` are Python's own. "
         "Columns are named with a string. The [cheat sheet](cheat-sheet.md) lists the arguments that are written differently.",
         "The call uses the DerSimonian-Laird estimator, the Knapp-Hartung test and a 90 percent level. It prints tau squared ({0}), I squared ({1} percent) and the interval {2} to {3}."),
    14: ("Test funnel asymmetry and fill the funnel",
         "Two quick checks for small-study effects need only a fitted model. `regtest` runs a regression test for funnel plot asymmetry, and `trimfill` estimates how many studies might be missing on one side and adds them. "
         "Neither proves publication bias: asymmetry has other causes, such as real differences between small and large studies. Treat the output as a prompt to look harder.",
         "The p value of the regression test is {0} and trim-and-fill adds {1} study. For the BCG data there is no clear asymmetry."),
    15: ("Check that no single study drives the result",
         "A leave-one-out analysis refits the model once for each study, leaving that study out, and shows how far the pooled estimate moves. If the range is narrow, no single study dominates. "
         "If one study shifts the estimate a lot, look at it closely before you decide how to report the result. `influence` gives further diagnostics, such as Cook's distance.",
         "Across the thirteen refits the pooled log risk ratio stays between {0} and {1}."),
}
TIPS_FMT = {1: "{:.4f}", 2: "{:.4f}", 3: "{:.4f}", 4: "{:.4g}", 5: "{:.4f}", 6: "{:.4f}", 7: "{:.4f}", 8: "{:.4f}", 9: "{:.4f}", 10: "{:.4g}",
            11: "{:.4f}", 12: "{:.4f}", 13: "{:.4g}", 14: "{:.4g}", 15: "{:.4f}"}


def _tip_numbers(n: int, out: str) -> list[str]:
    vals = [float(x) for x in out.split()]
    f = TIPS_FMT[n]
    if n == 4:
        return [f"{vals[0]:.4f}", f"{vals[1]:.4f}", f"{vals[2]:.2g}".replace("e-05", "e-05")]
    if n in (6, 7):
        return [str(int(vals[0])), f"{vals[1]:.4f}"]
    if n == 10:
        return [str(int(vals[0])), f"{vals[1]:g}", f"{vals[2]:g}"]
    if n == 11:
        return [f"{vals[0]:.4f}", f"{vals[1]:.4f}"]
    if n == 13:
        return [f"{vals[0]:.4f}", f"{vals[1]:.2f}", f"{vals[2]:.4f}", f"{vals[3]:.4f}"]
    if n == 14:
        return [f"{vals[0]:.4f}", str(int(vals[1]))]
    return [f.format(v) for v in vals]


def _tips_table_stats(text: str) -> tuple[int, float, int]:
    """(values compared, largest |Python - R|, values above 1e-6) from the Quantity / Python / R tables of the original page."""
    n = bad = 0
    big = 0.0
    for b in _blocks_of(text):
        if b[0].startswith("| Quantity | Python | R |"):
            for r in b[2:]:
                c = _cells(r)
                try:
                    d = abs(float(c[1]) - float(c[2]))
                except (ValueError, IndexError):
                    continue
                n += 1
                big = max(big, d)
                bad += d > 1e-6
    return n, big, bad


def tips_lesson(dst: Path) -> tuple[str, str]:
    """(lesson markdown, evidence-page markdown) of the Tips page."""
    d = dst / "diagram-tips-features"
    text = clean((d / "tips.python.md").read_text(encoding="utf-8"))
    n, big, bad = _tips_table_stats(text)
    codes = {int(m.group(1)): m.group(2) for m in re.finditer(r"(?ms)^### Tip (\d+)\..*?```python\n(.*?)```", text)}
    body = ["# Tips\n",
            f"@@BADGE@@\n",
            "Fifteen short tips for using metafor in Python. Each tip has a snippet that runs on a data set that ships with the package (mostly the 13 BCG vaccine trials, `dat.bcg`), "
            "the output the snippet prints, and a note on how to read that output. The snippets are short on purpose: copy one, change the data, and look at the printed numbers.\n"]
    for k in range(1, 16):
        head, pre, post = TIPS_TEXT[k]
        out = (OUTDIR / f"tips-{k}.txt").read_text(encoding="utf-8").strip("\n")
        body.append(f"## Tip {k}. {head}\n\n{pre}\n\n```python\n{codes[k].rstrip(chr(10))}\n```\n\nWhat it prints:\n\n```text\n{out}\n```\n\n"
                    f"*How to read this.* {post.format(*_tip_numbers(k, out))}\n")
    body.append("## How to read this\n\nEach output line lists the numbers the snippet prints, in the order of its `out` list or `print` call. "
                "They are shown as Python prints them, with many digits; round them sensibly before you report them. "
                "The notes under each snippet say which number is which.\n")
    body.append("## Licence and credit\n\n" + raw(GPL) + "\n")
    badge = (f"Checked against R metafor 5.3-4: {n} values, largest difference {_fmt_sci(big)}. [Details](r-check/tips.md)" if not bad else
             f"Checked against R metafor 5.3-4: {n} values, {bad} of them above the tolerance of the check (largest difference {_fmt_sci(big)}). The recorded reason is on the [details page](r-check/tips.md).")
    lesson = "\n".join(body).replace("@@BADGE@@", badge)
    # the evidence page: the page as it was (R code and the tables that set Python beside R)
    ev = ("# Numbers checked against R: Tips\n\n" + raw('<p class="crumb"><a href="index.html">R checks</a> / Tips</p>')
          + "\nThis page is for readers who want to see how closely the numbers of the [Tips](../tips.md) match R `metafor` 5.3-4. The lesson itself shows only the Python code and output. "
          "Each snippet below is shown in Python and in R, with the values from both.\n\n[Back to the lesson: Tips](../tips.md)\n\n"
          + raw(_count_line(n, big, bad)) + "\n"
          + tabify(shift(text.split("\n", 1)[1], -1), "tabs-tip") + "\n## Licence and credit\n\n" + raw(GPL) + "\n")
    CHECKS["tips"] = {"title": "Numbers checked against R: Tips", "name": "tips", "sec": "", "short": "Tips", "md": ev, "n": n, "big": big, "bad": bad, "path": "r-check/tips.md"}
    return lesson, ev


def cheat_md(dst: Path) -> str:
    d = dst / "diagram-tips-features"
    text = clean((d / "cheatsheet.python.md").read_text(encoding="utf-8"))
    head, rest = text.split("\n", 1)
    # forest and funnel are written forest(x, *args, **kw): R's argument names are all accepted as keywords, so a table that lists them as
    # "missing" misleads; the two rows are dropped and the sentence below the table says why
    rest, n_rows = re.subn(r"^\| `(?:forest|funnel)` \| .*\n", "", rest, flags=re.M)
    assert n_rows == 2, f"cheat sheet: expected the forest and funnel rows, found {n_rows}"
    rest = rest.replace("| `permutest` | `att` (extra keywords accepted) |\n", "| `permutest` | `att` (extra keywords accepted) |\n\n"
                        "`forest` and `funnel` are not in this table: they are written `forest(x, *args, **kw)` and `funnel(x, *args, **kw)`, so every R argument name "
                        "(`xlim`, `annotate`, `header`, `ilab`, `atransf` and the rest) is accepted as a keyword. The plot pages show the calls that were run.\n", 1)
    assert "`forest` and `funnel` are not in this table" in rest
    return "# R to Python cheat sheet\n\n" + shift(rest, -1).strip() + "\n\n## Licence and credit\n\n" + raw(GPL) + "\n"


def cheat_lesson(dst: Path) -> tuple[str, str]:
    """(lesson markdown, evidence-page markdown) of the cheat sheet: the lesson shows the Python call patterns and Python argument names only."""
    import inspect
    import metafor as _mf
    old = cheat_md(dst)
    rows = re.findall(r"^\| `([^`]+)` \| `([^`]+)` \| (\d+) \| (.*) \|$", old, flags=re.M)
    assert rows, "cheat sheet: no renamed-argument rows"
    ren = ["| Python argument | Functions where it is a named parameter | Example functions |", "|---|---:|---|"]
    ren += [f"| `{p}` | {n} | {ex} |" for r, p, n, ex in rows]
    sig = ["| Python function | Its parameters |", "|---|---|"]
    for fn in ("rma_uni", "escalc", "predict", "regplot", "rma_mv", "trimfill", "regtest", "leave1out", "robust", "permutest"):
        ps = [p for p in inspect.signature(getattr(_mf, fn)).parameters if p not in ("self",)]
        txt = ", ".join(f"`{p}`" for p in ps[:14]) + (f", and {len(ps) - 14} more" if len(ps) > 14 else "")
        sig.append(f"| `{fn}` | {txt} |")
    code = (OUTDIR / "cheat-sheet.py").read_text(encoding="utf-8").strip("\n")
    out = (OUTDIR / "cheat-sheet.txt").read_text(encoding="utf-8").strip("\n")
    lesson = ("# Python cheat sheet\n\n@@BADGE@@\n\n"
              "## Description\n\nThe call patterns of metafor in Python on one page: how names are written, how columns, formulas and options are passed, and how to read a result. "
              "Wolfgang Viechtbauer's list of the functions is at [wviechtb.github.io/metafor](https://wviechtb.github.io/metafor/reference/index.html).\n\n"
              "## Rule 1: dots become underscores\n\nPython reads a dot as member access, so a dot in a function name or an argument name is an underscore: `rma_uni(...)`, `transf_ilogit(x)`, `var_names=...`. "
              "That is the only change for most arguments. These are the arguments of the package that carry an underscore:\n\n" + "\n".join(ren) + "\n\n"
              "## Rule 2: other patterns\n\n| Do this in Python | Example |\n|---|---|\n"
              "| Booleans and missing values | `True`, `False`, `None`, `NaN` |\n"
              "| Name a column with a string | `rma(\"yi\", \"vi\", data=dat)` (or pass arrays) |\n"
              "| Write a model formula as a string | `mods=\"~ ablat + factor(alloc)\"` |\n"
              "| Write a vector as a list or a NumPy array | `[1, 2, 3]` |\n"
              "| Select studies by position (positions start at 1) | `subset=[1, 2, 3, 4, 5]` |\n"
              "| Pass options as a dictionary | `control=dict(optimizer=\"nlminb\")` |\n"
              "| Read a result with an attribute | `res.beta`, `res.tau2` |\n"
              "| Read a column of a data table | `dat[\"yi\"]` |\n"
              "| Pass a transformation as a function | `transf=numpy.exp` |\n"
              "| Set how missing values are handled (a module option, not an argument of `rma`) | `metafor.set_na_action(\"na.exclude\")` before fitting; read it with `metafor.get_na_action()` |\n"
              "| Digits of plot axis labels: a plain int keeps trailing zeros, a NumPy integer drops them | `forest(res, digits=1)` gives -1.0, -0.5; `forest(res, digits=numpy.int32(1))` gives -1, -0.5 |\n\n"
              "## pandas tables\n\n"
              "A pandas `Categorical` column is treated like an R factor: its categories are the levels, in their order. An unordered one gives one coefficient for each level after the first. "
              "An ordered one, including the output of `pandas.cut`, gets R's polynomial contrasts, so its coefficients are named `.L`, `.Q`, `.C` and so on, not after the levels. "
              "For one coefficient per level, remove the intercept (`- 1`) when it is the first factor of the formula, or make the column unordered (`.cat.as_unordered()`).\n\n"
              "Row labels: only the default index of a DataFrame (a `RangeIndex` starting at 0 in steps of 1) is shown as 1, 2, ..., n in the tables the package returns, as R numbers rows. "
              "Every other index is kept as it is, including the 0-based numbers left over after filtering or slicing; call `reset_index(drop=True)` first if you want 1, 2, ..., n. "
              "The study labels of a fitted model are set with `slab`, not by the index.\n\n"
              "## Code\n\n```python\n" + code + "\n```\n\n## Output\n\nWhat the code prints:\n\n```text\n" + out + "\n```\n\n"
              "## Key functions and their parameters\n\nThe parameters of ten commonly used functions, as Python names them. `forest` and `funnel` are written `forest(x, *args, **kw)` and `funnel(x, *args, **kw)`, "
              "so the argument names of the plot pages (`xlim`, `annotate`, `header`, `ilab`, `atransf` and the rest) are accepted as keywords.\n\n" + "\n".join(sig) + "\n\n"
              "## How to read this\n\nThe first printed number is the heterogeneity (tau squared) of a meta-regression on latitude, 0.0764. The two numbers on the next line are its intercept and slope, 0.2515 and -0.0291. "
              "The third line is the pooled log risk ratio of the first five studies (-1.0586) and the number of studies used (5), which shows that `subset` counts from 1. "
              "The last line is the inverse logit of 0, which is 0.5. Each pattern in the table above was used in this snippet.\n\n"
              "## Licence and credit\n\n" + raw(GPL) + "\n")
    ev = ("# Cheat sheet: R arguments and Python arguments\n\n" + raw('<p class="crumb"><a href="index.html">R checks</a> / Cheat sheet</p>')
          + "\nThis page is for readers who want to see the R side of the [cheat sheet](../cheat-sheet.md): the R names and the R conventions that the lesson translates. "
          "The tables were built from the real signatures of R `metafor` 5.3-4 and of the Python package.\n\n[Back to the lesson: Cheat sheet](../cheat-sheet.md)\n\n"
          + shift(old.split("\n", 1)[1], 0).split("## Licence and credit")[0].replace("\n## Rule", "\n## Rule", 1).strip() + "\n\n## Licence and credit\n\n" + raw(GPL) + "\n")
    badge = "The R names, the R conventions and the table of R arguments without a same-name Python parameter are on the [details page](r-check/cheat-sheet.md)."
    CHECKS["cheat-sheet"] = {"title": "Cheat sheet: R arguments and Python arguments", "name": "cheat-sheet", "sec": "", "short": "Cheat sheet", "md": ev, "n": 0, "big": 0.0, "bad": 0,
                             "path": "r-check/cheat-sheet.md", "basis": "argument names compared"}
    return lesson.replace("@@BADGE@@", badge), ev


CSS = """
/* ---- analysis examples, function map, features, tips ---- */
.fmap { overflow-x: auto; border: 1px solid var(--border); border-radius: .4rem; background: #fff; margin: 1rem 0 1.5rem; }
.fmap svg { display: block; max-width: none; height: auto; }
table.ref.aidx { display: table; width: 100%; table-layout: fixed; }
table.ref.aidx th:first-child { width: 42%; }
table.ref.aidx td:first-child { white-space: normal; }
table.ref.aidx td { overflow-wrap: break-word; }
#features-and-r-parity td code, #tips td code, #r-to-python-cheat-sheet td code, #python-cheat-sheet td code { overflow-wrap: normal; word-break: keep-all; }
table.ref.aidx td { vertical-align: top; }
.content section img { max-width: 100%; height: auto; }
.content table:has(td img) { display: table; width: 100%; table-layout: fixed; }
.content td img { display: block; width: 100%; height: auto; background: #fff; }
/* ---- links to R metafor and to the Julia version ---- */
.same-elsewhere, .also-available { border: 1px solid var(--border); border-radius: .5rem; padding: .6rem 1rem; margin: 1rem 0 1.5rem; background: var(--surface); }
.same-elsewhere p, .also-available p { margin: .2rem 0; }
.same-elsewhere ul, .also-available ul { margin: .3rem 0 .2rem 1.2rem; padding: 0; }
.same-elsewhere li, .also-available li { overflow-wrap: anywhere; }
table.fn3 code { white-space: normal; overflow-wrap: anywhere; }
"""


def build(write, SRC: Path, HERE: Path) -> dict:
    """Write the pages under SRC.  Returns {'toctree': markdown fence for the home page, 'dst': content folder}."""
    dst = sync(HERE)
    for slug, part, f in ANALYSES:
        write(SRC / "analyses" / f"{slug}.md", analysis_md(slug, py_md(dst / part / f).read_text(encoding="utf-8")))
        if slug in IMAGES:
            frag_dir = (dst / part / f).parent
            for img in sorted(frag_dir.glob(IMAGES[slug])):
                out = SRC / "analyses" / img.relative_to(frag_dir)
                out.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(img, out)
    build_wave(write, SRC, dst)
    write(SRC / "analyses" / "index.md", index_md(dst))
    write(SRC / "function-map.md", function_map_md(dst))
    write(SRC / "features.md", features_md(dst))
    _tl, _te = tips_lesson(dst)
    write(SRC / "tips.md", _tl)
    write(SRC / "r-check" / "tips.md", _te)
    _cl, _ce = cheat_lesson(dst)
    write(SRC / "cheat-sheet.md", _cl)
    write(SRC / "r-check" / "cheat-sheet.md", _ce)
    write(SRC / "r-check" / "index.md", rcheck_index_md())
    vp = SRC / "verification.md"
    if vp.exists() and CHECKS:
        v = vp.read_text(encoding="utf-8")
        add = "\nThe numbers behind each worked lesson, Python beside R, are on the [R checks](r-check/index.md) page.\n"
        vp.write_text(v.rstrip("\n") + "\n" + add, encoding="utf-8")
    (HERE / "assets" / "guide.css").write_text(CSS, encoding="utf-8")
    return {"dst": dst}


# ---------------------------------------------------------------------------- check
def _text(h: str) -> str:
    return _html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<(script|style)\b.*?</\1>", "", h, flags=re.S)))


def check(ROOT: Path, HERE: Path) -> list[str]:
    """Problems on the new pages (empty list = pass): sections, links, language columns in tables, licence notice."""
    probs: list[str] = []
    pages = {f"analyses/{s}.html": s for s, _, _ in ANALYSES}
    pages.update({"analyses/index.html": "index", "function-map.html": "function-map", "features.html": "features",
                  "tips.html": "tips", "cheat-sheet.html": "cheat-sheet"})
    for rel, key in pages.items():
        f = ROOT / rel
        if not f.exists():
            probs.append(f"{rel} missing")
            continue
        h = f.read_text(encoding="utf-8")
        t = _text(h)
        if not ("GPL-2.0-only" in t and "Wolfgang Viechtbauer" in t and "Licence and credit" in t):
            probs.append(f"{rel}: no GPL notice")
        if "—" in t:
            probs.append(f"{rel}: em dash in page text")
        if re.search(r"\bport\b", t, re.I):
            probs.append(f"{rel}: the word 'port' in page text")
        for m in re.finditer(r'(?:href|src)="([^"#:?]+)(?:[#?][^"]*)?"', h):
            tgt = (f.parent / m.group(1)).resolve()
            if not tgt.exists():
                probs.append(f"{rel}: broken link {m.group(1)}")
        if rel.startswith("analyses/") and key != "index":
            for sid, name in zip(("description", "code", "results", "how-to-read-this"), ("Description", "Code", "Results", "How to read this")):
                if f'id="{sid}"' not in h:
                    probs.append(f"{rel}: section '{name}' missing")
            if 'class="highlight' not in h and "<pre" not in h:
                probs.append(f"{rel}: no Python code block")
            if 'class="tabs"' in h or 'class="t-r"' in h:
                probs.append(f"{rel}: the lesson still has language tabs (R code belongs on the R check page)")
            for tb in re.findall(r"<table\b.*?</table>", h, re.S):
                heads = [re.sub(r"<[^>]+>", "", x).strip() for x in re.findall(r"<th[^>]*>(.*?)</th>", tb, re.S)]
                if "R" in heads or any(x.startswith("Python minus") for x in heads) or "Check" in heads:
                    probs.append(f"{rel}: the lesson shows an R or difference column")
            ev = ROOT / "r-check" / rel
            if f'href="../r-check/{rel}"' not in h:
                probs.append(f"{rel}: no link to its R check page")
            if not ev.exists():
                probs.append(f"r-check/{rel} missing")
            else:
                eh = ev.read_text(encoding="utf-8")
                if f'href="../../{rel}"' not in eh:
                    probs.append(f"r-check/{rel}: no link back to the lesson")
                if "Python minus R" not in _text(eh) or 'class="highlight' not in eh and "<pre" not in eh:
                    probs.append(f"r-check/{rel}: no 'Python minus R' table or no R code")
                if 'href="../index.html"' not in eh:
                    probs.append(f"r-check/{rel}: not linked to the R checks index")
                if not re.search(r'href="[^"]*r-check/' + re.escape(rel) + '"', (ROOT / "r-check" / "index.html").read_text(encoding="utf-8")) and f'href="{rel}"' not in (ROOT / "r-check" / "index.html").read_text(encoding="utf-8"):
                    probs.append(f"r-check/index.html does not list {rel}")
        if key == "index":
            for s, _, _ in ANALYSES:
                if f'href="{s}.html"' not in h:
                    probs.append(f"{rel}: no link to {s}")
        if key == "function-map" and "<svg" not in h:
            probs.append(f"{rel}: the diagram is not embedded")
        if key == "function-map" and "<svg" in h:
            svgs = re.findall(r"<svg\b.*?</svg>", h, re.S)
            if any("<code" in x for x in svgs) or re.search(r"<svg\b(?:(?!</svg>).)*<code", h, re.S):
                probs.append(f"{rel}: a <code> element sits inside the SVG")
            nrect = max((len(re.findall(r"<rect\b", x)) for x in svgs), default=0)
            if nrect <= 100:
                probs.append(f"{rel}: the built SVG has only {nrect} rect elements (wanted more than 100)")
            if re.search(r"(?<![\w.#-])svg\s*\{", h):
                probs.append(f"{rel}: a global svg{{}} style rule is present")
        if key == "function-map":
            for hid in ("description", "how-to-read-it", "result"):
                if f'id="{hid}"' not in h:
                    probs.append(f"{rel}: section {hid} missing")
        if key == "features":
            if 'id="counts"' not in h or "Both groups" not in t:
                probs.append(f"{rel}: counts table missing")
        if key == "tips":
            n = len(re.findall(r'id="tip-\d+', h))
            if not 12 <= n <= 15:
                probs.append(f"{rel}: {n} tips, wanted 12 to 15")
            if 'class="tabs"' in h or "tabpanel" in h:
                probs.append(f"{rel}: the lesson still has language tabs")
            if 'href="r-check/tips.html"' not in h:
                probs.append(f"{rel}: no link to its R check page")
            _ev = ROOT / "r-check" / "tips.html"
            if not _ev.exists() or 'href="../tips.html' not in _ev.read_text(encoding="utf-8"):
                probs.append("r-check/tips.html missing or without a link back to the lesson")
            if 'href="tips.html"' not in (ROOT / "r-check" / "index.html").read_text(encoding="utf-8"):
                probs.append("r-check/index.html does not list tips")
        if key == "cheat-sheet":
            if 'id="rule-1' not in h:
                probs.append(f"{rel}: rule 1 missing")
            if 'class="tabs"' in h or "tabpanel" in h:
                probs.append(f"{rel}: the lesson has language tabs")
            if any(re.sub(r"<[^>]+>", "", x).strip().startswith("R ") or re.sub(r"<[^>]+>", "", x).strip() == "In R" for x in re.findall(r"<th[^>]*>(.*?)</th>", h, re.S)):
                probs.append(f"{rel}: the lesson shows an R column")
            if 'href="r-check/cheat-sheet.html"' not in h:
                probs.append(f"{rel}: no link to its R check page")
            _ev = ROOT / "r-check" / "cheat-sheet.html"
            if not _ev.exists() or 'href="../cheat-sheet.html' not in _ev.read_text(encoding="utf-8"):
                probs.append("r-check/cheat-sheet.html missing or without a link back to the lesson")
            if 'href="cheat-sheet.html"' not in (ROOT / "r-check" / "index.html").read_text(encoding="utf-8"):
                probs.append("r-check/index.html does not list the cheat sheet")
    # features counts come from the parity JSON
    pj = HERE / "content" / "diagram-tips-features" / "parity-table.json"
    ft = ROOT / "features.html"
    if pj.exists() and ft.exists():
        a = json.loads(pj.read_text(encoding="utf-8"))["summary"]["all"]
        if f"{a['total']}" not in _text(ft.read_text(encoding="utf-8")):
            probs.append("features.html: total from the parity JSON not shown")
    # home page keeps its sentence
    ix = ROOT / "index.html"
    if ix.exists():
        it = re.sub(r"\s+", " ", _text(ix.read_text(encoding="utf-8")))
        if "brings the R package metafor" not in it or "developed by Wolfgang Viechtbauer" not in it or "to Python users" not in it:
            probs.append("index.html: the sentence naming metafor for Python as the Python version is missing")
    probs += wave_check(ROOT, HERE)
    return probs


def wave_check(ROOT: Path, HERE: Path) -> list[str]:
    """Problems on the mirrored pages and on 'How closely we match R' (empty list = pass): page exists, licence notice, no em dash or
    the word 'port', links and figures resolve, the Analysis examples index and the Tips and notes index link every page, and
    the saved results of R, Python and Julia agree within the tolerances of agreement-policy.json (this is a build failure)."""
    probs: list[str] = []
    dst = HERE / "content"
    rows = wave_rows(dst)
    idx = {"analyses": ROOT / "analyses" / "index.html", "notes": ROOT / "notes" / "index.html"}
    idxt = {k: (v.read_text(encoding="utf-8") if v.exists() else "") for k, v in idx.items()}
    plots_t = (ROOT / "plots.html").read_text(encoding="utf-8") if (ROOT / "plots.html").exists() else ""
    seen = 0
    for r in rows:
        sec, name = wave_target(r["slug"])
        rel = f"{sec + '/' if sec else ''}{name}.html"
        f = ROOT / rel
        if not f.exists():
            probs.append(f"{rel} missing")
            continue
        seen += 1
        h = f.read_text(encoding="utf-8")
        t = _text(h)
        if not ("GPL-2.0-only" in t and "Wolfgang Viechtbauer" in t and "Licence and credit" in t):
            probs.append(f"{rel}: no GPL notice")
        if "\u2014" in t:
            probs.append(f"{rel}: em dash in page text")
        if re.search(r"\bport(?:s|ed|ing)?\b", t, re.I):
            probs.append(f"{rel}: the word 'port' in page text")
        if re.search(r"/Users/|lib\.loc", h):
            probs.append(f"{rel}: private path in the page")
        for m in re.finditer(r'(?:href|src)="([^"#:?]+)(?:[#?][^"]*)?"', h):
            if not (f.parent / m.group(1)).resolve().exists():
                probs.append(f"{rel}: broken link {m.group(1)}")
        if not is_lesson(sec, name) and sec not in ("", "analyses", "plots") and name != "index" and r["group"] != "other" and "\n### Python" in (dst / r["wave"] / r["slug"] / "page.md").read_text(encoding="utf-8"):   # a page with no code (the superseded note) has no tabs
            if h.count('class="tabs"') < 1:
                probs.append(f"{rel}: no code tabs")
            for k, lname, _ in LANGS:
                if f'class="tabpanel p-{k}"' not in h:
                    probs.append(f"{rel}: no {lname} code tab")
        if is_lesson(sec, name):
            sp = f"{sec}/" if sec else ""
            up = "../../" if sec else "../"
            ev = ROOT / "r-check" / f"{sp}{name}.html"
            tag = f"{sp}{name}.html"
            if not ev.exists():
                probs.append(f"r-check/{tag} missing")
            else:
                eh = ev.read_text(encoding="utf-8")
                if f'href="{up}{tag}"' not in eh:
                    probs.append(f"r-check/{tag}: no link back to the lesson")
                if f'href="{"../" if sec else ""}r-check/{tag}"' not in h:
                    probs.append(f"{tag}: no link to its R check page")
                if "\u2014" in _text(eh) or re.search(r"\bport(?:s|ed|ing)?\b", _text(eh), re.I):
                    probs.append(f"r-check/{tag}: em dash or the word 'port'")
                if not any(x in _text(eh) for x in ("Python minus R", "R code", "Figures drawn in R", "Summary of the check")):
                    probs.append(f"r-check/{tag}: no comparison, no R code and no R figure")
            if any(x.startswith("Python minus") or x == "Check" for x in re.findall(r"<th[^>]*>(.*?)</th>", h)) or 'class="tabs"' in h:
                probs.append(f"{tag}: the lesson shows R columns or tabs")
        if sec == "analyses" and f'href="{name}.html"' not in idxt["analyses"]:
            probs.append(f"analyses/index.html does not link {name}")
        if sec == "notes" and name != "index" and f"notes/{name}" not in EVIDENCE_STYLE and f'href="{name}.html"' not in idxt["notes"]:
            probs.append(f"notes/index.html does not link {name}")
        if sec == "plots" and f'href="plots/{name}.html"' not in plots_t:
            probs.append(f"plots.html does not link plots/{name}")
    for n in ("help", "faq", "match-r", "three-way"):
        if not (ROOT / f"{n}.html").exists():
            probs.append(f"{n}.html missing")
    mt = ROOT / "three-way.html"
    if mt.exists():
        t = _text(mt.read_text(encoding="utf-8"))
        for need in ("We do not claim to be perfect", "nlminb", "Deliberate differences", "Known gaps", "Done (matches R)"):
            if need not in t:
                probs.append(f"three-way.html: lacks '{need}'")
        if "\u2014" in t or re.search(r"\bport(?:s|ed|ing)?\b", t, re.I):
            probs.append("three-way.html: em dash or the word 'port'")
    ap, npages = agreement_problems(dst)
    probs += [f"agreement R/Python/Julia: {x}" for x in ap]
    if npages < 80:
        probs.append(f"agreement check compared only {npages} pages")
    return probs
