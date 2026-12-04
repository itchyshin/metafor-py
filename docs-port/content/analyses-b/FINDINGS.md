# Findings for the package owners (analyses-b)

Checked against R metafor 5.3-4 (private library). Python: `metafor-py-m2/src`. Julia: `Metafor.jl-m2`.
Scripts: `binary/`, `multilevel/`, `multivariate/` (run from this folder; `compare.py` lists every difference).

## Summary

Of all compared quantities, none differs from R by more than 1e-6. Largest difference: 8.0e-7, the random-effects
correlation `rho` of the `vcalc`-based unstructured model (see item 2). Binary-data methods agree to about 1e-13.

## 1. Defect (Python and Julia): interaction `outcome:year` in `mods` loses a column

Call (same in both languages, with `V = bldiag(blocks)`, data `dat.berkey1998`, `yearc = year - 1983`):

    rma.mv(yi, V, mods = ~ 0 + outcome + outcome:yearc, random = ~ outcome | trial, struct = "UN", data = dat, method = "ML")

- R 5.3-4: 4 coefficients, named `outcomeAL`, `outcomePD`, `outcomeAL:yearc`, `outcomePD:yearc`
  (beta = -0.33513, 0.34790, -0.01083, 0.00097; logLik 6.0043; QE 125.756).
- Python (`rma_mv(mods="~ 0 + outcome + outcome:yearc", ...)`) and Julia (`rma_mv(...; mods="~ 0 + outcome + outcome:yearc", struct_="UN")`):
  3 coefficients, `p = 3` (beta = -0.33728, 0.34550, 0.00514; logLik 5.9116). The two interaction columns are collapsed into one
  common slope, so a different (smaller) model is fitted. Python and Julia agree with each other to 1e-13, so the cause is
  probably shared in the formula-to-model-matrix step (a numeric variable in an interaction with a factor that has its main
  effect already in the model).
- The scripts avoid the call by writing the same model with two explicit columns `yearc_AL`, `yearc_PD`
  (`~ 0 + outcome + yearc_AL + yearc_PD`), which all three languages fit identically. The site page does not show the
  interaction form. Worth checking `~ factor:numeric` and `~ factor*numeric` in `rma_uni` and `rma_mv` model matrices too (not tested here).

## 2. Near the 1e-6 line: optimiser tolerance in `rma_mv` with `struct = "UN"`

All differences are under 1e-6, but the unstructured models show the largest ones:

| Model | Largest difference from R | Quantity |
|---|---|---|
| UN, ML, V from `vcalc` (rho = 0.5) | 8.0e-7 | correlation of random effects |
| same | 7.1e-7 | confidence limit of a coefficient |
| UN, ML, `bldiag` V | 2.5e-8 | correlation of random effects |
| UN, REML, `bldiag` V | 1.1e-7 | correlation of random effects |
| three-level (`district/school`) | 2.0e-9 | confidence limits |

The log-likelihood differs by about 1e-10 or less in the same fits, so the likelihood is nearly flat and the three optimisers stop
at slightly different points; this is not a different model. Python and Julia agree with each other to 1e-12 or better in all
fits, so both follow the same path and stop at the same point, which is a little different from R's `nlminb`. If a tighter
agreement with R is wanted (1e-8 or better for `rho`), the stopping rule of the optimiser is the place to look.
No convergence warnings appeared in any language.

## 3. Differences in call shape (not defects)

- Julia: `struct` is a reserved word, so the keyword is `struct_` (`rma_mv(...; struct_ = "UN")`). Page text should say so.
- Julia: `LinearAlgebra` and `JSON` are not dependencies of the package environment, so a script run with `--project=<package>` cannot
  `using` them. The scripts write JSON with a small helper (`jsonlite_min.jl`) and avoid `diag`.
- Python: `anova(full, reduced)` result has `.pval`, `.LRT`; Julia the same. R: `$LRT`, `$pval`. Consistent.
- Python and Julia take `mods` and `random` as formula strings (`"~ 0 + outcome"`); R takes formulas. Consistent between the two.
- Python and Julia `rma_mh` expose `TA`, `TAp`, `MH`, `MHp`. For `measure = "RR"` R gives `NA` for the Tarone statistic (written as null in
  the JSON files); Julia returns `missing`. Handled in the scripts with an `isfinite` check.

## 4. Suspected R issues

None found in these analyses. Nothing appended to POSSIBLE-R-ISSUES.md.
