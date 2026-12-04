## Features and R parity

<!-- Generator hint: function names in the three name columns are written as `code`. Style them with `white-space: nowrap` (for example `td code, .fn { white-space: nowrap; }`) so that names never break in the middle of a word; let the table scroll sideways in its own frame instead. -->

This table compares every function that the R package metafor 5.3-4 exports with the names exported by the Python and Julia versions. It was produced by a script that reads the NAMESPACE file of the R library, the `__all__` list of the Python package and `names()` of the Julia module. A name counts as present when the same name (R dots written as underscores) is exported; presence says nothing about whether every argument behaves like R, which the comparison pages check separately.

### Counts

| Group | R names | In Python | In Julia | In all three | Python only | Julia only | R only |
|---|---:|---:|---:|---:|---:|---:|---:|
| Functions (not S3 methods) | 119 | 118 | 118 | 118 | 0 | 0 | 1 |
| Generics (predict, anova, plot, ...) | 38 | 38 | 37 | 37 | 1 | 0 | 0 |
| Both groups | 157 | 156 | 155 | 155 | 1 | 0 | 1 |

R exports 279 names in total. 160 of them are S3 method names that R lists next to the ordinary functions (for example `print.rma.uni`); R registers 160 S3 methods overall. These are reached in Python and Julia through the generic (`print`, `plot`, `predict`, ...), so they are counted by generic below rather than one by one.

### Table by group

#### Data and effect sizes

| R name | Kind | Python name | In Python | Julia name | In Julia | Note |
|---|---|---|:--:|---|:--:|---|
| `bldiag` | function | `bldiag` | yes | `bldiag` | yes |  |
| `blsplit` | function | `blsplit` | yes | `blsplit` | yes |  |
| `cmicalc` | function | `cmicalc` | yes | `cmicalc` | yes |  |
| `contrmat` | function | `contrmat` | yes | `contrmat` | yes |  |
| `conv.2x2` | function | `conv_2x2` | yes | `conv_2x2` | yes |  |
| `conv.delta` | function | `conv_delta` | yes | `conv_delta` | yes |  |
| `conv.fivenum` | function | `conv_fivenum` | yes | `conv_fivenum` | yes |  |
| `conv.wald` | function | `conv_wald` | yes | `conv_wald` | yes |  |
| `escalc` | function | `escalc` | yes | `escalc` | yes |  |
| `pairmat` | function | `pairmat` | yes | `pairmat` | yes |  |
| `rcalc` | function | `rcalc` | yes | `rcalc` | yes |  |
| `replmiss` | function | `replmiss` | yes | `replmiss` | yes |  |
| `to.long` | function | `to_long` | yes | `to_long` | yes |  |
| `to.table` | function | `to_table` | yes | `to_table` | yes |  |
| `to.wide` | function | `to_wide` | yes | `to_wide` | yes |  |
| `vcalc` | function | `vcalc` | yes | `vcalc` | yes |  |
| `vec2mat` | function | `vec2mat` | yes | `vec2mat` | yes |  |
| `aggregate` | generic | `aggregate` | yes | `aggregate` | yes |  |

#### Models

| R name | Kind | Python name | In Python | Julia name | In Julia | Note |
|---|---|---|:--:|---|:--:|---|
| `blup` | function | `blup` | yes | `blup` | yes |  |
| `deltamethod` | function | `deltamethod` | yes | `deltamethod` | yes |  |
| `matreg` | function | `matreg` | yes | `matreg` | yes |  |
| `ranef` | function | `ranef` | yes | `ranef` | yes |  |
| `rma` | function | `rma` | yes | `rma` | yes |  |
| `rma.glmm` | function | `rma_glmm` | yes | `rma_glmm` | yes |  |
| `rma.mh` | function | `rma_mh` | yes | `rma_mh` | yes |  |
| `rma.mv` | function | `rma_mv` | yes | `rma_mv` | yes |  |
| `rma.peto` | function | `rma_peto` | yes | `rma_peto` | yes |  |
| `rma.uni` | function | `rma_uni` | yes | `rma_uni` | yes |  |
| `coef` | generic | `coef` | yes | `coef` | yes |  |
| `df.residual` | generic | `df_residual` | yes | `df_residual` | yes |  |
| `fitted` | generic | `fitted` | yes | `fitted` | yes |  |
| `formula` | generic | `formula` | yes | `formula` | yes |  |
| `model.matrix` | generic | `model_matrix` | yes | `model_matrix` | yes |  |
| `nobs` | generic | `nobs` | yes | `nobs` | yes |  |
| `residuals` | generic | `residuals` | yes | `residuals` | yes |  |
| `sigma` | generic | `sigma` | yes | `sigma` | yes |  |
| `simulate` | generic | `simulate` | yes | `simulate` | yes |  |
| `update` | generic | `update` | yes | `update` | yes |  |
| `vcov` | generic | `vcov` | yes | `vcov` | yes |  |
| `weights` | generic | `weights` | yes | `weights` | yes |  |

#### Inference and tests

| R name | Kind | Python name | In Python | Julia name | In Julia | Note |
|---|---|---|:--:|---|:--:|---|
| `emmprep` | function | `emmprep` | yes | `emmprep` | yes |  |
| `fitstats` | function | `fitstats` | yes | `fitstats` | yes |  |
| `hc` | function | `hc` | yes | `hc` | yes |  |
| `permutest` | function | `permutest` | yes | `permutest` | yes |  |
| `robust` | function | `robust` | yes | `robust` | yes |  |
| `AIC` | generic | `AIC` | yes | `AIC` | yes |  |
| `BIC` | generic | `BIC` | yes | `BIC` | yes |  |
| `anova` | generic | `anova` | yes | `anova` | yes |  |
| `confint` | generic | `confint` | yes | `confint` | yes |  |
| `deviance` | generic | `deviance` | yes | `deviance` | yes |  |
| `logLik` | generic | `logLik` | yes | `logLik` | yes |  |
| `predict` | generic | `predict` | yes | `predict` | yes |  |
| `summary` | generic | `summary` | yes | `summary` | yes | Julia: methods of Base.summary |

#### Diagnostics

| R name | Kind | Python name | In Python | Julia name | In Julia | Note |
|---|---|---|:--:|---|:--:|---|
| `cumul` | function | `cumul` | yes | `cumul` | yes |  |
| `gosh` | function | `gosh` | yes | `gosh` | yes |  |
| `hettest` | function | `hettest` | yes | `hettest` | yes |  |
| `leave1out` | function | `leave1out` | yes | `leave1out` | yes |  |
| `vif` | function | `vif` | yes | `vif` | yes |  |
| `cooks.distance` | generic | `cooks_distance` | yes | `cooks_distance` | yes |  |
| `dfbetas` | generic | `dfbetas` | yes | `dfbetas` | yes |  |
| `hatvalues` | generic | `hatvalues` | yes | `hatvalues` | yes |  |
| `influence` | generic | `influence` | yes | `influence` | yes |  |
| `profile` | generic | `profile` | yes | `profile` | yes |  |
| `rstandard` | generic | `rstandard` | yes | `rstandard` | yes |  |
| `rstudent` | generic | `rstudent` | yes | `rstudent` | yes |  |

#### Publication bias

| R name | Kind | Python name | In Python | Julia name | In Julia | Note |
|---|---|---|:--:|---|:--:|---|
| `fsn` | function | `fsn` | yes | `fsn` | yes |  |
| `ranktest` | function | `ranktest` | yes | `ranktest` | yes |  |
| `regtest` | function | `regtest` | yes | `regtest` | yes |  |
| `selmodel` | function | `selmodel` | yes | `selmodel` | yes |  |
| `tes` | function | `tes` | yes | `tes` | yes |  |
| `trimfill` | function | `trimfill` | yes | `trimfill` | yes |  |

#### Plots

| R name | Kind | Python name | In Python | Julia name | In Julia | Note |
|---|---|---|:--:|---|:--:|---|
| `addpoly` | function | `addpoly` | yes | `addpoly` | yes |  |
| `baujat` | function | `baujat` | yes | `baujat` | yes |  |
| `forest` | function | `forest` | yes | `forest` | yes |  |
| `funnel` | function | `funnel` | yes | `funnel` | yes |  |
| `labbe` | function | `labbe` | yes | `labbe` | yes |  |
| `llplot` | function | `llplot` | yes | `llplot` | yes |  |
| `radial` | function | `radial` | yes | `radial` | yes |  |
| `regplot` | function | `regplot` | yes | `regplot` | yes |  |
| `plot` | generic | `plot` | yes | `plot` | yes |  |
| `points` | generic | `points` | yes | `points` | no |  |
| `qqnorm` | generic | `qqnorm` | yes | `qqnorm` | yes |  |

#### Utilities

| R name | Kind | Python name | In Python | Julia name | In Julia | Note |
|---|---|---|:--:|---|:--:|---|
| `dfround` | function | `dfround` | yes | `dfround` | yes |  |
| `fmtp` | function | `fmtp` | yes | `fmtp` | yes |  |
| `fmtp2` | function | `fmtp2` | yes | `fmtp2` | yes |  |
| `fmtt` | function | `fmtt` | yes | `fmtt` | yes |  |
| `fmtx` | function | `fmtx` | yes | `fmtx` | yes |  |
| `getmfopt` | function | `getmfopt` | yes | `getmfopt` | yes |  |
| `metafor.news` | function | `metafor_news` | no | `metafor_news` | no |  |
| `reporter` | function | `reporter` | yes | `reporter` | yes |  |
| `se` | function | `se` | yes | `se` | yes |  |
| `setmfopt` | function | `setmfopt` | yes | `setmfopt` | yes |  |
| `transf.abt` | function | `transf_abt` | yes | `transf_abt` | yes |  |
| `transf.ahw` | function | `transf_ahw` | yes | `transf_ahw` | yes |  |
| `transf.arcsin` | function | `transf_arcsin` | yes | `transf_arcsin` | yes |  |
| `transf.clestod` | function | `transf_clestod` | yes | `transf_clestod` | yes |  |
| `transf.dtobesd` | function | `transf_dtobesd` | yes | `transf_dtobesd` | yes |  |
| `transf.dtocles` | function | `transf_dtocles` | yes | `transf_dtocles` | yes |  |
| `transf.dtocles.int` | function | `transf_dtocles_int` | yes | `transf_dtocles_int` | yes |  |
| `transf.dtocliffd` | function | `transf_dtocliffd` | yes | `transf_dtocliffd` | yes |  |
| `transf.dtolnor.logis` | function | `transf_dtolnor_logis` | yes | `transf_dtolnor_logis` | yes |  |
| `transf.dtolnor.norm` | function | `transf_dtolnor_norm` | yes | `transf_dtolnor_norm` | yes |  |
| `transf.dtomd` | function | `transf_dtomd` | yes | `transf_dtomd` | yes |  |
| `transf.dtoovl` | function | `transf_dtoovl` | yes | `transf_dtoovl` | yes |  |
| `transf.dtorbis` | function | `transf_dtorbis` | yes | `transf_dtorbis` | yes |  |
| `transf.dtorpb` | function | `transf_dtorpb` | yes | `transf_dtorpb` | yes |  |
| `transf.dtou1` | function | `transf_dtou1` | yes | `transf_dtou1` | yes |  |
| `transf.dtou2` | function | `transf_dtou2` | yes | `transf_dtou2` | yes |  |
| `transf.dtou3` | function | `transf_dtou3` | yes | `transf_dtou3` | yes |  |
| `transf.exp.int` | function | `transf_exp_int` | yes | `transf_exp_int` | yes |  |
| `transf.exp.mode` | function | `transf_exp_mode` | yes | `transf_exp_mode` | yes |  |
| `transf.iabt` | function | `transf_iabt` | yes | `transf_iabt` | yes |  |
| `transf.iabt.int` | function | `transf_iabt_int` | yes | `transf_iabt_int` | yes |  |
| `transf.iabt.mode` | function | `transf_iabt_mode` | yes | `transf_iabt_mode` | yes |  |
| `transf.iahw` | function | `transf_iahw` | yes | `transf_iahw` | yes |  |
| `transf.iahw.int` | function | `transf_iahw_int` | yes | `transf_iahw_int` | yes |  |
| `transf.iahw.mode` | function | `transf_iahw_mode` | yes | `transf_iahw_mode` | yes |  |
| `transf.iarcsin` | function | `transf_iarcsin` | yes | `transf_iarcsin` | yes |  |
| `transf.iarcsin.int` | function | `transf_iarcsin_int` | yes | `transf_iarcsin_int` | yes |  |
| `transf.iarcsin.mode` | function | `transf_iarcsin_mode` | yes | `transf_iarcsin_mode` | yes |  |
| `transf.iirft` | function | `transf_iirft` | yes | `transf_iirft` | yes |  |
| `transf.ilogit` | function | `transf_ilogit` | yes | `transf_ilogit` | yes |  |
| `transf.ilogit.int` | function | `transf_ilogit_int` | yes | `transf_ilogit_int` | yes |  |
| `transf.ilogit.mode` | function | `transf_ilogit_mode` | yes | `transf_ilogit_mode` | yes |  |
| `transf.ipft` | function | `transf_ipft` | yes | `transf_ipft` | yes |  |
| `transf.ipft.hm` | function | `transf_ipft_hm` | yes | `transf_ipft_hm` | yes |  |
| `transf.iprobit` | function | `transf_iprobit` | yes | `transf_iprobit` | yes |  |
| `transf.iprobit.int` | function | `transf_iprobit_int` | yes | `transf_iprobit_int` | yes |  |
| `transf.iprobit.mode` | function | `transf_iprobit_mode` | yes | `transf_iprobit_mode` | yes |  |
| `transf.irft` | function | `transf_irft` | yes | `transf_irft` | yes |  |
| `transf.isqrt` | function | `transf_isqrt` | yes | `transf_isqrt` | yes |  |
| `transf.lnortod.logis` | function | `transf_lnortod_logis` | yes | `transf_lnortod_logis` | yes |  |
| `transf.lnortod.norm` | function | `transf_lnortod_norm` | yes | `transf_lnortod_norm` | yes |  |
| `transf.lnortord` | function | `transf_lnortord` | yes | `transf_lnortord` | yes |  |
| `transf.lnortorr` | function | `transf_lnortorr` | yes | `transf_lnortorr` | yes |  |
| `transf.lnortortet.digby` | function | `transf_lnortortet_digby` | yes | `transf_lnortortet_digby` | yes |  |
| `transf.lnortortet.pearson` | function | `transf_lnortortet_pearson` | yes | `transf_lnortortet_pearson` | yes |  |
| `transf.logit` | function | `transf_logit` | yes | `transf_logit` | yes |  |
| `transf.pft` | function | `transf_pft` | yes | `transf_pft` | yes |  |
| `transf.probit` | function | `transf_probit` | yes | `transf_probit` | yes |  |
| `transf.r2toz` | function | `transf_r2toz` | yes | `transf_r2toz` | yes |  |
| `transf.rpbtod` | function | `transf_rpbtod` | yes | `transf_rpbtod` | yes |  |
| `transf.rpbtorbis` | function | `transf_rpbtorbis` | yes | `transf_rpbtorbis` | yes |  |
| `transf.rtod` | function | `transf_rtod` | yes | `transf_rtod` | yes |  |
| `transf.rtorpb` | function | `transf_rtorpb` | yes | `transf_rtorpb` | yes |  |
| `transf.rtoz` | function | `transf_rtoz` | yes | `transf_rtoz` | yes |  |
| `transf.ztor` | function | `transf_ztor` | yes | `transf_ztor` | yes |  |
| `transf.ztor.int` | function | `transf_ztor_int` | yes | `transf_ztor_int` | yes |  |
| `transf.ztor.mode` | function | `transf_ztor_mode` | yes | `transf_ztor_mode` | yes |  |
| `transf.ztor2` | function | `transf_ztor2` | yes | `transf_ztor2` | yes |  |
| `as.data.frame` | generic | `as_data_frame` | yes | `as_data_frame` | yes |  |
| `as.matrix` | generic | `as_matrix` | yes | `as_matrix` | yes |  |
| `cbind` | generic | `cbind` | yes | `cbind` | yes |  |
| `head` | generic | `head` | yes | `head` | yes |  |
| `print` | generic | `print` | yes | `print` | yes | Python: the built-in print() shows an object's text form; Julia: print falls back to show() |
| `rbind` | generic | `rbind` | yes | `rbind` | yes |  |
| `tail` | generic | `tail` | yes | `tail` | yes |  |
