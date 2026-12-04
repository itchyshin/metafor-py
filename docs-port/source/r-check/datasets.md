# Numbers checked against R: Datasets: the metadat data in Python

```{raw} html
<p class="crumb"><a href="index.html">R checks</a> / Datasets: the metadat data in Python</p>
```

This page is for readers who want to see how closely the numbers of [Datasets: the metadat data in Python](../datasets.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Datasets: the metadat data in Python](../datasets.md)

```{raw} html
<p class="count-line" data-n="27" data-big="2.9e-11" data-bad="0"><strong>Values listed on this page: 27</strong> (Python beside R, in the tables below). Largest difference 2.9e-11; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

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

## Python beside R

### How many datasets, and do the collections differ?

| Totals over all datasets | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Number of datasets in the metadat collection (110 of them ship with <code>metafor</code> for Python) | 114 | 114 | 0 | ok |
| Number of objects (a list counts once per component) | 131 | 131 | 0 | ok |
| Rows, all tables added up | 10941 | 10941 | 0 | ok |
| Columns, all tables added up | 1337 | 1337 | 0 | ok |
| Missing values | 8778 | 8778 | 0 | ok |
| Phylogenetic trees | 5 | 5 | 0 | ok |

|  | Python | R |
|---|---|---|
| Dataset names in the metadat collection | 114 | 114 |
| Storage | 126 CSV files and 5 tree files, plus 1 description file | R data objects inside the package |
| Datasets offered by the loader inside <code>metafor</code> (`load_dataset`) | 110 | not applicable (R <code>metafor</code> uses metadat directly) |

### Sum of all numbers in a dataset

| Sum of all numbers in a dataset | Python | R | Python minus R | Check |
|---|---|---|---|---|
| `dat.bcg` | 383434 | 383434 | 0 | ok |
| `dat.konstantopoulos2011` | 118898 | 118898 | 0 | ok |
| `dat.senn2013` | 6727.06 | 6727.06 | 9.1e-13 | ok |
| `dat.metap` | 65082.3 | 65082.3 | 2.9e-11 | ok |
| `dat.assink2016` | 6715.3 | 6715.3 | 0 | ok |
| `dat.normand1999` | 2477 | 2477 | 0 | ok |

### Three summary figures

| Models behind the three figures | Python | R | Python minus R | Check |
|---|---|---|---|---|
| `dat.bcg`: pooled log risk ratio | -0.714532 | -0.714532 | 1.1e-16 | ok |
| `dat.bcg`: standard error | 0.179782 | 0.179782 | 4.4e-16 | ok |
| `dat.bcg`: tau^2 (REML) | 0.313243 | 0.313243 | 1.7e-16 | ok |
| `dat.bcg`: I^2 (%) | 92.2214 | 92.2214 | 2.8e-14 | ok |
| `dat.konstantopoulos2011`: pooled standardized mean difference | 0.127932 | 0.127932 | 2.8e-16 | ok |
| `dat.konstantopoulos2011`: standard error | 0.0438703 | 0.0438703 | 6.9e-18 | ok |
| `dat.konstantopoulos2011`: tau^2 (REML) | 0.0884385 | 0.0884385 | 8.3e-17 | ok |
| `dat.konstantopoulos2011`: Q statistic | 578.864 | 578.864 | 4.5e-13 | ok |
| `dat.senn2013`: number of comparisons with placebo | 20 | 20 | 0 | ok |
| `dat.senn2013`: mean difference, Costa (1997), acarbose | -0.8 | -0.8 | 0 | ok |
| `dat.senn2013`: sampling variance, Costa (1997), acarbose | 0.0204966 | 0.0204966 | 2.8e-17 | ok |
| `dat.senn2013`: mean difference, De Fronzo (1995), metformin | -1.9 | -1.9 | 0 | ok |
| `dat.senn2013`: sampling variance, De Fronzo (1995), metformin | 0.0199982 | 0.0199982 | 6.9e-18 | ok |
| `dat.senn2013`: mean difference, Garber (2008), vildagliptin | -0.7 | -0.7 | 0 | ok |
| `dat.senn2013`: sampling variance, Garber (2008), vildagliptin | 0.0161997 | 0.0161997 | 3.1e-17 | ok |

|  | Python | R |
|---|---|---|
| One dataset | `mf.load_dataset("dat.bcg")` | `dat.bcg` (after `library(metafor)`) |
| What you get | a pandas DataFrame (a dict for the datasets that hold several objects) | a data frame |
| All names | `mf.list_datasets()` (a list of the 110 shipped names) | `data(package = "metadat")` |
| Help text | `mf.dataset_info("dat.bcg")` | `help(dat.bcg)` |
| Missing value | `NaN` in numeric columns, `None` in text columns | `NA` |
| Categorical column (R factor) | pandas `Categorical`, with the levels in R's order | factor |

## Figures drawn in R

The lesson shows the Python figure. The same figure drawn by R:

![Forest plot for dat.bcg, drawn in R](../datasets_files/bcg_forest_R.png)

![Funnel plot for dat.konstantopoulos2011, drawn in R](../datasets_files/konstantopoulos_funnel_R.png)

![Forest plot of comparisons with placebo in dat.senn2013, drawn in R](../datasets_files/senn_forest_R.png)

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
