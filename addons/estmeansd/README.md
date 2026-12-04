# metafor-estmeansd

Optional add-on for the metafor Python package. It provides the estimators of the R package estmeansd (version
1.0.1, Sean McGrath and co-authors) that `conv_fivenum()` uses for `method="qe"` (quantile estimation), `"bc"`
(Box-Cox) and `"mln"` (unknown non-normal distribution). Without this add-on those three methods raise an error
that names this package; the other methods of `conv_fivenum()`, including `"blue"`, do not need it.

Install it from a metafor-py checkout, after metafor itself:

```text
pip install ./addons/estmeansd
```

Licence: GPL-3.0-or-later (the main metafor package is GPL-2.0-only). See `LICENSE` and `NOTICE`.
