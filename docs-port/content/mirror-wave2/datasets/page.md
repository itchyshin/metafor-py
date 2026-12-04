# Datasets: the metadat data in R, Python and Julia

## Description

The examples on this site use published meta-analytic datasets from the R package metadat (version 1.6.0), which R metafor loads automatically.
The same 114 datasets are available in Python and Julia through two small data packages (`metadat` for Python, `Metadat` for Julia), under the names they have in R.
This page shows how to list and load them in each language, counts and compares the contents of the three collections, lists every dataset with its size, and draws one summary figure for each of three datasets with different layouts:
counts in 2x2 tables (`dat.bcg`), ready-made effect sizes (`dat.konstantopoulos2011`) and one row per treatment arm (`dat.senn2013`).

Versions: R metafor 5.3-4 with metadat 1.6.0, Python metafor with metadat, Julia Metafor with Metadat.

## Loading a dataset

| | R | Python | Julia |
|---|---|---|---|
| One dataset | `dat.bcg` (after `library(metafor)`) | `metadat.load("dat.bcg", as_frame=True)` | `DataFrame(Metadat.dat_bcg())` or `DataFrame(Metadat.load("dat.bcg"))` |
| What you get | a data frame | a pandas DataFrame (without `as_frame`, a dict of NumPy arrays) | a named tuple of column vectors, which `DataFrame` accepts |
| All names | `data(package = "metadat")` | `metadat.datasets()` (a dict of name and title) | `Metadat.datasets()` (names, titles, kinds) |
| Help text | `help(dat.bcg)` | `metadat.info("dat.bcg")` | `Metadat.info("dat.bcg")` |
| Missing value | `NA` | `NaN` in numeric columns, `None` in text columns | `missing` |
| Categorical column (R factor) | factor | pandas `Categorical`, with the levels in R's order | strings; the levels are returned by `Metadat.levels` |

These rows were checked by running the calls. Two details differ between Python and Julia: Python accepts `"dat.bcg"`, `"dat_bcg"` and the short name `"bcg"`, while Julia accepts `"dat.bcg"` and `"dat_bcg"` (and the function `dat_bcg()`) but not the short name `"bcg"`, which raises an error.

## Steps

1. List the dataset names and count them.
2. Describe every dataset with one small function: number of objects, rows, columns, missing values, and the sum of all numbers in it. The sum is a simple fingerprint: if a single value differed between languages, the sums would differ.
3. Draw a forest plot for `dat.bcg` after computing log risk ratios.
4. Draw a funnel plot for `dat.konstantopoulos2011`, which already holds effect sizes and variances.
5. For `dat.senn2013`, pair each active treatment arm with the placebo arm of the same trial, compute mean differences, and draw them without a pooled estimate.
6. Compare the numbers across languages.

### R

```r
# The metadat datasets: count them, describe each one, and draw three summary figures
library(metafor)   # attaches metadat, where the datasets live

# 1. Names of all datasets in the metadat package
nms <- data(package = "metadat")$results[, "Item"]
length(nms)

# 2. One line per dataset: kind of object, rows, columns, missing values, and the sum of all numbers (a simple fingerprint)
describe_frame <- function(d) {
  num <- vapply(d, is.numeric, TRUE)
  c(rows = nrow(d), cols = ncol(d), missing = sum(is.na(d)), total = sum(unlist(d[num]), na.rm = TRUE), trees = 0)
}
describe_part <- function(x) {
  if (is.data.frame(x)) return(describe_frame(x))
  if (is.matrix(x)) return(c(rows = nrow(x), cols = ncol(x), missing = sum(is.na(x)), total = sum(x, na.rm = TRUE), trees = 0))
  if (is.numeric(x)) return(c(rows = length(x), cols = 1, missing = sum(is.na(x)), total = sum(x, na.rm = TRUE), trees = 0))
  c(rows = 0, cols = 0, missing = 0, total = 0, trees = 1)   # a phylogenetic tree
}
describe_dataset <- function(name) {
  x <- get(name)
  if (is.data.frame(x)) c(parts = 1, describe_frame(x)) else c(parts = length(x), rowSums(sapply(x, describe_part)))
}
overview <- data.frame(name = nms, t(sapply(nms, describe_dataset)), row.names = NULL)
head(overview)
overview[overview$parts > 1, ]   # the four datasets that are lists of several objects
colSums(overview[, c("parts", "rows", "cols", "missing", "trees")])

# 3. Figure 1, dat.bcg: 2x2 counts to log risk ratios, random-effects model, forest plot
bcg <- escalc(measure = "RR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg, slab = paste(author, year))
res_bcg <- rma(yi, vi, data = bcg)
png("bcg_forest_R.png", width = 8, height = 5.5, units = "in", res = 150)
forest(res_bcg, atransf = exp, at = log(c(0.05, 0.25, 1, 4)), header = c("Trial", "Risk ratio [95% CI]"),
       xlab = "Risk ratio (log scale)", cex = 0.85)
dev.off()

# 4. Figure 2, dat.konstantopoulos2011: 56 ready-made effect sizes (standardized mean differences), funnel plot
kon <- dat.konstantopoulos2011
res_kon <- rma(yi, vi, data = kon)
png("konstantopoulos_funnel_R.png", width = 7, height = 6, units = "in", res = 150)
funnel(res_kon, xlab = "Standardized mean difference")
dev.off()

# 5. Figure 3, dat.senn2013: one row per treatment arm; pair every active arm with the placebo arm of its trial
senn <- dat.senn2013
pairs <- merge(subset(senn, treatment != "placebo"), subset(senn, treatment == "placebo"), by = "study", suffixes = c(".t", ".p"))
pairs <- pairs[order(pairs$treatment.t, pairs$study, method = "radix"), ]
pairs <- escalc(measure = "MD", m1i = mi.t, sd1i = sdi.t, n1i = ni.t, m2i = mi.p, sd2i = sdi.p, n2i = ni.p, data = pairs)
nrow(pairs)
png("senn_forest_R.png", width = 8, height = 6, units = "in", res = 150)
forest(pairs$yi, pairs$vi, slab = pairs$study, ilab = pairs$treatment.t, ilab.xpos = -3.6, ilab.pos = 4, xlim = c(-6.5, 3),
       header = c("Trial", "Mean difference [95% CI]"), xlab = "Difference in HbA1c from placebo (percentage points)", cex = 0.8)
dev.off()
```

### Python

```python
# The metadat datasets: count them, describe each one, and draw three summary figures
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import metadat
import metafor as mf
from metafor.plot_render import render

# 1. Names of all datasets in the metadat package
nms = list(metadat.datasets())        # a dict {name: title}
print(len(nms))

# 2. One line per dataset: kind of object, rows, columns, missing values, and the sum of all numbers (a simple fingerprint)
def describe_part(x):
    if isinstance(x, pd.DataFrame):
        num = x.select_dtypes("number")
        return dict(rows=x.shape[0], cols=x.shape[1], missing=int(x.isna().sum().sum()), total=float(np.nansum(num.to_numpy(float))), trees=0)
    if isinstance(x, np.ndarray):     # a plain numeric vector
        return dict(rows=x.size, cols=1, missing=int(np.isnan(x).sum()), total=float(np.nansum(x)), trees=0)
    return dict(rows=0, cols=0, missing=0, total=0.0, trees=1)   # a phylogenetic tree (Newick text)

def describe_dataset(name):
    x = metadat.load(name, as_frame=True)
    parts = [x] if isinstance(x, pd.DataFrame) else list(x.values())
    out = pd.DataFrame([describe_part(p) for p in parts]).sum()
    return {"name": name, "parts": len(parts), **out}

overview = pd.DataFrame([describe_dataset(n) for n in nms]).astype({c: int for c in ["rows", "cols", "missing", "trees"]})
print(overview.head(6))
print(overview[overview["parts"] > 1])   # the four datasets that are dicts of several objects
print(overview[["parts", "rows", "cols", "missing", "trees"]].sum())

# 3. Figure 1, dat.bcg: 2x2 counts to log risk ratios, random-effects model, forest plot
bcg = mf.escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=metadat.load("dat.bcg", as_frame=True)).to_pandas()
res_bcg = mf.rma(bcg["yi"], bcg["vi"], slab=(bcg["author"] + " " + bcg["year"].astype(str)).tolist())
r = mf.forest(res_bcg, atransf=np.exp, at=np.log([0.05, 0.25, 1, 4]), header=["Trial", "Risk ratio [95% CI]"],
              xlab="Risk ratio (log scale)", cex=0.85, draw=False)
fig, ax = render(r["trace"], figsize=(8, 5.5))
fig.savefig("bcg_forest_Python.png", dpi=150)
plt.close(fig)

# 4. Figure 2, dat.konstantopoulos2011: 56 ready-made effect sizes (standardized mean differences), funnel plot
kon = metadat.load("dat.konstantopoulos2011", as_frame=True)
res_kon = mf.rma(kon["yi"], kon["vi"])
f = mf.funnel(res_kon, xlab="Standardized mean difference", draw=False)
fig, ax = render(f["trace"], figsize=(7, 6))
fig.savefig("konstantopoulos_funnel_Python.png", dpi=150)
plt.close(fig)

# 5. Figure 3, dat.senn2013: one row per treatment arm; pair every active arm with the placebo arm of its trial
senn = metadat.load("dat.senn2013", as_frame=True)
pairs = (senn.query("treatment != 'placebo'")
             .merge(senn.query("treatment == 'placebo'"), on="study", suffixes=("_t", "_p"))
             .sort_values(["treatment_t", "study"], ignore_index=True))
es = mf.escalc(measure="MD", m1i="mi_t", sd1i="sdi_t", n1i="ni_t", m2i="mi_p", sd2i="sdi_p", n2i="ni_p", data=pairs)
pairs = pairs.assign(yi=np.asarray(es["yi"]), vi=np.asarray(es["vi"]))
print(len(pairs))
r = mf.forest(pairs["yi"].to_numpy(), pairs["vi"].to_numpy(), slab=pairs["study"].tolist(), ilab=pairs["treatment_t"].tolist(),
              ilab_xpos=-3.6, ilab_pos=4, xlim=(-6.5, 3), header=["Trial", "Mean difference [95% CI]"],
              xlab="Difference in HbA1c from placebo (percentage points)", cex=0.8, draw=False)
fig, ax = render(r["trace"], figsize=(8, 6))
fig.savefig("senn_forest_Python.png", dpi=150)
plt.close(fig)
```

### Julia

```julia
# The metadat datasets: count them, describe each one, and draw three summary figures
using Metafor, Metadat, DataFrames
using Metafor: forest_trace, forest_default_trace, funnel_trace, render_trace

# 1. Names of all datasets in the Metadat package
nms = Metadat.datasets().name
println(length(nms))

# 2. One line per dataset: kind of object, rows, columns, missing values, and the sum of all numbers (a simple fingerprint)
isnum(col) = nonmissingtype(eltype(col)) <: Real
function describe_frame(d::DataFrame)
    total = sum((sum(Float64, skipmissing(c); init = 0.0) for c in eachcol(d) if isnum(c)); init = 0.0)
    (rows = size(d, 1), cols = size(d, 2),   # size() because Metafor and DataFrames both export nrow
     missing = sum(count(ismissing, c) for c in eachcol(d)), total = total, trees = 0)
end
describe_part(x::AbstractString) = (rows = 0, cols = 0, missing = 0, total = 0.0, trees = 1)   # a phylogenetic tree (Newick text)
function describe_part(x::NamedTuple)
    if keys(x) == (:matrix, :rownames, :colnames)       # a matrix with its row and column names
        return (rows = size(x.matrix, 1), cols = size(x.matrix, 2), missing = 0, total = Float64(sum(x.matrix)), trees = 0)
    elseif keys(x) == (:value, :name)                   # a plain numeric vector (with optional element names)
        return (rows = length(x.value), cols = 1, missing = 0, total = sum(x.value), trees = 0)
    end
    describe_frame(DataFrame(x))                        # a table
end
function describe_dataset(name)
    x = Metadat.load(name)
    parts = Metadat.info(name).kind == "data.frame" ? [x] : collect(values(x))
    d = DataFrame(describe_part.(parts))
    (name = name, parts = length(parts), rows = sum(d.rows), cols = sum(d.cols), missing = sum(d.missing), total = sum(d.total), trees = sum(d.trees))
end
overview = DataFrame(describe_dataset.(nms))
println(first(overview, 6))
println(filter(:parts => >(1), overview))   # the four datasets that are collections of several objects
println(combine(overview, [:parts, :rows, :cols, :missing, :trees] .=> sum))

# 3. Figure 1, dat.bcg: 2x2 counts to log risk ratios, random-effects model, forest plot
bcg = DataFrame(Metadat.dat_bcg())
es = escalc("RR"; ai = :tpos, bi = :tneg, ci = :cpos, di = :cneg, data = bcg)
res_bcg = rma(es.yi, es.vi; slab = string.(bcg.author, " ", bcg.year))
r = forest_trace(res_bcg; atransf = exp, at = log.([0.05, 0.25, 1, 4]), header = ["Trial", "Risk ratio [95% CI]"],
                 xlab = "Risk ratio (log scale)", cex = 0.85)
render_trace(r.rec.calls; file = "bcg_forest_Julia.png", size = (800, 550))

# 4. Figure 2, dat.konstantopoulos2011: 56 ready-made effect sizes (standardized mean differences), funnel plot
kon = DataFrame(Metadat.dat_konstantopoulos2011())
res_kon = rma(kon.yi, kon.vi)
f = funnel_trace(res_kon; xlab = "Standardized mean difference")
render_trace(f.rec.calls; file = "konstantopoulos_funnel_Julia.png", size = (700, 600))

# 5. Figure 3, dat.senn2013: one row per treatment arm; pair every active arm with the placebo arm of its trial
senn = DataFrame(Metadat.dat_senn2013())
active = rename(filter(:treatment => !=("placebo"), senn), [:ni, :treatment, :comment, :mi, :sdi] .=> [:ni_t, :treatment_t, :comment_t, :mi_t, :sdi_t])
placebo = rename(filter(:treatment => ==("placebo"), senn), [:ni, :treatment, :comment, :mi, :sdi] .=> [:ni_p, :treatment_p, :comment_p, :mi_p, :sdi_p])
pairs_df = sort(innerjoin(active, placebo; on = :study), [:treatment_t, :study])
es_s = escalc("MD"; m1i = :mi_t, sd1i = :sdi_t, n1i = :ni_t, m2i = :mi_p, sd2i = :sdi_p, n2i = :ni_p, data = pairs_df)
pairs_df.yi, pairs_df.vi = es_s.yi, es_s.vi
println(size(pairs_df, 1))
r = forest_default_trace(pairs_df.yi; vi = pairs_df.vi, slab = pairs_df.study, ilab = pairs_df.treatment_t, ilab_xpos = -3.6, ilab_pos = 4,
                         xlim = [-6.5, 3], header = ["Trial", "Mean difference [95% CI]"],
                         xlab = "Difference in HbA1c from placebo (percentage points)", cex = 0.8)
render_trace(r.rec.calls; file = "senn_forest_Julia.png", size = (800, 600))
```

The scripts that produced the saved results (`datasets.R`, `datasets.py`, `datasets.jl`) run these snippets and write the numbers to a results file. The Julia figures need CairoMakie.

## Results

### How many datasets, and do the collections differ?

| Totals over all datasets | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Number of datasets | 114 | 114 | 114 | 0 | ok |
| Number of objects (a list counts once per component) | 131 | 131 | 131 | 0 | ok |
| Rows, all tables added up | 10941 | 10941 | 10941 | 0 | ok |
| Columns, all tables added up | 1337 | 1337 | 1337 | 0 | ok |
| Missing values | 8778 | 8778 | 8778 | 0 | ok |
| Phylogenetic trees | 5 | 5 | 5 | 0 | ok |

All three collections hold the same 114 dataset names, in the same order. Per dataset, the number of objects, rows, columns and missing values is identical in the three languages for 114 of 114 datasets, and the sum of all numbers agrees to a relative difference of 3.5e-15 at worst (rounding in the order of addition; the stored values themselves are the same).

What does differ is how the data are stored and offered:

| | R | Python | Julia |
|---|---|---|---|
| Dataset names | 114 | 114 | 114 |
| Storage | R data objects inside the package | 126 CSV files and 5 tree files, plus 1 description file | 126 CSV files and 5 tree files, plus 2 description files |
| Datasets offered by the loader inside metafor (`load_dataset`) | not applicable (R metafor uses metadat directly) | 110 | 110 |

- There are more data files (131) than datasets (114) because four datasets are lists of several objects in R, and each object is stored in its own file in Python and Julia:

| Dataset | Objects | of which trees | Rows | Columns |
|---|---|---|---|---|
| `dat.lim2014` | 8 | 4 | 1229 | 34 |
| `dat.maire2019` | 2 | 0 | 70 | 45 |
| `dat.metap` | 9 | 0 | 155 | 30 |
| `dat.moura2021` | 2 | 1 | 1828 | 15 |

  `dat.lim2014` holds four tables and four phylogenetic trees, `dat.maire2019` a table and a 35 by 35 distance matrix, `dat.metap` six tables and three plain numeric vectors, and `dat.moura2021` a table and a tree. In Python such a dataset loads as a dict with one entry per object, in Julia as a named tuple. A tree is an `ape` tree object in R and its Newick text in Python and Julia; the distance matrix is a matrix in R and Julia and a square DataFrame in Python (with `as_frame=True`).
- The loader inside the Python and Julia metafor packages (`load_dataset`) lists 110 datasets, four fewer than the data packages. It refuses `dat.crede2010`, `dat.hannum2020`, `dat.landenberger2005`, `dat.lopez2019` with an error message that says the dataset is not bundled. We ran the call for each of the four in both languages to confirm this. The same four datasets do load from the data packages (`metadat.load` in Python, `Metadat.load` in Julia), and they are included in every count on this page.

### All datasets

Sizes are the R values; the last column says whether Python and Julia give the same number of objects, rows, columns and missing values and the same sum of all numbers. For the four list datasets, rows and columns are added over their objects.
Titles and topic keywords are quoted from the help pages of the metadat package (GPL, version 2 or later).

| Dataset | Title (from the metadat help page) | Topics | Objects | Rows | Columns | Missing values | Same in R, Python and Julia |
|---|---|---|---|---|---|---|---|
| `dat.aloe2013` | Studies on the Association Between Supervision Quality and Various Outcomes in Social, Mental Health, and Child Welfare Workers | social work, (semi-)partial correlations, meta-regression | 1 | 5 | 5 | 0 | yes |
| `dat.anand1999` | Studies on the Effectiveness of Oral Anticoagulants in Patients with Coronary Artery Disease | medicine, cardiology, odds ratios, Mantel-Haenszel method | 1 | 34 | 9 | 0 | yes |
| `dat.anker2025` | Cardiology Example Data with Subgroup and Interaction Effects | medicine, cardiology, incidence rates | 1 | 6 | 23 | 0 | yes |
| `dat.assink2016` | Studies on the Association between Recidivism and Mental Health | psychology, criminology, standardized mean differences, multilevel models, cluster-robust inference | 1 | 100 | 8 | 0 | yes |
| `dat.axfors2021` | Mortality Outcomes with Hydroxychloroquine and Chloroquine in COVID-19 from an International Collaborative Meta-Analysis of Randomized Trials | medicine, covid-19, odds ratios | 1 | 33 | 13 | 0 | yes |
| `dat.bakdash2021` | Dataset on Situation Awareness and Task Performance Associations | psychology, human factors, engineering, correlation coefficients, multilevel models, multivariate models, cluster-robust inference | 1 | 678 | 12 | 660 | yes |
| `dat.baker2009` | Studies on Pharmacologic Treatments for Chronic Obstructive Pulmonary Disease | medicine, pulmonology, odds ratios, network meta-analysis, component network meta-analysis | 1 | 94 | 6 | 0 | yes |
| `dat.bangertdrowns2004` | Studies on the Effectiveness of Writing-to-Learn Interventions | education, standardized mean differences, meta-regression | 1 | 48 | 16 | 35 | yes |
| `dat.bartos2023` | Results of 350,757 Coin Flips to Examine Same-Side Bias | physics, human factors, proportions, multivariate models | 1 | 48 | 7 | 0 | yes |
| `dat.baskerville2012` | Studies on the Effectiveness of Practice Facilitation Interventions | medicine, primary care, standardized mean differences, publication bias, meta-regression | 1 | 23 | 18 | 3 | yes |
| `dat.bassler2004` | Studies on Ketotifen Alone or as Additional Medication for Long-Term Control of Asthma and Wheeze in Children | risk ratios, medicine, subgroup analysis | 1 | 10 | 6 | 0 | yes |
| `dat.bauer2002` | Studies on OM-89 (Uro-Vaxom) in Urinary Tract Infections | medicine, common-language effect sizes, proportions | 1 | 5 | 10 | 1 | yes |
| `dat.bcg` | Studies on the Effectiveness of the BCG Vaccine Against Tuberculosis | medicine, risk ratios, meta-regression | 1 | 13 | 9 | 0 | yes |
| `dat.begg1989` | Studies on Bone-Marrow Transplantation versus Chemotherapy for the Treatment of Leukemia | medicine, oncology, single-arm studies, multilevel models | 1 | 20 | 6 | 0 | yes |
| `dat.berkey1998` | Studies on Treatments for Periodontal Disease | medicine, dentistry, raw mean differences, multivariate models | 1 | 10 | 9 | 0 | yes |
| `dat.berkey1998r` | Studies on Treatments for Periodontal Disease | medicine, dentistry, raw mean differences, multivariate models | 1 | 10 | 9 | 0 | yes |
| `dat.besson2016` | Dataset on How Maternal Diet Impacts Copying Styles in Rodents | ecology, evolution, standardized mean differences | 1 | 473 | 67 | 2984 | yes |
| `dat.bonett2010` | Studies on the Reliability of the CES-D Scale | psychology, Cronbach's alpha, reliability generalization, meta-regression | 1 | 9 | 6 | 0 | yes |
| `dat.bornmann2007` | Studies on Gender Differences in Grant and Fellowship Awards | sociology, odds ratios, multilevel models | 1 | 66 | 13 | 8 | yes |
| `dat.bourassa1996` | Studies on the Association between Handedness and Eye-Dominance | psychology, odds ratios, multilevel models | 1 | 96 | 14 | 3 | yes |
| `dat.cannon2006` | Studies on the Effectiveness of Intensive Versus Moderate Statin Therapy for Preventing Coronary Death or Myocardial Infarction | medicine, cardiology, odds ratios, Mantel-Haenszel method | 1 | 4 | 16 | 0 | yes |
| `dat.chiarito2020` | Studies Investigating the Efficacy of P2Y12-Inhibitors in Atherosclerosis | medicine, cardiology, odds ratios, risk-of-bias | 1 | 9 | 29 | 12 | yes |
| `dat.cohen1981` | Studies on the Relationship between Course Instructor Ratings and Student Achievement | education, correlation coefficients | 1 | 20 | 5 | 0 | yes |
| `dat.colditz1994` | Studies on the Effectiveness of the BCG Vaccine Against Tuberculosis | medicine, risk ratios, meta-regression | 1 | 13 | 9 | 0 | yes |
| `dat.collins1985a` | Studies on the Treatment of Upper Gastrointestinal Bleeding by a Histamine H2 Antagonist | medicine, odds ratios, Peto's method, generalized linear models | 1 | 27 | 14 | 21 | yes |
| `dat.collins1985b` | Studies on the Effects of Diuretics in Pregnancy | medicine, obstetrics, odds ratios, Peto's method | 1 | 9 | 16 | 4 | yes |
| `dat.craft2003` | Studies on the Relationship between the Competitive State Anxiety Inventory-2 and Sport Performance | psychology, correlation coefficients, multivariate models | 1 | 60 | 6 | 6 | yes |
| `dat.crede2010` | Studies on the Relationship between Class Attendance and Grades in College Students | education, correlation coefficients, multilevel models | 1 | 97 | 8 | 30 | yes |
| `dat.crisafulli2020` | Duchenne Muscular Dystrophy (DMD) Prevalence Data | medicine, epidemiology, proportions | 1 | 26 | 7 | 2 | yes |
| `dat.curtin2002` | Studies on Potassium Supplementation to Reduce Diastolic Blood Pressure | raw mean differences | 1 | 21 | 6 | 0 | yes |
| `dat.curtis1998` | Studies on the Effects of Elevated CO2 Levels on Woody Plant Mass | ecology, ratios of means | 1 | 102 | 20 | 0 | yes |
| `dat.dagostino1998` | Studies on the Effectiveness of Antihistamines in Reducing Symptoms of the Common Cold | medicine, standardized mean differences, odds ratios, multivariate models | 1 | 72 | 16 | 236 | yes |
| `dat.damico2009` | Studies on Topical plus Systemic Antibiotics to Prevent Respiratory Tract Infections | medicine, pulmonology, odds ratios | 1 | 16 | 8 | 0 | yes |
| `dat.debruin2009` | Studies on Standard Care Quality and HAART-Adherence | psychology, medicine, proportions, single-arm studies, meta-regression | 1 | 13 | 10 | 0 | yes |
| `dat.demir2022` | Studies on the Reliability of the MIBS Scale | psychology, Cronbach's alpha, reliability generalization | 1 | 33 | 10 | 0 | yes |
| `dat.dogliotti2014` | Studies on Antithrombotic Treatments to Prevent Strokes | medicine, odds ratios, network meta-analysis, Mantel-Haenszel method | 1 | 44 | 5 | 0 | yes |
| `dat.dong2013` | Studies on Safety of Inhaled Medications for Chronic Obstructive Pulmonary Disease | medicine, odds ratios, network meta-analysis, Mantel-Haenszel method | 1 | 99 | 4 | 0 | yes |
| `dat.dorn2007` | Studies on Complementary and Alternative Medicine for Irritable Bowel Syndrome | medicine, alternative medicine, risk ratios | 1 | 19 | 12 | 7 | yes |
| `dat.dumouchel1994` | Nitrogen dioxide data set | medicine, pulmonology, odds ratios, meta-regression | 1 | 9 | 7 | 0 | yes |
| `dat.egger2001` | Studies on the Effectiveness of Intravenous Magnesium in Acute Myocardial Infarction | medicine, cardiology, Peto's method, publication bias | 1 | 16 | 7 | 0 | yes |
| `dat.feng2019` | Studies on the Prevalence of Depression After Myocardial Infarction | psychology, cardiology, prevalence | 1 | 19 | 13 | 21 | yes |
| `dat.fine1993` | Studies on Radiation Therapy with or without Adjuvant Chemotherapy in Patients with Malignant Gliomas | medicine, oncology, odds ratios, longitudinal models | 1 | 17 | 11 | 4 | yes |
| `dat.franchini2012` | Studies on Dopamine Agonists to Reduce Off-Time in Patients with Advanced Parkinson Disease | medicine, raw mean differences, network meta-analysis | 1 | 7 | 13 | 24 | yes |
| `dat.frank2008` | Studies on the Association Between the CASP8 -652 6N del Promoter Polymorphism and Breast Cancer Risk | medicine, oncology, genetics, odds ratios | 1 | 4 | 7 | 0 | yes |
| `dat.furukawa2003` | Studies on Low Dosage Tricyclic Antidepressants for the Treatment of Depression | psychology, psychiatry, standardized mean differences | 1 | 17 | 8 | 0 | yes |
| `dat.gibson2002` | Studies on the Effectiveness of Self-Management Education and Regular Medical Review for Adults with Asthma | medicine, primary care, risk ratios, standardized mean differences | 1 | 15 | 13 | 40 | yes |
| `dat.graves2010` | Studies on the Effectiveness of Injected Cholera Vaccines | medicine, risk ratios, Mantel-Haenszel method | 1 | 17 | 5 | 0 | yes |
| `dat.greb2008` | Trials on High-Dose Chemotherapy with Autologous Stem Cell Transplantation in Aggressive Non-Hodgkin Lymphoma | medicine, oncology, risk ratios | 1 | 14 | 5 | 0 | yes |
| `dat.greenland1992` | Case-Control Studies on the Impact of Alcohol Consumption on Breast Cancer Risk | epidemiology, risk ratios | 1 | 16 | 4 | 0 | yes |
| `dat.gurusamy2011` | Studies on Interventions to Reduce Mortality after Liver Transplantation | medicine, odds ratios, network meta-analysis, Mantel-Haenszel method | 1 | 29 | 4 | 0 | yes |
| `dat.hackshaw1998` | Studies on the Risk of Lung Cancer in Women Exposed to Environmental Tobacco Smoke | medicine, oncology, epidemiology, smoking, odds ratios | 1 | 37 | 11 | 0 | yes |
| `dat.hahn2001` | Studies on the Effectiveness of Different Rehydration Solutions for the Prevention of Unscheduled Intravenous Infusion in Children with Diarrhoea | medicine, odds ratios, Mantel-Haenszel method | 1 | 12 | 5 | 0 | yes |
| `dat.hannum2020` | Studies Comparing Objective and Subjective Olfactory Loss in COVID-19 Patients | medicine, covid-19, proportions | 1 | 35 | 11 | 3 | yes |
| `dat.hart1999` | Studies on the Effectiveness of Warfarin for Preventing Strokes | medicine, cardiology, incidence rates | 1 | 6 | 12 | 0 | yes |
| `dat.hartmannboyce2018` | Studies on the Effectiveness of Nicotine Replacement Therapy for Smoking Cessation | medicine, smoking, risk ratios, Mantel-Haenszel method | 1 | 136 | 6 | 0 | yes |
| `dat.hasselblad1998` | Studies on the Effectiveness of Counseling for Smoking Cessation | medicine, psychology, smoking, odds ratios, network meta-analysis | 1 | 50 | 7 | 0 | yes |
| `dat.higgins2008` | Trials on Haloperidol in Schizophrenia | psychiatry, odds ratios, missing data | 1 | 17 | 7 | 0 | yes |
| `dat.hine1989` | Studies on Prophylactic Use of Lidocaine After a Heart Attack | medicine, cardiology, risk differences | 1 | 6 | 6 | 0 | yes |
| `dat.huber2000` | Individual Participant Data (IPD) from Five Studies on Uro-Vaxom in Urinary Tract Infections | medicine, proportions, individual participant data) | 1 | 601 | 3 | 0 | yes |
| `dat.ishak2007` | Studies on Deep-Brain Stimulation in Patients with Parkinson's disease | medicine, raw mean differences, longitudinal models | 1 | 46 | 11 | 204 | yes |
| `dat.kalaian1996` | Studies on the Effectiveness of Coaching for the SAT | education, standardized mean differences, multivariate models, meta-regression | 1 | 67 | 12 | 2 | yes |
| `dat.karner2014` | Studies on Tiotropium in Patients with COPD | medicine, pulmonology, odds ratios, raw mean differences, meta-regression, risk-of-bias | 1 | 22 | 33 | 45 | yes |
| `dat.kearon1998` | Studies on the Accuracy of Venous Ultrasonography for the Diagnosis of Deep Venous Thrombosis | medicine, odds ratios, diagnostic accuracy studies, multivariate models, publication bias | 1 | 34 | 8 | 12 | yes |
| `dat.knapp2017` | Studies on Differences in Planning Performance in Schizophrenia Patients versus Healthy Controls | psychology, standardized mean differences, multilevel models, multivariate models, cluster-robust inference, meta-regression | 1 | 66 | 14 | 77 | yes |
| `dat.konstantopoulos2011` | Studies on the Effects of Modified School Calendars on Student Achievement | education, standardized mean differences, multilevel models | 1 | 56 | 6 | 0 | yes |
| `dat.landenberger2005` | Studies on the Effectiveness of CBT for Reducing Recidivism | psychology, criminology, odds ratios, meta-regression | 1 | 58 | 32 | 41 | yes |
| `dat.laopaiboon2015` | Studies on the Effectiveness of Azithromycin for Treating Lower Respiratory Tract Infections | medicine, pulmonology, risk ratios | 1 | 15 | 11 | 0 | yes |
| `dat.lau1992` | Studies on Intravenous Streptokinase for Acute Myocardial Infarction | medicine, cardiology, odds ratios, cumulative meta-analysis | 1 | 33 | 6 | 0 | yes |
| `dat.lee2004` | Studies on Acupoint P6 Stimulation for Preventing Nausea | medicine, alternative medicine, risk ratios | 1 | 16 | 7 | 0 | yes |
| `dat.lehmann2018` | The Effect of Red on Perceived Attractiveness | psychology, attraction, standardized mean differences | 1 | 81 | 49 | 389 | yes |
| `dat.li2007` | Studies on the Effectiveness of Intravenous Magnesium in Acute Myocardial Infarction | medicine, cardiology, odds ratios, publication bias | 1 | 22 | 7 | 0 | yes |
| `dat.lim2014` | Studies on the Association Between Maternal Size, Offspring Size, and Number of Offsprings | ecology, evolution, correlation coefficients, multilevel models, phylogeny | 8 | 1229 | 34 | 6 | yes |
| `dat.linde2005` | Studies on the Effectiveness of St. John's Wort for Treating Depression | medicine, psychiatry, risk ratios | 1 | 26 | 17 | 22 | yes |
| `dat.linde2015` | Studies on Classes of Antidepressants for the Primary Care Setting | medicine, psychiatry, odds ratios, network meta-analysis | 1 | 66 | 24 | 478 | yes |
| `dat.linde2016` | Studies on Antidepressants for the Primary Care Setting | medicine, psychology, psychiatry, odds ratios, network meta-analysis, component network meta-analysis | 1 | 201 | 7 | 0 | yes |
| `dat.lloyd2010` | Studies on Anti-TNF-alpha Inhibitors in Rheumatoid Arthritis | medicine, rheumatology, raw mean differences | 1 | 16 | 9 | 33 | yes |
| `dat.lopez2019` | Studies on the Effectiveness of CBT for Depression | psychiatry, standardized mean changes, network meta-analysis | 1 | 172 | 23 | 255 | yes |
| `dat.maire2019` | Studies on Temporal Trends in Fish Community Structures in French Rivers | ecology, climate change, spatial correlation | 2 | 70 | 45 | 0 | yes |
| `dat.mccurdy2020` | Studies on the Generation Effect | psychology, memory, proportions, raw means, multilevel models, cluster-robust inference | 1 | 1653 | 26 | 2869 | yes |
| `dat.mcdaniel1994` | Studies on the Validity of Employment Interviews | psychology, correlation coefficients, meta-regression | 1 | 160 | 5 | 18 | yes |
| `dat.meeker2017` | Baseball Batting Averages | sports, raw means | 1 | 10 | 5 | 0 | yes |
| `dat.metap` | Example Data for the Meta-Analysis of Significance Values | combining p-values | 9 | 155 | 30 | 0 | yes |
| `dat.michael2013` | The Non-Persuasive Power of a Brain Image | psychology, persuasion, raw mean differences | 1 | 12 | 13 | 0 | yes |
| `dat.molloy2014` | Studies on the Relationship between Conscientiousness and Medication Adherence | psychology, medicine, correlation coefficients | 1 | 16 | 10 | 0 | yes |
| `dat.moore1998` | Trials on Non-Steroidal Anti-Inflammatory Drugs in Acute Pain | medicine, odds ratios, publication bias | 1 | 37 | 12 | 2 | yes |
| `dat.moura2021` | Studies on Assortative Mating | ecology, evolution, correlation coefficients, multivariate models, phylogeny, meta-regression | 2 | 1828 | 15 | 0 | yes |
| `dat.nakagawa2007` | Assessing the Function of House Sparrows' Bib Size Using a Flexible Meta-Analysis Method | ecology, correlation coefficients | 1 | 15 | 4 | 0 | yes |
| `dat.nielweise2007` | Studies on Anti-Infective-Treated Central Venous Catheters for Prevention of Catheter-Related Bloodstream Infections | medicine, odds ratios, generalized linear models | 1 | 18 | 7 | 0 | yes |
| `dat.nielweise2008` | Studies on Anti-Infective-Treated Central Venous Catheters for Prevention of Catheter-Related Bloodstream Infections | medicine, incidence rates, generalized linear models | 1 | 9 | 7 | 0 | yes |
| `dat.nissen2007` | Studies on the Effect of Rosiglitazone on the Risk of Myocardial Infarction and Death from Cardiovascular Causes | medicine, cardiology, odds ratios, Peto's method, generalized linear models | 1 | 42 | 15 | 0 | yes |
| `dat.normand1999` | Studies on the Length of Hospital Stay of Stroke Patients | medicine, raw mean differences, standardized mean differences | 1 | 9 | 8 | 0 | yes |
| `dat.obrien2003` | Studies on the Relationship Between BMI and Risk of Preeclampsia | medicine, obstetrics, risk ratios, proportions, multilevel models, dose-response models | 1 | 43 | 13 | 23 | yes |
| `dat.pagliaro1992` | Studies on the Effectiveness of Nonsurgical Treatments in Cirrhosis | medicine, odds ratios, Mantel-Haenszel method, network meta-analysis | 1 | 54 | 4 | 0 | yes |
| `dat.pignon2000` | Studies on the Effectiveness of Locoregional Treatment plus Chemotherapy for Head and Neck Squamous-Cell Carcinoma | medicine, oncology, hazard ratios | 1 | 65 | 5 | 0 | yes |
| `dat.poole2003` | Trials on Mucolytic Agents in Chronic Bronchitis or Chronic Obstructive Pulmonary Disease | medicine, pulmonology, raw mean differences, subgroup analysis | 1 | 19 | 9 | 0 | yes |
| `dat.pritz1997` | Studies on the Effectiveness of Hyperdynamic Therapy for Treating Cerebral Vasospasm | medicine, cardiology, single-arm studies, proportions | 1 | 14 | 4 | 0 | yes |
| `dat.quan2000` | Studies on Pharmacotherapy for Hypertension | medicine, cardiology, Peto's method | 1 | 11 | 5 | 0 | yes |
| `dat.raudenbush1985` | Studies on Assessing the Effects of Teacher Expectations on Pupil IQ | education, standardized mean differences, meta-regression | 1 | 19 | 10 | 0 | yes |
| `dat.riley2003` | Studies on MYC-N as a Prognostic Marker for Neuroblastoma | medicine, oncology, hazard ratios | 1 | 98 | 5 | 0 | yes |
| `dat.rivera2025` | Comparison of Two Diagnostic Tests for the Detection of Temporomandibular Disorders | medicine, dentistry, diagnostic accuracy studies | 1 | 10 | 18 | 4 | yes |
| `dat.roever2022` | Irinotecan / S-1 Toxicity Dataset | medicine, oncology, dose-response models | 1 | 37 | 5 | 0 | yes |
| `dat.senn2013` | Studies on the Effectiveness of Glucose-Lowering Agents | medicine, raw mean differences, network meta-analysis | 1 | 53 | 6 | 0 | yes |
| `dat.spooner2002` | Studies on Nedocromil Sodium for Preventing Exercise-Induced Bronchoconstriction | medicine, pulmonology, raw mean differences, subgroup analysis | 1 | 17 | 10 | 0 | yes |
| `dat.steurer2006` | Trials on Single-Agent Purine Analogues for the Treatment of Chronic Lymphocytic Leukaemia | medicine, oncology, hazard ratios | 1 | 4 | 9 | 0 | yes |
| `dat.stowe2010` | Studies on Adjuvant Treatments to Levodopa Therapy for Parkinson disease | medicine, raw mean differences, network meta-analysis | 1 | 29 | 14 | 84 | yes |
| `dat.tannersmith2016` | Studies on the Relationship between School Motivation and Criminal Behavior | psychology, criminology, correlation coefficients, multilevel models, cluster-robust inference, meta-regression | 1 | 113 | 8 | 0 | yes |
| `dat.thompson1999` | Trials on Serum Cholesterin Concentration Lowering and Risk of Ischaemic Heart Disease | medicine, cardiology, odds ratios, meta-regression | 1 | 28 | 9 | 0 | yes |
| `dat.tian2009` | Studies on the Effect of Rosiglitazone on the Risk of Myocardial Infarction and Death from Cardiovascular Causes | medicine, cardiology, odds ratios, Peto's method, generalized linear models | 1 | 96 | 16 | 62 | yes |
| `dat.ursino2021` | Sorafenib Toxicity Dataset | medicine, oncology, dose-response models | 1 | 49 | 5 | 0 | yes |
| `dat.vanhowe1999` | Studies on the Association between Circumcision and HIV Infection | medicine, epidemiology, odds ratios | 1 | 33 | 6 | 0 | yes |
| `dat.viechtbauer2021` | Studies to Illustrate Model Checking Methods | medicine, odds ratios, outliers, model checks | 1 | 20 | 6 | 0 | yes |
| `dat.white2020` | Studies on the Relationship between Sexual Signal Expression and Individual Quality | ecology, evolution, correlation coefficients | 1 | 186 | 15 | 0 | yes |
| `dat.woods2010` | Studies on Treatments for Chronic Obstructive Pulmonary Disease | medicine, odds ratios, network meta-analysis | 1 | 8 | 4 | 0 | yes |
| `dat.yusuf1985` | Studies of Beta Blockers During and After Myocardial Infarction | medicine, cardiology, odds ratios, Peto's method | 1 | 130 | 7 | 48 | yes |

### Sum of all numbers in a dataset

A few of the per-dataset fingerprints, as examples of what the last column of the table above compares:

| Sum of all numbers in a dataset | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| `dat.bcg` | 383434 | 383434 | 383434 | 0 | ok |
| `dat.konstantopoulos2011` | 118898 | 118898 | 118898 | 0 | ok |
| `dat.senn2013` | 6727.06 | 6727.06 | 6727.06 | 9.1e-13 | ok |
| `dat.metap` | 65082.3 | 65082.3 | 65082.3 | 2.9e-11 | ok |
| `dat.assink2016` | 6715.3 | 6715.3 | 6715.3 | 0 | ok |
| `dat.normand1999` | 2477 | 2477 | 2477 | 0 | ok |

### Three summary figures

`dat.bcg`: 13 trials of the BCG vaccine against tuberculosis. Each row has the four counts of a 2x2 table, so the effect size has to be computed first. The pooled risk ratio is 0.49, with large heterogeneity (I^2 = 92%).

![Forest plot for dat.bcg, drawn in R](bcg_forest_R.png)

![Forest plot for dat.bcg, drawn in Python](bcg_forest_Python.png)

![Forest plot for dat.bcg, drawn in Julia](bcg_forest_Julia.png)

`dat.konstantopoulos2011`: 56 standardized mean differences from 11 school districts, already computed. The funnel plot shows many points outside the pseudo confidence region, which reflects heterogeneity (Q = 579 on 55 degrees of freedom) and the clustering of schools within districts. A simple model that ignores the districts is used here only to draw the figure; the multilevel analysis of these data is on its own page.

![Funnel plot for dat.konstantopoulos2011, drawn in R](konstantopoulos_funnel_R.png)

![Funnel plot for dat.konstantopoulos2011, drawn in Python](konstantopoulos_funnel_Python.png)

![Funnel plot for dat.konstantopoulos2011, drawn in Julia](konstantopoulos_funnel_Julia.png)

`dat.senn2013`: 53 treatment arms from 26 trials of glucose-lowering drugs, one row per arm. Pairing each active arm with the placebo arm of its trial gives 20 mean differences in HbA1c. The join is done with `merge` in R, `DataFrame.merge` in pandas and `innerjoin` in DataFrames. No pooled estimate is drawn, because the rows belong to different drugs, and one trial (Willms 1999) appears twice with the same placebo arm. A proper analysis of these data is a network meta-analysis.

![Forest plot of comparisons with placebo in dat.senn2013, drawn in R](senn_forest_R.png)

![Forest plot of comparisons with placebo in dat.senn2013, drawn in Python](senn_forest_Python.png)

![Forest plot of comparisons with placebo in dat.senn2013, drawn in Julia](senn_forest_Julia.png)

| Models behind the three figures | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| `dat.bcg`: pooled log risk ratio | -0.714532 | -0.714532 | -0.714532 | 2.2e-16 | ok |
| `dat.bcg`: standard error | 0.179782 | 0.179782 | 0.179782 | 4.7e-16 | ok |
| `dat.bcg`: tau^2 (REML) | 0.313243 | 0.313243 | 0.313243 | 1.7e-16 | ok |
| `dat.bcg`: I^2 (%) | 92.2214 | 92.2214 | 92.2214 | 2.8e-14 | ok |
| `dat.konstantopoulos2011`: pooled standardized mean difference | 0.127932 | 0.127932 | 0.127932 | 3.3e-16 | ok |
| `dat.konstantopoulos2011`: standard error | 0.0438703 | 0.0438703 | 0.0438703 | 3.5e-17 | ok |
| `dat.konstantopoulos2011`: tau^2 (REML) | 0.0884385 | 0.0884385 | 0.0884385 | 8.3e-17 | ok |
| `dat.konstantopoulos2011`: Q statistic | 578.864 | 578.864 | 578.864 | 4.5e-13 | ok |
| `dat.senn2013`: number of comparisons with placebo | 20 | 20 | 20 | 0 | ok |
| `dat.senn2013`: mean difference, Costa (1997), acarbose | -0.8 | -0.8 | -0.8 | 0 | ok |
| `dat.senn2013`: sampling variance, Costa (1997), acarbose | 0.0204966 | 0.0204966 | 0.0204966 | 2.8e-17 | ok |
| `dat.senn2013`: mean difference, De Fronzo (1995), metformin | -1.9 | -1.9 | -1.9 | 0 | ok |
| `dat.senn2013`: sampling variance, De Fronzo (1995), metformin | 0.0199982 | 0.0199982 | 0.0199982 | 6.9e-18 | ok |
| `dat.senn2013`: mean difference, Garber (2008), vildagliptin | -0.7 | -0.7 | -0.7 | 0 | ok |
| `dat.senn2013`: sampling variance, Garber (2008), vildagliptin | 0.0161997 | 0.0161997 | 0.0161997 | 3.1e-17 | ok |

### Agreement across languages

The tables above set the R 5.3-4 value beside the Python and Julia value for 27 quantities. The largest absolute difference from R in any of them is 2.9e-11; no quantity differs by more than 1e-6. The tolerance used for the check column is 1e-6. Every value was produced by the scripts in this folder and written to `results_R.json`, `results_Python.json` and `results_Julia.json`.
Sums of whole datasets can be large (up to about 8 million), so for the 114 per-dataset fingerprints the comparison is relative: the largest relative difference from R is 3.5e-15.

## Notes

- Not yet available in the `load_dataset` function of the Python and Julia metafor packages: `dat.crede2010`, `dat.hannum2020`, `dat.landenberger2005`, `dat.lopez2019` (tested in both languages; each call raises an error). Load them from the data packages instead, as shown above.
- Julia: `Metafor` and `DataFrames` both export `nrow`, so the snippet uses `size(d, 1)`.
- Julia: `forest` for plain vectors of estimates and variances is called through `forest_default_trace` when the drawing is to be saved to a file, as here.
- The datasets keep the licence of the R package metadat (GPL, version 2 or later). When you use one in your own work, cite the original source given in its help text (`metadat.info(name)`, `Metadat.info(name)`).

## Source of the idea

Inspired by the way the metafor project website builds its worked analyses on the metadat datasets (https://www.metafor-project.org/doku.php/analyses), and by the metadat package itself (https://wviechtb.github.io/metadat/); see the original for the R version. The text, code and figures here are our own.
