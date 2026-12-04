# Python lane: rma_mh/peto and S3 methods of uni, ls, mv, glmm (3 Dec 2026). Saved by the parent session from the agent's hand-back.

R 4.6.0, metafor 5.3.4 (/Users/z3437171/metafor-work/Rlib-5.3-4). 116 models, 2,345 cases = 2,274 pass + 71 fail + 0 skipped. Files: planning/w5/py-mh-methods/ (record-mh-methods-py-fresh.json with struct_proposal_for_gen_py; re-run: Rscript export_datasets.R; python3 build_spec.py; Rscript run_r.R; run_py.py; compare.py; make_record.py).

## Tolerances (one per kind, fixed before the run): |py-R| <= abs + rel*|R|
cf (mh, peto, uni, ls fits and methods) 1e-10, 1e-8; root (confint tau2 uni) 1e-7, 1e-5; mv 1e-8, 1e-5; mvroot 1e-6, 1e-4; glmm 1e-6, 1e-4. NA positions equal (NA and NaN not told apart), Inf sign equal, strings, counts, dims exact. Print/summary at width 80 identical after trimming blanks. Errors: both must stop, same text after whitespace normalisation. Warnings recorded, not scored (R 33, Python 33, both 31).
Names are compared only where the Python result carries names; the port mostly returns plain arrays, so 677 of 2,345 cases (mhpeto 241, methods 363, mv 43, glmm 30) are NOT checked for names. "Passed" does not mean "same names".

## Counts
| STRUCT key | R cases | pass | fail | rule status |
|---|--:|--:|--:|---|
| mhpeto | 744 | 723 | 21 | Partly |
| methods (uni, ls) | 1144 | 1103 | 41 | Partly |
| methods_print | 64 | 62 | 2 | Partly |
| mv_methods | 229 | 226 | 3 | Partly |
| mv_methods_print | 16 | 16 | 0 | Measured |
| glmm_methods | 136 | 135 | 1 | Partly |
| glmm_methods_print | 12 | 9 | 3 | Partly |
All 116 R error cases are errors in Python; 101 have the same text. Largest share of allowance used among passing: cf 0.64, mv 0.61, glmm 0.48.
Key mapping: mhpeto replaces the old key; methods and methods_print split the old methods and uni part of print; mv_methods* and glmm_methods* have no old key.

## Discrepancies (R is truth; none hidden, no tolerance changed)
1. sigma() missing for rma_uni and rma_ls (32 cases). R sigma(rma(..., method="FE")) = 3.561753; Python raises "no applicable method for 'sigma'".
2. ranef()/blup() on rma_mh and rma_peto: different error text (14 cases).
3. na.action argument: R disregards it in rma.mh/peto/uni/mv (warning); the port accepts it (7 cases; a port extension).
4. vcov(type="obs"/"resid") under na.exclude: R pads to all k rows (13x13 bcg), Python returns 11x11 (rma_mv 12x12 vs 13x13) (3 cases).
5. rma_ls scale part: se.alpha[1] R 3.15003870817474 vs Python 3.1500413503975597 (ML, rel 8e-7); REML 3.41997148578602 vs 3.4200563091315863 (rel 2.5e-5); REML print/summary differ in the 4th decimal (6 cases).
6. rma_mh print/summary with every study double-zero: R prints "CMH = NA, df = 1, p-val = NA"; Python prints "test value not computable for these data" (2 cases).
7. rma_mh with data vectors of different length: different error text (1 case).
8. rma_mv just outside tolerance (2 cases): predict(newmods=c(1975,1990)) ci.lb[2] R -0.000923752615806711, Python -0.0009238025088086077 (abs gap 5.0e-8, allowed 1.9e-8); ranef similar.
9. rma_glmm (4 cases): CM.EL se.tau2 R 0.161211675714032 vs Python 0.16118929765921935; CM.EL Wald "Wld(df = 12)" R 268.4537 vs Python 163.0895 (known gap); UM.FS summary last digit.

## Not covered
Influence family (own record); robust, vif, profile, permutest, trimfill, selmodel, matreg (other lanes); rma_mv confint for one named component, tau2.levels, sparse, R=, user W, spatial; rma_glmm UM.RS, CM with moderators, control options; rma_uni GENQ, HSk, DLIT, SJIT, targs; as_data_frame, format, render, update, simulate, formula; other digits/widths; names on the 677 cases; optimisers run once.
About 55 minutes. Two thirds of first failures were harness faults.
