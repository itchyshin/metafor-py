# BUILD-REPORT: Python site, slice 1 (local preview, not published)

> **Update 2026-11-27 (alignment).** Superseded in part by `ALIGNMENT-REPORT.md` in this directory: section mapping now comes from the verified pinned `_pkgdown.yml` (12 sections, shared file `shared/pkgdown-0031b3e.json`), both sites have the same page set and navbar, and the counts below were re-run (see that report for current counts).

Built 2026-11-27 in `/Users/z3437171/metafor-work/metafor-py-m2/docs-port/`. No commits, pushes, installs, Actions or publishing.
`docs/`, `src/`, `tests/` and every `__init__.py` untouched. No dataset bundled.

Open: `/Users/z3437171/metafor-work/metafor-py-m2/docs-port/_build/html/index.html`

## Tooling
Sphinx 9.2.0 + MyST-Parser 5.2.0 (docutils 0.22.4), found in the repo venv
`/Users/z3437171/Dropbox/Github Local/metafor-py/.venv` (system python3 has neither). Nothing installed. Built with
`-W --keep-going` (warnings are errors); the final build has 0 warnings. Custom theme `_theme/pkgport` (standalone layout) plus
`assets/site.css`; no sphinx_rtd_theme.

Rebuild (from the worktree root):
```
PY="/Users/z3437171/Dropbox/Github Local/metafor-py/.venv/bin/python"
PYTHONPATH=src "$PY" docs-port/gen.py
(cd docs-port && "$PY" -m sphinx -b html -E -a -W --keep-going source _build/html)
PYTHONPATH=src "$PY" docs-port/check.py
```

## Built
* `gen.py`: imports `metafor_port`, reads `__all__` (187 names), writes `source/` (Markdown, regenerated each run).
  One page per export: signature, the port's own docstring (unedited, or "no docstring of its own"), an "R metafor" note
  (R name inferred from the port's naming and docstring, no R help text copied), and the measured R-vs-port block.
* Measured claims: 42 records typed in `gen.py`. For each, the source line is quoted verbatim from the report file at generation time
  (MORNING.md, W2 to W5 reports, PROVENANCE-glmm-utilities.md), and the build aborts if a typed number is absent from the quoted lines. Every
  measured block says the figure is for the report's function group, not the single function.
* Pages: Home (GPL-2.0-only notice and credit to Wolfgang Viechtbauer), Getting started (real calls, output captured at generation),
  Reference index (11 sections), 187 reference pages, Limitations (14 topics, each with its source report), News, R NEWS.
  Credit and licence notice also in the footer of every page.
* `assets/site.css`: self-contained, tokens and expected classes documented at the top, light/dark (automatic + toggle), phone-readable.

## Counts
* HTML pages 194 = 187 reference + index + home + getting started + limitations + news + R news + search.
* Status: 143 names with a recorded group-level R comparison; 44 NOT VERIFIED against R.
* Link check (`check.py`): internal links 4772 (2247 with a fragment), 0 broken; 382 external links counted, not fetched.
  187 of 187 exports have a page, are linked from the index, and carry a status label (a quoted source or NOT VERIFIED).

## NOT VERIFIED (44, no R comparison on record, or Python-side only)
BIC AIC logLik deviance fitted nobs df_residual model_matrix (individually not itemised in the reports); conv_fivenum (needs absent packages);
get_digits space_on default_digits escalc_info new_escalc copy_escalc register_escalc_methods unregister_escalc_methods reporter_rmd
load_metadat list_metadat; result types Escalc RmaUni RmaLs RmaMv RmaMh RmaPeto RmaGlmm ListRma Matreg EmmGrid; containers/constants
AttrArray NamedVector NamedVec RDataFrame RStrVec RFactor RMatrix RFrame Factor RArray RSparse RList NA IMPLEMENTED.
The other 143 are "measured" only at group level, with gaps quoted; several have large gaps (rma_glmm: 136 of 336 fit cases within 1e-4,
198 above; permutest_ls 18 of 22; selmodel 208 of 212).

## Placeholders and caveats
* R NEWS: copied unchanged from the metafor **5.0-1** NEWS.md installed on this machine, NOT the pinned 5.3-4 (not available locally).
  Labelled as a placeholder on the page.
* Section assignment of each name is the generator's own: upstream `_pkgdown.yml` is not on this machine; only section names and order
  come from planning/review-2-docs-fidelity.md. "Package Introduction" has no exports.
* News is compiled from the lane reports, not from commit history.
* The reports contain two small count oddities that are shown, not smoothed: escalc 2254 passes vs 2491 R cases; helpers 1121 passes vs 1120
  R cases; reshape 979 vs 978. Reports disagree slightly on influence (689 pass / 3 fail vs 692 / 0): both are quoted.
* Getting-started example uses invented counts (not a dataset) and is not compared with R. No figure: matplotlib is not in the venv.
* Python-vs-Julia pairwise comparison is not on any page (slice 3).

## Visual check
Viewed in the browser pane, served from a temporary local `http.server` (the pane refuses file:// screenshots), then stopped:
Home, a measured page (rma_uni) and a NOT VERIFIED page in dark mode (conv_fivenum), top of the Reference index, and rma_uni at
375 px width (no horizontal page scroll; tables scroll inside their own box). NOT viewed: Getting started, Limitations, News, R NEWS,
search, the wide-screen "On this page" column, tablet width, the rest of the 187 pages. The mobile navbar was made non-sticky after I
saw it take about a fifth of the screen; I did not re-view it after that change.


## Update 2026-11-28: worked examples and wording
* New: `Examples` section (index plus 6 pages, from `docs-port/examples/*.json`: escalc-rr-bcg, rma-reml-confint-predict-bcg, rma-moderators-bcg, escalc-smd-normand, leave1out-bcg, regtest-ranktest-bcg). Each page shows the R code, Python code, the three output blocks (R, Python, Julia), the comparison table (R, Python, Julia, absolute differences), a status badge, the data-access note, the NOT VERIFIED list, notes, and the GPL notice with credit to Wolfgang Viechtbauer. No dataset is bundled or printed; only results are shown. Vector-valued rows show the max abs difference over elements; the leave1out `transf=exp` se row is NA in R, Python and Julia and is labelled as having no numeric comparison.
* Navbar on every page (theme `layout.html`): Home, Getting started, Examples, Reference, Verification, Plots, Limitations, News. Home page has an Examples card.
* `check.py` now also: expects that navbar; requires each example page to exist, be linked from the Examples index, carry the right status badge, show the spec's code/output/data-access/NOT VERIFIED text verbatim, and show R and Python numbers for every compared row; recomputes each abs diff from the spec (max |python - R|) and fails if it disagrees; fails if the word "port" appears in page text (code, pre blocks and verbatim report quotes excluded).
* Wording: "port" removed from page text. "Compared with Julia" replaces the cross-port heading; prose says "metafor for Python" / "metafor for Julia"; "translated from R metafor" stays in the GPL notice and footer. `gen.py` has a `deport()` safety net that rewrites remaining prose (including the shared `cross.json` strings, which were not edited) at write time; verbatim quotes in `<pre>` blocks and code spans keep the original words. Package source not touched.
* Results of the rebuild: 203 HTML pages (187 reference + 6 examples + examples index + 8 others), sphinx build with `-W --keep-going`: 0 warnings; `check.py`: 0 broken internal links (6586 internal, 2681 with fragment), navbar wrong on 0 pages, examples problems 0, pages with the word "port": 0.

## Update 2026-11-28 (example provenance, badges, import name)
* Example badge: "measured" only when the spec status is "measured", otherwise "partly measured" (`.badge.partial`, already in `assets/extra.css`). Same on the Examples index.
* The blanket sentence "R values are from the real R metafor 5.3-4 output" is gone. The comparison table has an "R provenance" column built from each row's `r_provenance` ("oracle" is shown as "reference output"). The table heading reads "R metafor 5.3-4 reference output" only when every row's provenance starts with 5.3-4; otherwise it says that provenance is per row. The R output block heading uses the spec's `r_output_label` when present.
* `check.py` now fails when: a page says measured while any `r_provenance` contains "5.0-1" or `not_verified` is non-empty; the Examples index badge differs from the spec status; the Python code block differs from the spec's `python_code` (exact); the blanket sentence is present; internal jargon (oracle, lane, W2-W6) is on example or Getting started pages; `import metafor` or `using Metafor` is missing from Getting started, the Reference index or any reference page (the "Compared with Julia" block and the index now carry both lines).
* Wording: "port commit" became "package commit"; the footer banner says "test reports" instead of the internal term; "R oracle cases" became "R reference cases". Jargon check covers example pages and Getting started only; reference, Verification and Limitations pages still quote report names (MORNING.md, W2 to W6) because they cite those files.
* Build: gen.py ok, Sphinx 0 warnings, 0 broken internal links (6586 internal links), 187 of 187 reference pages. 
* check.py exit status 1 on purpose: 5 of 6 example specs (escalc-smd-normand, leave1out-bcg, regtest-ranktest-bcg, rma-moderators-bcg, rma-reml-confint-predict-bcg) carry status "measured" with a non-empty `not_verified` list. Their specs need status "partly measured" (spec files were not edited here). Only escalc-rr-bcg passes as measured. The Python 5.3-4 comparison itself was not re-run; no R run was made.
