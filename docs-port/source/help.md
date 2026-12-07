# Documentation and help

Checked against R <code>metafor</code> 5.3-4: 6 values, largest difference 2.6e-13. [Details](r-check/help.md)

## Code

1. Read the documentation of the function in your own language (the commands are listed below).
2. Check which version you have installed, because behaviour and defaults change between versions.
3. Search the documentation by keyword, and look at the analysis pages and tips pages of this site for worked calls.
4. If the problem remains, reduce it to a minimal reproducible example and ask for help with it.

### Reading the documentation at the prompt

These commands open documentation in an interactive session, so they are shown here but not run on this page.

| What you want | Python |
|---|---|
| Documentation of one function | `help(mf.rma_uni)` |
| The documentation as a string | `mf.rma_uni.__doc__` |
| Search by topic | scan the docstrings (snippet below), or `pydoc -k heterogeneity` |
| Run the examples of a manual page | no `example()` (checked below); see the analysis pages |
| Package overview | `dir(mf)` |
| Installed version | `python -m pip show metafor` (after the editable install described in the repository README); from a plain clone, the `version` line of `pyproject.toml` |

## Runnable part

The snippets below run on their own. They list the exported functions whose
names start with `rma`, check that the documentation text is available, run a keyword search, test whether an `example()` command exists, and then fit one small model.

```python
# Getting help: documentation as text, names, versions, and a minimal reproducible example

import numpy as np
import metafor as mf

# A minimal reproducible example: a data set that ships with the package, one call, no files
bcg = mf.load_dataset("dat.bcg")
dat = mf.escalc("RR", ai=bcg["tpos"], bi=bcg["tneg"], ci=bcg["cpos"], di=bcg["cneg"], data=bcg)
fit = mf.rma_uni(dat["yi"], dat["vi"], method="REML")
print(fit)
print(dict(k=fit.k, estimate=fit.beta[0], se=fit.se[0], tau2=fit.tau2, I2=fit.I2, QE=fit.QE))
```

The package is not on PyPI, so there is no installed version to print when you run it from a copy of the project folder; the version is the `version` line of `pyproject.toml`. After the editable install in the README, `python -m pip show metafor` prints it.

Output of the help lines when the snippets were run for this page (the model summary is shown in the next section):

| Line | Python |
|---|---|
| Version | not printed by the snippet (see the paragraph above) |
| Exported names starting with `rma` | `rma`, `rma_glmm`, `rma_mh`, `rma_mh_peto`, `rma_mv`, `rma_peto`, `rma_plot`, `rma_uni`, `rma_util` |
| Long documentation text available | True |
| Keyword search for "heterogeneity" | 11 exported objects with the word in the docstring |
| `example` available | False |

`rma_mh_peto`, `rma_plot` and `rma_util` are modules, not functions.

## Results

| Minimal example: 13 BCG trials, log risk ratio, REML | Python |
|---|---|
| Number of studies | 13 |
| Estimate (log risk ratio) | -0.714532 |
| Standard error | 0.179782 |
| tau squared | 0.313243 |
| I squared (percent) | 92.2214 |
| Q statistic (12 df) | 152.233 |

## How to read this

The summary is a random-effects model of the 13 BCG trials. The estimate is the pooled log risk ratio (-0.7145, standard error 0.1798); a negative value means fewer cases among the vaccinated. tau squared (0.3132) is the spread of the true effects between trials, and I squared (92.2 percent) says that most of the variation between trials is real, not sampling noise. The Q statistic (152.2 on 12 degrees of freedom) tests that heterogeneity. Ask for the description of any function with the help call shown above.


## Asking for help

- **Say which copy you use.** A question about the R package belongs to the R community; a question about the Python copy belongs to the issue tracker of its repository, https://github.com/itchyshin/metafor-py. Do not send questions about the Python copy to the maintainer of the R package, who answers R questions on the
  public mailing list for meta-analysis in R and asks not to be contacted privately.
- **Reduce the problem.** Use a data set that ships with the package, as in the runnable part above, or a few invented numbers typed into the call, so that others can run your code
  without your files.
- **Include the versions.** The package version, the language version and the operating system (in R `sessionInfo()`, in Python `platform.python_version()`).
- **Show the output you got and the output you expected.** If you expected R to give a different number, say which R version and which function call.
- **Check the known differences first.** The notes at the end of the analysis and tips pages say which options a copy does not have yet; a call that works in R can raise an
  error in Python for exactly that reason.
- **Statistics questions.** For questions about which model to use rather than how to call a function, general statistics question-and-answer sites and the meta-analysis mailing list are better places than a software tracker.

## Not yet available

Checked by running the snippets above: Python has no `example()` command that runs the examples attached to a function, so the analysis pages of this site take that role.
Keyword search does exist: Python has `pydoc -k` (`pydoc.apropos`), which searches the one-line summaries of every installed module and imports each of them,
so in a large Python environment it can be slow; here it printed its first hits but was still scanning after two minutes, and the docstring scan in the snippet above is the faster route.

---

Inspired by the Documentation and Help page of the <code>metafor</code> project; see the [original](https://www.metafor-project.org/doku.php/help) for the R version.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
