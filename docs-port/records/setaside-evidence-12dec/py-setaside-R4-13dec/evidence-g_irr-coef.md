# Rule R4 evidence, case g_irr/coef (record of the covering group: pc_coef_fresh, lane py-predict-confint-allclasses-r14)

Fit: `rma_glmm(x1i, t1i, x2i, t2i, measure='IRR', model='UM.FS')` on the 8-study data typed in the lane's spec.json (data set RG); the lane's case id is `g_irr`.
R 4.6.0, metafor 5.3.4, lme4 2.0.1 (live run 12 Dec 2026, front door `rma.glmm(control = list(glmerCtrl = ...))`; `r4_spread.R`, `r4_R_spread.json`). Port: metafor-py-m2 at 65399173, re-measured (`py_girr.py`, `py_girr.json`): values identical to the lane's out-py.json.
The R default run reproduces the lane's stored oracle to the last printed digit (asserted in `build_r4_tables.py`).

## coef (beta, intrcpt)

Port 0.3114832106; R default 0.3114821678; gap 1.043e-06 (relative 3.35e-06); outside kind B tolerance (relative 1e-6, absolute 1e-8): True.

| R setting | required by R4 | lme4 convergence warning | R value | port minus R |
|---|---|---|---|---|
| default | yes | no | 0.3114821678 | +1.043e-06 |
| bobyqa_tight | yes | no | 0.311484976 | -1.765e-06 |
| NelderMead_tight | yes | no | 0.3114278417 | +5.537e-05 |
| nloptwrap | yes | yes: Model failed to converge with max|grad| = 0.0102563 (tol = 0.002, component 1) | 0.3116121929 | -1.290e-04 |
| nloptwrap_tight | no | no | 0.3114850227 | -1.812e-06 |
| nloptwrap_NM_tight | no | no | 0.3114849638 | -1.753e-06 |
| bobyqa_default | no | no | 0.311484769 | -1.558e-06 |
| NelderMead_default | no | no | 0.3114278417 | +5.537e-05 |
| bobyqa_tight_pwrss | no | no | 0.311484961 | -1.750e-06 |
| NelderMead_tight_pwrss | no | no | 0.3114278417 | +5.537e-05 |
| bobyqa_tight_noinit | no | no | 0.3114849633 | -1.753e-06 |

- R range over the four required settings (default, bobyqa_tight, NelderMead_tight, nloptwrap): [0.3114278417, 0.3116121929], spread 1.844e-04; port inside: **True**; spread exceeds the gap 1.043e-06: **True**.

- R range over the three of them without a convergence warning (default, bobyqa_tight, NelderMead_tight): [0.3114278417, 0.311484976], spread 5.713e-05; port inside: **True**; spread exceeds the gap 1.043e-06: **True**.

- R range over the all 11 settings run: [0.3114278417, 0.3116121929], spread 1.844e-04; port inside: **True**; spread exceeds the gap 1.043e-06: **True**.

## Verdict

R4 met on every reading: the port's beta lies inside R's range over the four required settings and also inside R's range over the three that raised no lme4 warning (spread 5.7e-5, against a gap of 1.04e-6, both well above the gap).

## What R's reported figure measures (same run: `r4_devfun.R`, `r4_devfun.json`)

rma.glmm builds logLik, deviance and AIC for UM.FS from lme4's `deviance()` of the fitted object. That figure is not the objective the optimiser minimises. At R's four end points `deviance()` is default 8.7129969, bobyqa_tight 8.7128910, NelderMead_tight 8.7103462, nloptwrap 8.7797006, while lme4's own deviance function (nAGQ = 7) evaluated at the same four end points gives 10.3923650219, 10.3923650202, 10.3923656283, 10.3924274200. The port's (beta, tau2) with the study effects re-optimised on that objective gives 10.3923650209 (an upper bound, because the port does not expose its study effects). That is 9.7e-10 from R's default end point and 7.1e-10 from R's tight bobyqa end point, and 6.1e-07 below R's tight Nelder_Mead end point. On the optimiser's own objective the port is therefore as good as R's best end point; the reported logLik, AIC and deviance differ because that reported figure moves with the end point by far more than the objective does.
