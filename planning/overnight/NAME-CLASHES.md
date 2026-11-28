# Name clashes sweep (Julia `Metafor`, Python `metafor`), 2026-11-28

Method: a script read every top-level `function`, one-line method and `struct` in `src/port/*.jl` (main-module files, including the
new `tr_*.jl`; files that open their own `module` were excluded because their names are private to them), grouped by name, and compared
positional signatures. Python: AST scan of `src/metafor/*.py` plus the import lines of `__init__.py`. Nothing was run to prove dispatch
order; findings come from reading the definitions.

## Julia: names defined in more than one main-module file (32)
Almost all are legitimate extra methods of one generic (`coef`, `predict`, `confint`, `Base.show`, `Base.getproperty` and so on, each on
its own type). The ones that matter:

| Name | Where | Kind | Action |
|---|---|---|---|
| `_optim_nm` | optim_mv.jl vs selmodel.jl | SAME signature (keywords differ only): selmodel.jl silently replaced rma_mv's Nelder-Mead; broke kon-opt-optim-Nelder-Mead and sp-SPLIN-NM | FIXED earlier: rma_mv's copy is `_mv_optim_nm` |
| `_optim_numgrad` | optim_mv.jl (2 positional + `ndeps` keyword) vs selmodel.jl (3 positional) | different arity, no overlap today | RENAMED rma_mv's copy to `_mv_optim_numgrad` (2 uses, optim_mv.jl) |
| `_tr_rclass` | tr_missing_plot_methods.jl:41 vs tr_rma_model_object_utilities.jl:78 | SAME signature `(x)`: whichever file is included last silently wins. The two bodies differ (one knows `PermutestRmaUni`, `Dict` classes and `regplot`; the other knows `robust.rma` and `RmaUniSelmodel`) | NOT FIXED (tr_* off limits). Suggest `_trp_rclass` in tr_missing_plot_methods.jl, or merge the two bodies |
| `_tr_chkclass` | same two files | arities 1 vs 2, keywords differ; no overlap | report only; suggest the same file prefix rename |
| `_tr_coefnames` | tr_contrast_pair_vector_matrix_helpers.jl:130 `(x)` vs tr_missing_plot_methods.jl:195 `(x,y,z)` | no overlap | report only |
| `_rround` | fmt.jl `(x::Real, digits::Real)` (R's round algorithm) vs uni_methods.jl:828 `(v, d) = round(v; digits=d)` | the `Any` fallback in uni_methods is unreachable for numbers: its callers (anova/hyp printing, lines 813 and 822) get fmt's R-style rounding | NOT RENAMED: a rename would change output (half-even `round` vs R's algorithm). Behaviour is what has always run; decide if uni_methods should call `_rround` from fmt explicitly and drop its fallback |
| `_isna` | print_s5.jl (`Missing`, `Real`) vs permutest.jl `(v)` fallback | different specificity, same meaning | harmless; no change |
| `_expand1` | forest.jl:13 (3 args) vs uni_methods.jl:830 (2 args) | different arity, no overlap | not touched (forest.jl is a plot file) |
| `se` | tr_deltamethod_and_se_generics.jl defines `se(::Any; kwargs...)` plus `se(::Rma)`; w6_methods.jl `se(::RmaGlmm)` | the `Any` catch-all changes what `se(x)` does for any type without its own method (it used to be a MethodError) | report only: confirm that is intended |
| `coef`, `vcov` | tr_deltamethod_and_se_generics.jl adds `(::DeltaMethod)` | new type, no clash | none |

No clash was found for top-level constants or structs across main-module files (the repeated `yi`, `vi`, `res` hits are locals). `_RESERVED` and
`EPS` repeat only inside submodules.

Not renamed on purpose: names in selmodel.jl (W4 is still working there). The rename I would ask for there: `_optim_nm` to
`_sel_optim_nm`, `_optim_numgrad` to `_sel_optim_numgrad`, `_optim_bfgs` to `_sel_optim_bfgs`, `_optim_vmmin` to `_sel_optim_vmmin`,
`_optim_cgmin` to `_sel_optim_cgmin` (only the first two clash today, the rest follow the same convention).

Checks after the rename: `include("src/Metafor.jl"); using .Metafor` loads with no warning; W5 rma_mv optimizer cases
(kon-opt-optim*, berkey-UN-opt*, sp-SPLIN-NM; 20 testsets) pass 20 of 20 at 2 threads; full w5_mv rerun result is in the last line below.

## Python: shadowing through `__init__.py`
- There is no `from x import *` anywhere in `__init__.py`; all imports are explicit, so no silent star shadowing.
- Names imported from two modules (later line wins): `leave1out, hatvalues, weights, rstandard, rstudent, influence, cooks_distance, dfbetas`
  are imported from `uni_methods` and then from `w4_influence` (line 64), so the W4 versions are the public ones. `weights` is then
  redefined as a wrapper that sends `RmaMh`/`RmaPeto` to W2's version. This is intended (decision 2026-11-27) but the comment at
  `__init__.py` lines 59-60 still says "keep the W2 versions": stale text, not changed.
- Module-level public names defined in several modules but NOT exported with the same name, so no shadowing in the package namespace:
  `cumul` (w3_cumul only exports `plot_cumul`; `cumul` comes from w4_influence), `vif` (w4_bias exported; w6_glmm_methods has its own and is
  imported as a module), `AIC/BIC/coef/vcov/logLik/nobs/predict/residuals/df_residual/fitstats` (uni_methods exported; w6_glmm_methods
  imported as a module only), `selmodel` (_selmodel vs w4_selmodel), and many print helpers (`fmtx`, `get_digits`, `render_*`, `format_real`) that
  are private to their own module. Worth a look if any module later does `from .x import name` for one of them. Duplicated tr_* modules:
  `tr_print_rma_mv.py` / `tr_print_rma_mv_R_style_text_output_for_multilevel_fits_.py` and the two `tr_Printing_of_permutest_gosh...` files define the
  same `render_*` names: one copy of each should go before they are imported.
- Not fixed, as requested.
