# Features and R parity

R's own list of the functions: [wviechtb.github.io/metafor](https://wviechtb.github.io/metafor/reference/index.html).

This table compares every function that the R package <code>metafor</code> 5.3-4 exports with the names exported by the Python version. It was produced by a script that reads the NAMESPACE file of the R library and the `__all__` list of the Python package. A name counts as present when the same name (R dots written as underscores) is exported; presence says nothing about whether every argument behaves like R, which the comparison pages check separately.

## Counts

| Group | R names | In Python | R only |
|---|---:|---:|---:|
| Functions (not S3 methods) | 119 | 118 | 1 |
| Generics (predict, anova, plot, ...) | 38 | 38 | 0 |
| Both groups | 157 | 156 | 1 |

R exports 279 names in total. 160 of them are S3 method names that R lists next to the ordinary functions (for example `print.rma.uni`); R registers 160 S3 methods overall. These are reached in Python through the generic (`print`, `plot`, `predict`, ...), so they are counted by generic below rather than one by one.

## Table by group

### Data and effect sizes

| R name | Kind | Python name | In Python | Note |
|---|---|---|---|---|
| `bldiag` | function | `bldiag` | yes |  |
| `blsplit` | function | `blsplit` | yes |  |
| `cmicalc` | function | `cmicalc` | yes |  |
| `contrmat` | function | `contrmat` | yes |  |
| `conv.2x2` | function | `conv_2x2` | yes |  |
| `conv.delta` | function | `conv_delta` | yes |  |
| `conv.fivenum` | function | `conv_fivenum` | yes |  |
| `conv.wald` | function | `conv_wald` | yes |  |
| `escalc` | function | `escalc` | yes |  |
| `pairmat` | function | `pairmat` | yes |  |
| `rcalc` | function | `rcalc` | yes |  |
| `replmiss` | function | `replmiss` | yes |  |
| `to.long` | function | `to_long` | yes |  |
| `to.table` | function | `to_table` | yes |  |
| `to.wide` | function | `to_wide` | yes |  |
| `vcalc` | function | `vcalc` | yes |  |
| `vec2mat` | function | `vec2mat` | yes |  |
| `aggregate` | generic | `aggregate` | yes |  |

### Models

| R name | Kind | Python name | In Python | Note |
|---|---|---|---|---|
| `blup` | function | `blup` | yes |  |
| `deltamethod` | function | `deltamethod` | yes |  |
| `matreg` | function | `matreg` | yes |  |
| `ranef` | function | `ranef` | yes |  |
| `rma` | function | `rma` | yes |  |
| `rma.glmm` | function | `rma_glmm` | yes |  |
| `rma.mh` | function | `rma_mh` | yes |  |
| `rma.mv` | function | `rma_mv` | yes |  |
| `rma.peto` | function | `rma_peto` | yes |  |
| `rma.uni` | function | `rma_uni` | yes |  |
| `coef` | generic | `coef` | yes |  |
| `df.residual` | generic | `df_residual` | yes |  |
| `fitted` | generic | `fitted` | yes |  |
| `formula` | generic | `formula` | yes |  |
| `model.matrix` | generic | `model_matrix` | yes |  |
| `nobs` | generic | `nobs` | yes |  |
| `residuals` | generic | `residuals` | yes |  |
| `sigma` | generic | `sigma` | yes |  |
| `simulate` | generic | `simulate` | yes |  |
| `update` | generic | `update` | yes |  |
| `vcov` | generic | `vcov` | yes |  |
| `weights` | generic | `weights` | yes |  |

### Inference and tests

| R name | Kind | Python name | In Python | Note |
|---|---|---|---|---|
| `emmprep` | function | `emmprep` | yes |  |
| `fitstats` | function | `fitstats` | yes |  |
| `hc` | function | `hc` | yes |  |
| `permutest` | function | `permutest` | yes |  |
| `robust` | function | `robust` | yes |  |
| `AIC` | generic | `AIC` | yes |  |
| `BIC` | generic | `BIC` | yes |  |
| `anova` | generic | `anova` | yes |  |
| `confint` | generic | `confint` | yes |  |
| `deviance` | generic | `deviance` | yes |  |
| `logLik` | generic | `logLik` | yes |  |
| `predict` | generic | `predict` | yes |  |
| `summary` | generic | `summary` | yes |  |

### Diagnostics

| R name | Kind | Python name | In Python | Note |
|---|---|---|---|---|
| `cumul` | function | `cumul` | yes |  |
| `gosh` | function | `gosh` | yes |  |
| `hettest` | function | `hettest` | yes |  |
| `leave1out` | function | `leave1out` | yes |  |
| `vif` | function | `vif` | yes |  |
| `cooks.distance` | generic | `cooks_distance` | yes |  |
| `dfbetas` | generic | `dfbetas` | yes |  |
| `hatvalues` | generic | `hatvalues` | yes |  |
| `influence` | generic | `influence` | yes |  |
| `profile` | generic | `profile` | yes |  |
| `rstandard` | generic | `rstandard` | yes |  |
| `rstudent` | generic | `rstudent` | yes |  |

### Publication bias

| R name | Kind | Python name | In Python | Note |
|---|---|---|---|---|
| `fsn` | function | `fsn` | yes |  |
| `ranktest` | function | `ranktest` | yes |  |
| `regtest` | function | `regtest` | yes |  |
| `selmodel` | function | `selmodel` | yes |  |
| `tes` | function | `tes` | yes |  |
| `trimfill` | function | `trimfill` | yes |  |

### Plots

| R name | Kind | Python name | In Python | Note |
|---|---|---|---|---|
| `addpoly` | function | `addpoly` | yes |  |
| `baujat` | function | `baujat` | yes |  |
| `forest` | function | `forest` | yes |  |
| `funnel` | function | `funnel` | yes |  |
| `labbe` | function | `labbe` | yes |  |
| `llplot` | function | `llplot` | yes |  |
| `radial` | function | `radial` | yes |  |
| `regplot` | function | `regplot` | yes |  |
| `plot` | generic | `plot` | yes |  |
| `points` | generic | `points` | yes |  |
| `qqnorm` | generic | `qqnorm` | yes |  |

### Utilities

| R name | Kind | Python name | In Python | Note |
|---|---|---|---|---|
| `dfround` | function | `dfround` | yes |  |
| `fmtp` | function | `fmtp` | yes |  |
| `fmtp2` | function | `fmtp2` | yes |  |
| `fmtt` | function | `fmtt` | yes |  |
| `fmtx` | function | `fmtx` | yes |  |
| `getmfopt` | function | `getmfopt` | yes |  |
| `metafor.news` | function | `metafor_news` | no |  |
| `reporter` | function | `reporter` | yes |  |
| `se` | function | `se` | yes |  |
| `setmfopt` | function | `setmfopt` | yes |  |
| `transf.abt` | function | `transf_abt` | yes |  |
| `transf.ahw` | function | `transf_ahw` | yes |  |
| `transf.arcsin` | function | `transf_arcsin` | yes |  |
| `transf.clestod` | function | `transf_clestod` | yes |  |
| `transf.dtobesd` | function | `transf_dtobesd` | yes |  |
| `transf.dtocles` | function | `transf_dtocles` | yes |  |
| `transf.dtocles.int` | function | `transf_dtocles_int` | yes |  |
| `transf.dtocliffd` | function | `transf_dtocliffd` | yes |  |
| `transf.dtolnor.logis` | function | `transf_dtolnor_logis` | yes |  |
| `transf.dtolnor.norm` | function | `transf_dtolnor_norm` | yes |  |
| `transf.dtomd` | function | `transf_dtomd` | yes |  |
| `transf.dtoovl` | function | `transf_dtoovl` | yes |  |
| `transf.dtorbis` | function | `transf_dtorbis` | yes |  |
| `transf.dtorpb` | function | `transf_dtorpb` | yes |  |
| `transf.dtou1` | function | `transf_dtou1` | yes |  |
| `transf.dtou2` | function | `transf_dtou2` | yes |  |
| `transf.dtou3` | function | `transf_dtou3` | yes |  |
| `transf.exp.int` | function | `transf_exp_int` | yes |  |
| `transf.exp.mode` | function | `transf_exp_mode` | yes |  |
| `transf.iabt` | function | `transf_iabt` | yes |  |
| `transf.iabt.int` | function | `transf_iabt_int` | yes |  |
| `transf.iabt.mode` | function | `transf_iabt_mode` | yes |  |
| `transf.iahw` | function | `transf_iahw` | yes |  |
| `transf.iahw.int` | function | `transf_iahw_int` | yes |  |
| `transf.iahw.mode` | function | `transf_iahw_mode` | yes |  |
| `transf.iarcsin` | function | `transf_iarcsin` | yes |  |
| `transf.iarcsin.int` | function | `transf_iarcsin_int` | yes |  |
| `transf.iarcsin.mode` | function | `transf_iarcsin_mode` | yes |  |
| `transf.iirft` | function | `transf_iirft` | yes |  |
| `transf.ilogit` | function | `transf_ilogit` | yes |  |
| `transf.ilogit.int` | function | `transf_ilogit_int` | yes |  |
| `transf.ilogit.mode` | function | `transf_ilogit_mode` | yes |  |
| `transf.ipft` | function | `transf_ipft` | yes |  |
| `transf.ipft.hm` | function | `transf_ipft_hm` | yes |  |
| `transf.iprobit` | function | `transf_iprobit` | yes |  |
| `transf.iprobit.int` | function | `transf_iprobit_int` | yes |  |
| `transf.iprobit.mode` | function | `transf_iprobit_mode` | yes |  |
| `transf.irft` | function | `transf_irft` | yes |  |
| `transf.isqrt` | function | `transf_isqrt` | yes |  |
| `transf.lnortod.logis` | function | `transf_lnortod_logis` | yes |  |
| `transf.lnortod.norm` | function | `transf_lnortod_norm` | yes |  |
| `transf.lnortord` | function | `transf_lnortord` | yes |  |
| `transf.lnortorr` | function | `transf_lnortorr` | yes |  |
| `transf.lnortortet.digby` | function | `transf_lnortortet_digby` | yes |  |
| `transf.lnortortet.pearson` | function | `transf_lnortortet_pearson` | yes |  |
| `transf.logit` | function | `transf_logit` | yes |  |
| `transf.pft` | function | `transf_pft` | yes |  |
| `transf.probit` | function | `transf_probit` | yes |  |
| `transf.r2toz` | function | `transf_r2toz` | yes |  |
| `transf.rpbtod` | function | `transf_rpbtod` | yes |  |
| `transf.rpbtorbis` | function | `transf_rpbtorbis` | yes |  |
| `transf.rtod` | function | `transf_rtod` | yes |  |
| `transf.rtorpb` | function | `transf_rtorpb` | yes |  |
| `transf.rtoz` | function | `transf_rtoz` | yes |  |
| `transf.ztor` | function | `transf_ztor` | yes |  |
| `transf.ztor.int` | function | `transf_ztor_int` | yes |  |
| `transf.ztor.mode` | function | `transf_ztor_mode` | yes |  |
| `transf.ztor2` | function | `transf_ztor2` | yes |  |
| `as.data.frame` | generic | `as_data_frame` | yes |  |
| `as.matrix` | generic | `as_matrix` | yes |  |
| `cbind` | generic | `cbind` | yes |  |
| `head` | generic | `head` | yes |  |
| `print` | generic | `print` | yes | the built-in print() shows an object's text form |
| `rbind` | generic | `rbind` | yes |  |
| `tail` | generic | `tail` | yes |  |

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```

