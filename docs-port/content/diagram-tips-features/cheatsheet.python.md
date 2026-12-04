## R to Python: argument-renaming cheat sheet

Versions: R metafor 5.3-4, Python metafor. The translations follow a few rules, and the tables below were built from the real signatures of both packages (the formal arguments in R, `inspect.signature` in Python).

### Rule 1: dots become underscores

In R, dots are part of names. Python reads a dot as member access, so every dot in a function name or an argument name becomes an underscore. That is the only change for most arguments.

| R argument | Python argument | Functions where the renamed argument is a named parameter in Python | Example functions |
|---|---|---:|---|
| `var.names` | `var_names` | 7 | `conv_2x2`, `conv_delta`, `conv_fivenum`, `conv_wald` ... |
| `add.measure` | `add_measure` | 1 | `escalc` |
| `arc.res` | `arc_res` | 1 | `radial` |
| `cex.axis` | `cex_axis` | 1 | `radial` |
| `cex.lab` | `cex_lab` | 1 | `radial` |
| `ci.lb` | `ci_lb` | 1 | `conv_wald` |
| `ci.ub` | `ci_ub` | 1 | `conv_wald` |
| `ret.fit` | `ret_fit` | 1 | `regtest` |
| `tes.alpha` | `tes_alpha` | 1 | `tes` |
| `tes.alternative` | `tes_alternative` | 1 | `tes` |

### Rule 2: other conventions

| In R | In Python |
|---|---|
| TRUE / FALSE / NULL / NA | `True` / `False` / `None` / `NaN` or `None` |
| `rma(yi, vi, data = dat)`: bare column names | column names as strings: `rma("yi", "vi", data=dat)`, or arrays |
| `mods = ~ ablat + factor(alloc)` | `mods="~ ablat + factor(alloc)"` (a string) |
| `c(1, 2, 3)` | `[1, 2, 3]` or a NumPy array |
| `subset = 1:5` or `c(2, 4)` | `subset=[1, 2, 3, 4, 5]` (positions start at 1, as in R) |
| `control = list(optimizer = "nlminb")` | `control=dict(optimizer="nlminb")` |
| `res$beta`, `res$tau2` | `res.beta`, `res.tau2` |
| `x$yi` on a data frame | `dat["yi"]` (pandas data frame) |
| `transf = exp` | `transf=numpy.exp` |
| `rma.uni(...)`, `transf.ilogit(x)` | `rma_uni(...)`, `transf_ilogit(x)` |

### Key functions: do the R arguments exist?

For twelve commonly used functions, this table lists R arguments that have no parameter of the same name (after the dot rule) in the Python function. Where a Python function takes extra keyword arguments (`**ddd`), an argument listed here may still be accepted.

| R function | R arguments without a same-name Python parameter |
|---|---|
| `rma_uni` | `ai`, `bi`, `ci`, `di`, `n1i`, `n2i`, `x1i`, `x2i`, `t1i`, `t2i`, `m1i`, `m2i`, `sd1i`, `sd2i`, `xi`, `mi`, `ri`, `ti`, `fi`, `pi`, `sdi`, `r2i`, `mini`, `maxi`, `ni` (extra keywords accepted) |
| `escalc` | none |
| `predict` | `object` (extra keywords accepted) |
| `forest` | `annotate`, `header`, `xlim`, `alim`, `olim`, `ylim`, `at`, `steps`, `refline`, `digits`, `width`, `xlab`, `ilab`, `ilab.lab`, `ilab.xpos`, `ilab.pos`, `transf`, `atransf`, `targs`, `rows`, `efac`, `pch`, `psize`, `col`, `colci`, `shade`, `colshade`, `lty`, `fonts`, `cex`, `cex.lab`, `cex.axis`, `vi`, `sei`, `ci.lb`, `ci.ub`, `showweights`, `level`, `slab`, `order`, `subset`, `plim`, `addfit`, `addpred`, `predstyle`, `preddist`, `predlim`, `mlab`, `colout`, `border` (extra keywords accepted) |
| `funnel` | `vi`, `sei`, `ni`, `subset`, `yaxis`, `xlim`, `ylim`, `xlab`, `ylab`, `slab`, `steps`, `at`, `atransf`, `targs`, `digits`, `level`, `back`, `shade`, `hlines`, `refline`, `lty`, `pch`, `col`, `bg`, `label`, `offset`, `legend`, `addtau2`, `type`, `pch.fill` (extra keywords accepted) |
| `regplot` | none |
| `rma_mv` | none |
| `trimfill` | none |
| `regtest` | `subset` (extra keywords accepted) |
| `leave1out` | `progbar` |
| `robust` | none |
| `permutest` | `att` (extra keywords accepted) |
