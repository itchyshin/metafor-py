"""Wording and code of the Python site that must be true for a public reader.

The shared pages (content-shared) were written when a separate Python data package called metadat was
available on the author's machine.  A public reader has only the repository: the data sets that ship with
metafor for Python are read with load_dataset, and the code runs from a clone of the repository (Getting
started).  The rules here rewrite the Python text of the shared pages to say that.  They touch only the
Python site (guide_pages.py applies them while it writes the Python pages); the shared sources are not edited.

Every page rule asserts that it matched, so a change in the shared source fails the build instead of leaving
the old sentence in place.
"""
from __future__ import annotations

import re

CLONE = "from a clone of the repository (see Getting started)"
LOAD_NOTE_CREDE = ("# dat.crede2010 is not bundled (its source is a personal communication): export it once from R with\n"
                   "#   write.csv(metadat::dat.crede2010, \"export/dat.crede2010.csv\", row.names = FALSE)\n")


def _flex(s: str) -> str:
    """A regular expression for s in which every run of white space matches any run of white space."""
    return r"\s+".join(re.escape(w) for w in s.split())


def sub_once(md: str, old: str, new: str, where: str) -> str:
    rx = re.compile(_flex(old))
    assert rx.search(md), f"public_wording: {where}: text not found: {old[:70]!r}"
    return rx.sub(lambda m: new, md, count=1)


# ----------------------------------------------------------------------------- code of the data sets
def datasets_code(md: str) -> tuple[str, int]:
    """In every fenced python block: drop 'import metadat' and read the data with load_dataset (data sets that ship
    with the package).  Returns the new text and the number of blocks changed."""
    n = 0

    def block(m: re.Match) -> str:
        nonlocal n
        b = m.group(2)
        if "metadat.load" not in b and "import metadat" not in b:
            return m.group(0)
        if "metadat.datasets()" in b:       # the data sets page counts all 114 data sets with a separate data package: left as it is
            return m.group(0)
        al = re.search(r"^import metafor as (\w+)", b, re.M)
        alias = al.group(1) if al else "mf"
        b = re.sub(r"^import metadat[ \t]*\n", "", b, flags=re.M)
        b = b.replace('metadat.load("dat.crede2010")', 'mf.load_metadat("dat.crede2010", dir="export")' if alias == "mf" else f'{alias}.load_metadat("dat.crede2010", dir="export")')
        if "load_metadat" in b and "crede2010" in b and "export/dat.crede2010.csv" not in b:
            b = LOAD_NOTE_CREDE + b if not b.startswith("#") else b.split("\n", 1)[0] + "\n" + LOAD_NOTE_CREDE + b.split("\n", 1)[1]
        b = re.sub(r'metadat\.load\(("dat\.[\w.]+"), "dat", as_frame=True\)', rf'{alias}.load_dataset(\1)["dat"]', b)
        b = re.sub(r'metadat\.load\(("dat\.[\w.]+"), as_frame=True\)', rf"{alias}.load_dataset(\1)", b)
        b = re.sub(r'metadat\.load\(("dat\.[\w.]+")\)', rf"{alias}.load_dataset(\1)", b)
        b = re.sub(r"# (?:a )?dict of (?:columns|arrays):", "# columns:", b)   # the comment named the old return type (a dict); load_dataset returns a data frame
        assert "metadat." not in b.replace("metadat.datasets", ""), "public_wording: an unconverted metadat call is left:\n" + b[:300]
        if f"import metafor as {alias}" not in b and not al:
            pass                                 # a fragment of a longer script: the alias is defined in an earlier block
        n += 1
        return m.group(1) + b + m.group(3)

    return re.sub(r"(```python\n)(.*?)(\n```)", block, md, flags=re.S), n


# ----------------------------------------------------------------------------- prose
_PROSE = [
    # "These snippets run on their own once the package(s) [and ...] are installed [(...)]"
    (re.compile(r"once the (?:package|packages)(?: and (?:the data package|its metadat companion(?: package)?|the metadat companion package))? (?:is|are) installed(?: \(in Python, with the package on the path\))?"), CLONE),
    (re.compile(r"once the packages \(and the metadat companion for your language\) are installed"), CLONE),
    (re.compile(r"once the packages are installed \(`statsmodels` for the Python regression\)"), CLONE + " with statsmodels installed for the Python regression"),
    (re.compile(r"once the packages are installed \((?:nlme and lme4[^)]*)\)"), CLONE),
    (re.compile(r"once the packages are installed( \(Python also needs matplotlib for the figures\))"), CLONE + r"\1"),
    (re.compile(r"once the packages are installed( \(the Python snippet uses scipy for the t distribution\))"), CLONE + r"\1"),
    (re.compile(r"once the package(?:s)? (?:is|are) installed( \(the metadat companion package supplies `(dat\.\w+)`\))"), CLONE),
    (re.compile(r"once the package is installed \(the metadat companion package supplies `(dat\.\w+)`\)"), CLONE),
    (re.compile(r"once the packages are installed( |$)"), CLONE + r"\1"),
    (re.compile(r"once the package is installed"), CLONE),
    (re.compile(r"once the packages are installed"), CLONE),
    # data origin phrases
    (re.compile(r"The data are read with the metadat companion packages; no rows are printed here\."), "The data are read with `load_dataset`, which reads the copy of the data set that ships with metafor for Python; no rows are printed here."),
    (re.compile(r"The data come from the metadat package in R and from its Python companion\."), "The data come from the R package metadat; metafor for Python ships a copy, read with `load_dataset`."),
    (re.compile(r"Data: the metadat package for R, metadat for Python\."), "Data: the R package metadat, as shipped with metafor for Python and read with `load_dataset`."),
    (re.compile(r"\(Python: `metadat\.load\((\"dat\.\w+\")\)`\)"), r"(Python: `load_dataset(\1)`)"),
    (re.compile(r"Python `metadat\.load\((\"dat\.\w+\")\)`"), r"Python `load_dataset(\1)`"),
    (re.compile(r"; Python `metadat\.load\((\"dat\.\w+\")\)`\)"), r"; Python `load_dataset(\1)`)"),
    (re.compile(r"from the companion data packages: Python `metadat\.load\((\"dat\.\w+\")\)`"), r"from the metadat collection: Python `load_dataset(\1)`"),
    (re.compile(r"Python reads the data with `metadat\.load\((\"dat\.\w+\")\)`\."), r"Python reads the data with `load_dataset(\1)`."),
    (re.compile(r"\(the companion package metadat for Python holds the same data\)"), "(metafor for Python ships the same data)"),
    (re.compile(r"\(the companion package for Python carries the same data\)"), "(metafor for Python ships the same data)"),
    (re.compile(r"\(\d+ studies, \d+ effect sizes; the companion data package for Python carries the same data\)"), lambda m: m.group(0).replace("the companion data package for Python carries the same data", "metafor for Python ships the same data")),
    (re.compile(r"from the metadat package in R and its companion in Python\)"), "from the R package metadat; metafor for Python ships a copy)"),
    (re.compile(r"from the metadat package in R, from the companion metadat package in Python\)"), "from the R package metadat; metafor for Python ships a copy, read with `load_dataset`)"),
    (re.compile(r"\(`metadat` in R and Python\)"), "(the R package metadat; metafor for Python ships a copy)"),
    (re.compile(r"from the companion data package \(`metadat` in R and Python\)"), "from the metadat collection (the R package metadat; metafor for Python ships a copy)"),
    (re.compile(r"\(the R package and `metadat` for Python\)"), "(the R package metadat; metafor for Python ships a copy)"),
    (re.compile(r"in the metadat packages\b"), "in the metadat collection"),
    (re.compile(r"from the metadat packages\b"), "from the metadat collection"),
    (re.compile(r"from the metadat companion packages\b"), "from the metadat collection"),
    (re.compile(r"\(in the metadat companion packages\)"), "(in the metadat collection; the source is a personal communication, so it is not shipped with metafor for Python and you export it from R, see the code)"),
    (re.compile(r"in the metadat companion packages\b"), "in the metadat collection"),
    (re.compile(r"from the metadat companion package\b"), "from the metadat collection"),
    (re.compile(r"Both data sets come from the metadat companion packages\."), "Both data sets come from the metadat collection."),
    (re.compile(r"two data sets from the metadat companion packages\b"), "two data sets from the metadat collection"),
    (re.compile(r"the metadat companion packages\b"), "the metadat collection"),
    (re.compile(r"the metadat companion package of each package"), "the copy of the data that ships with the package"),
    (re.compile(r"The data come from the companion data package \(`metadat` in R and Python\), data set"), "The data come from the metadat collection, data set"),
    (re.compile(r"The data come from the metadat packages; no rows are shown here\."), "The data come from the metadat collection; no rows are shown here."),
    (re.compile(r"The data come from the metadat packages \("), "The data come from the metadat collection ("),
    (re.compile(r"\(from the metadat package\)"), "(from the metadat collection)"),
    (re.compile(r"Load `(dat\.\w+)` from the metadat package of each language\."), r"Load `\1` (in Python with `load_dataset`)."),
    (re.compile(r"The trial counts come from a published collection through the metadat package;"), "The trial counts come from a published collection (the metadat collection);"),
    (re.compile(r"the companion (?:data )?package (?:metadat )?(?:for Python )?(?:carries|holds) the same data"), "metafor for Python ships the same data"),
    (re.compile(r"the (?:Python )?data package holds the same (?:two )?tables?"), "metafor for Python ships the same data"),
    (re.compile(r"from the companion data package;"), "from the metadat collection;"),
    (re.compile(r"from the companion data packages:"), "from the metadat collection:"),
    (re.compile(r" \(the metadat companion package supplies `(dat\.\w+)`\)"), r" (the data set `\1` ships with the package)"),
]


def prose(md: str) -> str:
    """Install and data-package wording of the shared Python text (outside the page-specific rules)."""
    out, pos = [], 0
    for m in re.finditer(r"```.*?```", md, re.S):          # code is not touched
        out.append(_prose_chunk(md[pos:m.start()]))
        out.append(m.group(0))
        pos = m.end()
    out.append(_prose_chunk(md[pos:]))
    return "".join(out)


_PROSE = [(re.compile(rx.pattern.replace(" ", r"\s+")), rep) for rx, rep in _PROSE]


def _prose_chunk(t: str) -> str:
    for rx, rep in _PROSE:
        t = rx.sub(rep, t)
    return t


# ----------------------------------------------------------------------------- page-specific rules
# slug -> [(old text, new text)]; white space in "old" is free; each rule must match exactly once or the build stops.
PAGE: dict[str, list[tuple[str, str]]] = {
    "credits-and-links": [
        ("Each analysis, plot and note page of this site shows R and Python output side by side, with an agreement note. The page \"How closely we match R\" collects those notes in one place,\n"
         "and the Limitations page is meant to list what is not yet available in Python; it is part of the planned site navigation and was not yet written when this page was produced.",
         "The analysis, plot and note pages of this site show the Python code and its results only. Each one links to a page under [R checks](r-check/index.md) that sets the Python numbers beside the R numbers. "
         "The page \"How closely we match R\" collects the agreement in one place, and the [Limitations](limitations.md) page lists what is not yet available in Python."),
        ("- Williams, C., McGillycuddy, M., Brooks, M. E., Bolker, B. M., Mizuno, A., Yang, Y., Viechtbauer, W., Warton, D. I. and Nakagawa, S. (2026). Meta-analysis with the glmmTMB R package.\n"
         "  *Research Synthesis Methods*. We could not verify the volume, pages or DOI at the time of writing (a DOI we had noted did not resolve), so check the journal record before citing it. The idea behind the multilevel page that builds its sampling covariance matrix with `vcalc`.\n", ""),
    ],
    # lessons must not state an agreement with R that the badge does not carry (the badge and the R check page hold the numbers)
    "analyses-proportions-glmm": [
        ("For the model on this page the results equal those of R to 1e-6 or better, including the Laplace variant.",
         "How close the results of the model on this page are to R's, including the Laplace variant, is given by the badge at the top of the page and the R check page it links to."),
    ],
    # load_dataset returns the distance matrix as a data frame whose index and columns are the station names
    "analyses-spatial-maire2019": [
        ('dmat = (np.asarray(x["dmat"]["values"], dtype=float), x["dmat"]["row_names"])',
         'dmat = (x["dmat"].to_numpy(dtype=float), list(x["dmat"].index))'),
    ],
    "analyses-selection-models": [
        ("and all of them match R.", "and the R check page of this lesson holds the comparison with R."),
    ],
    "plots-gosh-plot": [
        ("The printed summary of the result (R `print`, Python `print`) has the same numbers to the four decimals shown in both languages.",
         "The numbers of the printed summary of the result are compared with R's on the R check page that the badge at the top of this page links to."),
    ],
    "plots-labbe-plot": [
        ("This is not a gap: R behaves the same way (see the table of other fit types), and the Python copy reproduces R's errors.",
         "This is not a gap: R does not draw them either (see the table of other fit types), and the Python copy raises an error in the same cases."),
    ],
    # the 2026 glmmTMB paper cannot be verified, so the page does not cite it (the credits page already dropped it)
    "multilevel-vcalc": [
        ("The usual\napproach, described for the glmmTMB R package by Williams, McGillycuddy, Brooks, Bolker, Mizuno, Yang, Viechtbauer, Warton and\n"
         "Nakagawa (2026, Research Synthesis Methods, doi 10.1017/rsm.2026.10128), first builds",
         "The usual\napproach first builds"),
        ("The paper fits the same model to the published data set `dat.assink2016`;", "The same model can be fitted to the published data set `dat.assink2016`;"),
        ("The glmmTMB model of the paper is shown only as R reference text,", "The glmmTMB model is shown only as R reference text,"),
        ("# The key quantities (Table 2 of Williams et al. 2026)", "# The key quantities (listed in the table further down)"),
        ("# The key quantities (Table 2 of Williams et al. 2026)", "# The key quantities (listed in the table further down)"),
        ("Table 2 of Williams et al. (2026) lists how to extract the key quantities of this model from a glmmTMB fit",
         "The table below lists how to extract the key quantities of this model from a glmmTMB fit"),
        ("The first column below is the paper's glmmTMB code, reproduced as reference text only:\nnothing in it is run on this page.",
         "The glmmTMB column below is reference text only:\nnothing in it is run on this page."),
        ("The paper reports that glmmTMB and metafor give the same estimates but different log-likelihoods, information criteria and\ndeviance, and that the same likelihood is obtained",
         "glmmTMB and metafor give the same estimates but different log-likelihoods, information criteria and\ndeviance, and the same likelihood is obtained"),
        ("### The paper's real-data values, as text", "### Real-data values, as text"),
        ("the paper uses `vcalc(vi,", "the call is `vcalc(vi,"),
        ("Its reported results were checked by running that code in R metafor 5.3-4 on the published data\n(not stored here):",
         "Running that code in R metafor 5.3-4 on the published data\n(not stored here) gives:"),
        ("the glmmTMB model of the paper (version 1.1.14", "the glmmTMB model (version 1.1.14"),
        ("- **Credit.** The model, the vcalc setting and the quantities in the mapping table follow Williams et al. (2026), Research Synthesis Methods, doi 10.1017/rsm.2026.10128. The code and the simulated data on this page were written for this project.",
         "- **Credit.** The code and the simulated data on this page were written for this project."),
    ],
    "tips": [
        ("- [rma() next to lm(), lme() and lmer()](../tips-rma-vs-lm-lme-lmer/page.md): what the general linear-model functions can and cannot reproduce (adapted: lme and lmer are R-only and Python has no equivalent).\n", ""),
    ],
    "faq": [
        ("collected in one snippet per language; the answers below refer to its results.", "collected in one snippet; the answers below refer to its results."),
        ("(`dat.bcg`, from the metadat packages)", "(`dat.bcg`, from the metadat collection; metafor for Python ships a copy, read with `load_dataset`)"),
        ("**How do I cite it?** Cite the R package, because the methods and the defaults are those of R metafor: Viechtbauer (2010), Conducting meta-analyses in R with the metafor package,\n"
         "Journal of Statistical Software 36(3), 1 to 48, doi 10.18637/jss.v036.i03. In R `citation(\"metafor\")` prints the current reference. Add the version of the package you ran (for these pages R 5.3-4 and the Python copy\n"
         "that matches it) and the function call, since options such as the estimator of tau squared change the numbers.",
         "**How do I cite it?** Please cite the original paper by Wolfgang Viechtbauer (2010, Journal of Statistical Software 36(3), 1 to 48, doi 10.18637/jss.v036.i03), because the methods and the defaults are his; "
         "the full reference is on the [Credits and links](credits-and-links.md) page. Add the version of the package you ran and the function call, since options such as the estimator of tau squared change the numbers."),
        ("**Was it validated?** For the Python copy the test is agreement with R metafor 5.3-4: the same inputs are run in both and the outputs are compared to a tolerance. The tables on this page are a small\n"
         "example of that check. Agreement with R says that the copy computes what R computes; it does not make a model appropriate for your data.",
         "**Was it validated?** Each lesson on this site links to a page under [R checks](r-check/index.md) that sets its Python numbers beside the numbers of the original package, with the size of the difference. "
         "Agreement with the original says that the copy computes what the original computes; it does not make a model appropriate for your data."),
        ("**Are there other meta-analysis packages?** Yes, many, in R (the CRAN task view on meta-analysis lists them) and some in Python. This site does not review them.",
         "**Are there other meta-analysis packages?** Yes, there are many, for R, for Python and for other languages (the CRAN task view on meta-analysis lists the ones for R). This site does not review them."),
        ("These snippets run on their own once the packages are installed (R: metafor and metadat; Python: metafor and the companion metadat package).",
         "The Python snippet runs " + CLONE + "; the data set is read with `load_dataset`, which returns a pandas data frame, so pandas must be installed."),
    ],
    "help": [
        ("| Installed version | `pip show metafor` | `packageVersion(\"metafor\")` |",
         "| Installed version | `python -m pip show metafor` (after the editable install described in the repository README); from a plain clone, the `version` line of `pyproject.toml` | `packageVersion(\"metafor\")` |"),
        ("They print the installed version where the language can report it, list the exported functions whose\nnames start with `rma`,",
         "They list the exported functions whose\nnames start with `rma`,"),
        ("try:\n    print(importlib.metadata.version(\"metafor\"))                  # which version is installed\nexcept importlib.metadata.PackageNotFoundError:\n    print(\"not installed with pip (running from a source folder)\")\n", ""),
        ("import importlib.metadata\n", ""),
        ("# A minimal reproducible example: companion data package, one call, no files\nbcg = metadat.load(\"dat.bcg\")",
         "# A minimal reproducible example: a data set that ships with the package, one call, no files\nbcg = mf.load_dataset(\"dat.bcg\")"),
        ("In Python the version line prints a message instead of a number when the package is imported from a source folder and not installed with pip;\n"
         "after `pip install` it prints the installed version. This is a difference in how the package is installed here, not in the statistics.",
         "The package is not on PyPI, so there is no installed version to print when you run it from a clone of the repository; the version is the `version` line of `pyproject.toml`. "
         "After the editable install in the README, `python -m pip show metafor` prints it."),
        ("| Version | no pip version (source folder) | 5.3.4 |", "| Version | not printed by the snippet (see the paragraph above) | 5.3.4 |"),
        ("(data set `dat.bcg`, from the metadat package in R,\nfrom the companion metadat package in Python)",
         "(data set `dat.bcg`, from the R package metadat; metafor for Python ships a copy, read with `mf.load_dataset`)"),
        ("Use a built-in or companion data set, as in the runnable part above,", "Use a data set that ships with the package, as in the runnable part above,"),
        ("a question about the Python copy belongs to the issue tracker of the\nrepository you installed it from.",
         "a question about the Python copy belongs to the issue tracker of its repository, https://github.com/itchyshin/metafor-py."),
    ],
    "datasets": [
        ("The same 114 datasets are available in Python through a small data package (`metadat`), under the names they have in R.",
         "The Python package ships 110 of the 114 datasets of the metadat collection and reads them with `load_dataset`, under the names that collection uses. "
         "The four that are not shipped are `dat.crede2010`, `dat.hannum2020`, `dat.landenberger2005` and `dat.lopez2019` (their source rights are doubtful). "
         "The counts, tables and figures further down describe all 114 datasets of the R collection; they were made with a separate Python data package named metadat, "
         "which is not part of metafor for Python and is not described on this site."),
        ("Versions: R metafor 5.3-4 with metadat 1.6.0, Python metafor with metadat.", "Versions: R metafor 5.3-4 with metadat 1.6.0, Python metafor."),
        ("| Number of datasets | 114 | 114 | 0 | ok |", "| Number of datasets in the metadat collection (110 of them ship with metafor for Python) | 114 | 114 | 0 | ok |"),
        ("The Python collection holds the same 114 dataset names as R,", "The separate Python data package (not part of metafor for Python) holds the same 114 dataset names as R,"),
        ("| Dataset names | 114 | 114 |", "| Dataset names in the metadat collection | 114 | 114 |"),
        ("| One dataset | `metadat.load(\"dat.bcg\", as_frame=True)` |", "| One dataset | `mf.load_dataset(\"dat.bcg\")` |"),
        ("| What you get | a pandas DataFrame (without `as_frame`, a dict of NumPy arrays) |", "| What you get | a pandas DataFrame (a dict for the datasets that hold several objects) |"),
        ("| All names | `metadat.datasets()` (a dict of name and title) |", "| All names | `mf.list_datasets()` (a list of the 110 shipped names) |"),
        ("| Help text | `metadat.info(\"dat.bcg\")` |", "| Help text | `mf.dataset_info(\"dat.bcg\")` |"),
        ("lists 110 datasets, four fewer than the data package.", "lists 110 datasets, four fewer than the separate data package mentioned at the top of this page."),
        ("cite the original source given in its help text (`metadat.info(name)`)", "cite the original source given in its help text (`mf.dataset_info(name)`)"),
        ("The same four datasets do load from the data package (`metadat.load`), and they are included in every count on this page.",
         "The same four datasets load from that separate data package, and they are included in every count on this page."),
        ("Load them from the data packages instead, as shown above.",
         "To use one of them, export it once from the R package metadat (`write.csv(metadat::dat.crede2010, \"export/dat.crede2010.csv\", row.names = FALSE)`) and read it with `mf.load_metadat(\"dat.crede2010\", dir=\"export\")`."),
    ],
    "updates": [
        ("- **Data.** The data package (`metadat`) holds all 114 datasets of R metadat 1.6-0. ",
         "- **Data.** The Python package ships 110 of the 114 datasets of the metadat collection (R metadat 1.6-0) and reads them with `load_dataset`. "
         "The checks below describe all 114 datasets of the collection; they were made with a separate Python data package named metadat, which is not part of metafor for Python and is not described on this site. "),
        ("| Number of datasets in the data package | 114 | 114 | 0 | ok |",
         "| Number of datasets in the metadat collection (110 of them ship with metafor for Python) | 114 | 114 | 0 | ok |"),
        ("the other four load from the data package (see the Datasets page).",
         "the other four (`dat.crede2010`, `dat.hannum2020`, `dat.landenberger2005`, `dat.lopez2019`) are not shipped; the Datasets page says why and how to use one."),
    ],
    "three-way": [
        ("Two small data packages, `metadat` for Python and `Metadat` for Julia, now hold the same 114 datasets as the R package metadat 1.6.0 (131 objects: 126 tables, vectors or matrices and 5 trees). "
         "For every dataset, the sum of all numbers agrees with R to 3.5e-15 (relative). One difference we found: `load_dataset` inside metafor for Python and Julia offers 110 of them and refuses four "
         "(`dat.crede2010`, `dat.hannum2020`, `dat.landenberger2005`, `dat.lopez2019`), which load from the data packages.",
         "The metadat collection of R (metadat 1.6.0) has 114 datasets (131 objects: 126 tables, vectors or matrices and 5 trees). "
         "For every dataset, the sum of all numbers agrees with R to 3.5e-15 (relative); this was checked with two small data packages, `metadat` for Python and `Metadat` for Julia, which are not part of metafor. "
         "`load_dataset` inside metafor for Python and Julia ships 110 of the 114 and does not ship four "
         "(`dat.crede2010`, `dat.hannum2020`, `dat.landenberger2005`, `dat.lopez2019`; their source rights are doubtful)."),
    ],
}


def general(md: str) -> str:
    """The code and prose rules only (no page rules): for text that is read before the page is written, such as an index entry."""
    md, _ = datasets_code(md)
    return prose(md)


def apply(slug: str, md: str) -> str:
    """Page-specific rules, then the general code and prose rules."""
    for old, new in PAGE.get(slug, []):
        md = sub_once(md, old, new, slug)
    md, _ = datasets_code(md)
    return prose(md)
