# Bundled metadat datasets (2026-11-28)

Source: the R package metadat 1.6-0 (Date/Publication 2026-04-29), licence `GPL (>= 2)`, as installed for R 4.6.0
(`~/Library/R/arm64/4.6/library/metadat`). The user approved bundling metadat datasets as CSV with codebooks and source
citations; datasets with doubtful source rights stay out and are listed below.

Location: `metafor-py-m2/src/metafor/data/` and a byte-identical copy in `Metafor.jl-m2/data/` (`diff -r` clean).
Export script: `data/export_metadat.R` (run as `Rscript export_metadat.R <outdir>`; it uses metadat, ape and jsonlite).

## Counts

| | Number |
|---|---|
| Datasets in metadat 1.6-0 | 114 |
| Tabular (data frames, 11 of them class `escalc`) | 110 |
| Tabular excluded (doubtful source rights) | 4 |
| **Tabular bundled** | **106** (7,297 rows in all) |
| List datasets bundled (one file per element) | 4 |
| **Datasets bundled in total** | **110** (each listed in `index.json`) |
| Files | 239: 122 CSV, 5 Newick, 110 codebooks + `index.json`, 1 R script |
| Total size | 2,118,100 bytes (2.0 MiB; `du` 2.5 MB on disk): CSV 1,484,845, JSON 585,985, Newick 31,592, R 15,678 |

Largest: dat.mccurdy2020 (355 KB), dat.moura2021 (308 KB), dat.besson2016 (297 KB), dat.lim2014 (147 KB), dat.bakdash2021 (145 KB).

## Excluded (doubtful source rights; not bundled, listed in `index.json` -> `excluded`)

| Dataset | Reason |
|---|---|
| dat.crede2010 | Rd gives the source as 'personal communication' (data obtained via personal communication), not a published table |
| dat.landenberger2005 | source is 'personal communication' |
| dat.lopez2019 | source is 'personal communication' |
| dat.hannum2020 | source is a web dashboard plus GitHub tracker (COVID-19 Smell Loss Prevalence Tracker); the Rd does not state the upstream repo's licence |

The Python and Julia readers raise an error naming the reason when one of these is requested.

## List datasets (non-tabular)

| Dataset | Files |
|---|---|
| dat.lim2014 | 4 data frames `dat.lim2014.{m_o_size, m_o_fecundity, o_o_unadj, o_o_adj}.csv` (357, 517, 170, 185 rows) and 4 trees `dat.lim2014.<element>_tree.nwk` (231, 315, 120, 98 tips) |
| dat.maire2019 | `dat.maire2019.dat.csv` (35 x 10) and the 35 x 35 distance matrix `dat.maire2019.dmat.csv` (row names in column 1, column names in the header) |
| dat.metap | 6 data frames (cholest, mourning, naep, rosenthal, validity, zhang) and 3 numeric vectors (beckerp, edgington, teachexpect) as one-column CSVs |
| dat.moura2021 | `dat.moura2021.dat.csv` (1828 x 15) and the tree `dat.moura2021.tree.nwk` |

Each list codebook has a `list_note` (how the R list maps to files) and an `elements` array (kind, file, dimensions,
columns, per-element description from the Rd `\describe` items where present).

## File format

- CSV: UTF-8, LF line ends, header = R's column names. Strings and factor labels are always double-quoted; NA is an
  unquoted empty field, so `""` (empty string, e.g. dat.linde2015$treatment3, dat.stowe2010$t3) and the literal string
  `"NA"` (18 cells of dat.bakdash2021$DTIC.link) stay distinct from NA. Logicals `TRUE`/`FALSE`. Doubles are written with
  `%.15g`, or `%.17g` where 15 digits do not reproduce the value.
- Codebook `<name>.json`: name, title, description, details, `format_note`, concepts, R class, nrow/ncol, `columns`
  (name, R class, `csv_type` integer/double/string/logical, `rd_type`, description, `n_missing`, factor `levels` and
  `ordered`, `escalc_measure`), `escalc` (yi.names, vi.names, digits) for escalc objects, `row_names` where R's row names
  are not 1..n (dat.bauer2002, dat.meeker2017), `source` (plain text rendered from the Rd), `source_rd` (the Rd
  `\source{}` verbatim), `metadat_version`, `licence` ("GPL (>= 2)"), `licence_note`, `export` (format rules, R version).
- Rd text: rendered from `tools::Rd_db("metadat")` (markup removed, `--` shown as an en dash, `\eqn{latex}{ascii}`
  shown as the ascii form, html-only blocks dropped). dat.berkey1998r is documented in dat.berkey1998.Rd.

## Checks run

1. R (round trip): every CSV read back as text and compared with the R object: strings, factor labels and levels,
   logicals, NA positions; matrices and trees read back (`ape::read.tree`) and compared. All pass except 12 double
   columns where R's own `as.numeric()` parser does not round 17-digit strings correctly.
2. Python (exact): those doubles, and all 330 double columns / matrix columns / branch-length sets, compared bit for bit
   with R's `sprintf("%a")` hex dump using Python's correctly rounded `float()`: 0 differences. So the files are exact;
   the 12 R-side differences are R's parser, not the files.
3. Python reader `metafor.w6_data.load_dataset`: all 110 datasets load; 290 double columns equal R bit for bit; the
   existing `test_loader` (user-export reader) still passes.
4. Julia reader `read_metadat` (bundled default): all 1225 data-frame columns: row counts, NA counts, types and doubles
   (bit-exact) match; matrix and tree readers and the error paths work.

5. Python loader rewrite (`load_dataset` now returns a pandas DataFrame; `tests/port/test_w6_data.py`): all 110
   datasets load with codebook dtypes (int64 / float64 / object / `pandas.Categorical` with R's level order), NA counts
   match the codebooks; 10 data frames compared with live R cell by cell (89,242 cells: doubles bit-exact via `%a`,
   integers, strings incl. empty strings and the literal "NA", factor labels, levels and ordered flags, row names);
   dat.maire2019$dmat bit-exact; `vcv_phylo()` on dat.moura2021$tree equals `ape::vcv()` bit for bit (corr=TRUE to
   1e-14). `vcv_phylo()` errors on the four dat.lim2014 trees, which have no branch lengths (as `ape::vcv` does).
   Run: `python tests/port/test_w6_data.py` (pytest is not installed in the miniconda Python); the R part is skipped when
   Rscript or the R library is missing.

## Rd text vs data (possible upstream issues, reported, not changed)

Columns with no row in the Rd `\format` table (codebook: `description_note`): dat.axfors2021 covid_status;
dat.dorn2007 jadad (Rd row says `jada`); dat.kearon1998 study (Rd says `author`); dat.knapp2017 authors (Rd says
`author`), yi_iq, vi_iq; dat.lehmann2018 PRPublication, Context, Photo_Similarity (the Rd lists Short_Citation, Study,
Peer_Reviewed, which are not columns); dat.obrien2003 grp. Codebooks with such Rd rows carry `rd_rows_without_column`.

## Not done here

- `pyproject.toml` is not edited (not owned). Wheels will not contain the data unless it gains
  `[tool.setuptools.package-data] metafor = ["data/*.csv", "data/*.json", "data/*.nwk"]`.
- `__init__.py` / `Metafor.jl` exports are not edited (see the lane report for the lines).
- No commit, push or install.
