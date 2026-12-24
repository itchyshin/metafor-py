"""Plots gallery and one page per plot (Python and R figures from the shared scripts folder; the Julia figures are on the Julia site).

Used by gen.py (build) and check.py (check). Prose for the first twelve pages is written here; the later pages take their
caption, alt text, what-to-look-for and parity note from plots-shared/captions/<id>.md. Scripts and images come from
the folder plots-shared (set METAFOR_WORK, default ~/metafor-work).
"""
import r_links as RL
import datetime
import html
import os
import re
import shutil
import subprocess
from pathlib import Path

SHARED = Path(os.environ.get("METAFOR_WORK", "~/metafor-work")).expanduser() / "plots-shared"
LANGS = [("py", "Python", "py"), ("r", "R", "R")]   # Python first, R (the reference) second
EXT = {"r": "R", "py": "py"}
import single_port_text as SPT   # Python-site text of the parity notes (the shared notes are written for three languages)
BIG = 300_000

# id, title, python function, R function, [figure ids], reference pages, shows, look-for, alt, parity differences
PLOTS = [
 dict(id="forest", name="Forest plot", fn="forest", rfn="forest.rma", figs=["forest"], refs=["forest", "addpoly"],
      shows="One row per trial with its risk ratio and 95% confidence interval, and the random-effects pooled estimate as a diamond at the bottom. Trial counts sit in columns beside the intervals.",
      look="Look at whether the intervals cross the line at 1 (no effect) and how widely the trial estimates spread around the diamond.",
      alt={"forest": "Forest plot of 13 BCG trials: risk ratios with 95% confidence intervals, count columns, and a pooled diamond below 1"},
      diffs=["All three scripts set the x label to Risk Ratio and the last header to Risk Ratio [95% CI], and the figures show these. Without those arguments the default is Observed Outcome (x label) and Estimate [95% CI] (header) in Python and Julia.",
             "Python draws the column headers in a plain weight, R and Julia in bold, and Python uses smaller type for the row text.",
             "In Julia the header argument must be a vector, not a single string."]),
 dict(id="funnel", name="Funnel plot", fn="funnel", rfn="funnel.rma", figs=["funnel"], refs=["funnel"],
      shows="Each trial's log risk ratio against its standard error, with shaded bands for the p-value regions around the null effect. The standard error axis runs downward so precise trials sit at the top.",
      look="Look for lopsidedness (small studies missing on one side) and for points outside the funnel.",
      alt={"funnel": "Funnel plot of 13 BCG trials: log risk ratio against standard error with shaded significance regions"},
      diffs=["Python: with the legend turned on, the drawing code stores the legend labels under a different key than it reads. The Python script copies the key before drawing (three lines); the drawing code itself still needs the fix.",
             "The standard error axis has the same ticks in all three (0, 0.182, 0.365, 0.547, 0.73); none of them is a round number, in R as well.",
             "The x axis label is Log Risk Ratio in all three; each script sets it. Without that argument Python and Julia would print Observed Outcome.",
             "Python: the legend writes the p-value ranges with <= (R draws the single symbol ≤), and the Studies entry shows a pale open circle where R shows a black dot like the points in the plot.",
             "Julia: the legend swatch for the white band (0.10 < p <= 1.00) has no outline, so it cannot be seen on the white legend background. R outlines every swatch. The script has no option to change this."]),
 dict(id="radial", name="Radial (Galbraith) plot", fn="radial", rfn="radial.rma", figs=["radial"], refs=["radial"],
      shows="Each trial's standardised effect against its precision. The slope of the line from the origin is the pooled estimate, and a band of plus or minus 2 around it marks the usual range.",
      look="Look for points well outside the band, which flag trials that do not fit the pooled estimate.",
      alt={"radial": "Radial (Galbraith) plot of 13 BCG trials with a fitted line, a band of plus or minus 2, and an arc scale of effect sizes"},
      diffs=["Python and Julia leave a large empty band above the data and place the arc scale far to the right of the panel. The content is the same (line, band, arc labels); the layout differs from R.",
             "R also leaves white space above the plot area, because its plot region is not square."]),
 dict(id="labbe", name="L'Abbe plot", fn="labbe", rfn="labbe.rma", figs=["labbe"], refs=["labbe"],
      shows="The event rate in the vaccinated group against the rate in the control group, one bubble per trial, sized by precision.",
      look="Look for bubbles below the diagonal (the vaccinated group does better) and how far they sit from it.",
      alt={"labbe": "L'Abbe plot of BCG trials: vaccinated-group risk against control-group risk, bubbles sized by precision"},
      diffs=["No difference is recorded in the figure notes. The three figures were not compared point by point."]),
 dict(id="baujat", name="Baujat plot", fn="baujat", rfn="baujat.rma", figs=["baujat"], refs=["baujat"],
      shows="Each trial's contribution to heterogeneity (horizontal axis) against its influence on the pooled result (vertical axis).",
      look="Look at the upper right corner: trials there drive both the heterogeneity and the result.",
      alt={"baujat": "Baujat plot of 13 BCG trials: squared Pearson residual against influence on the overall result, points labelled by trial number"},
      diffs=["No difference is recorded in the figure notes. The three figures were not compared point by point."]),
 dict(id="qqnorm", name="Normal quantile plot", fn="qqnorm", rfn="qqnorm.rma.uni", figs=["qqnorm"], refs=["qqnorm"],
      shows="The sorted standardised residuals against the values a normal distribution would give. No confidence envelope is drawn.",
      look="Look for points that bend away from the straight line, especially in the tails.",
      alt={"qqnorm": "Normal Q-Q plot of the standardised residuals of the random-effects model for the BCG trials"},
      diffs=["Python and Julia title the plot Normal Q-Q Plot. The R script sets the title Random-Effects Model; the other two scripts do not pass a title, so it was not changed."]),
 dict(id="regplot", name="Bubble plot of a meta-regression", fn="regplot", rfn="regplot.rma", figs=["regplot"], refs=["regplot", "points_regplot"],
      shows="The fitted meta-regression line of log risk ratio on absolute latitude, with its confidence band and one bubble per trial sized by weight.",
      look="Look for a clear slope (stronger effect away from the equator) and for bubbles far from the line.",
      alt={"regplot": "Bubble plot of the meta-regression of log risk ratio on absolute latitude, with confidence band and weighted bubbles"},
      diffs=["The y label is Risk Ratio (log scale) in all three, set in each script. The tick at 1 reads 1 in Python and Julia and 1.0 in R.",
             "The moderator is chosen differently. R takes the name (mod=\"ablat\"). Python and Julia count the intercept as column 1, so their scripts use mod=2; mod=1 would draw the intercept as a flat line with no bubbles."]),
 dict(id="cumul", name="Cumulative meta-analysis plots", fn="cumul", rfn="cumul.rma.uni", figs=["cumul-forest", "cumul-plot"], refs=["cumul", "plot_cumul", "forest"],
      shows="The pooled estimate after each trial is added, oldest first. The forest version shows the estimate and interval at each step. The second figure plots the pooled risk ratio against the between-trial variance tau squared along the same path; later steps are darker.",
      look="Look at where the estimate settles, whether later trials move it or only narrow the interval, and whether the path in the second figure stabilises.",
      alt={"cumul-forest": "Cumulative forest plot of the BCG trials, trials added in order of year, pooled risk ratio after each addition",
           "cumul-plot": "Path of the cumulative pooled risk ratio against tau squared as BCG trials are added in order of year"},
      diffs=["Labels: Julia's cumul always replaces the trial labels with Study 1, Study 2, and so on. The Julia script converts the result and restores the author and year labels. This is a candidate fix in the package.",
             "In the forest figure all three scripts set the x label to Risk Ratio (log scale) and the header to Author(s) and Year with Risk Ratio [95% CI]; the figures show these labels. Without them Python and Julia print Overall Estimate and Estimate.",
             "Second figure: the x label is Risk Ratio in R and Overall Estimate in Python and Julia; the scripts do not set it for this figure.",
             "Second figure: the first point (tau squared = 0) sits far to the left of the later path in all three. This is how R draws it."]),
 dict(id="influence", name="Influence diagnostics", fn="plot_infl", rfn="plot.infl.rma.uni", figs=["influence"], refs=["plot_infl", "influence"],
      shows="Eight panels with one value per trial: studentised residual, DFFITS, Cook's distance, covariance ratio, tau squared without the trial, Q without the trial, hat value and weight.",
      look="Look for trials that stand out in several panels at once, and for points beyond the dotted cut-offs.",
      alt={"influence": "Eight-panel influence diagnostics for the 13 BCG trials: rstudent, dffits, cook.d, cov.r, tau2.del, QE.del, hat and weight"},
      diffs=["R and Python draw the eight panels in a 4 by 2 grid. Julia draws them in a 3 by 3 grid.",
             "The R script sets its own 4 by 2 grid (layout=NULL with par(mfrow=c(4,2))) to match Python. Julia's 3 by 3 grid has one empty slot."]),
 dict(id="profile", name="Profile likelihood plot", fn="plot_profile", rfn="profile.rma.uni", figs=["profile"], refs=["plot_profile", "profile"],
      shows="The restricted log-likelihood across a grid of 40 tau squared values from 0 to 1, with the fitted value marked and dotted lines at the maximum and at the 95% confidence cut.",
      look="Look for a single clear peak at the estimate. A flat top means the variance is poorly determined.",
      alt={"profile": "Profile likelihood plot for tau squared of the random-effects model for the BCG trials"},
      diffs=["The first grid point (tau squared = 0) has a very low value (about -71) that stretches the vertical axis and squashes the peak. R draws it the same way, and so do Python and Julia.",
             "R joins the points with a line. Python and Julia draw the points only: the recorded call asks for points joined by a line, but the drawing code has no option for it and the scripts cannot change it. All three figures carry the title Profile Plot for tau^2; it is R's default title, and the R script does not set one. The Julia numbers were not checked against R."]),
 dict(id="gosh", name="GOSH plot", fn="plot_gosh", rfn="plot.gosh.rma", figs=["gosh"], refs=["plot_gosh", "gosh"],
      shows="For every possible subset of the 13 trials (8191 subsets, equal-effects model), the pooled estimate (horizontal) against I squared (vertical), with histograms on the margins.",
      look="Look for separate clusters: they show that a few trials pull the estimate and the heterogeneity in different directions.",
      alt={"gosh": "GOSH plot: pooled estimate against I squared for all subsets of the 13 BCG trials, with marginal histograms"},
      diffs=["Python and Julia label the x axis Overall Estimate. R labels it Log Risk Ratio. The scripts do not set a label.",
             "In an earlier Julia figure the top histogram sat to the left of the scatter. That is fixed: the histogram now spans the scatter's x axis and its tallest bar is at -0.3, as in R and Python.",
             "Julia: the function the script calls to compute the subsets is not exported from the package yet, so the script reaches it by its internal name."]),
 dict(id="plotrma", name="Default four-panel plot", fn="plot_rma", rfn="plot.rma.uni", figs=["plotrma"], refs=["plot_rma"],
      shows="Forest plot, funnel plot, radial plot and a standardised-residual plot of the same random-effects fit, in a 2 by 2 layout.",
      look="Look at whether the four views tell the same story: a pooled effect below zero on the log scale, some spread, and no strong asymmetry or outliers.",
      alt={"plotrma": "Four-panel default plot of the random-effects fit: forest, funnel, radial and standardised residuals"},
      diffs=["In all three the fourth panel is the standardised residuals by study, not a normal quantile plot. The R default is the residual plot; a quantile panel needs qqplot=True in Python.",
             "The forest panel is on the log scale (no back-transformation), so it differs from the stand-alone forest page on purpose.",
             "Python's forest panel uses a smaller font. The forest header reads Study in all three.",
             "Labels differ. R: forest header Log[RR] [95% CI], forest x label Log Risk Ratio. Python and Julia: header Estimate [95% CI], x label Observed Outcome. The residual panel x label is Study in all three.",
             "The residual axis of the R panel shows labels 1 to 10 and 12 and leaves out 11, as base R thins axis labels that would overlap; Python and Julia label all 13 studies.",
             "Python: in the forest panel the interval line of the second-to-last row runs through its annotation text. The function takes no option to move it."]),
]
for _p in PLOTS:
    _p["group"] = "standard"

# gallery groups, in page order: key, heading, anchor, one-line intro
GROUPS = [
    ("standard", "Standard plots", "standard-plots", "Drawn from the same 13 BCG vaccine trials and the same random-effects model."),
    ("forest", "Forest plot variations", "forest-plot-variations", "Extra columns, subgroups, several interval levels, moved text, superscripts and many estimates per study."),
    ("orchard", "Orchard and caterpillar plots", "orchard-and-caterpillar-plots", "Many estimates at once: dots by group, or all estimates sorted by size."),
    ("data", "Data handling", "data-handling", "Exact intervals, aggregated estimates and missing data."),
]

_BCG = "<code>dat.bcg</code>, 13 trials"
_ASSINK = "<code>dat.assink2016</code>, 100 standardised mean differences from 17 studies"
_DATE2 = "2026-11-30"
# later pages: prose from plots-shared/captions/<id>.md (read by _caption); here only the name, functions, data line and the
# what-to-look-for line for captions that have none
PLOTS2 = [
    dict(id="forest-het", group="forest", name="Forest plot with count columns and heterogeneity", fn="forest", rfn="forest.rma",
         refs=["forest", "escalc", "rma"], data=f"{_BCG}, log risk ratio, random-effects model fitted by REML.",
         look="Look at the heterogeneity line under the pooled row: a large Q and an I^2 near 92% say that the trials disagree far more than chance allows."),
    dict(id="forest-subgroups", group="forest", name="Forest plot with subgroups", fn="forest", rfn="forest.rma",
         refs=["forest", "addpoly", "rma"], data=f"{_BCG} grouped by allocation method, one random-effects fit (REML) per group and a meta-regression on the group for the test.",
         look="Look at how far apart the group diamonds sit and at the test line: here the groups do not differ clearly (p = 0.41)."),
    dict(id="forest-multici", group="forest", name="Forest plot with two interval levels", fn="forest", rfn="forest.rma",
         refs=["forest", "addpoly", "rma"], data=f"{_BCG}, log risk ratio, random-effects model fitted by REML.",
         look="Look at how much shorter the 80% interval is than the 95% interval, and whether the wider 99% interval of the pooled row still lies below 1."),
    dict(id="forest-textpos", group="forest", name="Forest plot with the annotation column moved", fn="forest", rfn="forest.rma",
         refs=["forest", "rma"], data=f"{_BCG}, log risk ratio, random-effects model fitted by REML.",
         look="Look at the layout: all text sits on the left and the plot panel takes the right edge."),
    dict(id="forest-superscript", group="forest", name="Forest plot with superscript reference numbers", fn="forest", rfn="forest.rma",
         refs=["forest", "rma"], data=f"{_BCG}, log risk ratio, random-effects model fitted by REML.",
         look="Look at the study labels: each author name carries a raised number, as a reference number in a paper would."),
    dict(id="forest-grouped", group="forest", name="Forest plot of many estimates per study", fn="forest", rfn="forest.default",
         refs=["forest", "addpoly", "rma_mv", "vcalc"], data=f"{_ASSINK}, multilevel model (<code>rma_mv</code>) with sampling covariances from <code>vcalc</code> (correlation 0.6).",
         look="Look at how much the estimates vary within a study compared with between studies."),
    dict(id="orchard", group="orchard", fn="forest", rfn="forest.default", refs=["forest", "addpoly", "rma"],
         data=f"{_BCG} grouped by allocation method, log risk ratio, one random-effects fit (REML) per group."),
    dict(id="caterpillar", group="orchard", fn="forest", rfn="forest.default", refs=["forest", "addpoly", "rma"],
         data=f"{_ASSINK}, sorted by size, random-effects model fitted by REML."),
    dict(id="exact-ci", group="data", fn="forest", rfn="forest.default", refs=["forest", "addpoly", "escalc", "rma"],
         data=f"{_BCG}, log odds ratio, Wald and exact intervals, random-effects model fitted by REML."),
    dict(id="aggregated", group="data", fn="aggregate", rfn="aggregate.escalc", refs=["aggregate", "vcalc", "rma_mv", "vcov", "forest"],
         data=f"{_ASSINK}, aggregated to one estimate per study after a multilevel fit (<code>rma_mv</code>, sampling correlation 0.6)."),
    dict(id="missing", group="data", fn="forest", rfn="forest.rma", refs=["forest", "rma"],
         data=f"{_BCG}, two of them set to missing, log risk ratio, random-effects model fitted by REML on the other 11.",
         missing_reason="The Python and Julia forest functions always leave out rows with a missing estimate, so the empty rows this plot is about cannot be drawn yet."),
]


def _caption(pid):
    """Fields of plots-shared/captions/<id>.md (two layouts: '**Name:** text' and '**Name.** text')."""
    t = (SHARED / "captions" / f"{pid}.md").read_text(encoding="utf-8")
    out = {}
    for m in re.finditer(r"^\*\*([A-Za-z ]+?)[.:]\*\*[.:]?\s*(.*?)(?=^\*\*[A-Za-z ]+?[.:]\*\*|\Z)", t, re.S | re.M):
        out[m.group(1).strip().lower()] = " ".join(m.group(2).split())
    return out


def _sentences(s):
    return [x.strip() for x in re.split(r"(?<=[.])\s+(?=[A-Z(`])", s) if x.strip()]


def _cap_text(s):
    """Caption sentences for the page: production notes (canvas size, report file names) left out."""
    keep = [x for x in _sentences(s) if not re.match(r"(Canvas|See FINDINGS|This figure is \d+ x \d+ in)", x)]
    return " ".join(keep)


for _p in PLOTS2:
    _c = _caption(_p["id"])
    _p.setdefault("name", _c.get("title", _p["id"]))
    _p["figs"] = [_p["id"]]
    _p["shows"] = _cap_text(_c["caption"])
    _p["look"] = _p.get("look") or ("What to look for: " + _c["what to look for"].rstrip(".") + ".")
    _p["alt"] = {_p["id"]: _c["alt text"]}
    _p["diffs"] = _sentences(_cap_text(_c["parity note"]))
    _p["date"] = _DATE2
    PLOTS.append(_p)
for _p in PLOTS:                      # this site: Python-and-R parity notes only
    _p["diffs"] = SPT.PLOT_PY_DIFFS[_p["id"]]
    _p["shows"] = SPT.PLOT_PY_SHOWS.get(_p["id"], _p["shows"])
    if _p.get("missing_reason"):
        _p["missing_reason"] = SPT.PLOT_PY_MISSING_REASON

FIG_ID = {"forest": "forest", "funnel": "funnel"}
_HELPERS = SPT.PLOT_PY_HELPERS


def _num(n):
    w = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty".split()
    return w[n] if n < len(w) else str(n)


def _inline(s):
    """Escaped text with `code` spans."""
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", esc(s))


def esc(s):
    return html.escape(str(s), quote=True)


def _clean_code(t):
    t = re.sub(r"/private/tmp/[^\s\"']*", "<figure-environment>", t)
    t = re.sub(r"/Users/[^/\s]+/metafor-work/plots-shared", "plots-shared", t)
    t = re.sub(r"/Users/[^/\s]+/metafor-work/Rlib-5.3-4", "<path to library with metafor 5.3-4>", t)
    t = re.sub(r"/Users/[^/\s]+/metafor-work/Metafor.jl-m2", "<Metafor.jl checkout>", t)
    t = re.sub(r"/Users/[^/\s]+/[^\s\"']*", "<local path>", t)
    # internal notes in the script headers (spec file, runner scripts of the batch folders) are left out
    t = re.sub(r" ?\(see SPEC\.md\)| See SPEC\.md\.", "", t)
    t = re.sub(r" ?\(the Julia version [^)]*\)", "", t)     # a comment about the other version's figure (this site shows Python and R)
    t = t.replace("same primitives in all three languages", "same primitives in both languages")   # shared script comment (strict-check gap: audience.py does not see code comments)
    t = re.sub(r"with batch2-plots-b1/run-jl\.sh (\S+) \(scripts/jl/run1\.sh no longer runs; see batch2-plots-b1/FINDINGS\.md\)",
               r'with: JULIA_LOAD_PATH="@:@stdlib:<figure-environment>" julia --project=<Metafor.jl checkout> scripts/jl/\1-jl.jl', t)
    t = re.sub(r"(?m)with batch2-plots-b2/run-b2\.sh \(or: (.*)\)$", r"with: \1", t)
    return t


def _gen_date(lang, fig, batch2):
    """Date a figure was generated, from scripts/<lang>/VERSION.txt: the line naming the figure id, else the line without an id list."""
    lines = (SHARED / "scripts" / lang / "VERSION.txt").read_text(encoding="utf-8").splitlines()
    plain = None
    for l in lines:
        m = re.search(r"figures generated (\d{4}-\d{2}-\d{2})(?: for: (.*))?", l)
        if not m:
            continue
        if m.group(2):
            if fig in m.group(2).split():
                return m.group(1)
        elif plain is None:
            plain = m.group(1)
    if plain:
        return plain
    f = SHARED / "img" / lang / f"{fig}-{lang}.png"
    return datetime.date.fromtimestamp(f.stat().st_mtime).isoformat() if f.exists() else None


def _date_text(p, lang):
    ds = []
    for fig in p["figs"]:
        if _missing(fig, lang):
            continue
        d = _gen_date(lang, fig, p in PLOTS2)
        if d and d not in ds:
            ds.append(d)
    return ", figures made " + " and ".join(ds) if ds else ""


def _versions():
    v = {}
    for k in ("r", "py"):
        v[k] = (SHARED / "scripts" / k / "VERSION.txt").read_text(encoding="utf-8").strip().splitlines()
    r = v["r"][0].strip()
    py = " ".join(v["py"][:3]).replace("\n", " ")
    commit = re.search(r"commit (\w+)", " ".join(v["py"]))
    pyl = {l.split()[0]: l for l in v["py"] if l.split()}
    return dict(
        r=r.replace("metafor ", "R metafor ").split(",")[0],
        py=("Python 3.13.2, matplotlib 3.11.1, numpy 2.3.3, pandas 2.3.3; metafor-py preview build" + (f" (local commit {commit.group(1)})" if commit else "")),
    )


def _prep_assets(assets: Path):
    out = assets / "plots"
    if out.exists():
        shutil.rmtree(out)
    (out / "thumb").mkdir(parents=True)
    (out / "mid").mkdir()
    state = {}
    for lang, _, _ in LANGS:
        for p in sorted((SHARED / "img" / lang).glob("*.png")):
            shutil.copy2(p, out / p.name)
            size = p.stat().st_size
            mid = None
            if size > BIG:
                subprocess.run(["sips", "--resampleWidth", "1100", str(p), "--out", str(out / "mid" / p.name)], check=True, capture_output=True)
                mid = f"mid/{p.name}"
            state[p.stem] = dict(full=p.name, mid=mid, size=size)
            if True:   # a thumbnail of each drawing: the gallery card shows the Python one (R's when no Python figure exists)
                subprocess.run(["sips", "--resampleWidth", "420", str(p), "--out", str(out / "thumb" / p.name)], check=True, capture_output=True)
    return state


def _missing(fig, lang):
    f = SHARED / "img" / lang / f"{fig}-{lang}.png"
    return not f.exists()


def _missing_reason(fig, lang):
    f = SHARED / "img" / lang / f"{fig}-{lang}.MISSING.txt"
    if f.exists():
        return _clean_code(f.read_text(encoding="utf-8").strip())[:600]
    return "No figure was produced for this version."


def gallery_html():
    def card(p):
        fig = p["figs"][0]
        tl = "py" if not _missing(fig, "py") else "r"
        return (f'<a class="plotcard" href="plots/{p["id"]}.html"><img src="_static/plots/thumb/{fig}-{tl}.png" width="420" loading="lazy" '
                f'alt="Thumbnail of the {esc(p["name"][0].lower() + p["name"][1:])} ({"Python" if tl == "py" else "R"} version)"><strong>{esc(p["name"])}</strong>'
                f'<span><code>{esc(p["fn"])}</code> (R: <code>{esc(p["rfn"])}</code>)</span><span class="small">Checked against R by eye</span></a>')
    n = len(PLOTS)
    r_only = [p for p in PLOTS if any(_missing(f, l) for f in p["figs"] for l, _, _ in LANGS)]
    out = ['<h2 id="start-here">Start here</h2>\n'
           f'<p>{_num(n).capitalize()} plot pages in {_num(len(GROUPS))} groups, and further plot pages are listed at the foot of this page. Each page shows the Python figure, the script that draws it and how to read it, with a link to a page that sets it beside the R figure. '
           'Thumbnails show the Python figure.' + (f' {_num(len(r_only)).capitalize()} page{"s" if len(r_only) != 1 else ""} ('
           + ", ".join(esc(p["name"].lower()) for p in r_only) + (') can show the R figure only, and says why.' if len(r_only) == 1 else ') can show the R figure only, and say why.') if r_only else "") + '</p>']
    for key, head, anchor, intro in GROUPS:
        ps = [p for p in PLOTS if p["group"] == key]
        if not ps:
            continue
        out.append(f'<h2 id="{anchor}">{esc(head)}</h2>')
        out.append(f'<p>{esc(intro)}</p>\n<div class="plotgrid">' + "\n".join(card(p) for p in ps) + "</div>")
    return "\n".join(out)


def figure_count():
    """The number of figure ids in the gallery pages, and how many of them were drawn in Python and in R."""
    figs = [f for p in PLOTS for f in p["figs"]]
    return len(figs), sum(1 for f in figs if not any(_missing(f, l) for l, _, _ in LANGS))


def _fig_block(fig, p, state, vers):
    lang_cells = []
    for lang, lname, _ in LANGS:
        sid = f"{fig}-{lang}"
        if _missing(fig, lang):
            cell = (f'<figure class="plotfig missing"><div class="plotmissing" role="note"><strong>Not yet available in {lname}.</strong> '
                    f'{esc(p.get("missing_reason") or _missing_reason(fig, lang))}</div><figcaption>{lname}: no figure for {esc(p["name"].lower())}.</figcaption></figure>')
        else:
            s = state[sid]
            shown = s["mid"] or s["full"]
            alt = f'{p["alt"][fig]} ({lname} version)'
            link = "Click for the full-size image."
            short = p["alt"][fig].split(":")[0] if ":" in p["alt"][fig] else p["name"]
            cap = f'{lname}{" (reference, metafor 5.3-4)" if lang == "r" else ""}: {esc(short)}. {link}'.strip()
            cell = (f'<figure class="plotfig"><a href="{rel}_static/plots/{s["full"]}"><img src="{rel}_static/plots/{shown}" alt="{esc(alt)}" loading="lazy"></a>'
                    f'<figcaption>{cap}</figcaption></figure>')
        lang_cells.append(cell)
    return '<div class="plotrow">' + "".join(lang_cells) + "</div>"


rel = "../"


def _code_tabs(fig, p):
    gid = f"tabs-{fig}"
    ins, labs, panels = [], [], []
    have = [l for l, _, _ in LANGS if (SHARED / "scripts" / l / f"{fig}-{l}.{EXT[l]}").exists()]
    first = have[0] if have else LANGS[0][0]          # the tab shown first is the first script that exists
    for i, (lang, lname, _) in enumerate(LANGS):
        f = SHARED / "scripts" / lang / f"{fig}-{lang}.{EXT[lang]}"
        code = _clean_code(f.read_text(encoding="utf-8")) if f.exists() else f"# No script is available for {lname}."
        ins.append(f'<input type="radio" class="t-{lang}" name="{gid}" id="{gid}-{lang}"{" checked" if lang == first else ""}>')
        labs.append(f'<label for="{gid}-{lang}">{lname}</label>')
        panels.append(f'<div class="tabpanel p-{lang}"><pre><code>{esc(code)}</code></pre></div>')
    inter = "".join(f"{a}{b}" for a, b in zip(ins, labs))
    return f'<div class="tabs" role="group" aria-label="Script for {esc(fig)}">{inter}{"".join(panels)}</div>'


def _page(p, state, vers, stems, evidence=False):
    global rel
    rel = "../../" if evidence else "../"
    out = [f'# {"Figures checked against R: " if evidence else ""}{p["name"]}\n']
    h = []
    if evidence:
        h.append(f'<p class="crumb"><a href="../index.html">R checks</a> / {esc(p["name"])}</p>')
        h.append(f'<p>This page is for readers who want to see the Python figure beside the R figure for the {esc(p["name"].lower())}. The lesson shows the Python figure only. '
                 f'<a href="../../plots/{p["id"]}.html">Back to the lesson: {esc(p["name"])}</a>.</p>')
    else:
        h.append(f'<p class="crumb"><a href="../plots.html">Plots</a> / {esc(p["name"])}</p>')
    h.append(f'<h2 id="what-it-shows">What it shows</h2><p>{_inline(p["shows"])}</p><p>{_inline(p["look"])}</p>')
    data = p.get("data", "<code>dat.bcg</code>, 13 trials, log risk ratio, random-effects model fitted by REML.")
    h.append(f'<p class="small">Function: <code>{esc(p["fn"])}</code> in Python; <code>{esc(p["rfn"])}</code> in R. Data: {data}</p>')
    import guide_pages as _GP
    _c = _GP.COMPANIONS.get(f'plots/{p["id"]}')
    if _c:
        h.append(f'<p class="small">Related page on the same subject: <a href="{rel}plots/{_c[0]}.html">{esc(_c[0].replace("-", " "))}</a>, '
                 + _c[1]
                 + (f'; also <a href="{rel}plots/contour-enhanced-funnel-plot-2.html">the contour-enhanced funnel plot</a>' if p["id"] == "funnel" else "") + '.</p>')
    _d = RL.PLOT_DOKU.get(p["id"])
    if _d:
        h.append(f'<p class="small">R\'s own page for this plot, with its code and discussion: <a href="{RL.wiki(_d)}">metafor project, {esc(p["name"].lower())}</a>.</p>')
    h.append('<h2 id="figure">Figure</h2>')
    for fig in p["figs"]:
        if len(p["figs"]) > 1:
            h.append(f'<h3 id="fig-{fig}">{esc(fig.replace("-", " ").capitalize())}</h3>')
        h.append(_fig_block(fig, p, state, vers))
    h.append('<h2 id="code">Code</h2>')
    h.append(('<p>Each script is complete.' if len(p["figs"]) * len(LANGS) == sum(1 for f in p["figs"] for l, _, _ in LANGS if not _missing(f, l)) else '<p>Only the R script exists for this page.')
             + ' Run it from the folder that holds <code>img/</code> and <code>scripts/</code>, with the package environment active; it writes the image shown above.'
             + (" " + _HELPERS if (SHARED / "scripts" / "py" / f'{p["figs"][0]}-py.py').exists()
                and "textstyle" in (SHARED / "scripts" / "py" / f'{p["figs"][0]}-py.py').read_text(encoding="utf-8") else "") + '</p>')
    for fig in p["figs"]:
        if len(p["figs"]) > 1:
            h.append(f'<h3 id="code-{fig}">{esc(fig.replace("-", " ").capitalize())}</h3>')
        h.append(_code_tabs(fig, p))
    h.append('<h2 id="parity-note">Parity note</h2>')
    h.append('<dl class="ev"><dt>Python</dt><dd>' + esc(vers["py"]) + esc(_date_text(p, "py")) + '</dd><dt>R (reference)</dt><dd>' + esc(vers["r"]) + esc(_date_text(p, "r")) + '</dd></dl>')
    nlang = sum(1 for l, _, _ in LANGS if not any(_missing(f, l) for f in p["figs"]))
    h.append(("<p>Known differences between the two figures:</p>" if nlang == len(LANGS) else "<p>Notes on the figure:</p>") + "<ul>" + "".join(f"<li>{_inline(d)}</li>" for d in p["diffs"]) + "</ul>")
    if nlang == len(LANGS):
      h.append(f'<p class="small">R is the reference. The Python figure is drawn from a recorded list of R graphics calls, so fonts and marker sizes differ a little from R. Axis limits and ticks are set in every script, so shape differences are not caused by automatic choices. Looking alike is not a test; the recorded comparisons are on the <a href="{rel}verification.html">Verification</a> page.</p>')
    else:
      h.append('<p class="small">R is the reference. Only the R figure exists for this page; the reason is given in place of the Python figure above.</p>')
    refs = "".join(f'<li><a href="{rel}reference/{stems[r]}.html"><code>{esc(r)}</code></a></li>' for r in p["refs"] if r in stems)
    h.append(f'<h2 id="related-reference-pages">Related reference pages</h2><ul>{refs}</ul>')
    out.append("```{raw} html\n" + "\n".join(h) + "\n```\n")
    return "\n".join(out)


def _lesson(p, state, vers, stems):
    """The lesson page: the Python figure, then its script, how to read it, links. The side-by-side figures are on r-check/plots/<id>."""
    global rel
    rel = "../"
    miss = [f for f in p["figs"] if _missing(f, "py")]
    h = [f'<p class="crumb"><a href="../plots.html">Plots</a> / {esc(p["name"])}</p>']
    h.append(f'<p class="badge-line">Checked against R metafor 5.3-4 by eye, not by numbers: the Python and R figures were put side by side and no values were extracted. '
             f'<a href="../r-check/plots/{p["id"]}.html">Details</a></p>')
    h.append(f'<h2 id="what-it-shows">What it shows</h2><p>{_inline(p["shows"])}</p>')
    data = p.get("data", "<code>dat.bcg</code>, 13 trials, log risk ratio, random-effects model fitted by REML.")
    h.append(f'<p class="small">Function: <code>{esc(p["fn"])}</code>. Data: {data}</p>')
    # the figure comes first (a reader looks, then reads the script), as on the Julia site
    h.append('<h2 id="figure">Figure</h2>')
    for fig in p["figs"]:
        if len(p["figs"]) > 1:
            h.append(f'<h3 id="fig-{fig}">{esc(fig.replace("-", " ").capitalize())}</h3>')
        if _missing(fig, "py"):
            h.append(f'<div class="plotmissing" role="note"><strong>Not yet available in Python.</strong> {esc(p.get("missing_reason") or _missing_reason(fig, "py"))}</div>')
        else:
            s_ = state[f"{fig}-py"]
            shown = s_["mid"] or s_["full"]
            short = p["alt"][fig].split(":")[0] if ":" in p["alt"][fig] else p["name"]
            h.append(f'<figure class="plotfig lesson"><a href="{rel}_static/plots/{s_["full"]}"><img src="{rel}_static/plots/{shown}" alt="{esc(p["alt"][fig])} (Python version)" loading="lazy"></a>'
                     f'<figcaption>{esc(short)}. Click for the full-size image.</figcaption></figure>')
    h.append('<h2 id="code">Code</h2>')
    for fig in p["figs"]:
        if len(p["figs"]) > 1:
            h.append(f'<h3 id="code-{fig}">{esc(fig.replace("-", " ").capitalize())}</h3>')
        f = SHARED / "scripts" / "py" / f"{fig}-py.py"
        code = _clean_code(f.read_text(encoding="utf-8")) if f.exists() else "# No Python script is available for this figure yet."
        h.append(f'<pre><code>{esc(code)}</code></pre>')
    h.append(f'<h2 id="how-to-read-this">How to read this</h2><p>{_inline(p["look"])}</p>')
    links = []
    _c = None
    import guide_pages as _GP
    _c = _GP.COMPANIONS.get(f'plots/{p["id"]}')
    if _c:
        links.append(f'<li>Related page on the same subject: <a href="{_c[0]}.html">{esc(_c[0].replace("-", " "))}</a>, {_c[1]}.</li>')
    _d = RL.PLOT_DOKU.get(p["id"])
    if _d:
        links.append(f'<li>Wolfgang Viechtbauer\'s own page on this plot, with his code and discussion: <a href="{RL.wiki(_d)}">metafor project, {esc(p["name"].lower())}</a>.</li>')
    refs = "".join(f'<li><a href="../reference/{stems[r]}.html"><code>{esc(r)}</code></a></li>' for r in p["refs"] if r in stems)
    h.append(f'<h2 id="related-reference-pages">Related reference pages</h2><ul>{refs}{"".join(links)}</ul>')
    return f'# {p["name"]}\n\n' + "```{raw} html\n" + "\n".join(h) + "\n```\n"


def build(SRC: Path, HERE: Path, stems: dict):
    state = _prep_assets(HERE.parent / "assets" if False else HERE / "assets")
    vers = _versions()
    d = SRC / "plots"
    d.mkdir(parents=True, exist_ok=True)
    ev = SRC / "r-check" / "plots"
    ev.mkdir(parents=True, exist_ok=True)
    for p in PLOTS:
        (d / f'{p["id"]}.md').write_text(_lesson(p, state, vers, stems), encoding="utf-8")
        (ev / f'{p["id"]}.md').write_text(_page(p, state, vers, stems, evidence=True), encoding="utf-8")
    toc = "```{toctree}\n:hidden:\n:maxdepth: 1\n\n" + "\n".join(f'plots/{p["id"]}' for p in PLOTS) + "\n```\n"
    return toc


CSS = """
/* ---- plots gallery and plot pages ---- */
.plotgrid { display: grid; grid-template-columns: repeat(auto-fill, minmax(13rem, 1fr)); gap: 1rem; margin: 1rem 0 2rem; }
.plotcard { display: block; border: 1px solid var(--border); border-radius: .5rem; padding: .6rem; text-decoration: none; color: var(--fg); background: var(--surface); }
.plotcard:hover { border-color: var(--accent); }
.plotcard img { width: 100%; height: 9rem; object-fit: contain; background: #fff; border-radius: .25rem; display: block; margin-bottom: .4rem; }
.plotcard span { display: block; font-size: .85rem; color: var(--muted); }
.plotrow { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 1rem; align-items: start; margin: 0 0 1.5rem; }
.plotfig { margin: 0; }
.plotfig img { width: 100%; height: auto; display: block; background: #fff; border: 1px solid var(--border); border-radius: .25rem; }
.plotfig figcaption { font-size: .85rem; color: var(--muted); margin-top: .3rem; }
.badge-line { margin: .2rem 0 1rem; padding: .4rem .7rem; border-left: 3px solid var(--accent); background: var(--surface); font-size: .92rem; }
.plotfig.lesson { max-width: 46rem; margin-bottom: 1.5rem; }
.plotmissing { border: 1px dashed var(--nv-bd); background: var(--nv-bg); color: var(--nv-fg); border-radius: .4rem; padding: 1rem; min-height: 8rem; }
@media (max-width: 60rem) { .plotrow { grid-template-columns: minmax(0, 1fr); } .plotfig { max-width: 34rem; } }
.tabs { margin: 0 0 1.5rem; }
.tabs > input { position: absolute; opacity: 0; pointer-events: none; }
.tabs > label { display: inline-block; padding: .35rem .9rem; border: 1px solid var(--border); border-bottom: 0; border-radius: .4rem .4rem 0 0; cursor: pointer; background: var(--surface); color: var(--muted); margin-right: .15rem; }
.tabs > input:checked + label { background: var(--code-bg); color: var(--fg); font-weight: 600; }
.tabs > input:focus-visible + label { outline: 2px solid var(--accent); }
.tabs .tabpanel { display: none; }
.tabs .tabpanel pre { margin: 0; border-top-left-radius: 0; max-height: 32rem; }
.tabs > .t-r:checked ~ .p-r, .tabs > .t-py:checked ~ .p-py { display: block; }
"""


def check(ROOT: Path, HERE: Path, stems: dict):
    """Problems on the plot pages (empty list = pass): each lesson shows the Python figure only and links its evidence page, which sets Python beside R."""
    probs = []
    gal = ROOT / "plots.html"
    gt = gal.read_text(encoding="utf-8") if gal.exists() else ""
    for p in PLOTS:
        pg = ROOT / "plots" / f'{p["id"]}.html'
        ev = ROOT / "r-check" / "plots" / f'{p["id"]}.html'
        if not pg.exists():
            probs.append(f'plots/{p["id"]}.html missing')
            continue
        t = pg.read_text(encoding="utf-8")
        if f'href="plots/{p["id"]}.html"' not in gt:
            probs.append(f'gallery lacks a link to {p["id"]}')
        for hid in ("what-it-shows", "figure", "code", "how-to-read-this", "related-reference-pages"):
            if f'id="{hid}"' not in t:
                probs.append(f'{p["id"]}: heading {hid} missing')
        nmiss = sum(1 for f in p["figs"] if _missing(f, "py"))
        nfig = t.count("<figure ")
        if nfig != len(p["figs"]) - nmiss:
            probs.append(f'{p["id"]}: {nfig} figures, wanted {len(p["figs"]) - nmiss}')
        if len(re.findall(r'<pre><code>', t)) != len(p["figs"]) or 'class="tabs"' in t:
            probs.append(f'{p["id"]}: wanted one Python code block per figure and no tabs')
        if re.search(r"\(R version\)|R \(reference", t):
            probs.append(f'{p["id"]}: an R figure on the lesson')
        for im in re.findall(r"<img\b[^>]*>", t):
            m = re.search(r'alt="([^"]*)"', im)
            if not m or len(m.group(1).strip()) < 10:
                probs.append(f'{p["id"]}: image without alt text')
            s_ = re.search(r'src="([^"]+)"', im)
            if s_ and not (pg.parent / s_.group(1)).resolve().exists():
                probs.append(f'{p["id"]}: broken image {s_.group(1)}')
        if f'href="../r-check/plots/{p["id"]}.html"' not in t:
            probs.append(f'{p["id"]}: no link to its R check page')
        if re.search(r"\bJulia\b|\.jl\b|Makie", re.sub(r"<a\b[^>]*>.*?</a>", "", t, flags=re.S)):
            probs.append(f'{p["id"]}: names the Julia version')
        if "\u2014" in re.sub(r"<pre>.*?</pre>", "", t, flags=re.S):
            probs.append(f'{p["id"]}: em dash')
        # the evidence page: the old checks (both figures, both scripts, parity note)
        if not ev.exists():
            probs.append(f'r-check/plots/{p["id"]}.html missing')
            continue
        t = ev.read_text(encoding="utf-8")
        if f'href="../../plots/{p["id"]}.html"' not in t:
            probs.append(f'r-check/plots/{p["id"]}: no link back to the lesson')
        for hid in ("what-it-shows", "figure", "code", "parity-note", "related-reference-pages"):
            if f'id="{hid}"' not in t:
                probs.append(f'r-check/{p["id"]}: heading {hid} missing')
        imgs = re.findall(r"<img\b[^>]*>", t)
        if len(imgs) < len(p["figs"]) * len(LANGS) - sum(1 for f in p["figs"] for l, _, _ in LANGS if _missing(f, l)):
            probs.append(f'r-check/{p["id"]}: fewer images than figures')
        for im in imgs:
            s_ = re.search(r'src="([^"]+)"', im)
            if s_ and not (ev.parent / s_.group(1)).resolve().exists():
                probs.append(f'r-check/{p["id"]}: broken image {s_.group(1)}')
        if len(re.findall(r'<pre><code>', t)) != len(p["figs"]) * len(LANGS):
            probs.append(f'r-check/{p["id"]}: wrong number of code tabs')
        if ("Known differences" not in t and "Notes on the figure" not in t) or "R metafor 5.3-4" not in t or not re.search(r"20\d\d-\d\d-\d\d", t):
            probs.append(f'r-check/{p["id"]}: parity note incomplete')
        if re.search(r"\bJulia\b|\.jl\b|Makie", re.sub(r"<a\b[^>]*>.*?</a>", "", t, flags=re.S)):
            probs.append(f'r-check/{p["id"]}: names the Julia version')
    return probs
