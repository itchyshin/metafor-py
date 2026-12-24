# Phylogenetic meta-analysis: a known correlation matrix among species

```{raw} html
<p class="crumb"><a href="index.html">Analysis examples</a> / Phylogenetic meta-analysis: a known correlation matrix among species</p>
```

R functions used here: [`rma.mv`](https://wviechtb.github.io/metafor/reference/rma.mv.html) (R has no separate write-up of this analysis).

Checked against R <code>metafor</code> 5.3-4: 69 values, largest difference 1.6e-08. [Details](../r-check/analyses/phylogenetic-lim2014.md)

## Description

Meta-analyses in ecology and evolution combine studies of many species, and species are not independent: close relatives share ancestry, so they tend
to be alike. A phylogenetic meta-analysis adds a random effect for species whose correlation matrix is known in advance from the evolutionary tree.
Two species that split recently get a correlation near 1, two species on opposite sides of the root get a correlation near 0. In `rma.mv` such a known matrix
is given through the argument `R`, and the model then estimates only the size of the variance that follows the tree.

The example asks whether animals that produce more offspring produce smaller ones. Lim, Senior and Nakagawa (2014) collected correlations between offspring size
and offspring number within species, for 120 species that include arthropods, fishes, amphibians and reptiles. This page is an independent worked example written for this project.

## Code

1. Load the data and the tree, and turn each correlation into Fisher's z with its sampling variance (`escalc`, measure `ZCOR`).
2. The tree comes without branch lengths. Give it lengths by Grafen's method: the height of a node is the number of tips below it minus 1, divided by the number of all tips minus 1, and a branch is as long as the difference in height between its two ends.
3. Turn the tree into the correlation matrix `A` expected under Brownian motion (two species correlate by the share of their path from the root that they have in common).
4. Fit three models with `rma.mv`: random effects for article and effect size; plus species; plus a second species effect (`phylo`) whose correlation matrix is `A`, given as `R = list(phylo = A)`.
5. Compare the last two models with a likelihood ratio test and get profile likelihood intervals for the two species variances with `confint`.
6. Back-transform the pooled Fisher's z to a correlation with `predict`.
7. See what `Rscale` does, using a second tree in which every branch has length 1.

```python
# Phylogenetic meta-analysis: offspring size against offspring number, with a known correlation matrix among species
import numpy as np
import pandas as pd
from scipy import optimize, stats
import metafor as mf

lim = mf.load_dataset("dat.lim2014")                           # a dict: four data sets and four trees
dat = pd.DataFrame(lim["o_o_unadj"])                        # 170 correlations between offspring size and offspring number
tree = lim["o_o_unadj_tree"]                                # topology of the species tree (Newick text), without branch lengths

# Fisher's z transformed correlations and their sampling variances
dat = mf.escalc("ZCOR", ri=dat["ri"], ni=dat["ni"], data=dat).to_pandas()   # back to a pandas DataFrame
dat["esid"] = np.arange(1, len(dat) + 1)                    # one level per effect size
dat["phylo"] = dat["species"]                               # a second copy of species, for the phylogenetic random effect


def add_branch_lengths(newick, method="grafen"):
    """Newick text with branch lengths added: Grafen's method (a node's height is the number of tips below it
    minus 1, divided by the number of all tips minus 1) or, with method="unit", every branch of length 1."""
    text, pos = newick.strip().rstrip(";"), 0

    def parse():                                            # returns (label, list of children)
        nonlocal pos
        children = []
        if text[pos] == "(":
            pos += 1
            while True:
                children.append(parse())
                pos += 1                                    # step over "," or ")"
                if text[pos - 1] == ")":
                    break
        start = pos
        while pos < len(text) and text[pos] not in ",()":
            pos += 1
        return text[start:pos], children

    def n_tips(node):
        return sum(n_tips(child) for child in node[1]) or 1

    root = parse()
    total = n_tips(root)

    def height(node):
        return (n_tips(node) - 1) / (total - 1)

    def write(node, parent=None):
        label, children = node
        out = "(" + ",".join(write(child, node) for child in children) + ")" + label if children else label
        if parent is None:
            return out + ";"
        return f"{out}:{height(parent) - height(node) if method == 'grafen' else 1.0!r}"

    return write(root)


# Branch lengths by Grafen's method, then the correlation matrix implied by Brownian motion along the tree
C, tips = mf.vcv_phylo(add_branch_lengths(tree), corr=True)
A = pd.DataFrame(C, index=tips, columns=tips)               # labelled, so rma_mv can match rows to species

# Three models of increasing structure
res_a = mf.rma_mv(dat["yi"], dat["vi"], random=["~ 1 | article", "~ 1 | esid"], data=dat)
res_s = mf.rma_mv(dat["yi"], dat["vi"], random=["~ 1 | article", "~ 1 | esid", "~ 1 | species"], data=dat)
four = ["~ 1 | article", "~ 1 | esid", "~ 1 | species", "~ 1 | phylo"]
res_p = mf.rma_mv(dat["yi"], dat["vi"], random=four, R={"phylo": A}, data=dat)

# Does the phylogenetic component improve the fit?
lrt = mf.anova(res_p, res_s)

# Profile likelihood intervals for the species and the phylogenetic variance
# (confint does not yet work for a fit with an R matrix in Python, see the text; the same interval by hand)
def profile_interval(component, level=0.95):
    """(estimate, lower, upper) for variance component 1 to 4 of res_p: the values at which twice the drop
    in the restricted log-likelihood equals the chi-square cut-off."""
    cut = stats.chi2.ppf(level, df=1)
    estimate = res_p.sigma2[component - 1]

    def gap(value):
        fixed = [np.nan] * 4                                # NaN = estimate this component
        fixed[component - 1] = value
        held = mf.rma_mv(dat["yi"], dat["vi"], random=four, R={"phylo": A}, sigma2=fixed, data=dat)
        return 2 * (mf.logLik(res_p) - mf.logLik(held)) - cut

    lower = 0.0 if gap(0.0) < 0 else optimize.brentq(gap, 0.0, estimate, xtol=1e-10)
    upper = optimize.brentq(gap, estimate, max(10 * estimate, 1.0), xtol=1e-10)
    return estimate, lower, upper


ci_s = profile_interval(3)
ci_p = profile_interval(4)

# Share of the total heterogeneity that follows the tree
h2 = res_p.sigma2[3] / res_p.sigma2.sum()

# Pooled correlation, back-transformed from Fisher's z
pr = mf.predict(res_p, transf=mf.transf_ztor)

# Rscale: a tree with every branch of length 1 is not ultrametric, so its covariance matrix is not a correlation matrix
C1, tips1 = mf.vcv_phylo(add_branch_lengths(tree, method="unit"))
A1 = pd.DataFrame(C1, index=tips1, columns=tips1)
res_cor = mf.rma_mv(dat["yi"], dat["vi"], random=four, R={"phylo": A1}, Rscale="cor", data=dat)
res_none = mf.rma_mv(dat["yi"], dat["vi"], random=four, R={"phylo": A1}, Rscale=False, data=dat)
```

- **Tree handling.** R uses the ape package (`compute.brlen`, `vcv`). Python has `vcv_phylo`, which reads a Newick text with branch lengths and returns the matrix and the tip labels, but it has no function that adds branch lengths. The snippet therefore carries a short helper, `add_branch_lengths`, written as a nested function with a recursive reader. It was checked against ape: the matrix `A` agrees with `ape::vcv` to rounding error (table below).
- **Labelled matrix.** `rma.mv` matches the rows of `A` to the species names. In R the names are the dimnames of the matrix. In Python the natural carrier is a pandas DataFrame with the species as index and columns.
- **Staying in pandas.** `escalc` in Python returns its own table type; `.to_pandas()` turns it back into a DataFrame so the rest of the snippet can keep using pandas.
- **confint.** See the note under "Not yet available" below: R calls `confint` directly, and Python computes the same interval with a few lines of scipy.

## Output

The code above fits the models and prints nothing. Add these lines at the end to print the results:

```python
print(res_a)
print(res_s)
print(res_p)
print(lrt)
print("species variance, 95% profile interval:", ci_s)
print("phylogenetic variance, 95% profile interval:", ci_p)
print("share of the heterogeneity that follows the tree:", h2)
print(pr)
print(res_cor)
print(res_none)
```

What the code prints with those lines added:

```text
Multivariate Meta-Analysis Model (k = 170; method: REML)

Variance Components:

            estim    sqrt  nlvls  fixed   factor 
sigma^2.1  0.1741  0.4172    125     no  article 
sigma^2.2  0.0091  0.0952    170     no     esid 

Test for Heterogeneity:
Q(df = 169) = 1823.4239, p-val < .0001

Model Results:

estimate      se     zval    pval    ci.lb    ci.ub     
 -0.1159  0.0406  -2.8559  0.0043  -0.1955  -0.0364  ** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


Multivariate Meta-Analysis Model (k = 170; method: REML)

Variance Components:

            estim    sqrt  nlvls  fixed   factor 
sigma^2.1  0.1741  0.4172    125     no  article 
sigma^2.2  0.0091  0.0952    170     no     esid 
sigma^2.3  0.0000  0.0000    120     no  species 

Test for Heterogeneity:
Q(df = 169) = 1823.4239, p-val < .0001

Model Results:

estimate      se     zval    pval    ci.lb    ci.ub     
 -0.1159  0.0406  -2.8559  0.0043  -0.1955  -0.0364  ** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


Multivariate Meta-Analysis Model (k = 170; method: REML)

Variance Components:

            estim    sqrt  nlvls  fixed   factor    R 
sigma^2.1  0.1387  0.3725    125     no  article   no 
sigma^2.2  0.0093  0.0962    170     no     esid   no 
sigma^2.3  0.0000  0.0000    120     no  species   no 
sigma^2.4  0.0572  0.2392    120     no    phylo  yes 

Test for Heterogeneity:
Q(df = 169) = 1823.4239, p-val < .0001

Model Results:

estimate      se     zval    pval    ci.lb   ci.ub    
 -0.1564  0.1277  -1.2242  0.2209  -0.4067  0.0940    

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


        df      AIC      BIC     AICc   logLik    LRT   pval        QE 
Full     5 177.8373 193.4868 178.2054 -83.9187               1823.4239 
Reduced  4 184.4803 196.9999 184.7242 -88.2401 8.6429 0.0033 1823.4239 

species variance, 95% profile interval: (np.float64(1.7169631676086084e-10), 0.0, 0.03993296181957925)
phylogenetic variance, 95% profile interval: (np.float64(0.05721489611982019), 0.009929362637379476, 0.23263085276947293)
share of the heterogeneity that follows the tree: 0.2788173301194109

    pred   ci.lb  ci.ub   pi.lb  pi.ub 
 -0.1551 -0.3857 0.0937 -0.7928 0.6447 


Multivariate Meta-Analysis Model (k = 170; method: REML)

Variance Components:

            estim    sqrt  nlvls  fixed   factor    R 
sigma^2.1  0.1336  0.3654    125     no  article   no 
sigma^2.2  0.0087  0.0934    170     no     esid   no 
sigma^2.3  0.0000  0.0000    120     no  species   no 
sigma^2.4  0.0544  0.2333    120     no    phylo  yes 

Test for Heterogeneity:
Q(df = 169) = 1823.4239, p-val < .0001

Model Results:

estimate      se     zval    pval    ci.lb   ci.ub    
 -0.1643  0.1135  -1.4478  0.1477  -0.3866  0.0581    

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


Multivariate Meta-Analysis Model (k = 170; method: REML)

Variance Components:

            estim    sqrt  nlvls  fixed   factor    R 
sigma^2.1  0.1415  0.3762    125     no  article   no 
sigma^2.2  0.0093  0.0965    170     no     esid   no 
sigma^2.3  0.0000  0.0000    120     no  species   no 
sigma^2.4  0.0043  0.0655    120     no    phylo  yes 

Test for Heterogeneity:
Q(df = 169) = 1823.4239, p-val < .0001

Model Results:

estimate      se     zval    pval    ci.lb   ci.ub    
 -0.1581  0.0971  -1.6289  0.1033  -0.3484  0.0321    

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1
```

## Results

### Data and correlation matrix A (120 x 120)

| Data and correlation matrix A (120 x 120) | Python |
|---|---|
| Effect sizes | 170 |
| Articles | 125 |
| Species | 120 |
| Sum of the Fisher's z values | -18.4379 |
| Sum of the sampling variances | 6.75635 |
| A: number of species | 120 |
| A: sum of all elements | 4840 |
| A: sum of the diagonal | 120 |
| A: element [1, 2] (a spider and a scorpion, sister tips) | 0.991597 |
| A: element [1, 3] | 0.907563 |
| A: smallest element | 0 |

### Figure

The figure is drawn with matplotlib: the correlation matrix `A` among the 120 species,
in the order of the tree. Bright blocks on the diagonal are groups of close relatives; the dark band along the first rows and columns is the first split at the root, which separates twelve arthropod species from the rest.

![Heat map of the phylogenetic correlation matrix among the 120 species, Python](phylogenetic-lim2014_files/fig_lim2014_Python.png)

## How to read this

Model 1 gives a pooled Fisher's z of -0.116 (p = 0.004): on average, more offspring go with smaller offspring. Model 3 gives -0.156, a slightly stronger estimate, but the standard error triples (0.041 to 0.128) and the interval now includes zero (p = 0.22). The reason is that related species no longer count as independent pieces of evidence: the data hold fewer independent lineages than species. Adding it improves the fit (likelihood ratio statistic 8.64, p = 0.003; the test is conservative because zero is on the edge of the allowed range), and its profile interval (0.010 to 0.233) excludes zero. About 28 percent of the heterogeneity follows the tree. Once shared ancestry is in the model, species do not differ beyond what the tree and the articles explain (upper limit 0.040).

Wolfgang Viechtbauer's reference pages for the functions used here: [`rma.mv`](https://wviechtb.github.io/metafor/reference/rma.mv.html).

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
