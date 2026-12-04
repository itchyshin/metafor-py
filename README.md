# metafor for Python

**Meta-analysis in Python. Based on the R package metafor by Wolfgang Viechtbauer (original R package author), version 5.3-4.**

## Who this is for

You run meta-analyses in R with `metafor` and want the same models, with the same numbers, in
Python. Function names follow R where they can. R's dots become underscores, so `rma.mv()` is
`rma_mv()`, `rma.uni()` is `rma_uni()` and `transf.exp.int()` is `transf_exp_int()`. Arguments keep
their R names (`yi`, `vi`, `mods`, `random`, `method = "REML"` and so on).

## Status: early preview

- This is an early preview. It is **not on PyPI**, so `pip install metafor` will not find it. Install it
  from a local copy of this folder, as shown below.
- Much of R metafor is here, but not all of it, and not every option of every function.
  If something is missing, you get a clear "not implemented" error rather than a wrong answer.
- Each function in the online reference carries a status label that says how closely it has
  been checked against R (see "What NOT VERIFIED means" below).

## Install from the local folder

You need Python 3.10 or newer. From inside this folder:

```sh
python -m pip install -e .            # numpy and scipy come with it
python -m pip install -e '.[plot]'    # adds matplotlib, for forest and funnel plots
python -m pip install -e '.[tables]'  # adds pandas and patsy, for data frames and formulas
```

`pip` downloads its build tool (setuptools) the first time, so this step needs an internet
connection once. Without one, you can still use the package straight from the folder, with no
install at all:

```sh
PYTHONPATH=src python -c "import metafor; print(metafor.__file__)"
```

## Three examples

All numbers below are made up. Each example prints the same results R metafor gives for the
same input (checked with R metafor 5.3-4).

### 1. Odds ratios from 2x2 tables, random-effects model

```python
import metafor as mf

# events and non-events in the treatment (ai, bi) and control (ci, di) groups
dat = mf.escalc(measure="OR",
                ai=[12, 8, 20, 5, 15], bi=[38, 42, 60, 25, 35],
                ci=[20, 15, 30, 10, 18], di=[30, 35, 50, 20, 32])
print(dat)                     # log odds ratios (yi) and their sampling variances (vi)

res = mf.rma(dat["yi"], dat["vi"])
print(res)                     # pooled log odds ratio -0.6208, SE 0.1974, p = 0.0017
print(mf.predict(res, transf=mf.transf_exp_int))   # back on the odds-ratio scale: 0.54
```

### 2. Standardised mean differences with a moderator

```python
import metafor as mf

dat = mf.escalc(measure="SMD",
                m1i=[5.2, 6.1, 4.8, 7.0, 5.5, 6.3], sd1i=[1.1, 1.3, 0.9, 1.5, 1.2, 1.0],
                n1i=[20, 25, 18, 30, 22, 26],
                m2i=[4.6, 5.0, 4.5, 5.6, 5.1, 5.2], sd2i=[1.0, 1.2, 1.0, 1.4, 1.1, 1.1],
                n2i=[20, 24, 19, 28, 21, 25])
temperature = [12, 18, 10, 24, 14, 20]

res = mf.rma(dat["yi"], dat["vi"], mods=temperature)
print(res)                                       # slope 0.0516 per degree, p = 0.043
print(mf.predict(res, newmods=[15, 25]))         # predicted effect at 15 and 25 degrees
```

### 3. Several effect sizes per study (multilevel model)

```python
import metafor as mf

d = {"study": [1, 1, 2, 2, 3, 3, 4, 4, 5, 5],
     "es":    [1, 2, 3, 4, 5, 6, 7, 8, 9, 10],
     "yi":    [0.30, 0.45, 0.10, 0.22, 0.55, 0.60, 0.05, 0.18, 0.40, 0.25],
     "vi":    [0.04, 0.05, 0.03, 0.04, 0.06, 0.05, 0.02, 0.03, 0.05, 0.04]}

res = mf.rma_mv("yi", "vi", random="~ 1 | study/es", data=d)
print(res.beta, res.se, res.ci_lb, res.ci_ub)    # 0.278, SE 0.083, CI 0.116 to 0.440
print(res.sigma2)                                # between-study and within-study variances
```

## Running the tests

```sh
python tools/run_all_tests.py
```

This runs every test file and prints one table with the passed, failed and skipped counts
and the time each one took. It runs one file at a time with few threads, so it stays light on a shared computer;
`--jobs 2` runs two at once. Some tests compare against saved R results that are not in this
folder, and those are skipped or reported as failed when the files are missing.

## What NOT VERIFIED means

The online reference gives every function one of these labels:

- **Measured**: the results were compared with R metafor on a stated number of cases, at a
  stated tolerance, and no gaps are listed.
- **Measured with gaps**: compared with R, but some cases did not match or some options are
  not implemented. The gaps are listed.
- **Recorded as matching R**: a record says it matched R, but the record lacks a tolerance or
  usable case counts. Read the details; this is weaker than the two labels above.
- **NOT VERIFIED against R**: no comparison with R is recorded yet. Treat its results as
  unchecked. This does not mean they are wrong. Check important results against R yourself.

## More documentation

- [Documentation site](https://itchyshin.github.io/metafor-py/): a getting-started guide, tutorials and
  the function reference with status labels.
- [COMPATIBILITY.md](COMPATIBILITY.md): what is supported, partly supported, missing, or
  deliberately different from R.

## Credit and licence

Based on the R package metafor by Wolfgang Viechtbauer (original R package author). All of the
statistical methods, defaults and printed output come from
[metafor](https://www.metafor-project.org/). Please cite the R package when you use this one:

> Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package.
> *Journal of Statistical Software*, 36(3), 1–48. https://doi.org/10.18637/jss.v036.i03

The Python version is written by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer. From the [NOTICE](NOTICE) file:

```text
Copyright (C) Wolfgang Viechtbauer (original R package metafor)
Copyright (C) 2026 Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer (Python and Julia versions)
Licensed under the GNU General Public License, version 2 only (GPL-2.0-only).
```

R metafor itself is GPL-2.0-or-later. This package also contains translations of R packages that are GPL-2 only
(numDeriv, metaBLUE, Rsolnp, mvtnorm), so the package as a whole is GPL-2.0-only. The full text is in [LICENSE](LICENSE).
The translation of the R package estmeansd (GPL-3.0-or-later) is not part of this package: it is the separate optional
add-on `metafor-estmeansd` in `addons/estmeansd` (`pip install ./addons/estmeansd`), needed only for
`conv_fivenum(method="qe" | "bc" | "mln")`.

The NOTICE file lists every translated third-party routine. Translations of three GPL-3 packages (calculus, pracma,
clubSandwich) are still inside this package; whether that is allowed is an open question for the owners and their
adviser, not decided (see NOTICE).
