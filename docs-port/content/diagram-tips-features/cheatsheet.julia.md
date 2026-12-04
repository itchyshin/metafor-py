## R to Julia: argument-renaming cheat sheet

Versions: R metafor 5.3-4, Julia Metafor. The translations follow a few rules, and the tables below were built from the real signatures of both packages (the formal arguments in R, the method tables in Julia).

### Rule 1: dots become underscores

In R, dots are part of names. Julia reads a dot as member access, so every dot in a function name or an argument name becomes an underscore. That is the only change for most arguments.

| R argument | Julia argument | Functions where the renamed argument is a named parameter in Julia | Example functions |
|---|---|---:|---|
| `var.names` | `var_names` | 5 | `conv_2x2`, `conv_delta`, `conv_fivenum`, `conv_wald` ... |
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
| `tes.alpha` | `tes_alpha` | 1 | `tes` |
| `tes.alternative` | `tes_alternative` | 1 | `tes` |

### Rule 2: other conventions

| In R | In Julia |
|---|---|
| TRUE / FALSE / NULL / NA | `true` / `false` / `nothing` / `NaN` or `missing` |
| `rma(yi, vi, data = dat)`: bare column names | column names as symbols: `rma(:yi, :vi, data=dat)`, or vectors |
| `mods = ~ ablat + factor(alloc)` | `mods="~ ablat + factor(alloc)"` (a string) |
| `c(1, 2, 3)` | `[1, 2, 3]` |
| `subset = 1:5` or `c(2, 4)` | `subset=1:5` (positions start at 1) |
| `control = list(optimizer = "nlminb")` | `control=(optimizer="nlminb",)` (a named tuple) or a `Dict` |
| `res$beta`, `res$tau2` | `res.beta`, `res.tau2` |
| `x$yi` on a data frame | `dat.yi` or `dat[:, :yi]` (DataFrames.jl) |
| `transf = exp` | `transf=exp` |
| `rma.uni(...)`, `transf.ilogit(x)` | `rma_uni(...)`, `transf_ilogit(x)` |

### Key functions: do the R arguments exist?

For twelve commonly used functions, this table lists R arguments that have no parameter of the same name (after the dot rule) in the Julia function. Julia functions that collect keywords with `kwargs...` cannot be checked from the signature alone.

| R function | R arguments without a same-name Julia argument |
|---|---|
| `rma_uni` | keywords are collected by `kwargs...`, so the signature does not list them; same names as R with dots as underscores |
| `escalc` | keywords are collected by `kwargs...`, so the signature does not list them; same names as R with dots as underscores |
| `predict` | keywords are collected by `kwargs...`, so the signature does not list them; same names as R with dots as underscores |
| `forest` | keywords are collected by `kwargs...`, so the signature does not list them; same names as R with dots as underscores |
| `funnel` | keywords are collected by `kwargs...`, so the signature does not list them; same names as R with dots as underscores |
| `regplot` | none |
| `rma_mv` | keywords are collected by `kwargs...`, so the signature does not list them; same names as R with dots as underscores |
| `trimfill` | none |
| `regtest` | keywords are collected by `kwargs...`, so the signature does not list them; same names as R with dots as underscores |
| `leave1out` | `cluster`, `progbar` |
| `robust` | keywords are collected by `kwargs...`, so the signature does not list them; same names as R with dots as underscores |
| `permutest` | keywords are collected by `kwargs...`, so the signature does not list them; same names as R with dots as underscores |
