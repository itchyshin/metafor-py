# Python cheat sheet

R's own list of the functions: [wviechtb.github.io/metafor](https://wviechtb.github.io/metafor/reference/index.html).

The R names, the R conventions and the table of R arguments without a same-name Python parameter are on the [details page](r-check/cheat-sheet.md).

## Description

The call patterns of <code>metafor</code> in Python on one page: how names are written, how columns, formulas and options are passed, and how to read a result. Wolfgang Viechtbauer's list of the functions is at [wviechtb.github.io/metafor](https://wviechtb.github.io/metafor/reference/index.html).

## Rule 1: dots become underscores

Python reads a dot as member access, so a dot in a function name or an argument name is an underscore: `rma_uni(...)`, `transf_ilogit(x)`, `var_names=...`. That is the only change for most arguments. These are the arguments of the package that carry an underscore:

| Python argument | Functions where it is a named parameter | Example functions |
|---|---:|---|
| `var_names` | 7 | `conv_2x2`, `conv_delta`, `conv_fivenum`, `conv_wald` ... |
| `add_measure` | 1 | `escalc` |
| `arc_res` | 1 | `radial` |
| `cex_axis` | 1 | `radial` |
| `cex_lab` | 1 | `radial` |
| `ci_lb` | 1 | `conv_wald` |
| `ci_ub` | 1 | `conv_wald` |
| `ret_fit` | 1 | `regtest` |
| `tes_alpha` | 1 | `tes` |
| `tes_alternative` | 1 | `tes` |

## Rule 2: other patterns

| Do this in Python | Example |
|---|---|
| Booleans and missing values | `True`, `False`, `None`, `NaN` |
| Name a column with a string | `rma("yi", "vi", data=dat)` (or pass arrays) |
| Write a model formula as a string | `mods="~ ablat + factor(alloc)"` |
| Write a vector as a list or a NumPy array | `[1, 2, 3]` |
| Select studies by position (positions start at 1) | `subset=[1, 2, 3, 4, 5]` |
| Pass options as a dictionary | `control=dict(optimizer="nlminb")` |
| Read a result with an attribute | `res.beta`, `res.tau2` |
| Read a column of a data table | `dat["yi"]` |
| Pass a transformation as a function | `transf=numpy.exp` |
| Set how missing values are handled (a module option, not an argument of `rma`) | `metafor.set_na_action("na.exclude")` before fitting; read it with `metafor.get_na_action()` |
| Digits of plot axis labels: a plain int keeps trailing zeros, a NumPy integer drops them | `forest(res, digits=1)` gives -1.0, -0.5; `forest(res, digits=numpy.int32(1))` gives -1, -0.5 |

## pandas tables

A pandas `Categorical` column is treated like an R factor: its categories are the levels, in their order. An unordered one gives one coefficient for each level after the first. An ordered one, including the output of `pandas.cut`, gets R's polynomial contrasts, so its coefficients are named `.L`, `.Q`, `.C` and so on, not after the levels. For one coefficient per level, remove the intercept (`- 1`) when it is the first factor of the formula, or make the column unordered (`.cat.as_unordered()`).

Row labels: only the default index of a DataFrame (a `RangeIndex` starting at 0 in steps of 1) is shown as 1, 2, ..., n in the tables the package returns, as R numbers rows. Every other index is kept as it is, including the 0-based numbers left over after filtering or slicing; call `reset_index(drop=True)` first if you want 1, 2, ..., n. The study labels of a fitted model are set with `slab`, not by the index.

## Code

```python
import numpy as np
import metafor as mf

bcg = mf.load_dataset("dat.bcg")
dat = mf.escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=bcg)
res = mf.rma("yi", "vi", mods="~ ablat", data=dat, method="REML", control=dict(optimizer="nlminb"))
print(round(float(res.tau2), 4))
print(np.round(np.asarray(res.beta).ravel(), 4))
sub = mf.rma("yi", "vi", data=dat, subset=[1, 2, 3, 4, 5], method="REML")
print(round(float(sub.beta[0]), 4), sub.k)
print(round(float(mf.transf_ilogit(0.0)), 2))
```

## Output

What the code prints:

```text
0.0764
[ 0.2515 -0.0291]
-1.0586 5
0.5
```

## Key functions and their parameters

The parameters of ten commonly used functions, as Python names them. `forest` and `funnel` are written `forest(x, *args, **kw)` and `funnel(x, *args, **kw)`, so the argument names of the plot pages (`xlim`, `annotate`, `header`, `ilab`, `atransf` and the rest) are accepted as keywords.

| Python function | Its parameters |
|---|---|
| `rma_uni` | `yi`, `vi`, `sei`, `weights`, `mods`, `scale`, `measure`, `data`, `slab`, `subset`, `add`, `to`, `drop00`, `intercept`, and 12 more |
| `escalc` | `measure`, `ai`, `bi`, `ci`, `di`, `n1i`, `n2i`, `x1i`, `x2i`, `t1i`, `t2i`, `m1i`, `m2i`, `sd1i`, and 32 more |
| `predict` | `x`, `newmods`, `intercept`, `tau2_levels`, `gamma2_levels`, `hetvar`, `prob`, `addx`, `level`, `adjust`, `digits`, `transf`, `targs`, `vcov`, and 3 more |
| `regplot` | `x`, `mod`, `pred`, `ci`, `pi`, `shade`, `xlim`, `ylim`, `predlim`, `olim`, `xlab`, `ylab`, `at`, `digits`, and 26 more |
| `rma_mv` | `yi`, `V`, `W`, `mods`, `data`, `slab`, `subset`, `random`, `struct`, `intercept`, `method`, `test`, `dfs`, `level`, and 15 more |
| `trimfill` | `x`, `side`, `estimator`, `maxiter`, `verbose`, `ilim`, `ddd` |
| `regtest` | `x`, `vi`, `sei`, `ni`, `model`, `predictor`, `ret_fit`, `digits`, `data`, `subset`, `ddd` |
| `leave1out` | `x`, `cluster`, `digits`, `transf`, `targs`, `na_action`, `time`, `code1`, `code2`, `progbar`, `ddd` |
| `robust` | `x`, `cluster`, `adjust`, `clubSandwich`, `digits`, `kw` |
| `permutest` | `x`, `exact`, `iter`, `btt`, `permci`, `progbar`, `digits`, `control`, `rng`, `ddd` |

## How to read this

The first printed number is the heterogeneity (tau squared) of a meta-regression on latitude, 0.0764. The two numbers on the next line are its intercept and slope, 0.2515 and -0.0291. The third line is the pooled log risk ratio of the first five studies (-1.0586) and the number of studies used (5), which shows that `subset` counts from 1. The last line is the inverse logit of 0, which is 0.5. Each pattern in the table above was used in this snippet.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```

