# Phylogenetic meta-analysis: a known correlation matrix among species

## Description

Meta-analyses in ecology and evolution combine studies of many species, and species are not independent: close relatives share ancestry, so they tend
to be alike. A phylogenetic meta-analysis adds a random effect for species whose correlation matrix is known in advance from the evolutionary tree.
Two species that split recently get a correlation near 1, two species on opposite sides of the root get a correlation near 0. In `rma.mv` such a known matrix
is given through the argument `R`, and the model then estimates only the size of the variance that follows the tree.

The example asks whether animals that produce more offspring produce smaller ones. Lim, Senior and Nakagawa (2014) collected correlations between offspring size
and offspring number within species, for 120 species that include arthropods, fishes, amphibians and reptiles. This page is an independent worked example written for this project.

The data are the `dat.lim2014` data set of the metadat package (the companion data package for Julia carries the same data). It is a list with four data
sets and four trees; the one used here is `o_o_unadj` (170 correlations from 125 articles) with its tree `o_o_unadj_tree`. `ri` is the correlation between offspring size and number,
`ni` the sample size. The first rows:

| article | author | year | species | amniotes | environment | ri | ni |
|---|---|---|---|---|---|---|---|
| 1 | Abell, A.J. | 1999 | Sceloporus_virgatus | yes | wild | 0.10 | 21 |
| 1 | Abell, A.J. | 1999 | Sceloporus_virgatus | yes | wild | -0.17 | 14 |
| 1 | Abell, A.J. | 1999 | Sceloporus_virgatus | yes | wild | -0.07 | 21 |

Versions: R metafor 5.3-4 (with ape for the tree), Julia Metafor.

## Steps

1. Load the data and the tree, and turn each correlation into Fisher's z with its sampling variance (`escalc`, measure `ZCOR`).
2. The tree comes without branch lengths. Give it lengths by Grafen's method: the height of a node is the number of tips below it minus 1, divided by the number of all tips minus 1, and a branch is as long as the difference in height between its two ends.
3. Turn the tree into the correlation matrix `A` expected under Brownian motion (two species correlate by the share of their path from the root that they have in common).
4. Fit three models with `rma.mv`: random effects for article and effect size; plus species; plus a second species effect (`phylo`) whose correlation matrix is `A`, given as `R = list(phylo = A)`.
5. Compare the last two models with a likelihood ratio test and get profile likelihood intervals for the two species variances with `confint`.
6. Back-transform the pooled Fisher's z to a correlation with `predict`.
7. See what `Rscale` does, using a second tree in which every branch has length 1.

### Julia

```julia
# Phylogenetic meta-analysis: offspring size against offspring number, with a known correlation matrix among species
using Metafor, Metadat, DataFrames

lim = Metadat.dat_lim2014()                  # a NamedTuple: four data sets and four trees
dat = DataFrame(lim.o_o_unadj)               # 170 correlations between offspring size and offspring number
tree = lim.o_o_unadj_tree                    # topology of the species tree (Newick text), without branch lengths

# Fisher's z transformed correlations and their sampling variances
es = escalc("ZCOR"; ri = dat.ri, ni = dat.ni)
dat.yi, dat.vi = es.yi, es.vi
dat.esid = 1:size(dat, 1)                    # one level per effect size
dat.phylo = dat.species                      # a second copy of species, for the phylogenetic random effect

# A tree node: its label and its children (a tip has none)
struct Node
    label::String
    children::Vector{Node}
end
ntips(n::Node) = isempty(n.children) ? 1 : sum(ntips, n.children)

"""
Newick text with branch lengths added: Grafen's method (a node's height is the number of tips below it minus 1,
divided by the number of all tips minus 1) or, with `method = :unit`, every branch of length 1.
"""
function add_branch_lengths(newick::AbstractString; method::Symbol = :grafen)
    text = collect(rstrip(strip(newick), ';'))
    pos = Ref(1)
    function parse_node()
        children = Node[]
        if text[pos[]] == '('
            pos[] += 1
            while true
                push!(children, parse_node())
                pos[] += 1                   # step over ',' or ')'
                text[pos[] - 1] == ')' && break
            end
        end
        start = pos[]
        while pos[] <= length(text) && !(text[pos[]] in (',', '(', ')'))
            pos[] += 1
        end
        return Node(String(text[start:pos[] - 1]), children)
    end
    root = parse_node()
    height(n) = (ntips(n) - 1) / (ntips(root) - 1)
    function write(n, parent)
        out = isempty(n.children) ? n.label : "(" * join((write(c, n) for c in n.children), ",") * ")" * n.label
        parent === nothing && return out * ";"
        return out * ":" * string(method == :grafen ? height(parent) - height(n) : 1.0)
    end
    return write(root, nothing)
end

# Branch lengths by Grafen's method, then the correlation matrix implied by Brownian motion along the tree
A, tips = vcv_phylo(add_branch_lengths(tree); corr = true)

# Three models of increasing structure
res_a = rma_mv(dat.yi, dat.vi; random = ["~ 1 | article", "~ 1 | esid"], data = dat)
res_s = rma_mv(dat.yi, dat.vi; random = ["~ 1 | article", "~ 1 | esid", "~ 1 | species"], data = dat)
four = ["~ 1 | article", "~ 1 | esid", "~ 1 | species", "~ 1 | phylo"]
res_p = rma_mv(dat.yi, dat.vi; random = four, R = Dict("phylo" => (tips, A)), data = dat)   # labels first, so rows are matched to species

# Does the phylogenetic component improve the fit?
lrt = anova(res_p, res_s)

# Profile likelihood intervals for the species and the phylogenetic variance
# (confint refits the model many times; with an R matrix the refit has to be passed in, see the text)
refit_p = (; sigma2 = nothing, kw...) -> rma_mv(dat.yi, dat.vi; random = four, R = Dict("phylo" => (tips, A)), data = dat, sigma2 = sigma2)
ci_s = confint(res_p; sigma2 = 3, refit = refit_p, control = Dict(:tol => 1e-10))
ci_p = confint(res_p; sigma2 = 4, refit = refit_p, control = Dict(:tol => 1e-10))

# Share of the total heterogeneity that follows the tree
h2 = res_p.sigma2[4] / sum(res_p.sigma2)

# Pooled correlation, back-transformed from Fisher's z
pr = predict(res_p; transf = transf_ztor)

# Rscale: a tree with every branch of length 1 is not ultrametric, so its covariance matrix is not a correlation matrix
A1, tips1 = vcv_phylo(add_branch_lengths(tree; method = :unit))
res_cor = rma_mv(dat.yi, dat.vi; random = four, R = Dict("phylo" => (tips1, A1)), Rscale = "cor", data = dat)
res_none = rma_mv(dat.yi, dat.vi; random = four, R = Dict("phylo" => (tips1, A1)), Rscale = false, data = dat)
```

### R

```r
# Phylogenetic meta-analysis: offspring size against offspring number, with a known correlation matrix among species
library(metafor)
library(metadat)
library(ape)

dat  <- dat.lim2014$o_o_unadj                # 170 correlations between offspring size and offspring number
tree <- dat.lim2014$o_o_unadj_tree           # topology of the species tree, without branch lengths

# Fisher's z transformed correlations and their sampling variances
dat <- escalc(measure = "ZCOR", ri = ri, ni = ni, data = dat)
dat$esid  <- seq_len(nrow(dat))              # one level per effect size
dat$phylo <- dat$species                     # a second copy of species, for the phylogenetic random effect

# Branch lengths by Grafen's method, then the correlation matrix implied by Brownian motion along the tree
tree <- compute.brlen(tree, method = "Grafen")
A <- vcv(tree, corr = TRUE)

# Three models of increasing structure
res_a <- rma.mv(yi, vi, random = list(~ 1 | article, ~ 1 | esid), data = dat)
res_s <- rma.mv(yi, vi, random = list(~ 1 | article, ~ 1 | esid, ~ 1 | species), data = dat)
res_p <- rma.mv(yi, vi, random = list(~ 1 | article, ~ 1 | esid, ~ 1 | species, ~ 1 | phylo), R = list(phylo = A), data = dat)

# Does the phylogenetic component improve the fit?
lrt <- anova(res_p, res_s)

# Profile likelihood intervals for the species and the phylogenetic variance
ci_s <- confint(res_p, sigma2 = 3, control = list(tol = 1e-10))
ci_p <- confint(res_p, sigma2 = 4, control = list(tol = 1e-10))

# Share of the total heterogeneity that follows the tree
h2 <- res_p$sigma2[4] / sum(res_p$sigma2)

# Pooled correlation, back-transformed from Fisher's z
pr <- predict(res_p, transf = transf.ztor)

# Rscale: a tree with every branch of length 1 is not ultrametric, so its covariance matrix is not a correlation matrix
A1 <- vcv(compute.brlen(tree, 1))
res_cor  <- rma.mv(yi, vi, random = list(~ 1 | article, ~ 1 | esid, ~ 1 | species, ~ 1 | phylo), R = list(phylo = A1), Rscale = "cor",  data = dat)
res_none <- rma.mv(yi, vi, random = list(~ 1 | article, ~ 1 | esid, ~ 1 | species, ~ 1 | phylo), R = list(phylo = A1), Rscale = FALSE, data = dat)
```

What differs between R and Julia, beyond names:

- **Tree handling.** R uses the ape package (`compute.brlen`, `vcv`). Julia has `vcv_phylo`, which reads a Newick text with branch lengths and returns the matrix and the tip labels, but it has no function that adds branch lengths. The snippet therefore carries a short helper, `add_branch_lengths`, written with a small `struct Node`. It was checked against ape: the matrix `A` agrees with `ape::vcv` to rounding error (table below).
- **Labelled matrix.** `rma.mv` matches the rows of `A` to the species names. In R the names are the dimnames of the matrix. In Julia it is a tuple of labels and matrix, `(tips, A)`; note the order, because `vcv_phylo` returns `(A, tips)`.
- **confint.** See the note under "Not yet available" below: R calls `confint` directly, and Julia needs the `refit` argument.

The scripts that produced the saved results (`lim2014.R`, `lim2014.jl`) run these snippets and additionally write the numbers to `results_*.json`.

## Results

The summary shows R 5.3-4 values. The tables after it set R and Julia side by side.

| Quantity | R metafor 5.3-4 |
|---|---|
| Pooled Fisher's z without phylogeny (model 1) | -0.1159 (standard error 0.0406, p = 0.0043) |
| Pooled Fisher's z with phylogeny (model 3) | -0.1564 (standard error 0.1277, p = 0.2209) |
| Variances in model 3: article, effect size, species, phylogeny | 0.1387, 0.0093, 0.0000, 0.0572 |
| Model 3 against model 2 | likelihood ratio statistic 8.643, p = 0.0033 |
| 95% profile interval for the phylogenetic variance | 0.0099 to 0.2326 |
| Share of the heterogeneity that follows the tree | 27.9 percent |
| Pooled correlation with phylogeny (95% CI) | -0.155 (-0.386 to 0.094) |
| 95% prediction interval for the correlation | -0.793 to 0.645 |

### Data and correlation matrix A (120 x 120)

| Data and correlation matrix A (120 x 120) | Julia | R | Julia minus R | Check |
|---|---|---|---|---|
| Effect sizes | 170 | 170 | 0 | ok |
| Articles | 125 | 125 | 0 | ok |
| Species | 120 | 120 | 0 | ok |
| Sum of the Fisher's z values | -18.4379 | -18.4379 | 2.1e-14 | ok |
| Sum of the sampling variances | 6.75635 | 6.75635 | 1.8e-15 | ok |
| A: number of species | 120 | 120 | 0 | ok |
| A: sum of all elements | 4840 | 4840 | 2.8e-10 | ok |
| A: sum of the diagonal | 120 | 120 | 0 | ok |
| A: element [1, 2] (a spider and a scorpion, sister tips) | 0.991597 | 0.991597 | 2.2e-16 | ok |
| A: element [1, 3] | 0.907563 | 0.907563 | 0 | ok |
| A: smallest element | 0 | 0 | 0 | ok |

### Model 1: article and effect size

| Model 1: article and effect size | Julia | R | Julia minus R | Check |
|---|---|---|---|---|
| Pooled Fisher's z | -0.115938 | -0.115938 | 2.9e-13 | ok |
| Standard error | 0.0405953 | 0.0405953 | 6.2e-13 | ok |
| z value | -2.85595 | -2.85595 | 3.7e-11 | ok |
| p value | 0.00429088 | 0.00429088 | 5.0e-13 | ok |
| CI lower | -0.195503 | -0.195503 | 1.5e-12 | ok |
| CI upper | -0.0363726 | -0.0363726 | 9.4e-13 | ok |
| sigma2, article | 0.174088 | 0.174088 | 1.4e-11 | ok |
| sigma2, effect size | 0.00907125 | 0.00907125 | 9.2e-12 | ok |
| Log-likelihood (REML) | -88.2401 | -88.2401 | 2.8e-14 | ok |
| AIC | 182.48 | 182.48 | 4.5e-13 | ok |

### Model 2: plus species

| Model 2: plus species | Julia | R | Julia minus R | Check |
|---|---|---|---|---|
| Pooled Fisher's z | -0.115938 | -0.115938 | 7.3e-12 | ok |
| Standard error | 0.0405953 | 0.0405953 | 2.4e-11 | ok |
| z value | -2.85595 | -2.85595 | 1.9e-09 | ok |
| p value | 0.00429088 | 0.00429088 | 2.6e-11 | ok |
| CI lower | -0.195503 | -0.195503 | 4.0e-11 | ok |
| CI upper | -0.0363726 | -0.0363726 | 5.5e-11 | ok |
| sigma2, article | 0.174088 | 0.174088 | 6.6e-11 | ok |
| sigma2, effect size | 0.00907123 | 0.00907123 | 3.5e-10 | ok |
| sigma2, species (not phylogenetic) | 5.89295e-10 | 5.89271e-10 | 2.4e-14 | ok |
| Log-likelihood (REML) | -88.2401 | -88.2401 | 4.1e-13 | ok |
| AIC | 184.48 | 184.48 | 1.0e-12 | ok |

### Model 3: plus phylogeny (R = A)

| Model 3: plus phylogeny (R = A) | Julia | R | Julia minus R | Check |
|---|---|---|---|---|
| Pooled Fisher's z | -0.156372 | -0.156372 | 2.6e-10 | ok |
| Standard error | 0.127737 | 0.127737 | 8.9e-09 | ok |
| z value | -1.22418 | -1.22418 | 8.3e-08 | ok |
| p value | 0.220885 | 0.220885 | 3.1e-08 | ok |
| CI lower | -0.406731 | -0.406731 | 1.8e-08 | ok |
| CI upper | 0.0939868 | 0.0939869 | 1.7e-08 | ok |
| sigma2, article | 0.138735 | 0.138735 | 3.6e-09 | ok |
| sigma2, effect size | 0.00925588 | 0.00925587 | 8.3e-09 | ok |
| sigma2, species (not phylogenetic) | 1.79213e-10 | 1.7e-10 | 9.2e-12 | ok |
| sigma2, phylogeny | 0.0572149 | 0.0572149 | 9.5e-09 | ok |
| Log-likelihood (REML) | -83.9187 | -83.9187 | 4.1e-10 | ok |
| AIC | 177.837 | 177.837 | 8.3e-10 | ok |
| Likelihood ratio statistic against model 2 (1 df) | 8.64292 | 8.64292 | 8.3e-10 | ok |
| p value of the likelihood ratio test | 0.00328334 | 0.00328334 | 1.5e-12 | ok |
| Share of the heterogeneity that follows the tree | 0.278817 | 0.278817 | 4.0e-08 | ok |

### Profile likelihood intervals and back-transformed result (model 3)

| Profile likelihood intervals and back-transformed result (model 3) | Julia | R | Julia minus R | Check |
|---|---|---|---|---|
| sigma2 species: lower limit | 0 | 0 | 0 | ok |
| sigma2 species: upper limit | 0.039933 | 0.039933 | 8.7e-12 | ok |
| sigma2 phylogeny: lower limit | 0.00992936 | 0.00992936 | 2.7e-12 | ok |
| sigma2 phylogeny: upper limit | 0.232631 | 0.232631 | 2.2e-11 | ok |
| Pooled correlation | -0.15511 | -0.15511 | 2.5e-10 | ok |
| CI lower | -0.385694 | -0.385694 | 1.5e-08 | ok |
| CI upper | 0.0937111 | 0.0937111 | 1.7e-08 | ok |
| Prediction interval lower | -0.792773 | -0.792773 | 5.6e-09 | ok |
| Prediction interval upper | 0.64466 | 0.64466 | 8.5e-09 | ok |

### Rscale with a tree whose branches all have length 1

| Rscale with a tree whose branches all have length 1 | Julia | R | Julia minus R | Check |
|---|---|---|---|---|
| Covariance matrix: sum of all elements | 49457 | 49457 | 0 | ok |
| Covariance matrix: smallest diagonal element | 3 | 3 | 0 | ok |
| Covariance matrix: largest diagonal element | 18 | 18 | 0 | ok |
| Rscale = "cor": pooled Fisher's z | -0.164262 | -0.164262 | 2.3e-09 | ok |
| Rscale = "cor": standard error | 0.113453 | 0.113453 | 5.1e-09 | ok |
| Rscale = "cor": sigma2, article | 0.133551 | 0.133551 | 5.5e-10 | ok |
| Rscale = "cor": sigma2, phylogeny | 0.0544087 | 0.0544087 | 6.4e-09 | ok |
| Rscale = "cor": log-likelihood | -85.1648 | -85.1648 | 1.4e-10 | ok |
| Rscale off: pooled Fisher's z | -0.158112 | -0.158112 | 2.4e-13 | ok |
| Rscale off: standard error | 0.0970683 | 0.0970683 | 2.4e-12 | ok |
| Rscale off: sigma2, article | 0.141494 | 0.141494 | 1.3e-11 | ok |
| Rscale off: sigma2, phylogeny | 0.00429339 | 0.00429339 | 5.0e-13 | ok |
| Rscale off: log-likelihood | -86.5162 | -86.5162 | 1.8e-13 | ok |

### Figure

Each panel is drawn with the plotting tools of its own language (base graphics in R, CairoMakie in Julia): the correlation matrix `A` among the 120 species,
in the order of the tree. Bright blocks on the diagonal are groups of close relatives; the dark band along the first rows and columns is the first split at the root, which separates twelve arthropod species from the rest.

**Julia**

![Heat map of the phylogenetic correlation matrix among the 120 species, Julia](fig_lim2014_Julia.png)

**R**

![Heat map of the phylogenetic correlation matrix among the 120 species, R](fig_lim2014_R.png)

## Compared with R

The tables above set the R value beside the Julia value for 69 quantities. The largest absolute difference from R in any of them is 8.3e-08;
no quantity differs by more than 1e-6. The tolerance used for the check column is 1e-6. Every value was written by the scripts in this folder to
`results_R.json` and `results_Julia.json`.

Three things are worth knowing about this agreement.

- The matrix `A` is built by ape in R and by our own helper plus `vcv_phylo` in Julia. It agrees to 2.8e-10, so the helper reproduces Grafen's branch lengths.
- The species variance is estimated at zero. The optimisers stop at slightly different tiny values (around 1e-10 in both R and Julia), which is why that row agrees only in absolute terms.
- The limits of the profile intervals come from a root finder. With its default tolerance R reports 0.009908 to 0.232632 for the phylogenetic variance; with the tolerance tightened to 1e-10, as on this page, it reports 0.009929 to 0.232631.
  The default is accurate to about four decimals, which is enough for reporting, but a comparison to 1e-6 needs the tighter setting in both R and Julia.

## How to read it

- **Without the tree, a clear trade-off.** Model 1 gives a pooled Fisher's z of -0.116 (p = 0.004): on average, more offspring go with smaller offspring.
- **With the tree, the average is uncertain.** Model 3 gives -0.156, a slightly stronger estimate, but the standard error triples (0.041 to 0.128) and the interval now includes zero (p = 0.22). The reason is that related species no longer count as independent pieces of evidence: the data hold fewer independent lineages than species.
- **The phylogenetic variance is real.** Adding it improves the fit (likelihood ratio statistic 8.64, p = 0.003; the test is conservative because zero is on the edge of the allowed range), and its profile interval (0.010 to 0.233) excludes zero. About 28 percent of the heterogeneity follows the tree.
- **The plain species variance is zero.** Once shared ancestry is in the model, species do not differ beyond what the tree and the articles explain (upper limit 0.040). Most of the remaining variance is between articles (0.139). Since 106 of the 120 species appear in a single article, article and species effects are hard to separate in these data.
- **Effects vary widely.** The prediction interval for the correlation in a new setting runs from -0.79 to 0.64. The average says little about what a given species does.
- **Branch lengths are an assumption.** Grafen's method uses only the shape of the tree. It makes the tree ultrametric (every tip is at the same distance from the root), so the covariance matrix is already a correlation matrix.
- **What Rscale does.** With all branches of length 1 the tips are 3 to 18 steps from the root, so the covariance matrix has unequal diagonal values. The default `Rscale = "cor"` turns it into a correlation matrix first, and the phylogenetic variance (0.0544) is then on the same scale as the other variances. With `Rscale` switched off the matrix is used as it is, and the estimate (0.0043) is a variance per unit of branch length; the fit differs too (log-likelihood -86.52 against -85.16), because the two matrices imply different variances for different species. Keep the default unless the branch lengths mean something you want to keep.
- **A warning that R does not give.** For the model with `Rscale = "cor"` and the unit-length tree, Julia warns that some values of the matrix are larger than 1 after rescaling. R gives no such warning. The cause is rounding in the last digit of the rescaled diagonal; the fitted values are the same as in R (table above).
- **Not yet available.**
  - `confint` for a fit that uses `R` returns no limits in Julia unless a refitting function is passed through its `refit` argument (tested: missing limits without it, limits equal to R with it, as in the snippet).
  - There is no counterpart of `ape::compute.brlen` in Julia (tested: no such function, and `vcv_phylo` stops with a clear message when the tree has no branch lengths; see `test_features.txt`). The helper `add_branch_lengths` in the snippet fills the gap for Grafen's method and for unit lengths.
  - Everything else on this page (`vcv_phylo`, `R`, `Rscale`, the likelihood ratio test, `predict` with a back-transformation) runs in R and Julia.

Inspired by the worked analyses on the metafor project site (https://www.metafor-project.org/doku.php/analyses) and by the example that accompanies this data set in the metadat package; see the originals for the R version. The code, text and figures on this page were written for this project.
