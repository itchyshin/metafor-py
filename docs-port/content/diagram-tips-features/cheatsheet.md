## R to Python and R to Julia: argument-renaming cheat sheet

Versions: R metafor 5.3-4, Python metafor, Julia Metafor. The translations follow a few rules, and the tables below were built from the real signatures of all three packages (the formal arguments in R, `inspect.signature` in Python, the method tables in Julia).

### Rule 1: dots become underscores

In R, dots are part of names. Python and Julia read a dot as member access, so every dot in a function name or an argument name becomes an underscore. That is the only change for most arguments.

| R argument | Python and Julia argument | Functions where the renamed argument is a named parameter (Python or Julia) | Example functions |
|---|---|---:|---|
| `var.names` | `var_names` | 7 | `conv_2x2`, `conv_delta`, `conv_fivenum`, `conv_wald` ... |
| `cex.axis` | `cex_axis` | 2 | `forest`, `radial` |
| `cex.lab` | `cex_lab` | 2 | `forest`, `radial` |
| `add.measure` | `add_measure` | 1 | `escalc` |
| `arc.res` | `arc_res` | 1 | `radial` |
| `ci.lb` | `ci_lb` | 1 | `conv_wald` |
| `ci.ub` | `ci_ub` | 1 | `conv_wald` |
| `ilab.lab` | `ilab_lab` | 1 | `forest` |
| `ilab.pos` | `ilab_pos` | 1 | `forest` |
| `ilab.xpos` | `ilab_xpos` | 1 | `forest` |
| `pch.fill` | `pch_fill` | 1 | `funnel` |
| `ret.fit` | `ret_fit` | 1 | `regtest` |
| `tes.alpha` | `tes_alpha` | 1 | `tes` |
| `tes.alternative` | `tes_alternative` | 1 | `tes` |

### Rule 2: other conventions

| In R | In Python | In Julia |
|---|---|---|
| TRUE / FALSE / NULL / NA | `True` / `False` / `None` / `NaN` or `None` | `true` / `false` / `nothing` / `NaN` or `missing` |
| `rma(yi, vi, data = dat)`: bare column names | column names as strings: `rma("yi", "vi", data=dat)`, or arrays | column names as symbols: `rma(:yi, :vi, data=dat)`, or vectors |
| `mods = ~ ablat + factor(alloc)` | `mods="~ ablat + factor(alloc)"` (a string) | `mods="~ ablat + factor(alloc)"` (a string) |
| `c(1, 2, 3)` | `[1, 2, 3]` or a NumPy array | `[1, 2, 3]` |
| `subset = 1:5` or `c(2, 4)` | `subset=[1, 2, 3, 4, 5]` (positions start at 1, as in R) | `subset=1:5` (positions start at 1) |
| `control = list(optimizer = "nlminb")` | `control=dict(optimizer="nlminb")` | `control=(optimizer="nlminb",)` (a named tuple) or a `Dict` |
| `res$beta`, `res$tau2` | `res.beta`, `res.tau2` | `res.beta`, `res.tau2` |
| `x$yi` on a data frame | `dat["yi"]` (pandas data frame) | `dat.yi` or `dat[:, :yi]` (DataFrames.jl) |
| `transf = exp` | `transf=numpy.exp` | `transf=exp` |
| `rma.uni(...)`, `transf.ilogit(x)` | `rma_uni(...)`, `transf_ilogit(x)` | `rma_uni(...)`, `transf_ilogit(x)` |

### Key functions: do the R arguments exist?

For twelve commonly used functions, this table lists R arguments that have no parameter of the same name (after the dot rule) in the Python or Julia function. Where a Python function takes extra keyword arguments (`**ddd`), an argument listed here may still be accepted. Julia functions that collect keywords with `kwargs...` cannot be checked from the signature alone.

| R function | R arguments without a same-name Python parameter | R arguments without a same-name Julia argument |
|---|---|---|
| `rma_uni` | `ai`, `bi`, `ci`, `di`, `n1i`, `n2i`, `x1i`, `x2i`, `t1i`, `t2i`, `m1i`, `m2i`, `sd1i`, `sd2i`, `xi`, `mi`, `ri`, `ti`, `fi`, `pi`, `sdi`, `r2i`, `mini`, `maxi`, `ni` (extra keywords accepted) | keywords are collected by `kwargs...`, so the signature does not list them; same names as R with dots as underscores |
| `escalc` | none | keywords are collected by `kwargs...`, so the signature does not list them; same names as R with dots as underscores |
| `predict` | `object` (extra keywords accepted) | keywords are collected by `kwargs...`, so the signature does not list them; same names as R with dots as underscores |
| `forest` | `annotate`, `header`, `xlim`, `alim`, `olim`, `ylim`, `at`, `steps`, `refline`, `digits`, `width`, `xlab`, `ilab`, `ilab.lab`, `ilab.xpos`, `ilab.pos`, `transf`, `atransf`, `targs`, `rows`, `efac`, `pch`, `psize`, `col`, `colci`, `shade`, `colshade`, `lty`, `fonts`, `cex`, `cex.lab`, `cex.axis`, `vi`, `sei`, `ci.lb`, `ci.ub`, `showweights`, `level`, `slab`, `order`, `subset`, `plim`, `addfit`, `addpred`, `predstyle`, `preddist`, `predlim`, `mlab`, `colout`, `border` (extra keywords accepted) | keywords are collected by `kwargs...`, so the signature does not list them; same names as R with dots as underscores |
| `funnel` | `vi`, `sei`, `ni`, `subset`, `yaxis`, `xlim`, `ylim`, `xlab`, `ylab`, `slab`, `steps`, `at`, `atransf`, `targs`, `digits`, `level`, `back`, `shade`, `hlines`, `refline`, `lty`, `pch`, `col`, `bg`, `label`, `offset`, `legend`, `addtau2`, `type`, `pch.fill` (extra keywords accepted) | keywords are collected by `kwargs...`, so the signature does not list them; same names as R with dots as underscores |
| `regplot` | none | none |
| `rma_mv` | none | keywords are collected by `kwargs...`, so the signature does not list them; same names as R with dots as underscores |
| `trimfill` | none | none |
| `regtest` | `subset` (extra keywords accepted) | keywords are collected by `kwargs...`, so the signature does not list them; same names as R with dots as underscores |
| `leave1out` | `progbar` | `cluster`, `progbar` |
| `robust` | none | keywords are collected by `kwargs...`, so the signature does not list them; same names as R with dots as underscores |
| `permutest` | `att` (extra keywords accepted) | keywords are collected by `kwargs...`, so the signature does not list them; same names as R with dots as underscores |
